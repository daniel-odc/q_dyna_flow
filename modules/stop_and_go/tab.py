# -*- coding: utf-8 -*-
"""
/***************************************************************************
 QDynaFlow
 UI Stop and go tab: the id of the links, the cycles, their phasing (see README.md of this folder)
                              -------------------
    Project     :   QDynaFlow
    Version     :   0.1
    Date        :   2026-11-20
    Author      :   OpenDC
    Email       :   info@open-dc.com
 ***************************************************************************/
"""
import os
import re

from qgis.PyQt.QtCore import QEvent, QTime, Qt
from qgis.PyQt.QtGui import QColor, QIcon, QPixmap
from qgis.PyQt.QtWidgets import QComboBox, QMenu, QSizePolicy, QTableWidgetItem

from ...engine import config as cfg
from .model import C_CYCLE, C_DURATION, C_END, C_START, C_UNIT, ID_FIELD, UNITS
from .phasing_widget import PhasingWidget
from . import sections_layer
from ...help_dialog import HelpDialog
from ...tab_base import TabBase
from ...translation import tr
from ...engine.translation import QT_TR_NOOP
from ... import qgis_layers as ql
from ... import ui_utils as uiu
from ... import ui_config as uicfg

UNIT_NAMES = {'min': QT_TR_NOOP('minutes'), 's': QT_TR_NOOP('seconds')}     # shown translated (tr)


class TabStopAndGo(TabBase):
    """
    Stop and go tab: sets the ``stop_and_go_id`` of the selected links, defines cycles (name, unit, start time, duration, end
    time) and the phasing of the links of each id in a cycle (the go window, in green, of each id)
    :param parent: main UI logic (`UiLogic`)
    """
    UI_FILE = 'tab_stop_and_go.ui'

    def __init__(self, parent=None):
        super().__init__(parent)

        # # UI widgets:
        self.pushSetId.setIcon(QIcon(uicfg.icons['apply']))
        self.pushAddCycle.setIcon(QIcon(uicfg.icons['add']))
        self.pushAddLinks.setIcon(QIcon(uicfg.icons['add']))
        self.checkShowSections.setIcon(QIcon(uicfg.icons['eye']))
        for widget in (self.timeStart, self.spinDuration):                        # as narrow as they need
            widget.setSizePolicy(QSizePolicy.Fixed, QSizePolicy.Fixed)
        self.toolHelp.setIcon(QIcon(uicfg.icons['help']))
        for unit in UNITS:
            self.comboUnit.addItem(tr(UNIT_NAMES[unit]), unit)
        self.comboUnit.setCurrentIndex(self.comboUnit.findData('s'))             # seconds by default
        self.timeEnd.setSpecialValueText(tr('until the end'))                    # 00:00:00: not filled
        self.timeEnd.setMinimumTime(QTime(0, 0))
        self.timeEnd.setFixedWidth(self.timeEnd.fontMetrics().horizontalAdvance(tr('until the end')) + 30)
        self.tableCycles.setColumnCount(5)
        self.tableCycles.setContextMenuPolicy(Qt.CustomContextMenu)               # right-click: remove the cycle
        self.tableCycles.setHorizontalHeaderLabels([tr('Name'), tr('Unit'), tr('Start time'), tr('Duration'),
                                                    tr('End time')])
        self._filling = False
        self.tableCycles.verticalHeader().setVisible(False)
        self.phasing = PhasingWidget()
        self.scrollPhasing.setWidget(self.phasing)
        self.scrollPhasing.viewport().installEventFilter(self)                   # the cycle fits the viewport

        # # Connect to actions:
        self.toolHelp.clicked.connect(lambda: HelpDialog.show_topic(self, 'stop_and_go', tr('Stop and go')))
        self.pushSetId.clicked.connect(self._set_id)
        self.comboUnit.currentIndexChanged.connect(self._unit_changed)
        self.pushAddCycle.clicked.connect(self._add_cycle)
        self.tableCycles.itemChanged.connect(self._cycle_edited)
        self.tableCycles.customContextMenuRequested.connect(self._cycles_menu)
        self.checkShowSections.toggled.connect(self._show_sections)
        self.comboCycle.currentIndexChanged.connect(self._show_phasing)
        self.pushAddLinks.clicked.connect(self._add_links)
        self.phasing.goChanged.connect(self._go_changed)
        self.phasing.invertedChanged.connect(self._inverted_changed)
        self.phasing.removeRequested.connect(self._remove_links)
        self.pushRemoveLegacy.clicked.connect(self._remove_legacy)
        self._unit_changed()

    def eventFilter(self, source, event):
        if source is self.scrollPhasing.viewport() and event.type() == QEvent.Resize:
            self.phasing.set_available_width(source.width())
        return super().eventFilter(source, event)

    @property
    def plan(self):
        return self.scenario.stop_and_go_plan

    # # Id of the links ----------------------------------------------------------------------------------
    def _network_layer(self):
        source = self.scenario.sources.get(cfg.k_network)
        return ql.find_layer(ql.absolute_source(source, self.project.layers_folder)) if source else None

    def _set_id(self):
        """The `stop_and_go_id` of the links selected in the network layer set (the field is added if it is not there)"""
        text = self.lineId.text().strip()
        if not text:
            uiu.show_warning(self, tr('Type a stop and go id.'))
            return
        layer = self._network_layer()
        if layer is None:
            uiu.show_warning(self, tr('Load the network of the scenario (Network tab: "Zoom to current network") and '
                                      'select links on the map.'))
            return
        selected = layer.selectedFeatureIds()
        if not selected:
            uiu.show_warning(self, tr('No link selected in the network of the scenario ({network}).').format(
                network=layer.name()))
            return
        try:
            with uiu.busy(self, tr('Writing the stop and go id...')):
                count = ql.set_values(layer, selected, {ID_FIELD: text})
        except OSError as error:
            uiu.report(str(error), 'error')
            return
        self.scenario.network = None                                         # built again with the field
        if self.checkShowSections.isChecked():                                # the layer shown with the new ids
            self._show_sections(True)
        uiu.report(tr('Stop and go id "{id}" set on {count} links.').format(id=text, count=count), 'ok')
        self._fill_ids()
        self.comboIds.setCurrentIndex(max(self.comboIds.findText(text), 0))

    def _network_ids(self):
        """The distinct stop_and_go_id of the network layer, sorted"""
        values = set()
        layer = self._network_layer()
        if layer is not None:
            index = layer.fields().lookupField(ID_FIELD)
            if index >= 0:
                values = {str(v).strip() for v in layer.uniqueValues(index) if v is not None and str(v).strip() != 'NULL'}
        elif self.scenario.network is not None and ID_FIELD in self.scenario.network.sections.columns:
            values = set(self.scenario.network.sections[ID_FIELD])
        return sorted(v for v in values if v)

    def _fill_ids(self):
        current = self.comboIds.currentText()
        self.comboIds.clear()
        self.comboIds.addItems(self._network_ids())
        self.comboIds.setCurrentIndex(max(self.comboIds.findText(current), 0))
        self._enable()

    def _show_sections(self, checked):
        """The sections with a stop and go id shown on the map (a circle with the id) or hidden"""
        if self.scenario is None:
            return
        name = self.scenario.name
        if not checked:
            sections_layer.hide(name)
            return
        source = self.scenario.sources.get(cfg.k_network)
        layer = sections_layer.create(name, ql.absolute_source(source, self.project.layers_folder),
                                       sections_layer.id_colors(self.plan)) if source else None
        if layer is None:
            uiu.show_warning(self, tr('No stop and go id in the network yet: set it on selected links first.'))
            self.checkShowSections.blockSignals(True)
            self.checkShowSections.setChecked(False)
            self.checkShowSections.blockSignals(False)
            return
        ql.make_visible(layer, exclusive=False)

    # # Cycles -------------------------------------------------------------------------------------------
    def _unit(self):
        return self.comboUnit.currentData() or 'min'

    def _unit_changed(self, *_):
        self.labelDuration.setText(tr('Duration ({unit}):').format(unit=tr(UNIT_NAMES[self._unit()])))

    @staticmethod
    def _seconds(time):
        return float(QTime(0, 0).secsTo(time))

    def _add_cycle(self):
        end = self._seconds(self.timeEnd.time())
        try:
            self.plan.add_cycle(self.lineName.text(), self._unit(), self._seconds(self.timeStart.time()),
                                self.spinDuration.value() * UNITS[self._unit()], end if end > 0 else None)
        except ValueError as error:
            uiu.show_warning(self, tr(str(error)))
            return
        self.save()
        self.lineName.clear()
        self.refresh_ui(select=self.plan.names()[-1])

    def _remove_cycle(self, name):
        if uiu.ask_yes_no(self, tr('Remove the cycle "{name}" and its phasing?').format(name=name)):
            self.plan.remove_cycle(name)
            self.save()
            self.refresh_ui()

    def _cycles_menu(self, position):
        """Right-click on a cycle: remove it"""
        item = self.tableCycles.itemAt(position)
        if item is None:
            return
        menu = QMenu(self)
        remove = menu.addAction(QIcon(uicfg.icons['remove']), tr('Remove cycle'))
        if menu.exec_(self.tableCycles.viewport().mapToGlobal(position)) is remove:
            self._remove_cycle(self.tableCycles.item(item.row(), 0).data(Qt.UserRole))

    @staticmethod
    def _parse_time(text):
        """Seconds of a time typed as `h:mm:ss`, `h:mm` or a number of seconds; None if it is empty or the text of an
        open end; ValueError if it is not a time"""
        text = text.strip()
        if not text or text == tr('until the end'):
            return None
        parts = text.replace(',', '.').split(':')
        if len(parts) > 3 or not all(re.fullmatch(r'\d+(\.\d+)?', part.strip()) for part in parts):
            raise ValueError(text)
        return sum(float(part) * 60 ** i for i, part in enumerate(reversed(parts)))

    def _cycle_edited(self, item=None, unit=None):
        """A cell of the table of cycles edited (or the unit of a row changed): the cycle changed if it is valid"""
        if self._filling or self.scenario is None:
            return
        row = item.row() if item is not None else self.tableCycles.currentRow()
        name_item = self.tableCycles.item(row, 0)
        old = name_item.data(Qt.UserRole)
        cycle = self.plan.cycle(old)
        if cycle is None:
            return
        try:
            unit = unit or cycle[C_UNIT]
            text = lambda column: self.tableCycles.item(row, column).text()
            start = self._parse_time(text(2))
            duration = float(text(3).replace(',', '.')) * UNITS[unit]
            end = self._parse_time(text(4))
            if start is None:
                raise ValueError(text(2))
            self.plan.edit_cycle(old, text(0), unit, start, duration, end)
        except ValueError as error:
            message = str(error)
            uiu.show_warning(self, tr(message) if message[:1].isupper() else
                             tr('"{text}" is not a valid value.').format(text=message))
            self.refresh_ui()
            return
        self.save()
        self.refresh_ui(select=name_item.text().strip())

    def _fill_cycles(self, select=None):
        cycles = self.plan.cycles
        self._filling = True
        self.tableCycles.clearContents()                                          # and its cell widgets
        self.tableCycles.setRowCount(len(cycles))
        for row, cycle in enumerate(cycles.to_dict('records')):
            unit = cycle[C_UNIT]
            end = cycle[C_END]
            for column, text in ((0, cycle[C_CYCLE]), (2, uiu.format_time(cycle[C_START])),
                                 (3, f'{cycle[C_DURATION] / UNITS[unit]:g}'),
                                 (4, tr('until the end') if end != end else uiu.format_time(end))):
                self.tableCycles.setItem(row, column, QTableWidgetItem(str(text)))
            self.tableCycles.item(row, 0).setData(Qt.UserRole, cycle[C_CYCLE])
            swatch = QPixmap(12, 12)                                              # the colour of the cycle on the map
            swatch.fill(QColor(sections_layer.cycle_color(self.plan, cycle[C_CYCLE])))
            self.tableCycles.item(row, 0).setIcon(QIcon(swatch))
            combo = QComboBox()
            for key in UNITS:
                combo.addItem(tr(UNIT_NAMES[key]), key)
            combo.setCurrentIndex(combo.findData(unit))
            combo.currentIndexChanged.connect(lambda _, r=row, c=combo: (self.tableCycles.setCurrentCell(r, 0),
                                                                         self._cycle_edited(None, c.currentData())))
            self.tableCycles.setCellWidget(row, 1, combo)
        self.tableCycles.resizeColumnsToContents()
        self._filling = False
        current = select or self.comboCycle.currentText()
        self.comboCycle.blockSignals(True)
        self.comboCycle.clear()
        self.comboCycle.addItems(self.plan.names())
        self.comboCycle.setCurrentIndex(max(self.comboCycle.findText(current), 0))
        self.comboCycle.blockSignals(False)

    # # Phasing ------------------------------------------------------------------------------------------
    def _add_links(self):
        cycle, stop_and_go_id = self.comboCycle.currentText(), self.comboIds.currentText()
        if not cycle or not stop_and_go_id:
            return
        if self.plan.add_links(cycle, stop_and_go_id):
            self.save()
            self._show_phasing()
        else:
            uiu.report(tr('The stop and go id "{id}" is already in the cycle "{cycle}".').format(
                id=stop_and_go_id, cycle=cycle), 'warning')

    def _show_problems(self):
        """The inconsistencies of the plan (an id in cycles running at the same time, an id no link has)"""
        if self.scenario is None:                               # (no project, or new project)
            self.labelProblems.setVisible(False)
            return
        known = self._network_ids() if self._network_layer() is not None or self.scenario.network is not None else None
        texts = self.plan.problems(known)
        uiu.set_status(self.labelProblems, '\n'.join('⚠ ' + text for text in texts), 'warning')
        self.labelProblems.setVisible(bool(texts))

    def _show_phasing(self, *_):
        """The phasing of the cycle chosen: a row per stop and go id, in its unit"""
        cycle = self.plan.cycle(self.comboCycle.currentText()) if self.scenario is not None else None
        if cycle is None:
            self.phasing.set_cycle(0, '', [])
            self._show_problems()
            return
        unit = UNITS[cycle[C_UNIT]]
        rows = []
        for stop_and_go_id in self.plan.ids(cycle[C_CYCLE]):
            start, end = self.plan.go_window(cycle[C_CYCLE], stop_and_go_id)
            rows.append((stop_and_go_id, start / unit, end / unit, self.plan.is_inverted(cycle[C_CYCLE], stop_and_go_id)))
        self.phasing.set_cycle(round(cycle[C_DURATION] / unit), tr(UNIT_NAMES[cycle[C_UNIT]]), rows)
        self._show_problems()
        self._recolor_sections()

    def _go_changed(self, stop_and_go_id, start, end):
        cycle = self.plan.cycle(self.comboCycle.currentText())
        if cycle is None:
            return
        unit = UNITS[cycle[C_UNIT]]
        try:
            self.plan.set_go_window(cycle[C_CYCLE], stop_and_go_id, start * unit, end * unit)
        except ValueError as error:
            uiu.report(str(error), 'warning')
            self._show_phasing()
            return
        self.save()

    def _inverted_changed(self, stop_and_go_id, inverted):
        """Pattern of a row changed: go / stop / go (inverted) or stop / go / stop"""
        self.plan.set_inverted(self.comboCycle.currentText(), stop_and_go_id, inverted)
        self.save()
        self._show_phasing()

    def _recolor_sections(self):
        """The ids on the map drawn with the colour of their cycle"""
        layer = sections_layer.find(self.scenario.name) if self.scenario is not None else None
        if layer is not None:
            sections_layer.recolor(layer, sections_layer.id_colors(self.plan))

    def _remove_links(self, stop_and_go_id):
        self.plan.remove_links(self.comboCycle.currentText(), stop_and_go_id)
        self.save()
        self._show_phasing()

    # # Older rules (by section name) ----------------------------------------------------------------------
    def _show_legacy(self):
        rules = self.scenario.stop_and_go
        count = len(rules) if rules is not None else 0
        self.frameLegacy.setVisible(count > 0)
        self.labelLegacy.setText(tr('⚠ The scenario also has {count} stop and go rule(s) by section name (older '
                                    'versions): they are still applied.').format(count=count))

    def _remove_legacy(self):
        if uiu.ask_yes_no(self, tr('Remove the stop and go rules by section name of the scenario?')):
            self.scenario.stop_and_go = None
            self.save()
            self._show_legacy()

    # # Refresh ------------------------------------------------------------------------------------------
    def _enable(self):
        has_cycles, has_ids = self.comboCycle.count() > 0, self.comboIds.count() > 0
        uiu.set_enabled([self.pushAddLinks], has_cycles and has_ids,
                        tr('Define a cycle first.') if not has_cycles else
                        tr('No stop and go id in the network: set it on selected links (top of the tab).'))

    def _reset_ui(self):
        self.comboCycle.clear()
        self.comboIds.clear()
        self.tableCycles.setRowCount(0)
        self.phasing.set_cycle(0, '', [])
        self.labelProblems.hide()
        self.frameLegacy.hide()

    def refresh_ui(self, select=None):
        """Shows the cycles and phasing of the scenario"""
        super().refresh_ui()
        if self.scenario is None:
            return
        self._fill_cycles(select)
        self._fill_ids()
        self.checkShowSections.blockSignals(True)
        self.checkShowSections.setChecked(sections_layer.is_shown(self.scenario.name))
        self.checkShowSections.blockSignals(False)
        self._show_phasing()
        self._show_legacy()
