# -*- coding: utf-8 -*-
"""
/***************************************************************************
 Q Dyna Flow
 Results tab, animated outputs: the dynamic table of a scenario, the time label shown on the map, the time series chart
                              -------------------
    Project     :   QDynaFlow
    Version     :   0.1
    Date        :   2026-11-16
    Author      :   OpenDC
    Email       :   dmarin@open-dc.com
 ***************************************************************************/
"""
import numpy as np
import pyogrio
from matplotlib import rcParams, style as mpl_style
from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg
from matplotlib.figure import Figure
from matplotlib.ticker import FuncFormatter
from qgis.core import qgsfunction
from qgis.PyQt.QtCore import QEvent
from qgis.PyQt.QtWidgets import QLabel, QVBoxLayout, QWidget

from ...engine import config as cfg
from ...translation import tr
from ... import plugin_settings
from ... import ui_utils as uiu

LINE_STYLES = ('-', '--', ':', '-.')
LABEL_POSITIONS = (('top-right', 'Top-right'), ('right', 'Right'), ('bottom-right', 'Bottom-right'),
                   ('bottom', 'Bottom'), ('bottom-left', 'Bottom-left'), ('left', 'Left'), ('top-left', 'Top-left'),
                   ('top', 'Top'))                      # (key of the setting, text); texts are translated when shown
MAX_CELLS = 12                  # cells plotted at most


VIDEO_FRAME = {'values': np.zeros(0),          # level of service (0 = A...) of every cell at the time shown by the video, NaN: nobody
               'dots': False,                  # moving dots: the category of a cell is its level + 10 x its state of flows
               'state': np.zeros(0, dtype=int)}    # state of the flows of every cell: 1 direction 1, 2 direction 2, 3 both


@qgsfunction(args='auto', group='Q Dyna Flow')
def qdf_video_level(cell, feature, parent):
    """Level of service (0 = A...) of a cell (its id) at the time shown by the video of the Results tab (the style of
    the video layer); NULL if nobody is in the cell"""
    values = VIDEO_FRAME['values']
    if cell is None or not 0 <= cell < len(values) or np.isnan(values[cell]):
        return None
    if VIDEO_FRAME['dots']:
        state = VIDEO_FRAME['state']
        return int(values[cell]) + 10 * (int(state[cell]) if cell < len(state) else 1)
    return int(values[cell])


class DynamicTable:
    """
    Dynamic table of a scenario (cells at every time step, see `DynamicResult.to_table`) read once: values of a field
    at a time step (video) and series of a cell along the simulation (chart)
    :param path: parquet file of the table
    :param time_step: time step of the simulation (s)
    """

    BASE_FIELDS = (cfg.f_cell, cfg.f_time, cfg.f_density, cfg.f_pop)      # read at once: those of the video

    def __init__(self, path, time_step):
        # (the GDAL driver reads about 0.3 s per column of 450 000 rows: the other columns are read when asked)
        self.path = path
        self.fields = [field['name'] if isinstance(field, dict) else str(field)
                       for field in pyogrio.read_info(path)['fields']]
        frame = pyogrio.read_dataframe(path, read_geometry=False, columns=list(self.BASE_FIELDS))
        self.time_step = time_step
        steps = np.rint(frame[cfg.f_time].to_numpy() / time_step).astype(int)
        order = np.argsort(steps, kind='stable')
        self._order = order
        self.frame = frame.iloc[order].reset_index(drop=True)
        self.steps = steps[order]
        self.cells = self.frame[cfg.f_cell].to_numpy()
        self.n_steps = int(self.steps[-1]) + 1 if len(self.steps) else 1
        self._bounds = np.searchsorted(self.steps, np.arange(self.n_steps + 1))
        self.stamp = path.stat().st_mtime_ns
        self.connectors = np.zeros(0, dtype=int)         # cells of the connectors (not shown by the video)

    def column(self, field):
        """Values of a field of the table, read when first asked (in the order of the table)"""
        if field not in self.frame.columns:
            read = pyogrio.read_dataframe(self.path, read_geometry=False, columns=[field])[field]
            self.frame[field] = read.to_numpy()[self._order]
        return self.frame[field]

    def at_step(self, step, field):
        """Cells with a value at a time step and their values of `field` (the other cells: 0)"""
        low, high = self._bounds[step], self._bounds[step + 1]
        return self.cells[low:high], self.column(field).to_numpy()[low:high]

    def series(self, cell, field):
        """Values of `field` of a cell at every time step (0 where the table has no row: nobody, no flow)"""
        rows = np.flatnonzero(self.cells == cell)
        values = np.zeros(self.n_steps)
        values[self.steps[rows]] = self.column(field).to_numpy()[rows]
        return values

    def name_of(self, cell):
        """Name of the section of a cell if it has one, else the id of the cell"""
        if cfg.f_name in self.fields:
            rows = np.flatnonzero(self.cells == cell)
            if len(rows):
                name = self.column(cfg.f_name).iloc[rows[0]]
                if isinstance(name, str) and name.strip():
                    return name
        return str(cell)


class MapTimeLabel(QLabel):
    """Simulation time (HH:MM:SS) at the top right of the map canvas"""

    def __init__(self, canvas):
        super().__init__(canvas)
        self.canvas = canvas
        self.seconds = None                             # simulation time shown
        self.start, self.position = 0, 'top-right'      # settings of the video of the scenario
        self.setStyleSheet('background-color: rgba(0, 0, 0, 160); color: white; font-weight: bold; font-size: 16pt; '
                           'padding: 4px 10px; border-radius: 4px;')
        canvas.installEventFilter(self)
        self.hide()

    def configure(self, start, position):
        """Start time (s since 00:00:00) and position of the label (the video settings of the scenario)"""
        self.start, self.position = int(start), str(position)

    def show_time(self, seconds):
        """Simulation time `seconds` shown (from the start time of the video settings), at the position set"""
        self.seconds = seconds
        self.setText(uiu.format_time(seconds + self.start))
        self.adjustSize()
        self._place()
        self.show()
        self.raise_()

    def refresh(self):
        """Shown again with the current settings (if shown)"""
        if self.isVisible() and self.seconds is not None:
            self.show_time(self.seconds)

    def _place(self):
        position, margin = self.position, 10
        width, height = self.canvas.width(), self.canvas.height()
        x = margin if 'left' in position else width - self.width() - margin if 'right' in position \
            else (width - self.width()) // 2
        y = margin if 'top' in position else height - self.height() - margin if 'bottom' in position \
            else (height - self.height()) // 2
        self.move(max(x, 0), max(y, 0))

    def eventFilter(self, watched, event):
        if event.type() == QEvent.Resize and self.isVisible():
            self._place()
        return super().eventFilter(watched, event)


class SeriesChart(QWidget):
    """Chart of outputs along the simulation for some cells: the first unit on the left Y axis, the others on the right"""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.figure = Figure(figsize=(4, 3), tight_layout=True)
        self.canvas = FigureCanvasQTAgg(self.figure)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.addWidget(self.canvas)
        self.message(tr('Select cells on the map.'))

    def message(self, text):
        """Empty chart with a message"""
        self.figure.clear()
        with mpl_style.context('dark_background' if plugin_settings.is_dark() else 'default'):
            self.figure.set_facecolor(rcParams['figure.facecolor'])
            axes = self.figure.add_subplot(111)
            axes.set_axis_off()
            axes.text(0.5, 0.5, text, ha='center', va='center', transform=axes.transAxes, alpha=0.6, wrap=True)
        self.canvas.draw_idle()

    def plot(self, table, cells, outputs):
        """
        :param table: `DynamicTable`
        :param cells: ids of the cells plotted
        :param outputs: [(field, label, unit)] plotted
        """
        shown = cells[:MAX_CELLS]
        times = np.arange(table.n_steps) * table.time_step
        units = list(dict.fromkeys(unit for _, _, unit in outputs))
        self.figure.clear()
        with mpl_style.context('dark_background' if plugin_settings.is_dark() else 'default'):
            self.figure.set_facecolor(rcParams['figure.facecolor'])
            left = self.figure.add_subplot(111)
            right = left.twinx() if len(units) > 1 else None
            colors = rcParams['axes.prop_cycle'].by_key()['color']
            for i, cell in enumerate(shown):
                for j, (field, label, unit) in enumerate(outputs):
                    axes = left if unit == units[0] else right
                    name = table.name_of(cell)
                    text = name if len(outputs) == 1 else label if len(shown) == 1 else f'{name} - {label}'
                    axes.plot(times, table.series(cell, field), color=colors[i % len(colors)],
                              linestyle=LINE_STYLES[j % len(LINE_STYLES)], linewidth=1.4, label=text)
            left.set_xlabel(tr('Time'))
            if times[-1] > 3600:                        # over one hour: HH:MM:SS, else MM:SS
                left.xaxis.set_major_formatter(FuncFormatter(lambda value, _: uiu.format_time(value)))
            else:
                left.xaxis.set_major_formatter(FuncFormatter(
                    lambda value, _: f'{int(round(value)) // 60:02d}:{int(round(value)) % 60:02d}'))
            left.set_ylabel(units[0] if len(units) <= 2 else units[0])
            if right is not None:
                right.set_ylabel(' / '.join(units[1:]))
            left.grid(alpha=0.3)
            handles = left.get_lines() + (right.get_lines() if right is not None else [])
            left.legend(handles, [line.get_label() for line in handles], fontsize='small', loc='upper right')
            if len(cells) > MAX_CELLS:
                left.set_title(tr('{count} cells selected: the first {shown} plotted').format(
                    count=len(cells), shown=MAX_CELLS), fontsize='small')
        self.canvas.draw_idle()
