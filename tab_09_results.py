# -*- coding: utf-8 -*-
"""
/***************************************************************************
 Q Dyna Flow
 UI Results tab: result layers of the current scenario on the map (static and dynamic outputs), routes of an OD pair
                              -------------------
    Project     :   QDynaFlow
    Version     :   0.1
    Date        :   2026-09-30
    Author      :   OpenDC
    Email       :   dmarin@open-dc.com
 ***************************************************************************/
"""
import pandas as pd
import pyogrio
from qgis.core import QgsExpression, QgsProject, QgsVectorLayer
from qgis.PyQt.QtCore import QEvent, QPoint, QSize, Qt
from qgis.PyQt.QtGui import QIcon
from qgis.PyQt.QtWidgets import QButtonGroup, QComboBox, QCompleter, QToolButton

from .engine import config as cfg, units
from .help_dialog import HelpDialog
from .tab_00_base import TabBase
from .translation import tr
from . import plugin_settings
from . import qgis_layers as ql
from . import ui_utils as uiu
from . import zDeclarations as zd

LAYER_PROPERTY = 'q_dyna_flow/result'       # custom property of the result layers: '<scenario>|<result kind>'
STYLED_PROPERTY = 'q_dyna_flow/routes_styled'
# # Outputs: radio button -> output (static: style of the sections layer; dynamic: field of the cells layer)
ROUTES_OUTPUT = 'radioRoutes'               # radio button of the routes of an OD pair
STATIC_OUTPUTS = {'radioStatic': 'static', 'radioStaticDirection': 'static_per_direction',
                  'radioStaticClearance': 'static_clearance'}
DYNAMIC_OUTPUTS = {'radioDensityMax': cfg.f_density_max, 'radioQueueMax': cfg.f_queue_max,
                   'radioDensityPeak': cfg.f_density_peak, 'radioFlowRateMax': cfg.f_flow_rate_max,
                   'radioClearanceTime': cfg.f_clearance_time}
# # Field whose unit is shown in the labels, and number of decimals of the labels
UNIT_FIELDS = {cfg.f_density_max: cfg.f_density, cfg.f_density_peak: cfg.f_density, cfg.f_queue_max: cfg.f_queue,
               cfg.f_flow_rate_max: cfg.f_flow_rate, cfg.f_clearance_time: cfg.f_clearance_time,
               cfg.f_static_clearance_time: cfg.f_static_clearance_time}
DECIMALS = {cfg.f_density_max: 1, cfg.f_density_peak: 1, cfg.f_queue_max: 0, cfg.f_flow_rate_max: 0,
            cfg.f_clearance_time: 0, cfg.f_static_clearance_time: 0}


class TabResults(TabBase):
    """
    Results tab: the result layers of the current scenario (chosen in the scenario list) are loaded on the map, styled
    by the output chosen; the routes of an OD pair are shown one OD pair at a time
    :param parent: main UI logic (`UiLogic`)
    """
    UI_FILE = 'tab_09_results.ui'

    def __init__(self, parent=None):
        super().__init__(parent)

        # # Attributes:
        self._shown_for = None                  # scenario of the outputs shown
        self._pairs = []                        # sorted (origin, destination) of the routes of the scenario
        self._pair_paths = {}                   # {(origin, destination): number of paths}
        self._pair_volume = {}                  # {(origin, destination): people of the OD pair}
        self._helps = {}                        # {group box: its help button}
        self._pairs_of = None                   # (scenario name, modification time of its routes) of the pairs
        self._pair = None                       # OD pair shown on the map

        # # UI widgets:
        self.pushPrevious.setIcon(QIcon(zd.icons['previous']))
        self.pushNext.setIcon(QIcon(zd.icons['next']))
        self.pushZoom.setIcon(QIcon(zd.icons['zoom_in']))
        for button in (self.pushPrevious, self.pushNext):
            button.setIconSize(QSize(24, 24))
            button.setAutoRaise(True)
        self._add_help(self.groupStatic, 'results_static', tr('Static outputs'),
                       tr('Help on the static outputs'))
        self._add_help(self.groupDynamic, 'results_dynamic', tr('Dynamic outputs'),
                       tr('Help on the dynamic outputs'))
        self.outputs = QButtonGroup(self)       # one output shown at a time, static or dynamic
        for name, output in {**STATIC_OUTPUTS, ROUTES_OUTPUT: 'routes', **DYNAMIC_OUTPUTS}.items():
            radio = getattr(self, name)
            radio.setProperty('output', output)
            self.outputs.addButton(radio)
        self.groupRoutes.hide()                 # shown with the Routes output
        for combo in (self.comboOrigin, self.comboDestination):      # searchable lists
            combo.setEditable(True)
            combo.setInsertPolicy(QComboBox.NoInsert)
            combo.completer().setFilterMode(Qt.MatchContains)
            combo.completer().setCompletionMode(QCompleter.PopupCompletion)
            combo.lineEdit().setPlaceholderText(tr('Search...'))

        # # Connect to actions:
        self.pushZoom.clicked.connect(self._zoom)
        self.outputs.buttonClicked.connect(self._show_output)
        self.comboOrigin.activated.connect(self._origin_chosen)
        self.comboDestination.activated.connect(self._destination_chosen)
        self.pushPrevious.clicked.connect(lambda: self._browse(-1))
        self.pushNext.clicked.connect(lambda: self._browse(1))

    # # Help buttons (top right of the frames, enabled even if the frame is not) -------------------------------------
    def _add_help(self, group, topic, title, tooltip):
        button = QToolButton(self)
        button.setIcon(QIcon(zd.icons['help']))
        button.setAutoRaise(True)
        button.setFixedSize(QSize(22, 22))
        button.setToolTip(tooltip)
        button.clicked.connect(lambda: HelpDialog.show_topic(self, topic, title))
        self._helps[group] = button
        group.installEventFilter(self)

    def _place_help(self, group):
        button = self._helps[group]
        button.move(group.mapTo(self, QPoint(group.width() - button.width() - 4, 0)))
        button.raise_()

    def eventFilter(self, watched, event):
        if watched in self._helps and event.type() in (QEvent.Resize, QEvent.Move, QEvent.Show):
            self._place_help(watched)
        return super().eventFilter(watched, event)

    def showEvent(self, event):
        super().showEvent(event)
        for group in self._helps:
            self._place_help(group)

    # # Result layers ----------------------------------------------------------------------
    def _has(self, kind):
        """The result file of the current scenario exists"""
        return self.scenario is not None and self.project.result_path(self.scenario.name, kind).is_file()

    @staticmethod
    def _result_layers():
        """Result layers loaded by this tab: {(scenario, kind): layer}"""
        found = {}
        for layer in QgsProject.instance().mapLayers().values():
            key = layer.customProperty(LAYER_PROPERTY) if isinstance(layer, QgsVectorLayer) else None
            if key:
                found[tuple(key.split('|'))] = layer
        return found

    def _layer(self, kind, load=False):
        """Result layer of a kind of the current scenario in the QGIS project (loaded if `load`), None if not there"""
        name = self.scenario.name
        path = self.project.result_path(name, kind)
        layer = ql.find_layer(str(path)) if path.is_file() else None      # by file: a style loaded may reset properties
        if layer is None and load and self._has(kind):
            layer = QgsVectorLayer(str(self.project.result_path(name, kind)),
                                   tr('{name} - {kind}').format(name=name, kind=self._layer_titles()[kind]), 'ogr')
            if not layer.isValid():
                return None
            QgsProject.instance().addMapLayer(layer)
        if layer is not None:
            layer.setCustomProperty(LAYER_PROPERTY, f'{name}|{kind}')
        return layer

    @staticmethod
    def _layer_titles():
        return {cfg.l_sections: tr('static'), cfg.l_routes: tr('OD pair routes'), cfg.l_cells: tr('dynamic')}

    def _tick(self, layer, kinds):
        """Only `layer` ticked among the result layers of `kinds` (of any scenario)"""
        ql.tick_only(layer, [other for (_, kind), other in self._result_layers().items() if kind in kinds])

    def _zoom(self):
        """Map zoomed to the results of the scenario: the layer of the output shown, else the sections (or cells)"""
        if self.scenario is None:
            return
        shown = self.outputs.checkedButton()
        layer = None
        if shown is not None:
            layer = self._layer(cfg.l_routes if shown.objectName() == ROUTES_OUTPUT else
                                cfg.l_sections if shown.objectName() in STATIC_OUTPUTS else cfg.l_cells)
        if layer is None:                       # read only for its extent: not added to the project
            for kind in (cfg.l_sections, cfg.l_cells, cfg.l_routes):
                if self._has(kind):
                    layer = QgsVectorLayer(str(self.project.result_path(self.scenario.name, kind)), 'extent', 'ogr')
                    break
        if layer is None or not layer.isValid():
            uiu.report(tr('No results to zoom to: run the scenario first.'), 'warning')
            return
        ql.zoom_to(layer, self.iface.mapCanvas())

    # # Outputs ------------------------------------------------------------------------------------
    def _show_output(self, button):
        """Layer of the output chosen loaded (if not yet), styled and shown alone among the sections and cells"""
        output = button.property('output')
        self.groupRoutes.setVisible(button.objectName() == ROUTES_OUTPUT)
        if button.objectName() == ROUTES_OUTPUT:
            self._show_routes()
            return
        static = button.objectName() in STATIC_OUTPUTS
        layer = self._layer(cfg.l_sections if static else cfg.l_cells, load=True)
        if layer is None:
            uiu.report(tr('The result layer of the scenario is not found: run the scenario.'), 'error')
            return
        try:
            if static:
                self._style_static(layer, output)
            else:
                self._style_cells(layer, output)
        except (OSError, RuntimeError) as error:
            uiu.report(str(error), 'error')
            return
        layer.setCustomProperty(LAYER_PROPERTY, f'{self.scenario.name}|{cfg.l_sections if static else cfg.l_cells}')
        self._tick(layer, (cfg.l_sections, cfg.l_cells, cfg.l_routes))      # (a style loaded reset the properties)
        uiu.report(tr('Layer {layer} shown.').format(layer=layer.name()), 'ok')

    def _label_expression(self, field, connectors, per_section=False):
        """QGIS expression of the labels of a field: its value and unit ('12.3 s'), none on the connectors;
        `per_section`: the largest value of the cells of the section"""
        value = QgsExpression.quotedColumnRef(field)
        if per_section:
            value = f'maximum({value}, group_by:={QgsExpression.quotedColumnRef(cfg.f_section)})'
        text = f'format_number({value}, {DECIMALS.get(field, 1)})'
        unit = units.unit_text(UNIT_FIELDS.get(field, field), self.scenario.type)
        if unit:
            text += f' || {QgsExpression.quotedString(" " + unit)}'
        return f'CASE WHEN {connectors} THEN NULL ELSE {text} END'

    def _style_static(self, layer, output):
        """Static assignment and per direction: their .qml (labels shown below the scale of the Network tab labels);
        clearance time: classes with their labels"""
        max_scale = plugin_settings.get('max_zoom_labels')
        if output == 'static_clearance':
            ql.style_graduated(layer, cfg.f_static_clearance_time)
            ql.label_values(layer, self._label_expression(cfg.f_static_clearance_time,
                                                           f'"{cfg.f_type}" = {cfg.CONNECTOR_TYPE}'), max_scale)
        else:
            layer.loadNamedStyle(zd.styles[output])
            ql.set_label_expression(layer, None, max_scale)
        layer.triggerRepaint()
        layer.emitStyleChanged()

    def _style_cells(self, layer, field):
        """Densities with the levels of service colours, other indicators in classes; all labelled with their value"""
        if field == cfg.f_density_max or field == cfg.f_density_peak:
            ql.style_los(layer, field, self.scenario.settings.los_steps, units.unit_text(cfg.f_density, self.scenario.type))
        else:
            ql.style_graduated(layer, field)
        connectors = QgsExpression.quotedColumnRef(cfg.f_connector) if layer.fields().indexOf(cfg.f_connector) >= 0 \
            else 'false'
        per_section = layer.fields().indexOf(cfg.f_section) >= 0        # one label per section: the max of its cells
        ql.label_values(layer, self._label_expression(field, connectors, per_section),
                        plugin_settings.get('max_zoom_labels'), merge_lines=per_section)
        layer.emitStyleChanged()

    def _fill_labels(self):
        """Texts of the outputs, with the units of the scenario type"""
        scenario_type = self.scenario.type if self.scenario is not None else cfg.SCENARIO_TYPES[0]
        cars = units.base_type(scenario_type) == cfg.k_cars
        static = {'radioStatic': tr('Static assignment'), 'radioStaticDirection': tr('Static per direction'),
                  'radioStaticClearance': tr('Static clearance time'), ROUTES_OUTPUT: tr('Routes')}
        dynamic = {'radioDensityMax': (tr('Max density'), cfg.f_density),
                   'radioQueueMax': (tr('Max queue'), cfg.f_queue),
                   'radioDensityPeak': (tr('Peak time density'), cfg.f_density),
                   'radioFlowRateMax': (tr('Max throughput') if cars else tr('Max flow rate'), cfg.f_flow_rate),
                   'radioClearanceTime': (tr('Clearance time'), cfg.f_clearance_time)}
        for name, text in static.items():
            getattr(self, name).setText(text)
        for name, (text, field) in dynamic.items():
            getattr(self, name).setText(units.label(text, field, scenario_type))

    # # Routes of an OD pair ---------------------------------------------------------------------------
    def _read_pairs(self):
        """OD pairs of the routes of the current scenario (read again when the file changed)"""
        path = self.project.result_path(self.scenario.name, cfg.l_routes) if self.scenario is not None else None
        if path is None or not path.is_file():
            self._pairs, self._pair_paths, self._pair_volume, self._pairs_of = [], {}, {}, None
            return
        stamp = (self.scenario.name, path.stat().st_mtime_ns)
        if self._pairs_of == stamp:
            return
        try:
            frame = pyogrio.read_dataframe(path, read_geometry=False, columns=[
                cfg.f_origin, cfg.f_destination, cfg.f_demand, cfg.f_share])
        except (pyogrio.errors.DataSourceError, pyogrio.errors.DataLayerError, ValueError) as error:
            uiu.report(tr('Routes not read: {error}').format(error=error), 'error')
            self._pairs, self._pair_paths, self._pair_volume, self._pairs_of = [], {}, {}, None
            return
        frame['volume'] = frame[cfg.f_demand] * frame[cfg.f_share]
        grouped = frame.groupby([cfg.f_origin, cfg.f_destination])
        counts, volumes = grouped.size(), grouped['volume'].sum()
        self._pair_paths = {(int(o), int(d)): int(n) for (o, d), n in counts.items()}
        self._pair_volume = {(int(o), int(d)): float(v) for (o, d), v in volumes.items()}
        self._pairs = sorted(self._pair_paths)
        self._pairs_of = stamp

    def _fill_origins(self):
        origins = sorted({origin for origin, _ in self._pairs})
        self.comboOrigin.blockSignals(True)
        self.comboOrigin.clear()
        for origin in origins:
            self.comboOrigin.addItem(str(origin), origin)
        self.comboOrigin.setCurrentIndex(-1)
        self.comboOrigin.blockSignals(False)
        self._fill_destinations(None)

    def _fill_destinations(self, origin):
        """Destinations of the OD pairs of an origin (none if no origin)"""
        self.comboDestination.blockSignals(True)
        self.comboDestination.clear()
        for destination in sorted({d for o, d in self._pairs if o == origin}):
            self.comboDestination.addItem(str(destination), destination)
        self.comboDestination.setCurrentIndex(-1)
        self.comboDestination.blockSignals(False)

    def _origin_chosen(self, *_):
        """Origin chosen: its first destination shown"""
        origin = self.comboOrigin.currentData()
        if origin is None:
            return
        self._fill_destinations(origin)
        self.comboDestination.setCurrentIndex(0)
        self._show_pair((origin, self.comboDestination.currentData()))

    def _destination_chosen(self, *_):
        origin, destination = self.comboOrigin.currentData(), self.comboDestination.currentData()
        if origin is not None and destination is not None:
            self._show_pair((origin, destination))

    def _browse(self, step):
        """Previous / next OD pair (cyclic)"""
        if not self._pairs:
            return
        index = self._pairs.index(self._pair) + step if self._pair in self._pairs else 0 if step > 0 else -1
        self._select_pair(self._pairs[index % len(self._pairs)])

    def _select_pair(self, pair):
        """Origin and destination shown in the search boxes, routes of the pair on the map"""
        self.comboOrigin.blockSignals(True)
        self.comboOrigin.setCurrentIndex(self.comboOrigin.findData(pair[0]))
        self.comboOrigin.blockSignals(False)
        self._fill_destinations(pair[0])
        self.comboDestination.blockSignals(True)
        self.comboDestination.setCurrentIndex(self.comboDestination.findData(pair[1]))
        self.comboDestination.blockSignals(False)
        self._show_pair(pair)

    def _show_routes(self):
        """Routes output: the routes of the OD pair shown (the first one if none yet) alone on the map"""
        if self._pair is None and self._pairs:
            self._select_pair(self._pairs[0])
        elif self._pair is not None:
            self._select_pair(self._pair)

    def _show_pair(self, pair):
        """Routes of an OD pair alone on the map, zoomed to"""
        if pair not in self._pair_paths:
            uiu.report(tr('No route from {origin} to {destination}.').format(origin=pair[0], destination=pair[1]),
                       'warning')
            return
        layer = self._layer(cfg.l_routes, load=True)
        if layer is None:
            uiu.report(tr('The routes layer of the scenario is not found: run the scenario.'), 'error')
            return
        if not layer.customProperty(STYLED_PROPERTY):          # red arrows, the people of each path as label
            unit = units.unit_text(cfg.f_static, self.scenario.type)
            volume = f'format_number({QgsExpression.quotedColumnRef(cfg.f_demand)} * ' \
                     f'{QgsExpression.quotedColumnRef(cfg.f_share)}, 0)'
            ql.style_routes(layer)
            ql.label_values(layer, volume + (f' || {QgsExpression.quotedString(" " + unit)}' if unit else ''))
            layer.setCustomProperty(STYLED_PROPERTY, True)
            layer.setCustomProperty(LAYER_PROPERTY, f'{self.scenario.name}|{cfg.l_routes}')
        layer.setSubsetString(f'"{cfg.f_origin}" = {pair[0]} AND "{cfg.f_destination}" = {pair[1]}')
        layer.updateExtents()
        self._pair = pair
        self._tick(layer, (cfg.l_sections, cfg.l_cells, cfg.l_routes))      # the zoom is left as it is
        unit = units.unit_text(cfg.f_static, self.scenario.type)
        self.labelPair.setText(tr('OD pair {index} of {count}: {people:,.0f} {unit}, {paths} path(s)').format(
            index=self._pairs.index(pair) + 1, count=len(self._pairs), people=self._pair_volume[pair], unit=unit,
            paths=self._pair_paths[pair]))

    # # Refresh -----------------------------------------------------------------------
    def _reset_outputs(self):
        self.outputs.setExclusive(False)
        for button in self.outputs.buttons():
            button.setChecked(False)
        self.outputs.setExclusive(True)
        self.groupRoutes.hide()

    def _reset_ui(self):
        self._shown_for, self._pair, self._pairs_of = None, None, None
        self._pairs, self._pair_paths, self._pair_volume = [], {}, {}
        self._reset_outputs()
        self._fill_origins()
        self.labelPair.clear()
        self.labelState.clear()
        for label in (self.labelStaticWarning, self.labelDynamicWarning):
            label.hide()

    def _show_warnings(self):
        """Warnings of the last run of the scenario (demand not assigned, network blocked, failed run) and the one of
        results older than the inputs, in the frame they are about"""
        name = self.scenario.name
        outdated = [tr('The inputs changed after this run: the results may be out of date, run the scenario again.')] \
            if self.project.results_outdated(name) else []
        warnings = self.project.warnings(name)
        for label, kinds in ((self.labelStaticWarning, (cfg.WARNING_STATIC, cfg.WARNING_BOTH)),
                             (self.labelDynamicWarning, (cfg.WARNING_DYNAMIC, cfg.WARNING_BOTH))):
            texts = outdated + [text for kind, text in warnings if kind in kinds]
            if label is self.labelStaticWarning and not self._has(cfg.l_sections) and self._has(cfg.l_cells):
                texts.append(tr('The static layers were not written by the last run: run the scenario again.'))
            uiu.set_status(label, '\n'.join(texts), 'warning')
            label.setVisible(bool(texts))

    def refresh_ui(self):
        """Outputs of the current scenario: those with a result file; another scenario: nothing chosen yet"""
        super().refresh_ui()
        if self.scenario is None:
            return
        name = self.scenario.name
        self._fill_labels()
        static, cells, routes = self._has(cfg.l_sections), self._has(cfg.l_cells), self._has(cfg.l_routes)
        self.groupStatic.setEnabled(static or routes)
        for name in (*STATIC_OUTPUTS, ):
            getattr(self, name).setEnabled(static)
        self.radioRoutes.setEnabled(routes)
        self.groupRoutes.setEnabled(routes)
        self.groupDynamic.setEnabled(cells)
        self._show_warnings()
        if not static and not cells:
            self.labelState.setText(tr('Scenario {name}: no results, run it first (Run tab).').format(name=name))
        else:
            self.labelState.setText(tr('Results of scenario {name}:').format(name=name))
        if self._shown_for != name:             # another scenario: no output chosen yet
            self._shown_for, self._pair = name, None
            self._reset_outputs()
            self.labelPair.clear()
        shown = self.outputs.checkedButton()
        if shown is not None:                   # layer gone (removed from the map or the scenario run again)
            kind = cfg.l_routes if shown.objectName() == ROUTES_OUTPUT else \
                cfg.l_sections if shown.objectName() in STATIC_OUTPUTS else cfg.l_cells
            if self._layer(kind) is None:
                self._reset_outputs()
        self._read_pairs()
        if self._pair not in self._pair_paths or self._layer(cfg.l_routes) is None:
            self._pair = None
            self.labelPair.clear()
        self._fill_origins()
        if self._pair is not None:
            self.comboOrigin.blockSignals(True)
            self.comboOrigin.setCurrentIndex(self.comboOrigin.findData(self._pair[0]))
            self.comboOrigin.blockSignals(False)
            self._fill_destinations(self._pair[0])
            self.comboDestination.blockSignals(True)
            self.comboDestination.setCurrentIndex(self.comboDestination.findData(self._pair[1]))
            self.comboDestination.blockSignals(False)
        self.pushPrevious.setEnabled(bool(self._pairs))
        self.pushNext.setEnabled(bool(self._pairs))

    def select(self, name):
        """Shows the outputs of the current scenario (after a run)"""
        self.refresh_ui()
