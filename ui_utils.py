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
import functools
import inspect
import logging
import math
import re
from contextlib import contextmanager

from qgis.PyQt import QtWidgets
from qgis.PyQt.QtCore import Qt
from qgis.PyQt.QtGui import QColor, QValidator
from qgis.PyQt.QtWidgets import QApplication, QFileDialog, QInputDialog, QMessageBox, QProgressDialog, \
    QTableWidgetItem

from . import plugin_settings
from .translation import tr
from . import ui_config as uicfg

HEADER_COLOR = QColor('#eeeeee')
HEADER_COLOR_DARK = QColor('#3a3c41')
# # Colours of the status messages, light and dark themes (total: editable totals of the OD matrix; label: texts
# #     not editable next to editable ones):
STATUS_COLORS = {'error': ('red', '#ff7b72'), 'ok': ('green', '#56d364'), 'warning': ('orange', '#e3b341'),
                 'total': ('#1565c0', '#64b5f6'), 'label': ('#555555', '#a8a8a8')}


def status_color(level):
    """QColor of a status level (STATUS_COLORS) in the current theme"""
    return QColor(STATUS_COLORS[level][plugin_settings.is_dark()])


def natural_key(name):
    """Sort key of names: case ignored, numbers in order ('sc_2' before 'sc_10')"""
    return [int(part) if part.isdigit() else part for part in re.split(r'(\d+)', str(name).casefold())]


def sorted_names(names):
    return sorted(names, key=natural_key)


# # Editors of field values ------------------------------------------------------
NO_VALUE = -1               # minimum of the integer spin boxes: no value (empty cell)
MAX_VALUE = 1e9


class _EmptyMinimum:
    """Spin box whose minimum is no value: shown as an empty text, and an empty text gives it"""

    def textFromValue(self, value):
        return '' if value == self.minimum() else super().textFromValue(value)

    def valueFromText(self, text):
        return self.minimum() if not text.strip() else super().valueFromText(text)

    def validate(self, text, position):
        if not text.strip():
            return QValidator.Acceptable, text, position
        return super().validate(text, position)


class SpinBox(_EmptyMinimum, QtWidgets.QSpinBox):
    pass


class DoubleSpinBox(_EmptyMinimum, QtWidgets.QDoubleSpinBox):
    pass


def value_widget(field_type, value=None, decimals=3):
    """Editor of a field value, of its type (int, float or str); `value`: initial value (None: no value, empty cell);
    `decimals` of the float values"""
    if field_type is str:
        widget = QtWidgets.QLineEdit('' if value is None else str(value))
        widget.setFrame(False)                      # editors in table cells: the grid frames them
        return widget
    if field_type is int:
        widget = SpinBox()
        widget.setRange(NO_VALUE, int(MAX_VALUE))
    else:
        widget = DoubleSpinBox()
        widget.setDecimals(decimals)
        widget.setRange(-MAX_VALUE, MAX_VALUE)       # negative values allowed (altitudes): the minimum is no value
    widget.setButtonSymbols(QtWidgets.QAbstractSpinBox.NoButtons)     # no up/down arrows (the keyboard arrows work)
    widget.setFrame(False)
    widget.setValue(widget.minimum() if value is None else value)
    return widget


def set_widget_value(widget, value):
    """Shows `value` in an editor of value_widget() (None: no value)"""
    if isinstance(widget, QtWidgets.QLineEdit):
        widget.setText('' if value is None else str(value))
    else:
        widget.setValue(widget.minimum() if value is None else value)


def widget_value(widget):
    """Value of an editor of value_widget() (None: no value)"""
    if isinstance(widget, QtWidgets.QLineEdit):
        return widget.text().strip() or None
    return None if widget.value() == widget.minimum() else widget.value()


def cancel_icons(widget):
    """The Cancel and Ok buttons of a widget (dialog button boxes, buttons named ...Cancel) show the cancel and apply
    icons instead of the text (the tooltip says Cancel / OK)"""
    from qgis.PyQt.QtGui import QIcon
    buttons = [box.button(QtWidgets.QDialogButtonBox.Cancel) for box in widget.findChildren(QtWidgets.QDialogButtonBox)]
    buttons += [b for b in widget.findChildren(QtWidgets.QPushButton) if b.objectName().endswith('Cancel')]
    for button in buttons:
        if button is not None:
            button.setText('')
            button.setIcon(QIcon(uicfg.icons['cancel']))
            button.setToolTip(tr('Cancel'))
    for box in widget.findChildren(QtWidgets.QDialogButtonBox):
        button = box.button(QtWidgets.QDialogButtonBox.Ok)
        if button is not None:
            button.setText('')
            button.setIcon(QIcon(uicfg.icons['apply']))
            button.setToolTip(tr('OK'))


# # Wait box --------------------------------------------------------------------
_busy = []          # wait box open (nested calls keep it)


@contextmanager
def busy(parent, message):
    """
    Wait box (message, busy bar) and wait cursor while the block runs (closed even after an error).
    The interface does not redraw meanwhile: the bar does not move. Nested calls keep the first box.
    """
    if _busy:
        yield
        return
    box = QProgressDialog(message, None, 0, 0, parent)
    box.setWindowTitle(uicfg.app_name)
    box.setWindowModality(Qt.WindowModal)
    box.setCancelButton(None)
    box.setMinimumDuration(0)
    box.show()
    QApplication.processEvents()
    QApplication.setOverrideCursor(Qt.WaitCursor)
    _busy.append(box)
    try:
        yield
    finally:
        _busy.pop()
        QApplication.restoreOverrideCursor()
        box.close()
        box.deleteLater()


def waiting(message):
    """Decorator of the methods of a widget (or of UiLogic) running with a wait box (`message`); the extra
    arguments of the signals connected (e.g. `checked`) are not passed"""
    def decorate(method):
        parameters = list(inspect.signature(method).parameters.values())[1:]
        count = None if any(p.kind == p.VAR_POSITIONAL for p in parameters) else len(parameters)

        @functools.wraps(method)
        def wrapper(self, *args, **kwargs):
            with busy(getattr(self, 'dlg', self), message):
                return method(self, *args[:count], **kwargs)
        return wrapper
    return decorate


@contextmanager
def _normal_cursor():
    """Normal cursor in a message box opened during a wait box"""
    QApplication.setOverrideCursor(Qt.ArrowCursor)
    try:
        yield
    finally:
        QApplication.restoreOverrideCursor()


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


_LOG_LEVELS = {'error': logging.ERROR, 'warning': logging.WARNING}


def report(text, level=None):
    """Feedback of an action in the log console of the plugin (QGIS Log Messages, tab Q Dyna Flow) instead of in the
    active frame; `level`: 'error', 'warning' or 'ok' / None (information); empty text: nothing"""
    if text:
        logging.getLogger(__package__).log(_LOG_LEVELS.get(level, logging.INFO), text)


def set_status(label, text, level=None):
    """Shows a status message in a label, coloured by level ('error', 'ok', 'warning'; None: default colour)"""
    label.setStyleSheet(f'color: {STATUS_COLORS[level][plugin_settings.is_dark()]}' if level else '')
    label.setText(text)


def set_box_status(box, text, level=None):
    """Title of a group box (foldable or not) with a status message, coloured by level like `set_status`"""
    box.setTitle(text)
    color = STATUS_COLORS[level][plugin_settings.is_dark()] if level else None
    sheet = re.sub(r'/\*qdf-status\*/.*?/\*end\*/', '', box.styleSheet(), flags=re.S)      # (foldable boxes have a style of their own)
    box.setStyleSheet(sheet + (f'/*qdf-status*/QGroupBox::title {{ color: {color}; }}/*end*/' if color else ''))


def set_enabled(widgets, enabled, reason=''):
    """Widgets enabled or greyed; a greyed widget gets the reason in its tooltip, above the tooltip it has otherwise"""
    for widget in widgets:
        base = widget.property('base_tooltip')
        if base is None:
            base = widget.toolTip()
            widget.setProperty('base_tooltip', base)
        widget.setEnabled(enabled)
        widget.setToolTip(base if enabled or not reason else f'{reason}\n{base}' if base else reason)


def shrink_buttons(widget):
    """The push buttons of a widget as narrow as their text (and icon) needs, not stretched by their layout"""
    for button in widget.findChildren(QtWidgets.QPushButton):
        policy = button.sizePolicy()
        policy.setHorizontalPolicy(QtWidgets.QSizePolicy.Maximum)
        button.setSizePolicy(policy)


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


def select_files(parent, caption, filters):
    """Paths of the files chosen (several)"""
    paths = QFileDialog.getOpenFileNames(parent, caption, _last_dir(), filters)[0]
    _remember(paths[0] if paths else '')
    return paths


def select_folder(parent, caption):
    return _remember(QFileDialog.getExistingDirectory(parent, caption, _last_dir()))


def ask_text(parent, title, label, text=''):
    value, ok = QInputDialog.getText(parent, title, label, text=text)
    return value.strip() if ok and value.strip() else None


def ask_yes_no(parent, message):
    with _normal_cursor():
        return QMessageBox.question(parent, uicfg.app_name, message) == QMessageBox.Yes


def show_message(parent, message, error=False):
    with _normal_cursor():
        (QMessageBox.critical if error else QMessageBox.information)(parent, uicfg.app_name, message)


def show_warning(parent, message):
    with _normal_cursor():
        QMessageBox.warning(parent, uicfg.app_name, message)
