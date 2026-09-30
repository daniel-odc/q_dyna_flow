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
from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg
from matplotlib.figure import Figure
from qgis.core import QgsProject, QgsVectorLayer

from .engine import config as cfg
from .tab_00_base import TabBase
from . import qgis_layers as ql
from . import ui_utils as uiu
from . import zDeclarations as zd

# # Result layers: {name suffix: (GeoPackage layer, .qml style)} (cells and dynamic layers styled in code)
LAYERS = {'static assignment': (cfg.l_sections, zd.styles['static']),
          'static assignment per direction': (cfg.l_sections, zd.styles['static_per_direction']),
          cfg.l_cells: (cfg.l_cells, None), cfg.l_dynamic: (cfg.l_dynamic, None)}
SERIES = {cfg.f_pop: 'Population (ppl)', cfg.f_density: 'Density (ppl/m²)', cfg.f_queue: 'Queue (ppl)'}


class TabResults(TabBase):
    """
    Results tab
    :param parent: main UI logic (`UiLogic`)
    """
    UI_FILE = 'tab_08_results.ui'

    def __init__(self, parent=None):
        super().__init__(parent)

        # # UI widgets:
        for field, label in zd.cell_indicators.items():
            self.comboIndicator.addItem(label, field)
        for field, label in SERIES.items():
            self.comboSeries.addItem(label, field)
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

    def _layer(self, kind):
        """Result layer of the selected scenario loaded in QGIS (None if not loaded)"""
        layers = QgsProject.instance().mapLayersByName(f'{self.name} - {kind}')
        return layers[0] if layers else None

    def _show_summary(self):
        summary = self.project.summary(self.name) if self.name else None
        if summary is None:
            self.tableSummary.setRowCount(0)
            return
        rows = {label: uiu.format_time(summary[key]) if kind == 'time' else
                ('yes' if summary[key] else 'no') if kind == 'bool' else f'{summary[key]:,.0f}'
                for key, (label, kind) in zd.summary_labels.items() if key in summary}
        rows.update({f'People x time at level of service {label}': f'{summary[f"share_los_{label}"]:.1%}'
                     for label in cfg.LOS_LABELS if f'share_los_{label}' in summary})
        uiu.fill_table(self.tableSummary, pd.DataFrame({'Indicator': list(rows), 'Value': list(rows.values())}))

    def _load_layers(self):
        """Loads the static assignment layers and, after a dynamic assignment, the cells and dynamic layers"""
        path, settings = self.project.result_path(self.name), self.project.scenarios[self.name].settings
        for kind, (gpkg_layer, style) in LAYERS.items():
            ql.remove_layers(f'{self.name} - {kind}')
            layer = QgsVectorLayer(f'{path}|layername={gpkg_layer}', f'{self.name} - {kind}', 'ogr')
            if not layer.isValid():         # no cells / dynamic layer after a static assignment
                continue
            if style:
                layer.loadNamedStyle(style)
            QgsProject.instance().addMapLayer(layer)
            if kind == cfg.l_dynamic:
                ql.style_los(layer, cfg.f_density, settings.los_steps)
                duration = (self.project.summary(self.name) or {}).get('clearance_time') or settings.simulation_time
                ql.set_temporal(layer, self.iface.mapCanvas(), settings.time_step, duration + settings.time_step)
        self._style_cells()

    def _style_cells(self):
        layer, field = self._layer(cfg.l_cells), self.comboIndicator.currentData()
        if layer is None:
            return
        if field.startswith(cfg.f_density):
            ql.style_los(layer, field, self.project.scenarios[self.name].settings.los_steps)
        else:
            ql.style_graduated(layer, field)

    def _series(self, cells, variable):
        """DataFrame of a variable (index: time in s, columns: cells), in memory if run in this session"""
        dt = self.project.scenarios[self.name].settings.time_step
        results = self._parent.results.get(self.name)
        if results is not None and results.dynamic is not None:
            d = results.dynamic
            values = {cfg.f_pop: d.population.sum(axis=2), cfg.f_density: d.density, cfg.f_queue: d.queue}[variable]
            return pd.DataFrame(values[:, cells], index=np.arange(len(values)) * dt, columns=cells)
        frame = pyogrio.read_dataframe(self.project.result_path(self.name), layer=cfg.l_dynamic, read_geometry=False,
                                       columns=[cfg.f_cell, cfg.f_time, variable],
                                       where=f'{cfg.f_cell} IN ({", ".join(map(str, cells))})')
        frame[cfg.f_time] = (pd.to_datetime(frame[cfg.f_time], utc=True)
                             - pd.Timestamp(cfg.GPKG_START, tz='UTC')).dt.total_seconds()
        table = frame.pivot_table(index=cfg.f_time, columns=cfg.f_cell, values=variable)
        return table.reindex(index=np.arange(0, table.index.max() + dt, dt), columns=cells).fillna(0.0)

    def _plot(self):
        layer = self._layer(cfg.l_cells)
        cells = sorted(f[cfg.f_cell] for f in layer.selectedFeatures()) if layer is not None else []
        if not cells:
            uiu.show_message(self, 'Load the layers and select cells on the map.', error=True)
            return
        variable = self.comboSeries.currentData()
        try:
            series = self._series(cells, variable)
        except (pyogrio.errors.DataLayerError, ValueError) as error:
            uiu.show_message(self, f'No time series (dynamic layer not written?): {error}', error=True)
            return
        self.figure.clear()
        ax = self.figure.add_subplot()
        for cell in cells[:20]:
            ax.plot(series.index / 60, series[cell], label=f'cell {cell}')
        ax.set_xlabel('Time (min)')
        ax.set_ylabel(SERIES[variable])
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
        names = [n for n in self.project.scenarios if self.project.result_path(n).is_file()]
        current = self._parent.current_name if self._parent.current_name in names else self.name
        self.comboScenario.blockSignals(True)
        self.comboScenario.clear()
        self.comboScenario.addItems(names)
        self.comboScenario.setCurrentText(current if current in names else (names[0] if names else ''))
        self.comboScenario.blockSignals(False)
        for widget in (self.pushLoad, self.groupPlot):
            widget.setEnabled(bool(names))
        self._show_summary()
