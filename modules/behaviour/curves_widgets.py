# -*- coding: utf-8 -*-
"""
/***************************************************************************
 Q Dyna Flow
 Chart of the behaviour curves (Static behaviour and Dynamic behaviour tabs)
                              -------------------
    Project     :   QDynaFlow
    Version     :   0.1
    Date        :   2026-11-19
    Author      :   OpenDC
    Email       :   dmarin@open-dc.com
 ***************************************************************************/
"""
import numpy as np
import matplotlib
from matplotlib import colors as mpl_colors, rcParams, style as mpl_style
from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg
from matplotlib.figure import Figure
from qgis.PyQt.QtWidgets import QVBoxLayout, QWidget

from ...translation import tr
from ... import plugin_settings


class CurveChart(QWidget):
    """Chart of behaviour curves: the density (unit of the scenario type) on the X axis"""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.figure = Figure(figsize=(4, 2.6), tight_layout=True)
        self.canvas = FigureCanvasQTAgg(self.figure)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.addWidget(self.canvas)
        self.message('')

    @staticmethod
    def _style():
        return mpl_style.context('dark_background' if plugin_settings.is_dark() else 'default')

    def message(self, text):
        """Empty chart with a message"""
        self.figure.clear()
        with self._style():
            self.figure.set_facecolor(rcParams['figure.facecolor'])
            axes = self.figure.add_subplot(111)
            axes.set_axis_off()
            axes.text(0.5, 0.5, text, ha='center', va='center', transform=axes.transAxes, alpha=0.6, wrap=True)
        self.canvas.draw_idle()

    def plot_static(self, table, unit, names, ylabel=None):
        """
        One curve per section type
        :param table: DataFrame, density in rows, section types in columns (share of the free speed kept)
        :param unit: unit of the density
        :param names: {section type: label}
        :param ylabel: label of the Y axis
        """
        if table is None or table.empty:
            self.message(tr('No curve.'))
            return
        self.figure.clear()
        with self._style():
            self.figure.set_facecolor(rcParams['figure.facecolor'])
            axes = self.figure.add_subplot(111)
            for column in table.columns:
                axes.plot(table.index.to_numpy(float), table[column].to_numpy(float), linewidth=1.6,
                          label=names.get(column, str(column)))
            axes.set_xlabel(tr('Density ({unit})').format(unit=unit), fontsize='small')
            axes.set_ylabel(ylabel or tr('Share of the free speed'), fontsize='small')
            axes.set_ylim(0, 1.05)
            axes.grid(alpha=0.3)
            axes.tick_params(labelsize='small')
            axes.legend(fontsize='small', loc='upper right')
        self.canvas.draw_idle()

    def plot_dynamic(self, table, unit, title='', opposite=True):
        """
        One curve per share of opposite flow, from light (one direction only) to dark (as many people each way)
        :param table: DataFrame, density in rows, % of opposite flow in columns (factor on the speed and the flow)
        :param unit: unit of the density
        :param opposite: the columns are the % of opposite flow (else, cars: one curve, one column)
        """
        if table is None or table.empty:
            self.message(tr('No curve.'))
            return
        self.figure.clear()
        with self._style():
            self.figure.set_facecolor(rcParams['figure.facecolor'])
            axes = self.figure.add_subplot(111)
            if not opposite:
                axes.plot(table.index.to_numpy(float), table.iloc[:, 0].to_numpy(float), linewidth=1.8)
                axes.set_xlabel(tr('Density ({unit})').format(unit=unit), fontsize='small')
                axes.set_ylabel(tr('Factor on speed and flow'), fontsize='small')
                axes.set_ylim(0, 1.05)
                axes.grid(alpha=0.3)
                axes.tick_params(labelsize='small')
                if title:
                    axes.set_title(title, fontsize='small')
                self.canvas.draw_idle()
                return
            norm = mpl_colors.Normalize(vmin=0.0, vmax=max(float(table.columns.max()), 1.0))
            colormap = matplotlib.colormaps['viridis_r']
            for column in table.columns:
                axes.plot(table.index.to_numpy(float), table[column].to_numpy(float), linewidth=1.6,
                          color=colormap(norm(float(column))), label=f'{float(column):g} %')
            axes.set_xlabel(tr('Density ({unit})').format(unit=unit), fontsize='small')
            axes.set_ylabel(tr('Factor on speed and flow'), fontsize='small')
            axes.set_ylim(0, 1.05)
            axes.grid(alpha=0.3)
            axes.tick_params(labelsize='small')
            axes.legend(title=tr('Opposite flows'), fontsize='small', title_fontsize='small', loc='upper right')
            if title:
                axes.set_title(title, fontsize='small')
        self.canvas.draw_idle()
