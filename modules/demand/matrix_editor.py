# -*- coding: utf-8 -*-
"""
/***************************************************************************
 QDynaFlow
 OD matrix editor (Demand tab): cells, editable totals, header menus, import, subset of large matrices
                              -------------------
    Project     :   QDynaFlow
    Version     :   0.1
    Date        :   2026-11-12
    Author      :   OpenDC
    Email       :   dmarin@open-dc.com
 ***************************************************************************/
"""
import math
import re
from os.path import dirname, join

import numpy as np

from qgis.PyQt import uic, QtWidgets
from qgis.PyQt.QtCore import Qt, pyqtSignal
from qgis.PyQt.QtGui import QFont, QIcon, QKeySequence

from ...engine import config as cfg, matrix_files_import as mfi, units, InputDataError
from ...help_dialog import HelpDialog
from .matrix_import_dialog import MatrixImportDialog
from ...translation import tr
from ... import ui_utils as uiu
from ... import ui_config as uicfg

UI_PATH = join(dirname(__file__), 'matrix_editor.ui')
ORIGIN, DESTINATION = 'origin', 'destination'
DECIMALS = 2                # of the demand values shown (the matrix keeps its values)


def matrix_filters():
    """File dialog filters of the matrix files (cfg.MATRIX_IMPORT_FORMATS)"""
    patterns = ' '.join(f'*.{extension}' for extension in cfg.MATRIX_IMPORT_FORMATS)
    every = tr('Matrix files')
    return ';;'.join([f'{every} ({patterns})'] +
                     [f'{tr(name)} (*.{extension})' for extension, name in cfg.MATRIX_IMPORT_FORMATS.items()])


def value_text(value):
    """Text of a demand value: at most DECIMALS decimals, no trailing zeros ('12', '3.92'); nothing for a pair
    without record (NaN)"""
    if math.isnan(value):
        return ''
    text = f'{float(value):.{DECIMALS}f}'.rstrip('0').rstrip('.')
    return text if text not in ('-0', '') else '0'


def is_large(matrix):
    """Matrix shown as a subset (cfg.MATRIX_MAX_ROWS, cfg.MATRIX_MAX_CELLS)"""
    return len(matrix.index) > cfg.MATRIX_MAX_ROWS or matrix.size > cfg.MATRIX_MAX_CELLS


def default_window(ids, size):
    """The first `size` OD ids, in ascending order (the subset shown by default of a large matrix)"""
    return sorted(ids)[:size]


def choose_ids(ids, text, size):
    """
    OD ids shown among `ids` (in ascending order): '' -> the first `size`; 'id' -> `size` ids from this one;
    'ids and ranges' ('12, 20-35') -> those ids (`size` at most)
    :raise ValueError: text not understood, or no id found (message)
    """
    ids, text = sorted(ids), text.strip()          # ascending OD ids, whatever the order of the nodes
    if not text:
        return ids[:size]
    if text.lstrip('-').isdigit():
        if int(text) not in ids:
            raise ValueError(tr('OD id {id} not found.').format(id=text))
        start = ids.index(int(text))
        return ids[start:start + size]
    ranges = []
    for part in filter(None, (p.strip() for p in text.replace(';', ',').split(','))):
        match = re.fullmatch(r'(-?\d+)\s*(?:-\s*(-?\d+))?', part)
        if match is None:
            raise ValueError(tr('"{text}" is not an OD id or a range of OD ids (e.g. 12, 20-35).').format(text=part))
        low = int(match.group(1))
        ranges.append((low, int(match.group(2)) if match.group(2) else low))
    chosen = [i for i in ids if any(low <= i <= high for low, high in ranges)]
    if not chosen:
        raise ValueError(tr('No OD id found in {text}.').format(text=text))
    return chosen[:size]


class MatrixEditor(QtWidgets.QWidget):
    """
    Editor of the OD matrix of a Demand (changed in place): one row per origin, one column per destination, a
    first row and column of totals (blue; editable: the row or column is scaled, the total turns green if it was
    decreased, red if increased). Right click on an OD id: zoom to its node, add or delete a row or column.
    A large matrix (`is_large`) is shown as a subset chosen with the search boxes.
    Emits `changed` after each change of the values, `shape_changed` after a change of its origins or destinations,
    `shown_changed` after another subset was chosen.
    :param zoom_to: function(od_id) zooming the map to the OD node (returns an error message or None)
    """
    changed = pyqtSignal()
    shape_changed = pyqtSignal()
    shown_changed = pyqtSignal()           # other origins or destinations shown (subset)

    def __init__(self, parent=None, zoom_to=None):
        super().__init__(parent)
        uic.loadUi(UI_PATH, self)
        uiu.shrink_buttons(self)

        # # Attributes:
        self.demand, self.scenario_type = None, cfg.k_ped
        self.zoom_to = zoom_to
        self.rows, self.columns = [], []        # OD ids shown
        self.marks = {}                         # {(ORIGIN or DESTINATION, od id): 'ok' (decreased), 'error'}
        self.history = []                       # previous versions: [(matrix, profile_ids)], last one last
        self._filling = False

        # # UI widgets:
        self.table = self.tableMatrix
        self.pushImport.setIcon(QIcon(uicfg.icons['import']))
        self.toolHelp.setIcon(QIcon(uicfg.icons['help']))
        self.pushRestore.setIcon(QIcon(uicfg.icons['refresh']))
        self._update_restore()
        for keys, function in ((QKeySequence.Copy, self.copy), (QKeySequence.Paste, self.paste),
                               (QKeySequence.Delete, self.clear_cells)):
            QtWidgets.QShortcut(keys, self.table, function, context=Qt.WidgetShortcut)
        self.frameWarnings.hide()
        self.labelWarnings.hide()
        self.labelWarnings.setSizePolicy(QtWidgets.QSizePolicy.Preferred, QtWidgets.QSizePolicy.Minimum)  # all lines
        self.table.setMinimumHeight(120)
        self.frameSubset.hide()
        for header in (self.table.verticalHeader(), self.table.horizontalHeader()):
            header.setContextMenuPolicy(Qt.CustomContextMenu)
        self.table.setContextMenuPolicy(Qt.CustomContextMenu)

        # # Connect to actions:
        self.pushImport.clicked.connect(self._import)
        self.pushRestore.clicked.connect(self.restore)
        self.toolHelp.clicked.connect(lambda: HelpDialog.show_topic(self, 'od_matrix', tr('OD matrix')))
        self.toolWarnings.toggled.connect(self._fold_warnings)
        self.pushShow.clicked.connect(self._show_subset)
        for line in (self.lineOrigins, self.lineDestinations):
            line.returnPressed.connect(self._show_subset)
        self.table.itemChanged.connect(self._item_changed)
        self.table.verticalHeader().customContextMenuRequested.connect(
            lambda position: self._header_menu(ORIGIN, self.table.verticalHeader().logicalIndexAt(position),
                                               self.table.verticalHeader().mapToGlobal(position)))
        self.table.horizontalHeader().customContextMenuRequested.connect(
            lambda position: self._header_menu(DESTINATION, self.table.horizontalHeader().logicalIndexAt(position),
                                               self.table.horizontalHeader().mapToGlobal(position)))
        self.table.customContextMenuRequested.connect(
            lambda position: self._header_menu(None, -1, self.table.viewport().mapToGlobal(position)))

    # # Demand -> table -----------------------------------------------------------------
    def set_demand(self, demand, scenario_type, reset=False):
        """
        Shows the matrix of a Demand (None: empty)
        :param reset: another matrix (scenario, import): total colours and subset chosen again
        """
        self.demand, self.scenario_type = demand, scenario_type
        if reset:
            self.marks = {}
            self.lineOrigins.clear()
            self.lineDestinations.clear()
        if demand is not None and not demand.matrix.empty and \
                any(dtype.kind != 'f' for dtype in demand.matrix.dtypes):
            demand.matrix = demand.matrix.astype(float)
        self._choose_shown(reset)
        self._fill()

    def set_warnings(self, messages):
        """Warnings shown in the foldable orange box (none: box hidden)"""
        self.frameWarnings.setVisible(bool(messages))
        color = uiu.status_color('warning').name()
        self.toolWarnings.setText(tr('Warnings on the OD nodes ({count})').format(count=len(messages)))
        self.frameWarnings.setStyleSheet(f'QFrame#frameWarnings {{border: 1px solid {color}; border-radius: 3px}}')
        self.toolWarnings.setStyleSheet(f'QToolButton {{color: {color}; font-weight: bold; border: none; '
                                        f'background: transparent}}')
        self.labelWarnings.setStyleSheet(f'color: {color}')
        self.labelWarnings.setText('\n'.join(f'- {message}' for message in messages))

    def _fold_warnings(self, unfolded):
        self.toolWarnings.setArrowType(Qt.DownArrow if unfolded else Qt.RightArrow)
        self.labelWarnings.setVisible(unfolded)

    @property
    def _matrix(self):
        return self.demand.matrix if self.demand is not None else None

    def _choose_shown(self, reset=False):
        """OD ids shown: all, or a subset of a large matrix (the current one kept if still valid)"""
        matrix = self._matrix
        if matrix is None or matrix.empty:
            self.rows, self.columns = [], []
            self.frameSubset.hide()
            return
        large = is_large(matrix)
        self.frameSubset.setVisible(large)
        if not large:
            self.rows, self.columns = list(matrix.index), list(matrix.columns)
            return
        rows, columns = cfg.MATRIX_SUBSET
        kept_rows = [i for i in self.rows if i in matrix.index] if not reset else []
        kept_columns = [i for i in self.columns if i in matrix.columns] if not reset else []
        self.rows = kept_rows or default_window(matrix.index, rows)
        self.columns = kept_columns or default_window(matrix.columns, columns)
        for line, ids in ((self.lineOrigins, matrix.index), (self.lineDestinations, matrix.columns)):
            completer = QtWidgets.QCompleter([str(i) for i in ids], line)
            completer.setFilterMode(Qt.MatchStartsWith)
            line.setCompleter(completer)

    def _show_subset(self):
        """Origins and destinations searched shown"""
        matrix = self._matrix
        if matrix is None or matrix.empty:
            return
        rows, columns = cfg.MATRIX_SUBSET
        try:
            self.rows = choose_ids(matrix.index, self.lineOrigins.text(), rows)
            self.columns = choose_ids(matrix.columns, self.lineDestinations.text(), columns)
        except ValueError as error:
            uiu.report(str(error), 'error')
            return
        self._fill()
        self.shown_changed.emit()

    @property
    def subset(self):
        """(origins, destinations) shown if the matrix is shown as a subset, else None"""
        matrix = self._matrix
        return (self.rows, self.columns) if matrix is not None and not matrix.empty and is_large(matrix) else None

    def _fill(self):
        """Table of the OD ids shown: totals first (row 0, column 0), then the cells"""
        self._filling = True
        matrix = self._matrix
        rows, columns = self.rows, self.columns
        self.table.clear()
        self.table.setRowCount(len(rows) + 1)
        self.table.setColumnCount(len(columns) + 1)
        self.table.setVerticalHeaderLabels([tr('Total')] + [str(i) for i in rows])
        self.table.setHorizontalHeaderLabels([tr('Total')] + [str(i) for i in columns])
        self.table.verticalHeaderItem(0).setToolTip(tr('Total attracted by each destination'))
        self.table.horizontalHeaderItem(0).setToolTip(tr('Total emitted by each origin'))
        if matrix is not None and not matrix.empty:
            values = matrix.loc[rows, columns].to_numpy()
            for i in range(len(rows)):
                for j in range(len(columns)):
                    self.table.setItem(i + 1, j + 1, QtWidgets.QTableWidgetItem(value_text(values[i, j])))
        self._fill_totals()
        self.table.resizeColumnsToContents()
        self._filling = False
        self._show_total()

    def _fill_totals(self):
        """Totals of the rows and columns shown (of the whole matrix) and grand total in the corner"""
        filling, self._filling = self._filling, True
        matrix = self._matrix
        empty = matrix is None or matrix.empty
        emitted = self.demand.emitted if not empty else None
        attracted = self.demand.attracted if not empty else None
        corner = uiu.read_only(QtWidgets.QTableWidgetItem(value_text(self.demand.total) if not empty else ''))
        corner.setBackground(uiu.header_color())
        corner.setToolTip(tr('Total of the matrix'))
        self.table.setItem(0, 0, corner)
        for i, od_id in enumerate(self.rows):
            self.table.setItem(i + 1, 0, self._total_item(emitted[od_id], (ORIGIN, od_id)))
        for j, od_id in enumerate(self.columns):
            self.table.setItem(0, j + 1, self._total_item(attracted[od_id], (DESTINATION, od_id)))
        self._filling = filling

    def _total_item(self, value, key):
        item = QtWidgets.QTableWidgetItem(value_text(value))
        item.setForeground(uiu.status_color(self.marks.get(key, 'total')))
        font = QFont(item.font())
        font.setBold(True)
        item.setFont(font)
        level = self.marks.get(key)
        item.setToolTip({'ok': tr('Total decreased'), 'error': tr('Total increased')}.get(
            level, tr('Edit the total to scale the cells of the row or column')))
        return item

    def _show_total(self):
        """Total emitted, in the unit of the scenario type"""
        total = self.demand.total if self.demand is not None else 0.0
        self.pushFromOdNodes.setVisible(self.demand is not None and total <= 0)      # empty or no volume
        unit = tr(cfg.DEMAND_UNITS[units.base_type(self.scenario_type)])
        whole, _, decimals = value_text(total).partition('.')
        text = f'{int(whole):,}'.replace(',', ' ') + (f'.{decimals}' if decimals else '')       # 1 200 026.5
        self.labelTotal.setText(tr('Total emitted: {total} {unit}').format(total=text, unit=unit))
        matrix = self._matrix
        if matrix is not None and not matrix.empty and is_large(matrix):
            self.labelSubset.setText(tr('Large matrix ({origins} origins x {destinations} destinations): '
                                        '{rows} origins and {columns} destinations shown.').format(
                origins=len(matrix.index), destinations=len(matrix.columns), rows=len(self.rows),
                columns=len(self.columns)))

    # # Edition -------------------------------------------------------------------------------
    def _item_changed(self, item):
        if self._filling or self.demand is None:
            return
        row, column = item.row(), item.column()
        if row == 0 and column == 0:
            return
        text = item.text().strip().replace(',', '.')
        total = row == 0 or column == 0
        try:
            value = float(text) if text else (0.0 if total else np.nan)      # blank cell: no record
            if value < 0 or math.isinf(value):
                raise ValueError
        except ValueError:
            uiu.report(tr('"{text}" is not a positive number.').format(text=item.text()),
                           'error')
            self._fill()
            return
        if row == 0 or column == 0:                      # a total: its row or column scaled
            origin = self.rows[row - 1] if column == 0 else None
            destination = self.columns[column - 1] if row == 0 else None
            key = (ORIGIN, origin) if origin is not None else (DESTINATION, destination)
            old = (self.demand.emitted[origin] if origin is not None else self.demand.attracted[destination])
            self.remember()
            self.demand.set_total(value, origin=origin, destination=destination)
            if value != old:
                self.marks[key] = 'ok' if value < old else 'error'
            self._fill()
        else:
            self.remember()
            self.demand.matrix.loc[self.rows[row - 1], self.columns[column - 1]] = value
            self._filling = True
            item.setText(value_text(value))
            self._filling = False
            self._fill_totals()
            self._show_total()
        self.changed.emit()

    def _header_menu(self, axis, index, position):
        """Menu of an OD id header (axis ORIGIN or DESTINATION; index 0: totals; None: empty table area)"""
        if self.demand is None:
            return
        menu = QtWidgets.QMenu(self)
        ids = self.rows if axis == ORIGIN else self.columns
        od_id = ids[index - 1] if axis is not None and index >= 1 else None
        if od_id is not None:
            menu.addAction(QIcon(uicfg.icons['zoom_in']), tr('Zoom to centroid'), lambda: self._zoom(od_id))
            menu.addSeparator()
        if axis in (ORIGIN, None):
            menu.addAction(QIcon(uicfg.icons['add']), tr('Add row'), lambda: self._add(ORIGIN))
        if axis in (DESTINATION, None):
            menu.addAction(QIcon(uicfg.icons['add']), tr('Add column'), lambda: self._add(DESTINATION))
        if od_id is not None:
            menu.addAction(QIcon(uicfg.icons['remove']),
                           tr('Delete row {id}').format(id=od_id) if axis == ORIGIN else
                           tr('Delete column {id}').format(id=od_id), lambda: self._delete(axis, od_id))
        menu.exec_(position)

    def _zoom(self, od_id):
        message = self.zoom_to(od_id) if self.zoom_to is not None else None
        uiu.report(message, 'warning')

    def _add(self, axis):
        """Row (origin) or column (destination) of a new OD id, blank"""
        matrix = self._matrix
        existing = list(matrix.index if axis == ORIGIN else matrix.columns) if not matrix.empty else []
        others = list(matrix.columns if axis == ORIGIN else matrix.index) if not matrix.empty else []
        proposed = next((i for i in others if i not in existing), max(existing + others + [0]) + 1)
        od_id, ok = QtWidgets.QInputDialog.getInt(
            self, uicfg.app_name, tr('OD id of the new origin (row):') if axis == ORIGIN else
            tr('OD id of the new destination (column):'), proposed, 0, 2 ** 31 - 1)
        if not ok:
            return
        if od_id in existing:
            uiu.report(tr('OD id {id} is already in the matrix.').format(id=od_id), 'error')
            return
        self.remember()
        self.demand.add_od(od_id, origin=axis == ORIGIN)
        if is_large(self._matrix):
            (self.rows if axis == ORIGIN else self.columns).append(od_id)
        self._shape_changed()
        uiu.report(tr('Row {id} added.').format(id=od_id) if axis == ORIGIN else
                       tr('Column {id} added.').format(id=od_id), 'ok')

    def _delete(self, axis, od_id):
        total = self.demand.emitted[od_id] if axis == ORIGIN else self.demand.attracted[od_id]
        question = (tr('Delete the row of origin {id} (total {total})?') if axis == ORIGIN else
                    tr('Delete the column of destination {id} (total {total})?')).format(
            id=od_id, total=value_text(total))
        if not uiu.ask_yes_no(self, question):
            return
        self.remember()
        self.demand.remove_od(od_id, origin=axis == ORIGIN)
        self.marks.pop((axis, od_id), None)
        shown = self.rows if axis == ORIGIN else self.columns
        if od_id in shown:
            shown.remove(od_id)
        self._shape_changed()
        uiu.report(tr('Row {id} deleted.').format(id=od_id) if axis == ORIGIN else
                       tr('Column {id} deleted.').format(id=od_id), 'ok')

    # # History (Restore previous matrix) ----------------------------------------------------------
    def _version(self):
        """Copy of the matrix and of the OD profiles"""
        ids = self.demand.profile_ids
        return self._matrix.copy(), ids.copy() if ids is not None else None

    def remember(self, version=None):
        """Keeps the current version (or `version`) before a change: restored by `restore`
        (cfg.MATRIX_HISTORY versions at most)"""
        if self.demand is None:
            return
        self.history.append(version if version is not None else self._version())
        del self.history[:-cfg.MATRIX_HISTORY]
        self._update_restore()

    def clear_history(self):
        """Another scenario: no previous version"""
        self.history = []
        self._update_restore()

    def _update_restore(self):
        self.pushRestore.setEnabled(bool(self.history))
        self.pushRestore.setToolTip(tr('Restore the matrix saved before the last change ({count} previous versions '
                                       'kept, {most} at most, during the session)').format(
            count=len(self.history), most=cfg.MATRIX_HISTORY))

    def restore(self):
        """Matrix (and OD profiles) as saved before the last change"""
        if not self.history or self.demand is None:
            return
        matrix, profile_ids = self.history.pop()
        self.demand.matrix = matrix
        self.demand.profile_ids = profile_ids
        self.marks = {}
        self._update_restore()
        self._choose_shown()
        self._fill()
        self.changed.emit()
        self.shape_changed.emit()
        uiu.report(tr('Previous matrix restored ({origins} origins x {destinations} '
                                          'destinations).').format(origins=len(matrix.index),
                                                                    destinations=len(matrix.columns)), 'ok')

    def _shape_changed(self):
        self._choose_shown()
        self._fill()
        self.changed.emit()
        self.shape_changed.emit()

    def _import(self):
        """Matrix of a file (replaces the current one, once confirmed)"""
        if self.demand is None:
            return
        path = uiu.select_file(self, tr('Import matrix file'), matrix_filters())
        if not path:
            return
        try:
            with uiu.busy(self, tr('Reading the file...')):
                grid = mfi.read_grid(path)
        except (InputDataError, OSError, ValueError) as error:
            uiu.show_message(self, tr('Matrix not imported: {error}').format(error=error), error=True)
            return
        dialog = MatrixImportDialog(self, grid, path)
        if not dialog.exec_():
            return
        if not self._matrix.empty and not uiu.ask_yes_no(self, tr('Replace the current matrix ({origins} origins x '
                                                                   '{destinations} destinations)?').format(
                origins=len(self._matrix.index), destinations=len(self._matrix.columns))):
            return
        try:
            with uiu.busy(self, tr('Importing the matrix...')):
                previous = self._version()
                matrix = self.demand.load_from_grid(grid, dialog.layout_, dialog.columns)
        except (InputDataError, OSError, ValueError) as error:
            uiu.show_message(self, tr('Matrix not imported: {error}').format(error=error), error=True)
            return
        self.remember(previous)
        self.set_demand(self.demand, self.scenario_type, reset=True)
        self.changed.emit()
        self.shape_changed.emit()
        uiu.report(tr('{origins} origins x {destinations} destinations imported.').format(
            origins=len(matrix.index), destinations=len(matrix.columns)), 'ok')

    # # Clipboard ------------------------------------------------------------------------------
    def _selection(self):
        """(first row, first column, last row, last column) of the selected block, None if no selection"""
        ranges = self.table.selectedRanges()
        if not ranges:
            return None
        return (min(r.topRow() for r in ranges), min(r.leftColumn() for r in ranges),
                max(r.bottomRow() for r in ranges), max(r.rightColumn() for r in ranges))

    def _value(self, row, column):
        """Value of a table cell (totals included), full precision"""
        if row == 0 and column == 0:
            return self.demand.total
        if column == 0:
            return self.demand.emitted[self.rows[row - 1]]
        if row == 0:
            return self.demand.attracted[self.columns[column - 1]]
        return self._matrix.at[self.rows[row - 1], self.columns[column - 1]]

    def copy(self):
        """Selected cells to the clipboard, tab-separated (pasted as cells in a spreadsheet)"""
        block = self._selection()
        if block is None or self.demand is None or self._matrix.empty:
            return
        top, left, bottom, right = block
        text = '\n'.join('\t'.join('' if math.isnan(float(self._value(i, j))) else f'{float(self._value(i, j)):.10g}'
                                   for j in range(left, right + 1))
                         for i in range(top, bottom + 1))
        QtWidgets.QApplication.clipboard().setText(text + '\n')
        uiu.report(tr('{count} cells copied.').format(
            count=(bottom - top + 1) * (right - left + 1)), 'ok')

    def paste(self):
        """Block of the clipboard (tab-separated, e.g. copied from a spreadsheet) pasted from the current cell
        (cells of the totals and beyond the table left out)"""
        if self.demand is None or self._matrix.empty:
            return
        text = QtWidgets.QApplication.clipboard().text().rstrip('\r\n')
        if not text:
            return
        top, left = max(self.table.currentRow(), 0), max(self.table.currentColumn(), 0)
        values = {}
        for i, line in enumerate(text.replace('\r\n', '\n').split('\n')):
            for j, cell in enumerate(line.split('\t')):
                row, column = top + i, left + j
                if row < 1 or column < 1 or row >= self.table.rowCount() or column >= self.table.columnCount():
                    continue
                cell = cell.strip().replace('\xa0', '').replace(' ', '').replace(',', '.')
                try:
                    value = float(cell) if cell else np.nan             # blank: no record
                    if value < 0 or math.isinf(value):
                        raise ValueError
                except ValueError:
                    uiu.report(tr('Not pasted: "{text}" is not a positive number.').format(
                        text=cell), 'error')
                    return
                values[(self.rows[row - 1], self.columns[column - 1])] = value
        if not values:
            return
        self.remember()
        for (origin, destination), value in values.items():
            self._matrix.at[origin, destination] = value
        self._fill()
        self.changed.emit()
        uiu.report(tr('{count} cells pasted.').format(count=len(values)), 'ok')

    def clear_cells(self):
        """Records of the selected cells deleted: blank cells (totals left out)"""
        block = self._selection()
        if block is None or self.demand is None or self._matrix.empty:
            return
        top, left, bottom, right = block
        self.remember()
        for i in range(max(top, 1), bottom + 1):
            for j in range(max(left, 1), right + 1):
                self._matrix.at[self.rows[i - 1], self.columns[j - 1]] = np.nan
        self._fill()
        self.changed.emit()
