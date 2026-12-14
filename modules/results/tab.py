# -*- coding: utf-8 -*-
"""
/***************************************************************************
 QDynaFlow
 UI Results tab: result layers of the current scenario on the map (static and dynamic outputs), routes of an OD pair
                              -------------------
    Project     :   QDynaFlow
    Version     :   0.1
    Date        :   2026-09-30
    Author      :   OpenDC
    Email       :   dmarin@open-dc.com
 ***************************************************************************/
"""
import numpy as np
import pandas as pd
import pyogrio
from qgis.core import QgsExpression, QgsExpressionContextUtils, QgsProject, QgsVectorLayer
from qgis.PyQt.QtCore import QEvent, QPoint, QSize, Qt, QTimer
from qgis.PyQt.QtGui import QIcon
from qgis.PyQt.QtWidgets import (QApplication, QButtonGroup, QComboBox, QCompleter, QListWidgetItem, QToolButton)

from ...engine import config as cfg, units
from ...help_dialog import HelpDialog
from ..stop_and_go.animation import StopSigns        # [stop and go]
from ...pair_browser import PairBrowser, show_pair_routes
from .results_widgets import VIDEO_FRAME, DynamicTable, MapTimeLabel, SeriesChart
from ...tab_base import TabBase
from .video_settings import VideoSettings
from ...engine.translation import QT_TR_NOOP
from ...translation import tr
from ... import plugin_settings
from ... import qgis_layers as ql
from ... import ui_utils as uiu
from ... import ui_config as uicfg

LAYER_PROPERTY = 'q_dyna_flow/result'       # custom property of the result layers: '<scenario>|<result kind>'
STYLED_PROPERTY = 'q_dyna_flow/routes_styled'
VIDEO_KIND = 'video'                        # kind of the layer of the video (the cells layer with its own style)
VIDEO_EXPRESSION = f'qdf_video_level("{cfg.f_cell}")'    # level of service of the cell at the time shown (results_widgets)
ALL_KINDS = (cfg.l_sections, cfg.l_cells, cfg.l_routes, VIDEO_KIND)     # layers shown one output at a time
# # Outputs of the time series: (field of the dynamic table, label (translated by series_label), field giving its unit)
SERIES_OUTPUTS = ((cfg.f_density, QT_TR_NOOP('Density'), cfg.f_density), (cfg.f_queue, QT_TR_NOOP('Queue'), cfg.f_queue),
                  (cfg.f_pop, QT_TR_NOOP('Population'), cfg.f_pop),
                  (cfg.f_pop_d1, QT_TR_NOOP('Population, direction 1'), cfg.f_pop),
                  (cfg.f_pop_d2, QT_TR_NOOP('Population, direction 2'), cfg.f_pop),
                  (cfg.f_flow_rate, QT_TR_NOOP('Flow rate'), cfg.f_flow_rate),
                  (cfg.f_flow_rate_d1, QT_TR_NOOP('Flow rate, direction 1'), cfg.f_flow_rate),
                  (cfg.f_flow_rate_d2, QT_TR_NOOP('Flow rate, direction 2'), cfg.f_flow_rate),
                  (cfg.f_speed, QT_TR_NOOP('Speed'), cfg.f_speed),
                  (cfg.f_speed_d1, QT_TR_NOOP('Speed, direction 1'), cfg.f_speed),
                  (cfg.f_speed_d2, QT_TR_NOOP('Speed, direction 2'), cfg.f_speed))


def series_outputs(cars):
    """Outputs of the time series of a scenario type: no per-direction output for cars (one way links)"""
    return tuple(output for output in SERIES_OUTPUTS if not (cars and output[0] in (
        cfg.f_pop_d1, cfg.f_pop_d2, cfg.f_flow_rate_d1, cfg.f_flow_rate_d2, cfg.f_speed_d1, cfg.f_speed_d2)))


def series_label(label, cars):
    """Label of an output of the time series ('Flow rate' is the throughput of a cars scenario)"""
    if cars and label.startswith('Flow rate'):
        return {'Flow rate': tr('Throughput'), 'Flow rate, direction 1': tr('Throughput, direction 1'),
                'Flow rate, direction 2': tr('Throughput, direction 2')}[label]
    return tr(label)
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
    UI_FILE = 'tab_results.ui'

    def __init__(self, parent=None):
        super().__init__(parent)

        # # Attributes:
        self._shown_for = None                  # scenario of the outputs shown
        self._pair_paths = {}                   # {(origin, destination): number of paths}
        self._pair_volume = {}                  # {(origin, destination): people of the OD pair}
        self._helps = {}                        # {group box: its help button}
        self._table = None                      # DynamicTable of the scenario (read when first needed)
        self._steps_of = None                   # ((scenario, stamp of its dynamic table), number of steps)
        self._table_of = None                   # (scenario name, modification time) of the table
        self._step = None                       # time step shown by the video
        self._video_shown = False               # the video layer is the output shown on the map
        self._watched = set()                   # ids of the layers whose selection updates the chart
        self._series_for = None                 # scenario type of the outputs list
        self._geometry_of = None                # ((file, modification time), has geometry) of the routes file
        self._pairs_of = None                   # (scenario name, modification time of its routes) of the pairs

        # # UI widgets:
        self.pushZoom.setIcon(QIcon(uicfg.icons['zoom_in']))
        self.pushVideoPrevious.setIcon(QIcon(uicfg.icons['previous']))
        self.pushVideoNext.setIcon(QIcon(uicfg.icons['next']))
        self.pushVideoRestart.setIcon(QIcon(uicfg.icons['restart']))
        self.toolVideoClear.setIcon(QIcon(uicfg.icons['clear']))
        self.layoutVideoButtons.setColumnStretch(0, 1)       # the controls stay at the centre
        self.layoutVideoButtons.setColumnStretch(2, 1)
        self.sliderVideo.setRange(0, 0)
        self.pushVideoPlay.setIcon(QIcon(uicfg.icons['play']))
        self.toolVideoSettings.setIcon(QIcon(uicfg.icons['settings']))
        for button in (self.pushVideoPrevious, self.pushVideoPlay, self.pushVideoNext, self.pushVideoRestart,
                       self.toolVideoClear, self.toolVideoSettings):
            button.setIconSize(QSize(24, 24))
            button.setAutoRaise(True)
        self.timer = QTimer(self)               # next time step of the video
        self.time_label = MapTimeLabel(self.iface.mapCanvas())
        self.stop_signs = StopSigns()                       # [stop and go] stop signs on the closed sections
        self.chart = SeriesChart(self.widgetChart)
        self.layoutChart.addWidget(self.chart)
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
        self.pairs = PairBrowser()              # routes of an OD pair: search, previous / next
        self.layoutRoutes.addWidget(self.pairs)

        # # Connect to actions:
        self.pushZoom.clicked.connect(self._zoom)
        self.timer.timeout.connect(self._advance)
        self.pushVideoPlay.clicked.connect(self._play_stop)
        self.pushVideoPrevious.clicked.connect(lambda: self._step_by(-1))
        self.pushVideoNext.clicked.connect(lambda: self._step_by(1))
        self.pushVideoRestart.clicked.connect(self._restart)
        self.toolVideoClear.clicked.connect(self._video_clear)
        self.sliderVideo.valueChanged.connect(self._slider_moved)
        self.tabsDynamic.tabBar().moveTab(1, 0)                  # Animated first
        self.tabsDynamic.setCurrentIndex(0)
        self.tabsDynamic.currentChanged.connect(lambda _: self._sync_slider())
        self.toolVideoSettings.clicked.connect(self._video_settings)
        self.listSeriesOutputs.itemChanged.connect(lambda _: self._update_chart())
        self.outputs.buttonClicked.connect(self._show_output)
        self.pairs.chosen.connect(lambda origin, destination: self._show_pair((origin, destination)))

    # # Help buttons (top right of the frames, enabled even if the frame is not) -------------------------------------
    def _add_help(self, group, topic, title, tooltip):
        button = QToolButton(self)
        button.setIcon(QIcon(uicfg.icons['help']))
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
        layer = next((found for found in ql.find_layers(str(path)) if not self._is_video(found)), None) \
            if path.is_file() else None                          # by file: a style loaded may reset properties
        if layer is None and load and self._has(kind):
            layer = QgsVectorLayer(str(self.project.result_path(name, kind)),
                                   tr('{name} - {kind}').format(name=name, kind=self._layer_titles()[kind]), 'ogr')
            if not layer.isValid():
                return None
            ql.add_layer(layer, ql.RESULTS)
        if layer is not None:
            layer.setCustomProperty(LAYER_PROPERTY, f'{name}|{kind}')
            if kind == cfg.l_cells:
                self._watch(layer)
        return layer

    @staticmethod
    def _is_video(layer):
        return str(layer.customProperty(LAYER_PROPERTY) or '').endswith(f'|{VIDEO_KIND}')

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
                if self._has(kind) and (kind != cfg.l_routes or self._routes_drawable()):
                    layer = QgsVectorLayer(str(self.project.result_path(self.scenario.name, kind)), 'extent', 'ogr')
                    break
        if layer is None or not layer.isValid():
            uiu.report(tr('No results to zoom to: run the scenario first.'), 'warning')
            return
        ql.zoom_to(layer, self.iface.mapCanvas())

    # # Video: the density at each time step on the map ---------------------------------------------------
    def _dynamic_table(self):
        """Dynamic table of the scenario, read when first needed (and again if the scenario was run again)"""
        if self.scenario is None or not self._has(cfg.l_dynamic):
            return None
        path = self.project.result_path(self.scenario.name, cfg.l_dynamic)
        stamp = (self.scenario.name, path.stat().st_mtime_ns)
        if self._table is None or self._table_of != stamp:
            QApplication.setOverrideCursor(Qt.WaitCursor)
            try:
                self._table = DynamicTable(path, self.scenario.settings.time_step)
                self._table.connectors = self._connector_cells()
                self._table_of = stamp
            except (pyogrio.errors.DataSourceError, pyogrio.errors.DataLayerError, ValueError, KeyError) as error:
                uiu.report(tr('Dynamic results not read: {error}').format(error=error), 'error')
                self._table = None
            finally:
                QApplication.restoreOverrideCursor()
        return self._table

    def _connector_cells(self):
        """Ids of the cells of the connector sections (no density to show: they stand for the outside)"""
        network = self.scenario.network
        if network is None:
            return np.zeros(0, dtype=int)
        try:
            cells = pyogrio.read_dataframe(self.project.result_path(self.scenario.name, cfg.l_cells),
                                           read_geometry=False, columns=[cfg.f_cell, cfg.f_section])
        except (pyogrio.errors.DataSourceError, pyogrio.errors.DataLayerError, ValueError):
            return np.zeros(0, dtype=int)
        sections = network.sections.index[network.is_connector()]
        return cells[cfg.f_cell].to_numpy()[np.isin(cells[cfg.f_section].to_numpy(), sections)].astype(int)

    def _video_layer(self, load=False):
        """Layer of the video (the cells of the scenario with the style of the density at the time shown)"""
        key = f'{self.scenario.name}|{VIDEO_KIND}'
        layer = next((layer for layer in QgsProject.instance().mapLayers().values()
                      if isinstance(layer, QgsVectorLayer) and layer.customProperty(LAYER_PROPERTY) == key), None)
        if layer is None and load and self._has(cfg.l_cells):
            layer = QgsVectorLayer(str(self.project.result_path(self.scenario.name, cfg.l_cells)),
                                   tr('{name} - video').format(name=self.scenario.name), 'ogr')
            if not layer.isValid():
                return None
            ql.add_layer(layer, ql.RESULTS)
            self._style_video(layer)
            layer.setLabelsEnabled(False)
            layer.setCustomProperty(LAYER_PROPERTY, key)
        if layer is not None:
            self._watch(layer)
        return layer

    def _dots_mode(self):
        """Moving dots of the video: None (off), ``cfg.k_cars`` (one way links) or ``cfg.k_ped`` (two ways)"""
        if self.scenario is None or not self.scenario.settings.video_dots:
            return None
        return cfg.k_cars if units.base_type(self.scenario.type) == cfg.k_cars else cfg.k_ped

    def _style_video(self, layer):
        """Style of the video layer: the density colours of the levels of service, and the moving dots if ticked"""
        ql.style_los_or_empty(layer, VIDEO_EXPRESSION, self.scenario.settings.los_steps,
                              units.unit_text(cfg.f_density, self.scenario.type), self._dots_mode())

    def _restyle_video(self):
        """The video styled again (the dots ticked or not in the video settings) and the frame shown drawn again"""
        layer = self._video_layer() if self.scenario is not None else None
        if layer is not None:
            self._style_video(layer)
            if self._step is not None:
                self._show_step(self._step)

    def _dots_state(self, table, step, size):
        """State of the flows of every cell at a time step (1: people going in the direction of the drawing, 2: the other
        way, 3: both; the cars: always 1, one way links)"""
        state = np.ones(size, dtype=int)
        if units.base_type(self.scenario.type) != cfg.k_cars:
            cells, first = table.at_step(step, cfg.f_pop_d1)
            _, second = table.at_step(step, cfg.f_pop_d2)
            known = cells < size
            state[cells[known]] = np.maximum((first[known] > cfg.EMPTY) * 1 + (second[known] > cfg.EMPTY) * 2, 1)
        return state

    def _video_ready(self):
        """(table, layer) of the video, the layer being the output shown on the map; None (with a message) if the
        scenario has no dynamic results"""
        table = self._dynamic_table()
        layer = self._video_layer(load=True) if table is not None else None
        if layer is None:
            uiu.report(tr('No dynamic results to play: run the dynamic assignment first.'), 'warning')
            return None
        if not self._video_shown:
            self._reset_outputs()
            self._tick(layer, ALL_KINDS)
            self._video_shown = True
        return table, layer

    def _show_step(self, step):
        """Density at a time step on the map, the simulation time at the top right of the map"""
        ready = self._video_ready()
        if ready is None:
            return False
        table, layer = ready
        step = min(max(step, 0), table.n_steps - 1)
        cells, values = table.at_step(step, cfg.f_density)
        density = np.full(max(layer.featureCount(), int(table.cells.max()) + 1 if len(table.cells) else 0), np.nan)
        _, population = table.at_step(step, cfg.f_pop)
        # the dynamic table is written in the units of the scenario type (veh/km/lane...): the levels of service and
        # the accuracy of the simulation (internal units) are compared with it in those units
        empty = float(units.from_internal(cfg.EMPTY, cfg.f_density, self.scenario.type))
        density[cells] = np.where((values > empty) & (population > cfg.EMPTY),
                                  np.digitize(values, self.scenario.settings.los_steps), np.nan)   # under: nobody
        density[table.connectors[table.connectors < len(density)]] = np.nan
        VIDEO_FRAME['values'] = density
        VIDEO_FRAME['dots'] = self._dots_mode() is not None
        if VIDEO_FRAME['dots']:                                 # the dots slide with the frame number
            VIDEO_FRAME['state'] = self._dots_state(table, step, len(density))
            QgsExpressionContextUtils.setLayerVariable(layer, ql.DOTS_VARIABLE, float(step))
        layer.triggerRepaint()
        self._step = step
        self._configure_time_label()
        self.time_label.show_time(step * table.time_step)
        self.stop_signs.show(self.scenario, step * table.time_step)             # [stop and go]
        self._sync_slider()
        return True

    def _steps_count(self):
        """Number of time steps of the dynamic table, without reading it (the summary of the run)"""
        path = self.project.result_path(self.scenario.name, cfg.l_dynamic)
        stamp = (self.scenario.name, path.stat().st_mtime_ns)
        if self._table is not None and self._table_of == stamp:
            return self._table.n_steps
        if self._steps_of is None or self._steps_of[0] != stamp:
            self._steps_of = (stamp, self.project.dynamic_steps(self.scenario.name))
        return self._steps_of[1]

    def _sync_slider(self):
        """The slider follows the time steps (its range is the number of steps of the dynamic table, from the summary
        of the run: the table is read when the video is played)"""
        if self.scenario is None or not self._has(cfg.l_dynamic):
            return
        n_steps = self._steps_count()
        if n_steps is None:
            return
        self.sliderVideo.blockSignals(True)
        self.sliderVideo.setRange(0, n_steps - 1)
        self.sliderVideo.setValue(self._step or 0)
        self.sliderVideo.blockSignals(False)
        self._show_slider_time(self._step or 0)

    def _show_slider_time(self, step):
        seconds = step * self.scenario.settings.time_step + int(self.scenario.settings.video_start_time)
        self.labelVideoTime.setText(uiu.format_time(seconds))

    def _slider_moved(self, step):
        """Time step chosen on the slider shown on the map"""
        self._show_slider_time(step)
        self._show_step(step)

    def _restart(self):
        """Video started again from the first time step (playing, if it was)"""
        self._show_step(0)

    def _step_by(self, delta):
        """Previous / next time step (the first one if the video was not shown yet)"""
        self._set_playing(False)
        self._show_step(0 if self._step is None else self._step + delta)

    def _play_stop(self):
        if self.timer.isActive():
            self._set_playing(False)
            return
        table = self._dynamic_table()
        if table is None:
            uiu.report(tr('No dynamic results to play: run the dynamic assignment first.'), 'warning')
            return
        start = 0 if self._step is None or self._step >= table.n_steps - 1 else self._step
        if self._show_step(start):
            self._set_playing(True)

    def _advance(self):
        """Next time step of the video (stops at the last one)"""
        if self._table is None or self._step is None or self._step + 1 >= self._table.n_steps:
            self._set_playing(False)
            return
        if self.iface.mapCanvas().isDrawing():                  # big model: wait for the map to be drawn (else never completed)
            return
        self._show_step(self._step + 1)

    def _set_playing(self, playing):
        """Timer started (a time step every 1 / video speed seconds) or stopped; the play button shows the other action"""
        if playing:
            self.timer.start(max(int(1000 / float(self.scenario.settings.video_speed)), 1))
        else:
            self.timer.stop()
        self.pushVideoPlay.setIcon(QIcon(uicfg.icons['stop' if playing else 'play']))

    def shutdown(self):
        """The plugin is closed: the video stopped, its time label and stop signs removed from the map canvas"""
        self._video_hide()
        self.stop_signs.clear()                                 # [stop and go]

    def _video_clear(self):
        """Clear button: the time label and the stop signs removed from the map"""
        self.time_label.hide()
        self.stop_signs.clear()                                 # [stop and go]

    def _video_hide(self):
        """Video stopped and its time label hidden (another output is shown)"""
        self._set_playing(False)
        self._video_shown = False
        self.time_label.hide()

    def _configure_time_label(self):
        """The time label of the map follows the video settings of the scenario"""
        if self.scenario is not None:
            self.time_label.configure(self.scenario.settings.video_start_time, self.scenario.settings.video_label_position)

    def _video_settings(self):
        if self.scenario is None:
            return
        dialog = VideoSettings(self, self.scenario.settings)
        if dialog.exec_() and any(getattr(self.scenario.settings, key) != value for key, value in dialog.changes.items()):
            self.scenario.settings = self.scenario.settings.replace(**dialog.changes)         # of the scenario
            self.save()
        self._configure_time_label()
        self._restyle_video()                   # the dots
        if self.timer.isActive():
            self._set_playing(True)             # new speed
        self.time_label.refresh()               # new start time and position
        if self.scenario is not None and self._has(cfg.l_dynamic) and self._table is not None:
            self._show_slider_time(self._step or 0)

    # # Time series of the cells selected on the map -------------------------------------------------------
    def _watch(self, layer):
        """The chart follows the selection of the cells in the layer"""
        if layer.id() not in self._watched:
            self._watched.add(layer.id())
            layer.selectionChanged.connect(self._update_chart)

    def _selected_cells(self):
        """Ids of the cells selected in the cells layers of the scenario on the map"""
        cells = set()
        for (name, kind), layer in self._result_layers().items():
            if name == self.scenario.name and kind in (cfg.l_cells, VIDEO_KIND):
                cells |= {int(feature[cfg.f_cell]) for feature in layer.selectedFeatures()}
        return sorted(cells)

    def _fill_series_outputs(self):
        """One tick box per output of the dynamic table, with its unit for the scenario type (density ticked)"""
        scenario_type = self.scenario.type if self.scenario is not None else cfg.SCENARIO_TYPES[0]
        if self._series_for == scenario_type and self.listSeriesOutputs.count():
            return
        cars = units.base_type(scenario_type) == cfg.k_cars
        checked = {self.listSeriesOutputs.item(i).data(Qt.UserRole) for i in range(self.listSeriesOutputs.count())
                   if self.listSeriesOutputs.item(i).checkState() == Qt.Checked} or {cfg.f_density}
        self.listSeriesOutputs.blockSignals(True)
        self.listSeriesOutputs.clear()
        for field, label, unit_field in series_outputs(cars):
            item = QListWidgetItem(units.label(series_label(label, cars), unit_field, scenario_type))
            item.setData(Qt.UserRole, field)
            item.setFlags(item.flags() | Qt.ItemIsUserCheckable)
            item.setCheckState(Qt.Checked if field in checked else Qt.Unchecked)
            self.listSeriesOutputs.addItem(item)
        self.listSeriesOutputs.blockSignals(False)
        self._series_for = scenario_type

    def _checked_outputs(self):
        """[(field, label, unit)] of the outputs ticked"""
        scenario_type = self.scenario.type
        found = []
        outputs = series_outputs(units.base_type(scenario_type) == cfg.k_cars)
        for index, (field, label, unit_field) in enumerate(outputs):
            item = self.listSeriesOutputs.item(index)
            if item is not None and item.checkState() == Qt.Checked:
                found.append((field, item.text().rpartition(' (')[0] or item.text(),
                              units.unit_text(unit_field, scenario_type) or tr('no unit')))
        return found

    def _update_chart(self, *_):
        """Chart of the outputs ticked for the cells selected on the map"""
        if self.scenario is None or not self._has(cfg.l_dynamic):
            self.chart.message(tr('Run the dynamic assignment to plot its outputs.'))
            return
        outputs, cells = self._checked_outputs(), self._selected_cells()
        if not outputs:
            self.chart.message(tr('Tick an output.'))
        elif not cells:
            self.chart.message(tr('Select cells on the map (show an output of the Aggregated tab or the video).'))
        else:
            table = self._dynamic_table()
            if table is not None:
                self.chart.plot(table, cells, outputs)

    # # Outputs ------------------------------------------------------------------------------------
    def _show_output(self, button):
        """Layer of the output chosen loaded (if not yet), styled and shown alone among the sections and cells"""
        output = button.property('output')
        self._video_hide()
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
        self._tick(layer, ALL_KINDS)                                    # (a style loaded reset the properties)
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
            layer.loadNamedStyle(uicfg.styles[output])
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
        self.radioStaticDirection.setVisible(not cars)                  # (one way links: no direction)
        for name, (text, field) in dynamic.items():
            getattr(self, name).setText(units.label(text, field, scenario_type))

    # # Routes of an OD pair ---------------------------------------------------------------------------
    def _routes_drawable(self):
        """The routes file of the current scenario exists and has a geometry (a file of more than
        ``cfg.ROUTES_GEOMETRY_MAX`` routes is a table of the paths: it cannot be shown on the map)"""
        path = self.project.result_path(self.scenario.name, cfg.l_routes) if self.scenario is not None else None
        if path is None or not path.is_file():
            return False
        stamp = (str(path), path.stat().st_mtime_ns)
        if self._geometry_of is None or self._geometry_of[0] != stamp:
            try:
                geometry = bool(pyogrio.read_info(path)['geometry_type'])
            except (pyogrio.errors.DataSourceError, pyogrio.errors.DataLayerError, ValueError):
                geometry = False
            self._geometry_of = (stamp, geometry)
        return self._geometry_of[1]

    def _read_pairs(self):
        """OD pairs of the routes of the current scenario (read again when the file changed)"""
        path = self.project.result_path(self.scenario.name, cfg.l_routes) if self.scenario is not None else None
        if path is None or not self._routes_drawable():
            self._pair_paths, self._pair_volume, self._pairs_of = {}, {}, None
            return
        stamp = (self.scenario.name, path.stat().st_mtime_ns)
        if self._pairs_of == stamp:
            return
        try:
            frame = pyogrio.read_dataframe(path, read_geometry=False, columns=[
                cfg.f_origin, cfg.f_destination, cfg.f_demand, cfg.f_share])
        except (pyogrio.errors.DataSourceError, pyogrio.errors.DataLayerError, ValueError) as error:
            uiu.report(tr('Routes not read: {error}').format(error=error), 'error')
            self._pair_paths, self._pair_volume, self._pairs_of = {}, {}, None
            return
        frame['volume'] = frame[cfg.f_demand] * frame[cfg.f_share]
        grouped = frame.groupby([cfg.f_origin, cfg.f_destination])
        counts, volumes = grouped.size(), grouped['volume'].sum()
        self._pair_paths = {(int(o), int(d)): int(n) for (o, d), n in counts.items()}
        self._pair_volume = {(int(o), int(d)): float(v) for (o, d), v in volumes.items()}
        self._pairs_of = stamp

    def _show_routes(self):
        """Routes output: the routes of the OD pair shown (the first one if none yet) alone on the map"""
        if self.pairs.pair is None and self.pairs.pairs:
            self.pairs.select(self.pairs.pairs[0])
        elif self.pairs.pair is not None:
            self.pairs.select(self.pairs.pair)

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
        show_pair_routes(layer, pair, self.scenario.type)               # red arrows, the people of each path as label
        layer.setCustomProperty(LAYER_PROPERTY, f'{self.scenario.name}|{cfg.l_routes}')
        self.pairs.pair = pair
        self._tick(layer, ALL_KINDS)
        ql.ensure_visible([layer], self.iface.mapCanvas())              # zoom changed only if not all in view
        self._video_hide()
        unit = units.unit_text(cfg.f_static, self.scenario.type)
        self.pairs.set_text(tr('OD pair {index} of {count}: {people:,.0f} {unit}, {paths} path(s)').format(
            index=self.pairs.pairs.index(pair) + 1, count=len(self.pairs.pairs), people=self._pair_volume[pair],
            unit=unit, paths=self._pair_paths[pair]))

    # # Refresh -----------------------------------------------------------------------
    def _reset_outputs(self):
        self.outputs.setExclusive(False)
        for button in self.outputs.buttons():
            button.setChecked(False)
        self.outputs.setExclusive(True)
        self.groupRoutes.hide()

    def _unload_table(self):
        """Dynamic table (and the frame of the video) released from the memory: it is read again when an action of the
        Animated tab needs it"""
        self._table, self._table_of, self._steps_of = None, None, None
        VIDEO_FRAME['values'], VIDEO_FRAME['dots'] = np.zeros(0), False

    def _reset_ui(self):
        self._unload_table()
        self._shown_for, self._pairs_of = None, None
        self._pair_paths, self._pair_volume = {}, {}
        self._reset_outputs()
        self.pairs.reset()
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
        static, cells, routes = self._has(cfg.l_sections), self._has(cfg.l_cells), self._routes_drawable()
        dynamic = self._has(cfg.l_dynamic)
        run_static = tr('No static results: run the static or the dynamic assignment (Run tab).')
        run_dynamic = tr('No dynamic results: run the dynamic assignment (Run tab).')
        uiu.set_enabled([self.groupStatic], static or routes, run_static)
        uiu.set_enabled([getattr(self, radio) for radio in STATIC_OUTPUTS], static,
                        tr('No static layers: run the static or the dynamic assignment (Run tab).'))
        no_geometry = self._has(cfg.l_routes) and not routes
        uiu.set_enabled([self.radioRoutes, self.groupRoutes], routes,
                        tr('More than {count:,} routes: the routes file is a table without geometry, the routes cannot '
                           'be shown on the map.').format(count=cfg.ROUTES_GEOMETRY_MAX) if no_geometry else
                        tr('No routes: tick "Save route file" and run the static or the dynamic assignment (Run tab).'))
        uiu.set_enabled([self.groupDynamic, self.tabsDynamic, *(getattr(self, radio) for radio in DYNAMIC_OUTPUTS)],
                        cells, run_dynamic)
        uiu.set_enabled([self.pushVideoPrevious, self.pushVideoPlay, self.pushVideoNext, self.pushVideoRestart,
                         self.sliderVideo], cells and dynamic, run_dynamic)
        uiu.set_enabled([self.groupSeries, self.listSeriesOutputs], dynamic, run_dynamic)
        self._show_warnings()
        if not static and not cells:
            self.labelState.setText(tr('Scenario {name}: no results, run it first (Run tab).').format(name=name))
        else:
            self.labelState.setText(tr('Results of scenario {name}:').format(name=name))
        if self._shown_for != name:             # another scenario: no output chosen yet
            self._shown_for, self._step = name, None
            self.pairs.pair = None
            self._unload_table()
            self._video_hide()
            self._reset_outputs()
            self.pairs.set_text('')
        if self._step is not None and self._video_layer() is None:     # video layer gone (scenario run again)
            self._step = None
            self._video_hide()
        self._fill_series_outputs()
        self._sync_slider()
        self._update_chart()
        shown = self.outputs.checkedButton()
        if shown is not None:                   # layer gone (removed from the map or the scenario run again)
            kind = cfg.l_routes if shown.objectName() == ROUTES_OUTPUT else \
                cfg.l_sections if shown.objectName() in STATIC_OUTPUTS else cfg.l_cells
            if self._layer(kind) is None:
                self._reset_outputs()
        self._read_pairs()
        if self.pairs.pair not in self._pair_paths or self._layer(cfg.l_routes) is None:
            self.pairs.pair = None
            self.pairs.set_text('')
        self.pairs.set_pairs(self._pair_paths)

    def select(self, name):
        """Shows the outputs of the current scenario (after a run)"""
        self.refresh_ui()
