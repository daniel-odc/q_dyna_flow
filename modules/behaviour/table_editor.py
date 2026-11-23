# -*- coding: utf-8 -*-
"""
/***************************************************************************
 Q Dyna Flow
 Editable table bound to a pandas DataFrame (used by several tabs)
                              -------------------
    Project     :   QDynaFlow
    Version     :   0.1
    Date        :   2026-09-30
    Author      :   OpenDC
    Email       :   dmarin@open-dc.com
 ***************************************************************************/
"""
from os.path import dirname, join

import pandas as pd
from qgis.PyQt import uic, QtWidgets
from qgis.PyQt.QtCore import pyqtSignal, QEvent, Qt
from qgis.PyQt.QtGui import QIcon, QKeySequence

from ... import ui_config as uicfg
from ...translation import tr
from ... import ui_utils as uiu

UI_PATH = join(dirname(__file__), 'table_editor.ui')


class TableEditor(QtWidgets.QWidget):
    """
    Editable table of a DataFrame, in one of two modes:
        - grid: numeric table whose index and column labels are edited in the first column / row
          (OD matrix, profiles, curves);
        - records: one row per record, fixed columns (manual paths, stop and go).
    Emits `changed` after every edit.
    :param title: text shown above the table
    :param grid: grid mode (else records mode)
    :param converters: records mode: {column: function converting the cell text}
    :param resizable_columns: show the buttons adding / removing columns
    :param locked: grid mode: the values can be edited (and copied, pasted), not the labels nor the number of rows and
        columns (no button to add or remove them)
    """
    changed = pyqtSignal()

    def __init__(self, parent=None, title='', grid=True, converters=None, resizable_columns=True, locked=False):
        super().__init__(parent)
        uic.loadUi(UI_PATH, self)

        # # Attributes:
        self.grid = grid
        self.converters = converters or {}
        self.columns = []           # records mode: column names
        self.locked = locked and grid
        self._filling = False

        # # UI widgets:
        self.labelTitle.setText(title)
        self.labelTitle.setVisible(bool(title))
        self.table = self.tableData
        for button, icon in ((self.pushAddRow, 'add'), (self.pushRemoveRow, 'remove'), (self.pushImport, 'import'),
                             (self.pushExport, 'export')):
            button.setIcon(QIcon(uicfg.icons[icon]))
        self.pushAddColumn.setVisible(grid and resizable_columns and not self.locked)
        self.pushRemoveColumn.setVisible(grid and resizable_columns and not self.locked)
        for button in (self.pushAddRow, self.pushRemoveRow):
            button.setVisible(not self.locked)

        # # Connect to actions:
        self.pushAddRow.clicked.connect(self.add_row)
        self.pushRemoveRow.clicked.connect(self._remove_rows)
        self.pushAddColumn.clicked.connect(self._add_column)
        self.pushRemoveColumn.clicked.connect(self._remove_columns)
        self.pushImport.clicked.connect(self._import_csv)
        self.pushExport.clicked.connect(self._export_csv)
        self.table.itemChanged.connect(self._item_changed)
        self.table.installEventFilter(self)                     # Ctrl+C / Ctrl+V
        self.table.cellClicked.connect(self._cell_clicked)

    # # DataFrame <-> table -------------------------------------------------
    def set_frame(self, frame):
        """
        Shows the DataFrame (None or empty: empty table)
        :param frame: DataFrame
        """
        self._filling = True
        frame = frame if frame is not None else pd.DataFrame(columns=self.columns)
        self.table.clear()
        if self.grid:
            self.table.setRowCount(len(frame) + 1)
            self.table.setColumnCount(len(frame.columns) + 1)
            self.table.horizontalHeader().setVisible(False)
            self.table.verticalHeader().setVisible(False)
            self.set_cell(0, 0, frame.index.name or '', editable=False)
            for j, column in enumerate(frame.columns):
                self.set_cell(0, j + 1, column, header=True, editable=not self.locked)
            for i, (label, row) in enumerate(frame.iterrows()):
                self.set_cell(i + 1, 0, label, header=True, editable=not self.locked)
                for j, value in enumerate(row):
                    self.set_cell(i + 1, j + 1, value)
        else:
            self.columns = list(frame.columns) or self.columns
            self.table.setRowCount(len(frame))
            self.table.setColumnCount(len(self.columns))
            self.table.setHorizontalHeaderLabels(self.columns)
            for i, row in enumerate(frame[self.columns].itertuples(index=False)):
                for j, value in enumerate(row):
                    self.set_cell(i, j, value)
        self.table.resizeColumnsToContents()
        self._filling = False

    def frame(self, index_type=float, column_type=float):
        """
        DataFrame of the table
        :param index_type, column_type: grid mode: types of the labels
        :return: DataFrame
        """
        texts = [[self._text(i, j) for j in range(self.table.columnCount())] for i in range(self.table.rowCount())]
        if self.grid:
            if len(texts) < 2 or len(texts[0]) < 2:
                return pd.DataFrame()
            rows = [r for r in texts[1:] if r[0] != '']
            frame = pd.DataFrame([r[1:] for r in rows], index=[r[0] for r in rows], columns=texts[0][1:])
            frame = frame.loc[:, frame.columns != '']
            frame = frame.apply(pd.to_numeric, errors='coerce').fillna(0.0)
            frame.index = pd.to_numeric(frame.index).astype(index_type)
            frame.columns = pd.to_numeric(frame.columns).astype(column_type)
            return frame
        frame = pd.DataFrame(texts, columns=self.columns)
        for column, convert in self.converters.items():
            frame[column] = frame[column].map(convert)
        return frame

    def set_cell(self, i, j, value, editable=True, header=False):
        """Sets the value of a cell (grid mode: row / column 0 hold the labels)"""
        text = uiu.format_number(value) if not isinstance(value, (list, str)) else uiu.format_value(value)
        item = QtWidgets.QTableWidgetItem(text)
        if not editable:
            uiu.read_only(item)
        if header:
            item.setBackground(uiu.header_color())
        self.table.setItem(i, j, item)

    def _text(self, i, j):
        item = self.table.item(i, j)
        return item.text().strip() if item is not None else ''

    # # Actions ---------------------------------------------------------------
    def _cell_clicked(self, row, column):
        """A click on the first cell (the corner of the labels) selects the whole table"""
        if self.grid and row == 0 and column == 0:
            self.table.selectAll()

    # # Clipboard -----------------------------------------------------------------
    def eventFilter(self, source, event):
        """Ctrl+C: the selected cells to the clipboard; Ctrl+V: the clipboard pasted from the current cell"""
        if source is self.table and event.type() == QEvent.KeyPress:
            if event.matches(QKeySequence.Copy):
                self.copy()
                return True
            if event.matches(QKeySequence.Paste):
                self.paste()
                return True
        return super().eventFilter(source, event)

    def copy(self):
        """Selected cells to the clipboard, tab-separated (pasted as cells in a spreadsheet)"""
        cells = self.table.selectedIndexes()
        if not cells:
            return
        top, bottom = min(c.row() for c in cells), max(c.row() for c in cells)
        left, right = min(c.column() for c in cells), max(c.column() for c in cells)
        text = '\n'.join('\t'.join(self._text(i, j) for j in range(left, right + 1)) for i in range(top, bottom + 1))
        QtWidgets.QApplication.clipboard().setText(text + '\n')
        uiu.report(tr('{count} cells copied.').format(count=(bottom - top + 1) * (right - left + 1)), 'ok')

    def paste(self):
        """Block of the clipboard (tab-separated, e.g. copied from a spreadsheet) pasted from the current cell; the
        grid grows (rows, columns) to hold it, the first row and column holding the labels"""
        text = QtWidgets.QApplication.clipboard().text().rstrip('\r\n')
        if not text:
            return
        lines = [line.split('\t') for line in text.replace('\r\n', '\n').split('\n')]
        top, left = max(self.table.currentRow(), 0), max(self.table.currentColumn(), 0)
        if self.grid and self.locked:                           # the values only, inside the table
            top, left = max(top, 1), max(left, 1)
        elif self.grid:
            self.table.setRowCount(max(self.table.rowCount(), top + len(lines)))
            self.table.setColumnCount(max(self.table.columnCount(), left + max(len(line) for line in lines)))
        self._filling = True
        count = 0
        for i, line in enumerate(lines):
            for j, cell in enumerate(line):
                row, column = top + i, left + j
                if row >= self.table.rowCount() or column >= self.table.columnCount():
                    continue
                cell = cell.strip().replace('\xa0', '').replace(' ', '').replace(',', '.')
                item = self.table.item(row, column)
                if item is not None and not (item.flags() & Qt.ItemIsEditable):
                    continue
                self.set_cell(row, column, cell, header=self.grid and (row == 0 or column == 0))
                count += 1
        self._filling = False
        self.table.resizeColumnsToContents()
        self.changed.emit()
        uiu.report(tr('{count} cells pasted.').format(count=count), 'ok')

    def _item_changed(self, item):
        if not self._filling:
            self.changed.emit()

    def add_row(self):
        self.table.insertRow(self.table.rowCount())
        self.changed.emit()

    def _remove_rows(self):
        first = 1 if self.grid else 0
        for row in sorted({i.row() for i in self.table.selectedIndexes() if i.row() >= first}, reverse=True):
            self.table.removeRow(row)
        self.changed.emit()

    def _add_column(self):
        self.table.insertColumn(self.table.columnCount())
        self.changed.emit()

    def _remove_columns(self):
        for column in sorted({i.column() for i in self.table.selectedIndexes() if i.column() >= 1}, reverse=True):
            self.table.removeColumn(column)
        self.changed.emit()

    def _import_csv(self):
        path = uiu.select_file(self, tr('Import a csv file'), uicfg.files_filters['csv'])
        if not path:
            return
        frame = pd.read_csv(path, sep=None, engine='python', index_col=0 if self.grid else None)
        self.set_frame(frame)
        self.changed.emit()

    def _export_csv(self):
        path = uiu.select_file(self, tr('Export as a csv file'), uicfg.files_filters['csv'], save=True)
        if path:
            self.frame().to_csv(path, index=self.grid)
