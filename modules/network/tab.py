# -*- coding: utf-8 -*-
"""
/***************************************************************************
 QDynaFlow
 UI Network tab: zoom to the network of the scenario, properties of the selected links, defaults of the missing values
                              -------------------
    Project     :   QDynaFlow
    Version     :   0.1
    Date        :   2026-09-30
    Author      :   OpenDC
    Email       :   info@open-dc.com
 ***************************************************************************/
"""
import logging

from qgis.core import QgsExpression, QgsWkbTypes
from qgis.PyQt.QtCore import Qt
from qgis.PyQt.QtGui import QIcon
from qgis.PyQt.QtWidgets import QButtonGroup, QComboBox, QHeaderView, QRadioButton, QSizePolicy, QTableWidgetItem

from qgis.core import QgsFeature

from ...edit_tools import SAVE_UNSAVED, EditSession
from ...issues_panel import IssuesPanel
from ...engine import checks, config as cfg, units
from ...engine.network import read_layer
from ... import plugin_settings
from ... import qgis_layers as ql
from ... import ui_utils as uiu
from ...tab_base import TabBase
from ...translation import tr
from ... import ui_config as uicfg

log = logging.getLogger(__name__)

# # Fields of the properties of the links, in this order (those of the scenario type)
PROPERTY_FIELDS = (cfg.f_type, cfg.f_speed, cfg.f_fr_1w, cfg.f_throughput, cfg.f_fr_2w, cfg.f_nb_lanes,
                   cfg.f_max_density, cfg.f_width, cfg.f_area, cfg.f_name, cfg.f_one_way, cfg.f_z_start,
                   cfg.f_z_end, cfg.f_pop_init, cfg.f_status)
# #     fields without default value by link type
NO_DEFAULT_FIELDS = (cfg.f_type, cfg.f_name, cfg.f_status, cfg.f_one_way)
# #     decimals of the decimal fields (a dictionary when they depend on the scenario type; others: DECIMALS)
FIELD_DECIMALS = {cfg.f_speed: {cfg.k_ped: 1, cfg.k_cars: 0}, cfg.f_max_density: 1, cfg.f_width: 2,
                  cfg.f_z_start: 2, cfg.f_z_end: 2}
DECIMALS = 3
# # Network attributes on the map: radio buttons per row, key of the raw style (base style of the network)
ATTRIBUTE_COLUMNS = 4
RAW_STYLE = ''
CHECK_STYLE = '__check__'                       # radio button of the links to check (after a check with issues)
LABELED_ON_CONNECTORS = (cfg.f_width,)          # attributes labelled on the connectors too (others: not)


class TabNetwork(TabBase):
    """
    Network tab: edits the network layer of the scenario (loaded in QGIS); the changes are saved in the layer
    :param parent: main UI logic (`UiLogic`)
    """
    UI_FILE = 'tab_network.ui'

    def __init__(self, parent=None):
        super().__init__(parent)

        # # Attributes:
        self.property_widgets, self.default_widgets = {}, {}    # {field: editor}, {(link type, field): editor}
        self.add_widgets = {}                                   # {field: editor} of the links added
        self._next_id = None                                    # id of the next link added
        self._tables_for = None                                 # (scenario name, type) of the tables
        self._issues = []                                       # (level, message, feature ids) of the last check

        # # UI widgets:
        self.pushZoom.setIcon(QIcon(uicfg.icons['zoom_in']))
        self.pushCheck.setIcon(QIcon(uicfg.icons['query']))
        self.pushOppositeLinks.setIcon(QIcon(uicfg.icons['opposite']))
        self.panelChecks = IssuesPanel()          # the checks of the Scenario tab, and those of the Check button
        self.layout().insertWidget(self.layout().indexOf(self.groupAttributes), self.panelChecks)
        self.panelChecks.hide()
        self.pushApplyProperties.setIcon(QIcon(uicfg.icons['apply']))
        self.pushApplyDefaults.setIcon(QIcon(uicfg.icons['apply']))
        self.pushEditLinks.setIcon(QIcon(uicfg.icons['edit']))
        self.pushAddLink.setIcon(QIcon(uicfg.icons['add']))
        self.pushSaveLinks.setIcon(QIcon(uicfg.icons['save']))
        self.edit = EditSession(self.iface.mapCanvas(), 'line', self)     # edition of the network on the map
        for box in (self.groupAddLinks, self.groupProperties, self.groupOpposite, self.groupDefaults):
            box.setSaveCollapsedState(False)                    # (QGIS remembers the fold state of the boxes by name)
            box.setCollapsed(True)                              # all the foldable boxes are closed at start
        # #     the defaults table takes the free height when unfolded; the bottom spacer (pushing everything up) otherwise
        layout = self.layout()
        layout.setStretchFactor(self.groupDefaults, 1)
        self._spacer = next(item.spacerItem() for item in (layout.itemAt(i) for i in reversed(range(layout.count())))
                            if item.spacerItem())

        # # Connect to actions:
        self.pushZoom.clicked.connect(lambda: self._zoom())
        self.pushCheck.clicked.connect(self._check_network)
        self.pushApplyProperties.clicked.connect(self._apply_properties)
        self.pushEditLinks.clicked.connect(self._edit_clicked)
        self.pushAddLink.clicked.connect(self._add_link_clicked)
        self.pushSaveLinks.clicked.connect(self._save_links)
        self.edit.lineDigitized.connect(self._link_digitized)
        self.edit.stateChanged.connect(self._show_edit_state)
        self.pushOppositeLinks.clicked.connect(self._add_opposite_links)
        self.groupDefaults.collapsedStateChanged.connect(lambda collapsed: self._defaults_toggled(not collapsed))
        self.pushApplyDefaults.clicked.connect(self._apply_defaults)
        self.attribute_buttons = QButtonGroup(self)                # radio buttons of the attributes on the map
        self.attribute_buttons.buttonClicked.connect(self._show_attributes)

    def zoom_to_network(self):
        """Map zoomed to the network of the scenario (selected in the list), without message if it has none"""
        self._zoom(quiet=True)

    # # Network layer ---------------------------------------------------------------
    @property
    def _fields(self):
        """Fields of the scenario type, in the order of the tables"""
        fields = cfg.SECTION_FIELDS[units.base_type(self.scenario.type)]
        return [field for field in PROPERTY_FIELDS if field in fields]

    def _decimals(self, field):
        if cfg.FIELD_TYPES.get(field) is int:
            return 0
        decimals = FIELD_DECIMALS.get(field, DECIMALS)
        return decimals.get(units.base_type(self.scenario.type), DECIMALS) if isinstance(decimals, dict) else decimals

    def _layer_field(self, field):
        """Name of a standard field in the network layer of the scenario"""
        return (self.scenario.sources.get(cfg.k_fields) or {}).get(field) or field

    def _network_layer(self, load=False):
        """Network layer of the scenario in the QGIS project (loaded if `load`), else None"""
        source = self.scenario.sources.get(cfg.k_network)
        if not source:
            return None
        source = ql.absolute_source(source, self.project.layers_folder)
        return ql.load_layer(source, self._network_style) if load else ql.find_layer(source)

    @property
    def _network_style(self):
        """Raw style of the network of the scenario: the direction of the links is a half arrow on the right-hand side
        for cars (all the links are one way, a two-way road is two links), an arrow head for pedestrians"""
        cars = units.base_type(self.scenario.type) == cfg.k_cars
        return uicfg.styles['network_cars' if cars else 'network']

    def load_layers(self):
        """Adds the network and OD-node layers of the scenario to the map (with their style); among the network and
        OD-node layers of the project, only those of the scenario stay ticked"""
        if self.scenario is None:
            return
        folder = self.project.layers_folder
        with ql.showing():                                      # the network and the OD nodes are shown together
            for key, style, geometry in ((cfg.k_network, self._network_style, QgsWkbTypes.LineGeometry),
                                         (cfg.k_od_nodes, uicfg.styles['od_nodes'], QgsWkbTypes.PointGeometry)):
                source = self.scenario.sources.get(key)
                layer = ql.load_layer(ql.absolute_source(source, folder), style) if source else None
                if source and layer is None:
                    log.warning(tr('Scenario {name}: layer {layer} not found.').format(name=self.scenario.name,
                                                                                        layer=source))
                ql.tick_only(layer, ql.project_layers(folder, geometry))
        self.refresh_ui()

    def _zoom(self, quiet=False):
        """Only the network of the scenario ticked among the networks of the project, and zoomed to (`quiet`: no
        message if the scenario has no network layer)"""
        layer = self._network_layer(load=True) if self.scenario is not None else None
        if layer is None:
            if not quiet and self.scenario is not None:
                uiu.report(tr('The network layer of the scenario is not found.'), 'error')
            return
        ql.show_only(layer, ql.network_layers(self.project.layers_folder), self.iface.mapCanvas())
        self.iface.setActiveLayer(layer)
        self._update_missing()

    def _edited(self, message):
        """The network layer changed: network built again at its next use, checks done again"""
        self.scenario.network = None
        self._clear_checks()
        shown = self.attribute_buttons.checkedButton()
        if shown is not None and shown.property('field') != RAW_STYLE:
            self._show_attributes(shown, quiet=True)            # classes of the new values
        self._update_missing()
        uiu.report(message, 'ok')
        self._parent.update_all_tabs(exclude=self)

    # # Properties of the selected links -------------------------------------------------
    def _fill_properties(self):
        """The tables of the properties (selected links) and of the links added: one column per field"""
        self._build_properties_table(self.tableProperties, self.property_widgets)
        self._build_properties_table(self.tableAddLinks, self.add_widgets)

    def _build_properties_table(self, table, widgets):
        """One column per field in a one row table; the type combo fills the other cells with the defaults of the link
        type. `widgets`: {field: editor} filled"""
        fields, scenario_type = self._fields, self.scenario.type
        table.clear()
        table.setColumnCount(len(fields))
        table.setRowCount(1)
        widgets.clear()
        for column, field in enumerate(fields):
            header = QTableWidgetItem(uicfg.field_label(field))
            header.setToolTip(uicfg.field_tooltip(field, scenario_type))
            table.setHorizontalHeaderItem(column, header)
            if field == cfg.f_type:
                widget = QComboBox()
                widget.setFrame(False)
                for code, name in uicfg.link_types(scenario_type).items():
                    widget.addItem(f'{code} - {name}', code)
                widget.setCurrentIndex(max(widget.findData(cfg.DEFAULT_LINK_TYPE[units.base_type(scenario_type)]), 0))
                widget.currentIndexChanged.connect(lambda _, w=widgets: self._type_changed(w))
            else:
                widget = uiu.value_widget(cfg.FIELD_TYPES.get(field, str), decimals=self._decimals(field))
            widget.setToolTip(uicfg.field_tooltip(field, scenario_type))
            table.setCellWidget(0, column, widget)
            widgets[field] = widget
        table.resizeColumnsToContents()
        self._fit_height(table)
        self._type_changed(widgets)

    def _type_changed(self, widgets):
        """Defaults of the link type chosen in a table of properties ('none' for the fields without default)"""
        defaults = self.scenario.link_defaults.get(widgets[cfg.f_type].currentData(), {})
        for field, widget in widgets.items():
            if field != cfg.f_type:
                uiu.set_widget_value(widget, defaults.get(field))

    def _selected_links(self):
        """Feature ids of the links selected in the network layer of the scenario (None and a warning if none)"""
        layer = self._network_layer()
        if layer is None:
            message = tr('Load the network of the scenario ("Zoom to current network") and select links on the map.')
            uiu.report(message, 'warning')
            uiu.show_warning(self, message)
            return None, None
        ids = layer.selectedFeatureIds()
        if not ids:
            active = self.iface.activeLayer()
            other = active is not None and active.id() != layer.id() and getattr(active, 'selectedFeatureCount',
                                                                                 lambda: 0)()
            if other:
                message = tr('The selection is on another layer ({layer}): select links of the network of the '
                             'scenario ({network}).').format(layer=active.name(), network=layer.name())
            else:
                message = tr('No link selected in the network of the scenario ({network}).').format(
                    network=layer.name())
            uiu.report(message, 'warning')
            uiu.show_warning(self, message)
            return None, None
        return layer, ids

    def _value_text(self, field, value):
        """Value of a field shown to the user, with its unit: 'Flat ground', '1.2 m/s'"""
        if field == cfg.f_type:
            return uicfg.link_types(self.scenario.type).get(value, str(value))
        text = f'{value:.{self._decimals(field)}f}' if isinstance(value, float) else str(value)
        unit = '' if field in uicfg.no_unit_labels else units.unit_text(field, self.scenario.type)
        return f'{text} {unit}' if unit else text

    def _apply_properties(self):
        """Writes the values to the selected links, once confirmed (the values listed)"""
        layer, ids = self._selected_links()
        if layer is None:
            return
        values = {field: (widget.currentData() if field == cfg.f_type else uiu.widget_value(widget))
                  for field, widget in self.property_widgets.items()}
        values = {field: value for field, value in values.items() if value is not None}
        if not values:
            uiu.show_warning(self, tr('No value to write: fill at least one cell.'))
            return
        summary = '\n'.join(f'{uicfg.field_label(field)}: {self._value_text(field, value)}'
                            for field, value in values.items())
        question = tr('Update {count} selected links of {network} with these values?').format(
            count=len(ids), network=layer.name())
        if not uiu.ask_yes_no(self, f'{question}\n\n{summary}'):
            return
        values = {self._layer_field(field): value for field, value in values.items()}
        try:
            with uiu.busy(self, tr('Writing the properties...')):
                count = ql.set_values(layer, ids, values)
        except OSError as error:
            uiu.report(str(error), 'error')
            return
        self._edited(tr('{count} links updated.').format(count=count))

    # # Links added on the map ------------------------------------------------------------
    def _snap_layers(self):
        """Layers the snapping works on: the network and the OD nodes of the scenario (those loaded)"""
        found = []
        for key in (cfg.k_network, cfg.k_od_nodes):
            source = self.scenario.sources.get(key)
            layer = ql.find_layer(ql.absolute_source(source, self.project.layers_folder)) if source else None
            if layer is not None:
                found.append(layer)
        return found

    def _start_edit(self):
        """The network in edit mode with the snapping and the + pointer; False (with a message) if it cannot"""
        layer = self._network_layer(load=True)
        if layer is None:
            uiu.show_warning(self, tr('The network layer of the scenario is not found.'))
            return False
        if self.edit.active and self.edit.layer.id() == layer.id():
            self.edit.start(layer, self._snap_layers())
            return True
        with ql.showing():                                      # the network and the OD nodes shown together
            ql.make_visible(layer)
            od_source = self.scenario.sources.get(cfg.k_od_nodes)
            if od_source:
                ql.make_visible(ql.load_layer(ql.absolute_source(od_source, self.project.layers_folder),
                                              uicfg.styles['od_nodes']))
        if not self.edit.start(layer, self._snap_layers()):
            uiu.show_warning(self, tr('{layer} cannot be edited.').format(layer=layer.name()))
            return False
        self._next_id = None
        self.iface.setActiveLayer(layer)
        return True

    def _edit_clicked(self, checked):
        """Edit button: the edition started, or given up (once confirmed if links were added)"""
        if self.scenario is None:
            return
        if checked:
            if not self._start_edit():
                self.pushEditLinks.setChecked(False)
            return
        layer = self.edit.layer
        if layer is not None and layer.isModified() and not uiu.ask_yes_no(
                self, tr('Give up the {count} change(s) not saved?').format(count=self._unsaved())):
            self.pushEditLinks.setChecked(True)
            return
        self.edit.stop()

    def _unsaved(self):
        return self.edit.pending

    def _add_link_clicked(self, checked):
        """Add button: the map digitizes a link (left click: a vertex, right click: the last vertex)"""
        if self.scenario is None:
            return
        if checked and not self._start_edit():
            self.pushAddLink.setChecked(False)
            return
        self.edit.arm(checked)
        if checked:
            uiu.report(tr('Left click on the map for each vertex of the link, right click for the last one.'))

    def _next_link_id(self, layer):
        """Next free id of the links (the id field, if the layer has one)"""
        index = layer.fields().lookupField(self._layer_field(cfg.f_id))
        if index < 0:
            return None
        if self._next_id is None:
            maximum = layer.maximumValue(index)
            try:
                self._next_id = int(maximum) + 1
            except (TypeError, ValueError):
                self._next_id = 1
        value, self._next_id = self._next_id, self._next_id + 1
        return value

    def _link_digitized(self, geometry):
        """A link digitized: added to the network layer (edit buffer) with the values of the table"""
        layer = self.edit.layer
        if layer is None:
            return
        feature = QgsFeature(layer.fields())
        feature.setGeometry(geometry)
        for field, widget in self.add_widgets.items():
            value = widget.currentData() if field == cfg.f_type else uiu.widget_value(widget)
            index = layer.fields().lookupField(self._layer_field(field))
            if value is not None and index >= 0:
                feature.setAttribute(index, value)
        new_id = self._next_link_id(layer)
        id_index = layer.fields().lookupField(self._layer_field(cfg.f_id))
        if new_id is not None and id_index >= 0 and id_index not in layer.primaryKeyAttributes():
            feature.setAttribute(id_index, new_id)
        if not layer.addFeature(feature):
            uiu.report(tr('The link could not be added.'), 'error')
            return
        layer.triggerRepaint()
        self._show_edit_state()
        uiu.report(tr('Link added ({count} not saved yet).').format(count=self._unsaved()))

    def _save_links(self):
        """The links added saved, the edit mode left"""
        if not self.edit.active:
            uiu.report(tr('No edition in progress.'), 'warning')
            return
        try:
            with uiu.busy(self, tr('Saving the network...')):
                count = self.edit.save()
        except OSError as error:
            uiu.report(str(error), 'error')
            uiu.show_warning(self, str(error))
            return
        self._next_id = None
        self._edited(tr('{count} links added.').format(count=count))

    def _show_edit_state(self):
        """Buttons and label following the edition"""
        active = self.edit.active
        self.pushEditLinks.blockSignals(True)
        self.pushEditLinks.setChecked(active)
        self.pushEditLinks.blockSignals(False)
        self.pushAddLink.blockSignals(True)
        self.pushAddLink.setChecked(self.edit.armed)
        self.pushAddLink.blockSignals(False)
        self.pushSaveLinks.setEnabled(active)
        self.pushSaveLinks.setStyleSheet(SAVE_UNSAVED if active and self.edit.pending else '')      # red: not saved
        self.labelEditLinks.setText(tr('Editing {layer}: {changes}').format(
            layer=self.edit.layer.name(), changes=self.edit.summary()) if active else '')

    # # Opposite direction (cars: all the links are one way) -----------------------------------
    def _add_opposite_links(self):
        """A link in the opposite direction added for each selected link, once confirmed"""
        layer, ids = self._selected_links()
        if layer is None:
            return
        question = tr('Add a link in the opposite direction (same attributes, vertices reversed) for each of the {count} '
                      'selected links of {network}?').format(count=len(ids), network=layer.name())
        if not uiu.ask_yes_no(self, question):
            return
        try:
            with uiu.busy(self, tr('Adding the opposite links...')):
                added, skipped = ql.add_opposite_links(layer, ids, self._layer_field(cfg.f_id))
        except OSError as error:
            uiu.report(str(error), 'error')
            return
        message = tr('{count} opposite links added.').format(count=added)
        if skipped:
            message += ' ' + tr('{count} selected links already had their opposite.').format(count=skipped)
        self._edited(message)

    # # Defaults of the missing values ------------------------------------------------------
    def _fill_defaults(self):
        """Rows: fields, columns: link types, cells: defaults of the scenario (saved when changed)"""
        scenario_type = self.scenario.type
        types = uicfg.link_types(scenario_type)
        fields = [field for field in self._fields if field not in NO_DEFAULT_FIELDS]
        self.tableDefaults.clear()
        self.tableDefaults.setRowCount(len(fields))
        self.tableDefaults.setColumnCount(len(types))
        self.default_widgets = {}
        for column, (code, name) in enumerate(types.items()):
            header = QTableWidgetItem(name)
            header.setToolTip(tr('Link type {code}').format(code=code))
            self.tableDefaults.setHorizontalHeaderItem(column, header)
        for row, field in enumerate(fields):
            header = QTableWidgetItem(uicfg.field_label(field))
            header.setToolTip(uicfg.field_tooltip(field, scenario_type))
            self.tableDefaults.setVerticalHeaderItem(row, header)
            for column, code in enumerate(types):
                widget = uiu.value_widget(cfg.FIELD_TYPES.get(field, str),
                                          self.scenario.link_defaults.get(code, {}).get(field), self._decimals(field))
                for signal in ('textChanged', 'valueChanged'):
                    if hasattr(widget, signal):
                        getattr(widget, signal).connect(lambda *_, c=code, f=field: self._default_changed(c, f))
                self.tableDefaults.setCellWidget(row, column, widget)
                self.default_widgets[(code, field)] = widget
        self.tableDefaults.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.tableDefaults.resizeRowsToContents()
        self._fit_height(self.tableDefaults, min_rows=3)

    def _defaults_toggled(self, shown):
        """Defaults unfolded: their table takes the free height (the spacer stops expanding); else the spacer does"""
        self._spacer.changeSize(20, 0 if shown else 40, QSizePolicy.Minimum,
                                QSizePolicy.Minimum if shown else QSizePolicy.Expanding)
        self.layout().invalidate()

    @staticmethod
    def _fit_height(table, min_rows=None):
        """Height of the table: its rows (the vertical spacer of the tab takes the rest); with `min_rows`, the table
        can shrink down to these rows (then it scrolls) instead of making the window taller"""
        heights = [table.rowHeight(row) for row in range(table.rowCount())]
        frame = table.horizontalHeader().sizeHint().height() + 2 * table.frameWidth()
        if table.horizontalScrollBarPolicy() != Qt.ScrollBarAlwaysOff:
            frame += table.horizontalScrollBar().sizeHint().height()
        table.setMaximumHeight(frame + sum(heights))
        table.setMinimumHeight(frame + sum(heights[:min_rows]) if min_rows is not None else frame + sum(heights))

    def _default_changed(self, code, field):
        """A default value changed: saved with the scenario"""
        value = uiu.widget_value(self.default_widgets[(code, field)])
        values = self.scenario.link_defaults.setdefault(code, {})
        if value is None:
            values.pop(field, None)
        else:
            values[field] = value
        self.save()

    def _update_missing(self):
        """Number of links with a missing value in a mandatory field, next to the defaults (none if the network is
        not loaded)"""
        layer = self._network_layer() if self.scenario is not None else None
        if layer is None:
            uiu.set_box_status(self.groupDefaults, tr('Set default for missing values'))
            return
        fields = cfg.REQUIRED_FIELDS[units.base_type(self.scenario.type)]
        count = ql.count_missing(layer, [self._layer_field(field) for field in fields],
                                 self._layer_field(cfg.f_status))
        uiu.set_box_status(self.groupDefaults, tr('Set default for missing values ({count} links with missing values '
                                                  'on mandatory fields)').format(count=count), 'error' if count else 'ok')
        self.groupDefaults.setToolTip(tr('Mandatory fields: {fields} (links ignored by their status left out)').format(
            fields=', '.join(uicfg.field_label(field) for field in fields)))

    @uiu.waiting(tr('Setting the missing values...'))
    def _apply_defaults(self):
        layer = self._network_layer()
        if layer is None:
            uiu.report(tr('Load the network of the scenario ("Zoom to current network").'),
                           'warning')
            return
        defaults = {code: {self._layer_field(field): value for field, value in values.items()}
                    for code, values in self.scenario.link_defaults.items()}
        try:
            count, unknown = ql.fill_missing(layer, defaults, self._layer_field(cfg.f_type))
        except OSError as error:
            uiu.report(str(error), 'error')
            return
        message = tr('{count} missing values set.').format(count=count)
        if unknown:
            message += ' ' + tr('{count} links without a known type: not changed.').format(count=unknown)
        self._edited(message)

    # # Network attributes on the map ----------------------------------------------------
    def _fill_attributes(self, keep=None):
        """One radio button per attribute of the scenario type with a style, after the raw style (none checked: the
        style of the layer is not changed until one is clicked); the links to check last, if the check found issues
        (`keep`: field of the button checked again)"""
        for button in self.attribute_buttons.buttons():
            self.attribute_buttons.removeButton(button)
            self.layoutAttributes.removeWidget(button)
            button.setParent(None)                              # removed now (deleteLater: still drawn meanwhile)
        fields = [RAW_STYLE] + [field for field in self._fields if field in uicfg.attribute_styles]
        if self._check_ids('error') | self._check_ids('warning'):
            fields.append(CHECK_STYLE)
        for index, field in enumerate(fields):
            if field == RAW_STYLE:
                button = QRadioButton(tr('Raw style'))
                button.setToolTip(tr('Base style of the network'))
            elif field == CHECK_STYLE:
                button = QRadioButton(tr('Links to check'))
                button.setToolTip(tr('Links with errors in red, with warnings in orange (last network check)'))
            else:
                button = QRadioButton(uicfg.field_label(field))
                button.setToolTip(uicfg.field_tooltip(field, self.scenario.type))
            button.setProperty('field', field)
            self.attribute_buttons.addButton(button)
            self.layoutAttributes.addWidget(button, index // ATTRIBUTE_COLUMNS, index % ATTRIBUTE_COLUMNS)
            if field == keep:
                button.setChecked(True)

    def _show_attributes(self, button, quiet=False):
        """Style of the network layer: raw, or the attribute of the button (classes computed from its values)"""
        field = button.property('field')
        layer = self._network_layer(load=not quiet)
        if layer is None:
            if not quiet:
                uiu.report(tr('The network layer of the scenario is not found.'), 'error')
            return
        ql.make_visible(layer)
        if field == RAW_STYLE:
            ql.apply_base_style(layer, self._network_style)
            message = ''
        elif field == CHECK_STYLE:
            ql.style_links_to_check(layer, self._check_ids('error'), self._check_ids('warning'),
                                    {'error': tr('Errors'), 'warning': tr('Warnings'), 'other': tr('Other links')})
            message = ''
        else:
            labels = uicfg.link_types(self.scenario.type) if field == cfg.f_type else None
            try:
                count = ql.apply_attribute_style(layer, uicfg.attribute_styles[field], self._layer_field(field), labels,
                                                 self._decimals(field), self._label_expression(field, labels),
                                                 plugin_settings.get('max_zoom_labels'), self._network_style)
            except OSError as error:
                uiu.report(str(error), 'error')
                return
            message = '' if count else tr('No value of {field} in the network.').format(field=uicfg.field_label(field))
        if not quiet:
            self._update_missing()                              # the layer may have just been loaded
            uiu.report(message, 'warning' if message else None)

    def _label_expression(self, field, labels=None):
        """QGIS expression of the labels of an attribute: its value and unit ('1.2 m/s'), the link type with its name
        ('1 (Flat ground)'); no label on the connectors, except their width"""
        column = QgsExpression.quotedColumnRef(self._layer_field(field))
        if labels:
            cases = ' '.join(f'WHEN {column} = {code} THEN {QgsExpression.quotedString(f"{code} ({name})")}'
                             for code, name in labels.items())
            text = f'CASE {cases} ELSE to_string({column}) END'
        else:
            unit = '' if field in uicfg.no_unit_labels else units.unit_text(field, self.scenario.type)
            text = f'format_number({column}, {self._decimals(field)})'
            text = f"{text} || {QgsExpression.quotedString(' ' + unit)}" if unit else text
        if field in LABELED_ON_CONNECTORS:
            return text
        type_column = QgsExpression.quotedColumnRef(self._layer_field(cfg.f_type))
        return f'CASE WHEN {type_column} = {cfg.CONNECTOR_TYPE} THEN NULL ELSE {text} END'

    # # Network checks ---------------------------------------------------------------------
    def _check_ids(self, level):
        """Feature ids of the links with issues of a level in the last check"""
        return {fid for found, _, ids in self._issues if found == level for fid in ids}

    def _clear_checks(self):
        """The result of the links check is forgotten (the network changed, or another scenario): its issues and its radio
        removed (the raw style back if the links to check were shown)"""
        if not self._issues:
            return
        shown = self.attribute_buttons.checkedButton()
        shown_check = shown is not None and shown.property('field') == CHECK_STYLE
        self._issues = []
        self._show_issues()
        if self.scenario is not None:
            self._fill_attributes(keep=None if shown_check else shown.property('field') if shown is not None else None)
            if shown_check:
                raw = next(b for b in self.attribute_buttons.buttons() if b.property('field') == RAW_STYLE)
                raw.setChecked(True)
                self._show_attributes(raw, quiet=True)

    def _show_issues(self):
        """The issues in the box above the attributes: those of the network layer in the Scenario tab (seen here while the
        network is edited), then those of the last links check"""
        if self.scenario is None or not self.scenario.sources.get(cfg.k_network):
            self.panelChecks.hide()
            return
        issues = list(self._parent.tabs['scenario'].layer_issues(cfg.k_network)) + list(self._issues)
        self.panelChecks.set_issues(issues)
        self.panelChecks.show()

    def _network_issues(self):
        """Issues of the network of the scenario read from its files: [(level, message, feature ids)]"""
        scenario, folder = self.scenario, self.project.layers_folder
        network = read_layer(ql.absolute_source(scenario.sources[cfg.k_network], folder), fid=True)
        source = scenario.sources.get(cfg.k_od_nodes)
        od_nodes = read_layer(ql.absolute_source(source, folder)) if source else None
        return checks.check_network_links(network, od_nodes, scenario.type, scenario.settings.node_tolerance,
                                          scenario.sources.get(cfg.k_fields),
                                          vehicle_length=scenario.settings.vehicle_length)

    def _check_network(self):
        """Checks the network of the scenario (saved layer): the issues are listed in the box above the attributes, and the
        links to check can be shown on the map"""
        if self.scenario is None or not self.scenario.sources.get(cfg.k_network):
            uiu.report(tr('The network layer of the scenario is not found.'), 'error')
            return
        if self.edit.active and self.edit.pending:
            uiu.report(tr('The changes not saved are not checked: save the links first.'), 'warning')
        try:
            with uiu.busy(self, tr('Checking the network...')):
                issues = self._network_issues()
        except (OSError, ValueError, KeyError) as error:
            uiu.report(tr('The network could not be checked: {error}').format(error=error), 'error')
            return
        self._issues = issues
        self._show_issues()
        self.panelChecks.setCollapsed(False)                    # the check was asked for: its result is shown
        errors, warnings = (sum(1 for found, _, _ in issues if found == level) for level in (checks.ERROR, checks.WARNING))
        has_links = bool(self._check_ids('error') | self._check_ids('warning'))
        self._fill_attributes(keep=CHECK_STYLE if has_links else None)
        if has_links:
            self._show_attributes(next(b for b in self.attribute_buttons.buttons() if b.property('field') == CHECK_STYLE),
                                  quiet=True)
        uiu.report(tr('Network checked: {errors} error(s), {warnings} warning(s).').format(errors=errors, warnings=warnings),
                   'error' if errors else 'warning' if warnings else 'ok')

    def restyle_attributes(self):
        """The attribute shown on the map styled again (settings changed)"""
        shown = self.attribute_buttons.checkedButton()
        if self.scenario is not None and shown is not None and shown.property('field') != RAW_STYLE:
            self._show_attributes(shown, quiet=True)

    # # Refresh -----------------------------------------------------------------------
    def refresh_ui(self):
        """Tables of the scenario type (built again for another scenario)"""
        super().refresh_ui()
        self._update_missing()
        self._show_edit_state()
        self._show_issues()
        if self.scenario is None:
            self._tables_for = None
            return
        self.groupOpposite.setVisible(units.base_type(self.scenario.type) == cfg.k_cars)     # cars: one way links
        if self._tables_for != (self.scenario.name, self.scenario.type):
            if self.edit.active:                                # (another scenario: its edition cannot go on)
                uiu.report(tr('Edition of {layer} stopped: {count} change(s) not saved.').format(
                    layer=self.edit.layer.name(), count=self._unsaved()), 'warning')
                self.edit.stop()
            self._tables_for = (self.scenario.name, self.scenario.type)
            self._issues = []
            self._fill_properties()
            self._fill_defaults()
            self._fill_attributes()
    