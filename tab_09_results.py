# -*- coding: utf-8 -*-
"""
/***************************************************************************
 Q Dyna Flow
 UI Results tab: result layers, network indicators, time series of cells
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
from matplotlib import rcParams, style as mpl_style
from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg
from matplotlib.figure import Figure
from qgis.core import QgsProject, QgsVectorLayer

from .engine import config as cfg, units
from . import plugin_settings
from .tab_00_base import TabBase
from .translation import tr
from . import qgis_layers as ql
from . import ui_utils as uiu
from . import zDeclarations as zd

# # Result layers: {name suffix: (result kind, .qml style)} (cells layer styled in code)
LAYERS = {tr('static assignment'): (cfg.l_sections, zd.styles['static']),
          tr('static assignment per direction'): (cfg.l_sections, zd.styles['static_per_direction']),
          cfg.l_cells: (cfg.l_cells, None)}
SERIES = {cfg.f_pop: tr('Population'), cfg.f_density: tr('Density'), cfg.f_queue: tr('Queue')}    # + unit


class TabResults(TabBase):
    """
    Results tab
    :param parent: main UI logic (`UiLogic`)
    """
    UI_FILE = 'tab_09_results.ui'

    def __init__(self, parent=None):
        super().__init__(parent)

        # # UI widgets:
        self._fill_labels(cfg.SCENARIO_TYPES[0])
        self.figure = Figure(figsize=(4, 3), tight_layout=True)
        self.layoutPlot.addWidget(FigureCanvasQTAgg(self.figure))

        # # Connect to actions:
        self.comboScenario.currentTextChanged.connect(self._show_summary)
        self.pushLoad.clicked.connect(self._load_layers)
        self.comboIndicator.currentIndexChanged.connect(self._style_cells)
        self.pushPlot.clicked.connect(self._plot)

    @property
    def name(self):
        return self.comboScenario.currentText()

    @property
    def type(self):
        """Type of the selected scenario"""
        scenario = self.project.scenarios.get(self.name) if self.project is not None else None
        return scenario.type if scenario is not None else cfg.SCENARIO_TYPES[0]

    def _fill_labels(self, scenario_type):
        """Indicators and time series proposed, with the units of the scenario type"""
        for combo, labels in ((self.comboIndicator, zd.cell_indicators), (self.comboSeries, SERIES)):
            current = combo.currentIndex()
            combo.blockSignals(True)
            combo.clear()
            for field, label in labels.items():
                combo.addItem(units.label(label, field, scenario_type), field)
            combo.setCurrentIndex(max(current, 0))
            combo.blockSignals(False)

    def _layer(self, kind):
        """Result layer of the selected scenario loaded in QGIS (None if not loaded)"""
        layers = QgsProject.instance().mapLayersByName(f'{self.name} - {kind}')
        return layers[0] if layers else None

    def _show_summary(self):
        self._fill_labels(self.type)
        summary = self.project.summary(self.name) if self.name else None
        if summary is None:
            self.tableSummary.setRowCount(0)
            return
        rows = {label: uiu.format_time(summary[key]) if kind == 'time' else
                (tr('yes') if summary[key] else tr('no')) if kind == 'bool' else f'{summary[key]:,.0f}'
                for key, (label, kind) in zd.summary_labels.items() if key in summary}
        rows.update({tr('People x time at level of service {los}').format(los=label):
                     f'{summary[f"share_los_{label}"]:.1%}' for label in cfg.LOS_LABELS if f'share_los_{label}' in summary})
        uiu.fill_table(self.tableSummary, pd.DataFrame({tr('Indicator'): list(rows), tr('Value'): list(rows.values())}))

    @uiu.waiting(tr('Loading the results...'))
    def _load_layers(self):
        """Loads the static assignment layers and, after a dynamic assignment, the cells layer"""
        for kind, (result, style) in LAYERS.items():
            ql.remove_layers(f'{self.name} - {kind}')
            layer = QgsVectorLayer(str(self.project.result_path(self.name, result)), f'{self.name} - {kind}', 'ogr')
            if not layer.isValid():         # no cells after a static assignment
                continue
            if style:
                layer.loadNamedStyle(style)
            QgsProject.instance().addMapLayer(layer)
        self._style_cells()

    def _style_cells(self):
        layer, field = self._layer(cfg.l_cells), self.comboIndicator.currentData()
        if layer is None:
            return
        if field.startswith(cfg.f_density):
            ql.style_los(layer, field, self.project.scenarios[self.name].settings.los_steps,
                         units.unit_text(cfg.f_density, self.type))
        else:
            ql.style_graduated(layer, field)

    def _series(self, cells, variable):
        """DataFrame of a variable (index: time in s, columns: cells), in memory if run in this session"""
        dt = self.project.scenarios[self.name].settings.time_step
        results = self._parent.results.get(self.name)
        if results is not None and results.dynamic is not None:
            d = results.dynamic
            values = {cfg.f_pop: d.population.sum(axis=2), cfg.f_density: d.density, cfg.f_queue: d.queue}[variable]
            values = units.from_internal(values, variable, self.type)          # as in the result files
            return pd.DataFrame(values[:, cells], index=np.arange(len(values)) * dt, columns=cells)
        frame = pyogrio.read_dataframe(self.project.result_path(self.name, cfg.l_dynamic), read_geometry=False,
                                       columns=[cfg.f_cell, cfg.f_time, variable],
                                       where=f'{cfg.f_cell} IN ({", ".join(map(str, cells))})')
        table = frame.pivot_table(index=cfg.f_time, columns=cfg.f_cell, values=variable)
        return table.reindex(index=np.arange(0, table.index.max() + dt, dt), columns=cells).fillna(0.0)

    @uiu.waiting(tr('Reading the time series...'))
    def _plot(self):
        layer = self._layer(cfg.l_cells)
        cells = sorted(f[cfg.f_cell] for f in layer.selectedFeatures()) if layer is not None else []
        if not cells:
            uiu.show_message(self, tr('Load the layers and select cells on the map.'), error=True)
            return
        variable = self.comboSeries.currentData()
        try:
            series = self._series(cells, variable)
        except (pyogrio.errors.DataSourceError, pyogrio.errors.DataLayerError, ValueError) as error:
            uiu.show_message(self, tr('No time series (dynamic results not written?): {error}').format(error=error),
                             error=True)
            return
        self.figure.clear()
        with mpl_style.context('dark_background' if plugin_settings.is_dark() else 'default'):
            self.figure.set_facecolor(rcParams['figure.facecolor'])
            ax = self.figure.add_subplot()
            for cell in cells[:20]:
                ax.plot(series.index / 60, series[cell], label=tr('cell {cell}').format(cell=cell))
            ax.set_xlabel(tr('Time (min)'))
            ax.set_ylabel(units.label(SERIES[variable], variable, self.type))
            ax.grid(alpha=0.3)
            ax.legend(fontsize='small')
        self.figure.canvas.draw()

    def select(self, name):
        """Shows the results of a scenario (after a run)"""
        self.refresh_ui()
        self.comboScenario.setCurrentText(name)
        self._show_summary()

    def _reset_ui(self):
        self.comboScenario.clear()
        self.tableSummary.setRowCount(0)

    def refresh_ui(self):
        """Lists the scenarios with results"""
        super().refresh_ui()
        if self.project is None:
            return
        names = [n for n in uiu.sorted_names(self.project.scenarios) if self.project.summary_path(n).is_file()]
        current = self._parent.current_name if self._parent.current_name in names else self.name
        self.comboScenario.blockSignals(True)
        self.comboScenario.clear()
        self.comboScenario.addItems(names)
        self.comboScenario.setCurrentText(current if current in names else (names[0] if names else ''))
        self.comboScenario.blockSignals(False)
        for widget in (self.pushLoad, self.groupPlot):
            widget.setEnabled(bool(names))
        self._show_summary()
