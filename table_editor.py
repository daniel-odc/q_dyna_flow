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
from os.path import join

import pandas as pd
from qgis.PyQt import uic, QtWidgets
from qgis.PyQt.QtCore import pyqtSignal
from qgis.PyQt.QtGui import QIcon

from . import zDeclarations as zd
from .translation import tr
from . import ui_utils as uiu

UI_PATH = join(zd.path_ui, 'table_editor.ui')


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
    """
    changed = pyqtSignal()

    def __init__(self, parent=None, title='', grid=True, converters=None, resizable_columns=True):
        super().__init__(parent)
        uic.loadUi(UI_PATH, self)

        # # Attributes:
        self.grid = grid
        self.converters = converters or {}
        self.columns = []           # records mode: column names
        self._filling = False

        # # UI widgets:
        self.labelTitle.setText(title)
        self.labelTitle.setVisible(bool(title))
        self.table = self.tableData
        for button, icon in ((self.pushAddRow, 'add'), (self.pushRemoveRow, 'remove'), (self.pushImport, 'import'),
                             (self.pushExport, 'export')):
            button.setIcon(QIcon(zd.icons[icon]))
        self.pushAddColumn.setVisible(grid and resizable_columns)
        self.pushRemoveColumn.setVisible(grid and resizable_columns)

        # # Connect to actions:
        self.pushAddRow.clicked.connect(self.add_row)
        self.pushRemoveRow.clicked.connect(self._remove_rows)
        self.pushAddColumn.clicked.connect(self._add_column)
        self.pushRemoveColumn.clicked.connect(self._remove_columns)
        self.pushImport.clicked.connect(self._import_csv)
        self.pushExport.clicked.connect(self._export_csv)
        self.table.itemChanged.connect(self._item_changed)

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
                self.set_cell(0, j + 1, column, header=True)
            for i, (label, row) in enumerate(frame.iterrows()):
                self.set_cell(i + 1, 0, label, header=True)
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
        path = uiu.select_file(self, tr('Import a csv file'), zd.files_filters['csv'])
        if not path:
            return
        frame = pd.read_csv(path, sep=None, engine='python', index_col=0 if self.grid else None)
        self.set_frame(frame)
        self.changed.emit()

    def _export_csv(self):
        path = uiu.select_file(self, tr('Export as a csv file'), zd.files_filters['csv'], save=True)
        if path:
            self.frame().to_csv(path, index=self.grid)
