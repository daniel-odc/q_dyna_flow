# -*- coding: utf-8 -*-
"""
/***************************************************************************
 Q Dyna Flow
 "Import matrix file" dialog: layout of the file and its origin, destination and volume fields
                              -------------------
    Project     :   QDynaFlow
    Version     :   0.1
    Date        :   2026-11-12
    Author      :   OpenDC
    Email       :   dmarin@open-dc.com
 ***************************************************************************/
"""
from os.path import dirname, join
from pathlib import Path

import pandas as pd
from qgis.PyQt import uic, QtWidgets
from qgis.PyQt.QtWidgets import QDialogButtonBox

from ...engine import matrix_files_import as mfi
from ...translation import tr
from ... import ui_utils as uiu
from ... import ui_config as uicfg

UI_PATH = join(dirname(__file__), 'matrix_import.ui')
PREVIEW_ROWS, PREVIEW_COLUMNS = 6, 12


def _text(value):
    """Text of a cell of the file ('' if empty; 12.0 read from Excel shown as 12)"""
    if pd.isna(value):
        return ''
    if isinstance(value, float) and value.is_integer():
        return str(int(value))
    return str(value).strip()


class MatrixImportDialog(QtWidgets.QDialog):
    """
    Layout of a matrix file read as a grid (columns or square) and, for columns, the fields of the origins,
    destinations and volumes (guessed first: mfi.guess_layout). Once accepted: `layout`, `columns`
    :param grid: raw grid of the file (mfi.read_grid)
    :param path: file (shown)
    """

    def __init__(self, parent, grid, path):
        super().__init__(parent)
        uic.loadUi(UI_PATH, self)
        from ... import ui_utils as _uiu
        _uiu.cancel_icons(self)
        self.grid = grid
        self.layout_, self.columns = mfi.guess_layout(grid)

        # # UI widgets:
        self.labelFile.setText(tr('{file}: {rows} rows x {columns} columns').format(
            file=Path(path).name, rows=grid.shape[0], columns=grid.shape[1]))
        names = mfi.column_names(grid)
        self.combos = {'from': self.comboFrom, 'to': self.comboTo, 'volume': self.comboVolume}
        guessed = self.columns or dict(zip(mfi.KEYS, range(min(3, len(names)))))
        for key, combo in self.combos.items():
            for column, name in enumerate(names):
                combo.addItem(name, column)
            combo.setCurrentIndex(guessed.get(key, 0))
        (self.radioColumns if self.layout_ == mfi.COLUMNS else self.radioSquare).setChecked(True)
        self.radioColumns.setEnabled(len(names) >= 3)
        self.names = names
        self._layout_changed()

        # # Connect to actions:
        self.radioColumns.toggled.connect(self._layout_changed)
        for combo in self.combos.values():
            combo.currentIndexChanged.connect(self._check)

    def _fill_preview(self):
        """First rows and columns of the file: columns layout, its fields as titles (first row if it holds their
        names); square layout, origins (first column) and destinations (first row) as the row and column titles"""
        square = self.radioSquare.isChecked()
        if square:
            rows = self.grid.iloc[1:1 + PREVIEW_ROWS, 1:1 + PREVIEW_COLUMNS]
            titles = [_text(v) for v in self.grid.iloc[0, 1:1 + PREVIEW_COLUMNS]]
            row_titles = [_text(v) for v in self.grid.iloc[1:1 + PREVIEW_ROWS, 0]]
            self.labelPreview.setText(tr('First rows of the file: origins (rows) to destinations (columns)'))
        else:
            first = 1 if mfi.has_header(self.grid) else 0
            rows = self.grid.iloc[first:first + PREVIEW_ROWS, :PREVIEW_COLUMNS]
            titles = self.names[:PREVIEW_COLUMNS]
            row_titles = [str(first + i + 1) for i in range(len(rows))]       # line of the file
            self.labelPreview.setText(tr('First rows of the file:'))
        self.tablePreview.clear()
        self.tablePreview.setRowCount(len(rows))
        self.tablePreview.setColumnCount(rows.shape[1])
        self.tablePreview.setHorizontalHeaderLabels(titles)
        self.tablePreview.setVerticalHeaderLabels(row_titles)
        for i, row in enumerate(rows.itertuples(index=False)):
            for j, value in enumerate(row):
                self.tablePreview.setItem(i, j, QtWidgets.QTableWidgetItem(_text(value)))
        self.tablePreview.resizeColumnsToContents()

    def _layout_changed(self):
        columns = self.radioColumns.isChecked()
        for widget in (self.comboFrom, self.comboTo, self.comboVolume, self.labelFrom, self.labelTo,
                       self.labelVolume):
            widget.setEnabled(columns)
        self._fill_preview()
        self._check()

    def _check(self):
        """OK only with 3 different fields (columns layout)"""
        chosen = {combo.currentData() for combo in self.combos.values()}
        wrong = self.radioColumns.isChecked() and len(chosen) < 3
        uiu.set_status(self.labelInfo, tr('Choose 3 different fields.') if wrong else '', 'error' if wrong else None)
        self.buttonBox.button(QDialogButtonBox.Ok).setEnabled(not wrong)

    def accept(self):
        if self.radioColumns.isChecked():
            self.layout_ = mfi.COLUMNS
            self.columns = {key: combo.currentData() for key, combo in self.combos.items()}
        else:
            self.layout_, self.columns = mfi.SQUARE, None
        super().accept()
