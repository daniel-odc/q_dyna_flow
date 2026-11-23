# -*- coding: utf-8 -*-
"""
/***************************************************************************
 Q Dyna Flow
 UI Scenario tab: scenario information, "New scenario" frame (opened from the scenario list)
                              -------------------
    Project     :   QDynaFlow
    Version     :   0.1
    Date        :   2026-11-02
    Author      :   OpenDC
    Email       :   dmarin@open-dc.com
 ***************************************************************************/
"""
import logging

import pyogrio
from qgis.PyQt.QtCore import Qt
from qgis.PyQt.QtGui import QIcon
from qgis.PyQt.QtWidgets import QButtonGroup, QHBoxLayout, QPlainTextEdit, QPushButton, QRadioButton, QToolButton, \
    QVBoxLayout, QWidget

from ...engine import checks, config as cfg, InputDataError, QDynaFlowError, Scenario
from ...engine.network import read_layer
from .layer_choice import LayerChoice
from ...tab_base import TabBase
from ...translation import tr
from ... import qgis_layers as ql
from ... import ui_utils as uiu
from ... import ui_config as uicfg

TYPE_LABELS = {cfg.k_ped: tr('Pedestrians'), cfg.k_cars: tr('Cars'), cfg.k_abstract: tr('Abstracts')}
KINDS = (cfg.k_network, cfg.k_od_nodes)


class IssuesPanel(QWidget):
    """
    Foldable list of the issues of a layer: a header (number of errors and warnings) unfolding a text box, and a
    button fixing some issues (shown when they can be fixed)
    :param fix: (tooltip, function) of the fix button
    """

    def __init__(self, parent=None, fix=None):
        super().__init__(parent)
        layout, header = QVBoxLayout(self), QHBoxLayout()
        layout.setContentsMargins(12, 0, 0, 0)
        self.header = QToolButton()
        self.header.setToolButtonStyle(Qt.ToolButtonTextBesideIcon)
        self.header.setAutoRaise(True)
        self.header.setCheckable(True)
        self.header.toggled.connect(self._fold)
        self.fix = QToolButton()
        self.fix.setIcon(QIcon(uicfg.icons['fix']))
        self.fix.setAutoRaise(True)
        if fix is not None:
            self.fix.setToolTip(fix[0])
            self.fix.clicked.connect(fix[1])
        self.fix.hide()
        self.text = QPlainTextEdit()
        self.text.setReadOnly(True)
        self.text.setMaximumHeight(110)
        header.addWidget(self.header)
        header.addWidget(self.fix)
        header.addStretch()
        layout.addLayout(header)
        layout.addWidget(self.text)
        self._fold(False)

    def _fold(self, unfolded):
        self.header.setArrowType(Qt.DownArrow if unfolded else Qt.RightArrow)
        self.text.setVisible(unfolded)

    def set_issues(self, issues, fixable=False):
        """Shows the issues [(level, message)]: unfolded if there are errors; the fix button if `fixable`"""
        self.fix.setVisible(fixable)
        errors = sum(level == checks.ERROR for level, _ in issues)
        warnings = len(issues) - errors
        text = tr('Checks: {errors} error(s), {warnings} warning(s)').format(errors=errors, warnings=warnings) \
            if issues else tr('Checks: no issue found')
        uiu.set_status(self.header, text, 'error' if errors else 'warning' if warnings else 'ok')
        self.text.setPlainText('\n'.join((tr('Error: {message}') if level == checks.ERROR else
                                          tr('Warning: {message}')).format(message=message)
                                         for level, message in issues))
        uiu.set_enabled([self.header], bool(issues), tr('The checks found no issue.'))
        self.header.setChecked(bool(errors))
        self._fold(bool(errors))


class TabScenario(TabBase):
    """
    Scenario tab
    :param parent: main UI logic (`UiLogic`)
    """
    UI_FILE = 'tab_scenario.ui'

    def __init__(self, parent=None):
        super().__init__(parent)

        # # UI widgets: types, network and OD-node layer choices of the "New scenario" frame (hidden until opened)
        self.type_buttons = {}
        self.group_types = QButtonGroup(self)
        for scenario_type in cfg.SCENARIO_TYPES:
            self.type_buttons[scenario_type] = QRadioButton(TYPE_LABELS[scenario_type])
            self.group_types.addButton(self.type_buttons[scenario_type])
            self.layoutTypes.addWidget(self.type_buttons[scenario_type])
        self.layoutTypes.addStretch()
        self.network, self.od_nodes = LayerChoice(cfg.k_network), LayerChoice(cfg.k_od_nodes)
        self.layoutNetwork.addWidget(self.network)
        self.layoutOdNodes.addWidget(self.od_nodes)
        self.groupNew.hide()
        self._new_project = None            # project of the open "New scenario" frame

        # # UI widgets: scenario information, with the update of the name and layers, and the checks of the layers
        for button in (self.pushUpdateName, self.pushUpdateNetwork, self.pushUpdateOdNodes):
            button.setIcon(QIcon(uicfg.icons['update']))
        self.frameRename.hide()
        self.updates, self.update_frames, self.issues = {}, {}, {}
        self._checked = {}      # {(kind, file): (file time, type, CRS, tolerance, fields..., issues, duplicates)}
        self._shown = None                  # scenario shown
        for kind, layout, checks_layout in ((cfg.k_network, self.layoutNetworkUpdate, self.layoutNetworkChecks),
                                            (cfg.k_od_nodes, self.layoutOdNodesUpdate, self.layoutOdNodesChecks)):
            frame, frame_layout, buttons = QWidget(), QVBoxLayout(), QHBoxLayout()
            frame_layout.setContentsMargins(12, 0, 0, 6)
            self.updates[kind] = LayerChoice(kind, options=(LayerChoice.PROJECT, LayerChoice.IMPORT))
            apply, cancel = QPushButton(), QPushButton()
            cancel.setIcon(QIcon(uicfg.icons['cancel']))
            cancel.setToolTip(tr('Cancel'))
            apply.setIcon(QIcon(uicfg.icons['apply']))
            apply.setToolTip(tr('Apply'))
            apply.clicked.connect(lambda _, k=kind: self._apply_update(k))
            cancel.clicked.connect(lambda _, k=kind: self.update_frames[k].hide())
            buttons.addStretch()
            buttons.addWidget(apply)
            buttons.addWidget(cancel)
            frame_layout.addWidget(self.updates[kind])
            frame_layout.addLayout(buttons)
            frame.setLayout(frame_layout)
            frame.hide()
            layout.addWidget(frame)
            self.update_frames[kind] = frame
            self.issues[kind] = IssuesPanel(fix=(tr('Drop duplicates'), self._drop_duplicates)
                                            if kind == cfg.k_od_nodes else None)
            checks_layout.addWidget(self.issues[kind])

        # # Connect to actions:
        self.lineName.textChanged.connect(self._name_changed)
        self.group_types.buttonClicked.connect(self._type_changed)
        self.radioCopy.toggled.connect(self._start_changed)
        self.comboSource.activated.connect(lambda: self.radioCopy.setChecked(True))
        self.comboSource.currentTextChanged.connect(self._start_changed)
        self.pushCreate.clicked.connect(self._create)
        self.pushCancel.clicked.connect(self._close_new)
        self.pushUpdateName.clicked.connect(self._show_rename)
        self.pushRenameApply.setIcon(QIcon(uicfg.icons['apply']))
        self.pushRenameApply.clicked.connect(self._rename)
        self.lineRename.returnPressed.connect(self._rename)
        self.pushRenameCancel.clicked.connect(self.frameRename.hide)
        self.pushUpdateNetwork.clicked.connect(lambda: self._show_update(cfg.k_network))
        self.pushUpdateOdNodes.clicked.connect(lambda: self._show_update(cfg.k_od_nodes))

    # # New scenario frame ------------------------------------------------------
    @property
    def _source(self):
        """Scenario copied (None: empty scenario)"""
        return self.project.scenarios.get(self.comboSource.currentText()) if self.radioCopy.isChecked() else None

    @property
    def _type(self):
        return next(t for t, button in self.type_buttons.items() if button.isChecked())

    def _stem(self):
        return self.lineName.text().strip() or tr('scenario')

    def show_new(self, source=None):
        """Opens the "New scenario" frame: empty pedestrian scenario, or copy of the scenario `source`"""
        names = self.project.ordered_names()
        self.comboSource.blockSignals(True)
        self.comboSource.clear()
        self.comboSource.addItems(names)
        self.comboSource.setCurrentText(source or self._parent.current_name or '')
        self.comboSource.blockSignals(False)
        uiu.set_enabled((self.radioCopy, self.comboSource), bool(names), tr('The project has no scenario to copy.'))
        self.type_buttons[cfg.SCENARIO_TYPES[0]].setChecked(True)
        self.lineName.setText(tr('{name} - copy').format(name=source) if source else '')
        self.radioCopy.blockSignals(True)
        (self.radioCopy if source else self.radioEmpty).setChecked(True)
        self.radioCopy.blockSignals(False)
        self.labelError.clear()
        self._start_changed()
        self._new_project = self.project
        self.groupNew.show()
        self.groupInfo.hide()
        self.labelHint.hide()
        self.lineName.setFocus()

    def _start_changed(self):
        """Copy: type of the source, its layers selected; empty scenario: new layers"""
        source = self._source
        if source is not None:
            self.type_buttons[source.type].setChecked(True)
        uiu.set_enabled(self.type_buttons.values(), source is None,
                        tr('A copy has the type of the scenario it is copied from.'))
        for choice, key in ((self.network, cfg.k_network), (self.od_nodes, cfg.k_od_nodes)):
            choice.reset(self.project, self._type, f'{self._stem()}_{key}',
                         source.sources.get(key) if source is not None else None)

    def _name_changed(self):
        for choice, key in ((self.network, cfg.k_network), (self.od_nodes, cfg.k_od_nodes)):
            choice.set_stem(f'{self._stem()}_{key}')

    def _type_changed(self):
        for choice in (self.network, self.od_nodes):
            choice.set_type(self._type)

    def _close_new(self):
        self.groupNew.hide()
        self.refresh_ui()

    @uiu.waiting(tr('Creating the scenario...'))
    def _create(self):
        """Creates the layers to create, then the scenario with these layers"""
        name, source = self.lineName.text().strip(), self._source
        try:
            self.project.check_name(name)
            names = [choice.check() for choice in (self.network, self.od_nodes)]
            new = [n for n, choice in zip(names, (self.network, self.od_nodes)) if choice.choice != choice.PROJECT]
            if len(new) == 2 and new[0] == new[1]:
                raise InputDataError(tr('The network and OD-node layers must have different names.'))
            files = {cfg.k_network: self.network.apply(), cfg.k_od_nodes: self.od_nodes.apply()}
        except (InputDataError, OSError, ValueError) as error:
            uiu.report(str(error), 'error')
            return
        scenario = self.project.copy(source.name, name) if source is not None else \
            self.project.add(Scenario(name, type=self._type))
        for key, file in files.items():
            if scenario.sources.get(key) != file:          # another layer: the network is built again
                scenario.sources[key] = file
                scenario.sources.pop(cfg.k_fields if key == cfg.k_network else cfg.k_od_id_field, None)
                scenario.network = None
        self.groupNew.hide()
        self._parent.update_project(names=[name], refresh=False)
        self._parent.select_scenario(name)
        self._parent.dlg.tabAll.setCurrentWidget(self._parent.dlg.tabNetwork)

    # # Update of the scenario ----------------------------------------------------------
    def _show_rename(self):
        self.lineRename.setText(self.scenario.name)
        self.labelUpdateError.clear()
        self.frameRename.show()
        self.lineRename.setFocus()
        self.lineRename.selectAll()

    def _rename(self):
        name = self.lineRename.text().strip()
        if name != self.scenario.name:
            try:
                self._parent.rename_scenario(self.scenario.name, name)
            except (InputDataError, OSError) as error:
                uiu.report(str(error), 'error')
                return
        self.frameRename.hide()
        self.labelUpdateError.clear()

    def _show_update(self, kind):
        """Opens the choice of another layer of the project, or of a file to import"""
        free = self.project.free_layer_name(f'{self.scenario.name}_{kind}')[:-len('.gpkg')]
        self.updates[kind].reset(self.project, self.scenario.type, free, self.scenario.sources.get(kind))
        self.labelUpdateError.clear()
        self.update_frames[kind].show()

    @uiu.waiting(tr('Updating the scenario...'))
    def _apply_update(self, kind):
        """The scenario uses the layer chosen (imported if needed): its network is built again"""
        s = self.scenario
        try:
            file = self.updates[kind].apply()
        except (InputDataError, OSError, ValueError) as error:
            uiu.report(str(error), 'error')
            return
        if file != s.sources.get(kind):
            s.sources[kind] = file
            s.sources.pop(cfg.k_fields if kind == cfg.k_network else cfg.k_od_id_field, None)
            s.network = None
        self.update_frames[kind].hide()
        self.labelUpdateError.clear()
        self._parent.update_project(names=[s.name], refresh=False)
        self._parent.select_scenario(s.name)

    # # Checks of the layers ------------------------------------------------------------
    def _issues(self, kind):
        """
        Issues of the network or OD-node layer of the scenario (kept until the file or the scenario changes)
        :return: issues [(level, message)], duplicates (OD nodes: see checks.od_id_duplicates)
        """
        s, file = self.scenario, self.scenario.sources.get(kind)
        if not file:
            return [(checks.ERROR, tr('No layer.'))], (0, {})
        path = self.project.layers_folder / file
        if not path.is_file():
            return [(checks.ERROR, tr('File {file} not found in the layers folder of the project.').format(
                file=file))], (0, {})
        id_field = s.sources.get(cfg.k_od_id_field) or cfg.f_od_id
        key = (path.stat().st_mtime, s.type, self.project.crs, s.settings.node_tolerance, s.sources.get(cfg.k_fields),
               id_field)
        if self._checked.get((kind, file), (None,))[:-2] != key:
            duplicates = (0, {})
            try:
                layer = read_layer(path)
            except (pyogrio.errors.DataSourceError, pyogrio.errors.DataLayerError, OSError) as error:
                issues = [(checks.ERROR, tr('Layer not read: {error}').format(error=error))]
            else:
                try:
                    if kind == cfg.k_network:
                        issues = checks.check_input_network(layer, s.type, self.project.crs,
                                                            s.sources.get(cfg.k_fields))
                    else:
                        issues = checks.check_input_od_nodes(layer, self.project.crs, s.settings.node_tolerance,
                                                             id_field)
                        duplicates = checks.od_id_duplicates(layer, id_field, s.settings.node_tolerance)
                except (QDynaFlowError, ValueError, KeyError) as error:
                    issues = [(checks.ERROR, str(error))]
            self._checked[(kind, file)] = (*key, issues, duplicates)
        return self._checked[(kind, file)][-2:]

    def _drop_duplicates(self):
        """Drops the duplicated OD nodes of the OD-node layer (first node of each OD id kept), once confirmed"""
        s = self.scenario
        file, id_field = s.sources[cfg.k_od_nodes], s.sources.get(cfg.k_od_id_field) or cfg.f_od_id
        count, places = self._issues(cfg.k_od_nodes)[1]
        message = tr('Drop {count} duplicated OD nodes from {file}? The first node of each ID is kept; the layer is '
                     'modified for every scenario using it.').format(count=count, file=file)
        if places:
            listed = [(od_id, *points) for od_id, points in places.items()]
            nodes = ', '.join(map(str, listed[:checks.MAX_IDS])) + \
                (f' (+{len(listed) - checks.MAX_IDS})' if len(listed) > checks.MAX_IDS else '')
            message += '\n\n' + tr('Nodes {nodes} have duplicates in their ID but have different locations. If you '
                                    'press "Yes", you will lose the duplicated nodes.\nIf you press "No", please '
                                    'rename the IDs before going further.').format(nodes=nodes)
        if not uiu.ask_yes_no(self, message):
            return
        with uiu.busy(self, tr('Dropping the duplicates...')):
            ql.remove_file_layers(self.project.layers_folder / file)        # the file is rewritten
            try:
                dropped = self.project.drop_duplicate_od_nodes(file, id_field)
            except OSError as error:
                uiu.show_message(self, tr('Duplicates not dropped: {error}').format(error=error), error=True)
                return
            logging.getLogger(__package__).info(tr('{count} duplicated OD nodes dropped from {file}.').format(
                count=dropped, file=file))
            s.network = None
            self._parent.select_scenario(s.name)        # layers loaded again, checks done again

    # # Scenario information ------------------------------------------------------
    def refresh_ui(self):
        """Information of the current scenario (the New scenario frame stays open while used)"""
        uiu.set_enabled([self], self.project is not None, tr('No project open: create or open one (Project tab).'))
        if self.project is None or self.project is not self._new_project:
            self.groupNew.hide()
        creating = not self.groupNew.isHidden()
        s = self.scenario
        self.groupInfo.setVisible(s is not None and not creating)
        self.labelHint.setVisible(s is None and not creating)
        self.labelHint.setText(tr('No project: create or open one (menu Project).') if self.project is None else
                               tr('No scenario: click + in the scenario list to create one.'))
        if s is not None:
            self.labelName.setText(s.name)
            self.labelType.setText(TYPE_LABELS.get(s.type, s.type))
            self.labelNetwork.setText(s.sources.get(cfg.k_network, ''))
            self.labelOdNodes.setText(s.sources.get(cfg.k_od_nodes, ''))
            for kind in KINDS:
                issues, duplicates = self._issues(kind)
                self.issues[kind].set_issues(issues, fixable=duplicates[0] > 0)
        if s is None or s.name != self._shown:          # another scenario: the updates are closed
            self.frameRename.hide()
            for frame in self.update_frames.values():
                frame.hide()
            self.labelUpdateError.clear()
        self._shown = s.name if s is not None else None
