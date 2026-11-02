# -*- coding: utf-8 -*-
"""
/***************************************************************************
 Q Dyna Flow
 Generic user interface functions (dialogs, tables, formatting)
                              -------------------
    Project     :   QDynaFlow
    Version     :   0.1
    Date        :   2026-09-30
    Author      :   OpenDC
    Email       :   dmarin@open-dc.com
 ***************************************************************************/
"""
import math

from qgis.PyQt.QtCore import Qt
from qgis.PyQt.QtGui import QColor
from qgis.PyQt.QtWidgets import QFileDialog, QInputDialog, QMessageBox, QTableWidgetItem

from . import plugin_settings
from . import zDeclarations as zd

HEADER_COLOR = QColor('#eeeeee')
HEADER_COLOR_DARK = QColor('#3a3c41')
# # Colours of the status messages, light and dark themes:
STATUS_COLORS = {'error': ('red', '#ff7b72'), 'ok': ('green', '#56d364'), 'warning': ('orange', '#e3b341')}


def format_number(value):
    """Compact text of a number ('' for None / NaN)."""
    if value is None or (isinstance(value, float) and math.isnan(value)):
        return ''
    if isinstance(value, float):
        return f'{value:g}' if abs(value) < 1e6 else f'{value:.0f}'
    return str(value)


def format_value(value):
    """Text of a cell value: lists of points as 'x y; x y'."""
    if isinstance(value, list):
        return '; '.join(' '.join(format_number(c) for c in point) for point in value)
    return str(value)


def parse_points(text):
    """'x y; x y' -> [(x, y), ...]"""
    return [tuple(float(c) for c in point.split()) for point in str(text).split(';') if point.strip()]


def format_time(seconds):
    seconds = int(round(seconds))
    return f'{seconds // 3600:02d}:{seconds // 60 % 60:02d}:{seconds % 60:02d}'


def header_color():
    return HEADER_COLOR_DARK if plugin_settings.is_dark() else HEADER_COLOR


def set_status(label, text, level=None):
    """Shows a status message in a label, coloured by level ('error', 'ok', 'warning'; None: default colour)"""
    label.setStyleSheet(f'color: {STATUS_COLORS[level][plugin_settings.is_dark()]}' if level else '')
    label.setText(text)


def read_only(item):
    item.setFlags(item.flags() & ~Qt.ItemIsEditable)
    return item


def fill_table(table, frame, index=False):
    """Shows a DataFrame in a read-only QTableWidget."""
    columns = ([frame.index.name or ''] if index else []) + [str(c) for c in frame.columns]
    table.clear()
    table.setRowCount(len(frame))
    table.setColumnCount(len(columns))
    table.setHorizontalHeaderLabels(columns)
    for i, (label, row) in enumerate(frame.iterrows()):
        values = ([label] if index else []) + list(row)
        for j, value in enumerate(values):
            table.setItem(i, j, read_only(QTableWidgetItem(format_value(value) if isinstance(value, (list, str))
                                                           else format_number(value))))
    table.resizeColumnsToContents()


# # Dialogs -----------------------------------------------------------------
def _last_dir():
    return plugin_settings.get('last_dir')


def _remember(path):
    if path:
        from pathlib import Path
        folder = Path(path) if Path(path).is_dir() else Path(path).parent
        plugin_settings.set('last_dir', str(folder))
    return path


def select_file(parent, caption, filters, save=False):
    dialog = QFileDialog.getSaveFileName if save else QFileDialog.getOpenFileName
    return _remember(dialog(parent, caption, _last_dir(), filters)[0])


def select_folder(parent, caption):
    return _remember(QFileDialog.getExistingDirectory(parent, caption, _last_dir()))


def ask_text(parent, title, label, text=''):
    value, ok = QInputDialog.getText(parent, title, label, text=text)
    return value.strip() if ok and value.strip() else None


def ask_yes_no(parent, message):
    return QMessageBox.question(parent, zd.app_name, message) == QMessageBox.Yes


def show_message(parent, message, error=False):
    (QMessageBox.critical if error else QMessageBox.information)(parent, zd.app_name, message)
