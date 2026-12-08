# -*- coding: utf-8 -*-
"""
/***************************************************************************
 QDynaFlow
 OD profiles editor (Demand tab): profile followed by each OD pair, in the shape of the OD matrix
                              -------------------
    Project     :   QDynaFlow
    Version     :   0.1
    Date        :   2026-11-12
    Author      :   OpenDC
    Email       :   dmarin@open-dc.com
 ***************************************************************************/
"""
from os.path import dirname, join

from qgis.PyQt import uic, QtWidgets
from qgis.PyQt.QtCore import Qt, pyqtSignal
from qgis.PyQt.QtGui import QIcon, QKeySequence

from ...engine import config as cfg
from ...help_dialog import HelpDialog
from .matrix_editor import choose_ids, default_window, is_large
from .profiles_editor import profile_warnings
from ...translation import tr
from ... import ui_utils as uiu
from ... import ui_config as uicfg

UI_PATH = join(dirname(__file__), 'od_profiles_editor.ui')


class OdProfilesEditor(QtWidgets.QWidget):
    """
    Profile (row of the profiles table) followed by each OD pair: origins in rows, destinations in columns, the shape
    of the OD matrix (no row or column added or removed here). Cells edited, copied (Ctrl+C), pasted (Ctrl+V) or
    set to 0 (Delete); the last changes can be undone (Restore previous OD profiles). A profile not defined is shown
    in red. A large matrix is shown as a subset chosen with the Origins / Destinations search boxes (the first 100 ids by
    default, as in the OD matrix tab). Emits `changed` after a change.
    """
    changed = pyqtSignal()

    def __init__(self, parent=None):
        super().__init__(parent)
        uic.loadUi(UI_PATH, self)
        uiu.shrink_buttons(self)

        # # Attributes:
        self.demand = None
        self.rows, self.columns = [], []        # OD ids shown (all, or the subset of a large matrix)
        self.frameSubset.hide()
        self.history = []                       # previous OD profiles, last one last
        self._filling = False

        # # UI widgets:
        self.table = self.tableOdProfiles
        self.toolHelp.setIcon(QIcon(uicfg.icons['help']))
        self.pushRestore.setIcon(QIcon(uicfg.icons['refresh']))
        self.labelTitle.setText(tr('Profile followed by each OD pair (origins in rows, destinations in columns).'))
        for keys, function in ((QKeySequence.Copy, self.copy), (QKeySequence.Paste, self.paste),
                               (QKeySequence.Delete, self.clear_cells)):
            QtWidgets.QShortcut(keys, self.table, function, context=Qt.WidgetShortcut)
        for header in (self.table.verticalHeader(), self.table.horizontalHeader()):
            header.setContextMenuPolicy(Qt.CustomContextMenu)
        self._update_restore()

        # # Connect to actions:
        self.pushRestore.clicked.connect(self.restore)
        self.pushShow.clicked.connect(self._show_subset)
        for line in (self.lineOrigins, self.lineDestinations):
            line.returnPressed.connect(self._show_subset)
        self.toolHelp.clicked.connect(lambda: HelpDialog.show_topic(self, 'od_profiles', tr('OD profiles')))
        self.table.itemChanged.connect(self._item_changed)
        self.table.verticalHeader().customContextMenuRequested.connect(lambda position: self._header_menu(True, position))
        self.table.horizontalHeader().customContextMenuRequested.connect(
            lambda position: self._header_menu(False, position))

    # # Demand -> table ---------------------------------------------------------------------------------
    def set_demand(self, demand, reset=False):
        """
        Shows the OD profiles of a Demand (None: empty)
        :param reset: another matrix (scenario): the subset is chosen again (the first ids)
        """
        self.demand = demand
        if reset:
            self.lineOrigins.clear()
            self.lineDestinations.clear()
        self._choose_shown(reset)
        self._fill()

    @property
    def _ids(self):
        return self.demand.profile_ids if self.demand is not None else None

    def _choose_shown(self, reset=False):
        """OD ids shown: all, or a subset of a large matrix (the current one kept if still valid)"""
        ids = self._ids
        if ids is None or ids.empty:
            self.rows, self.columns = [], []
            self.frameSubset.hide()
            return
        large = is_large(ids)
        self.frameSubset.setVisible(large)
        if not large:
            self.rows, self.columns = list(ids.index), list(ids.columns)
            return
        rows, columns = cfg.MATRIX_SUBSET
        kept_rows = [i for i in self.rows if i in ids.index] if not reset else []
        kept_columns = [i for i in self.columns if i in ids.columns] if not reset else []
        self.rows = kept_rows or default_window(ids.index, rows)
        self.columns = kept_columns or default_window(ids.columns, columns)
        for line, values in ((self.lineOrigins, ids.index), (self.lineDestinations, ids.columns)):
            completer = QtWidgets.QCompleter([str(i) for i in values], line)
            completer.setFilterMode(Qt.MatchStartsWith)
            line.setCompleter(completer)

    def _show_subset(self):
        """Origins and destinations searched shown"""
        ids = self._ids
        if ids is None or ids.empty:
            return
        rows, columns = cfg.MATRIX_SUBSET
        try:
            self.rows = choose_ids(ids.index, self.lineOrigins.text(), rows)
            self.columns = choose_ids(ids.columns, self.lineDestinations.text(), columns)
        except ValueError as error:
            uiu.report(str(error), 'error')
            return
        self._fill()

    def _show_info(self):
        ids = self._ids
        if ids is not None and not ids.empty and is_large(ids):
            self.labelSubset.setText(tr('Large matrix ({origins} origins x {destinations} destinations): '
                                        '{rows} origins and {columns} destinations shown.').format(
                origins=len(ids.index), destinations=len(ids.columns), rows=len(self.rows),
                columns=len(self.columns)))

    def _fill(self):
        self._filling = True
        self.table.clear()
        self.table.setRowCount(len(self.rows))
        self.table.setColumnCount(len(self.columns))
        self.table.setVerticalHeaderLabels([str(i) for i in self.rows])
        self.table.setHorizontalHeaderLabels([str(i) for i in self.columns])
        if self.rows and self.columns:
            values = self.demand.profile_ids.loc[self.rows, self.columns].to_numpy()
            count = len(self.demand.profiles)
            for i in range(len(self.rows)):
                for j in range(len(self.columns)):
                    self.table.setItem(i, j, self._item(int(values[i, j]), count))
        self.table.resizeColumnsToContents()
        self._filling = False
        self._show_info()
        self.update_warnings()

    def update_warnings(self):
        """Profiles used but not defined (red), defined but not used (orange): as in the Profiles tab"""
        self.labelWarnings.setText(profile_warnings(self.demand))

    @staticmethod
    def _item(profile, count):
        item = QtWidgets.QTableWidgetItem(str(profile))
        if profile >= count:
            item.setForeground(uiu.status_color('error'))
            item.setToolTip(tr('Profile {id} is not defined (Profiles tab).').format(id=profile))
        return item

    # # Changes ------------------------------------------------------------------------------------
    @staticmethod
    def _parse(text):
        """Profile id of a cell text (empty: 0); ValueError if not a positive integer"""
        text = text.strip()
        value = float(text.replace(',', '.')) if text else 0.0
        if value < 0 or not value.is_integer():
            raise ValueError(text)
        return int(value)

    def _item_changed(self, item):
        if self._filling or self.demand is None:
            return
        try:
            profile = self._parse(item.text())
        except ValueError:
            uiu.report(tr('"{text}" is not a profile id (0, 1, 2...).').format(text=item.text()),
                           'error')
            self._fill()
            return
        self.remember()
        self.demand.profile_ids.at[self.rows[item.row()], self.columns[item.column()]] = profile
        self._filling = True
        self.table.setItem(item.row(), item.column(), self._item(profile, len(self.demand.profiles)))
        self._filling = False
        self.update_warnings()
        self.changed.emit()

    def copy(self):
        """Selected cells to the clipboard, tab-separated (pasted as cells in a spreadsheet)"""
        ranges = self.table.selectedRanges()
        if not ranges or self.demand is None or not self.rows:
            return
        top, left = min(r.topRow() for r in ranges), min(r.leftColumn() for r in ranges)
        bottom, right = max(r.bottomRow() for r in ranges), max(r.rightColumn() for r in ranges)
        ids = self.demand.profile_ids
        text = '\n'.join('\t'.join(str(int(ids.at[self.rows[i], self.columns[j]])) for j in range(left, right + 1))
                         for i in range(top, bottom + 1))
        QtWidgets.QApplication.clipboard().setText(text + '\n')
        uiu.report(tr('{count} cells copied.').format(
            count=(bottom - top + 1) * (right - left + 1)), 'ok')

    def paste(self):
        """Block of the clipboard pasted from the current cell (beyond the table: left out)"""
        if self.demand is None or not self.rows:
            return
        text = QtWidgets.QApplication.clipboard().text().replace('\r\n', '\n').rstrip('\n')
        if not text:
            return
        top, left = max(self.table.currentRow(), 0), max(self.table.currentColumn(), 0)
        values = {}
        for i, line in enumerate(text.split('\n')):
            for j, cell in enumerate(line.split('\t')):
                row, column = top + i, left + j
                if row >= len(self.rows) or column >= len(self.columns):
                    continue
                try:
                    values[(self.rows[row], self.columns[column])] = self._parse(cell)
                except ValueError:
                    uiu.report(tr('Not pasted: "{text}" is not a profile id (0, 1, 2...).').format(
                        text=cell), 'error')
                    return
        if not values:
            return
        self.remember()
        for (origin, destination), profile in values.items():
            self.demand.profile_ids.at[origin, destination] = profile
        self._fill()
        uiu.report(tr('{count} cells pasted.').format(count=len(values)), 'ok')
        self.changed.emit()

    def clear_cells(self):
        """Selected cells set to profile 0"""
        ranges = self.table.selectedRanges()
        if not ranges or self.demand is None or not self.rows:
            return
        self.remember()
        for r in ranges:
            for i in range(r.topRow(), r.bottomRow() + 1):
                for j in range(r.leftColumn(), r.rightColumn() + 1):
                    self.demand.profile_ids.at[self.rows[i], self.columns[j]] = 0
        self._fill()
        self.changed.emit()

    def _header_menu(self, rows, position):
        """Menu of an origin (`rows`) or destination header: apply a profile to the whole row or column"""
        header = self.table.verticalHeader() if rows else self.table.horizontalHeader()
        index = header.logicalIndexAt(position)
        ids = self.rows if rows else self.columns
        if self.demand is None or not 0 <= index < len(ids):
            return
        menu = QtWidgets.QMenu(self)
        text = tr('Apply profile to all destinations...') if rows else tr('Apply profile to all origins...')
        menu.addAction(text, lambda: self._apply_profile(rows, ids[index]))
        menu.exec_(header.mapToGlobal(position))

    def _apply_profile(self, row, od_id):
        """The profile chosen in a list applied to the whole row of an origin (`row`) or column of a destination, even
        beyond the OD ids shown"""
        profiles = [str(i) for i in range(len(self.demand.profiles))]
        label = tr('Profile for all the destinations of origin {id}:').format(id=od_id) if row else \
            tr('Profile for all the origins of destination {id}:').format(id=od_id)
        choice, ok = QtWidgets.QInputDialog.getItem(self, tr('Apply profile'), label, profiles, 0, False)
        if not ok:
            return
        self.remember()
        ids = self.demand.profile_ids
        if row:
            ids.loc[od_id, :] = int(choice)
        else:
            ids.loc[:, od_id] = int(choice)
        self._fill()
        uiu.report(tr('Profile {profile} applied to {count} OD pairs.').format(
            profile=choice, count=ids.shape[1] if row else ids.shape[0]), 'ok')
        self.changed.emit()

    # # History ----------------------------------------------------------------------------------------
    def remember(self):
        """Keeps the current OD profiles before a change (cfg.MATRIX_HISTORY versions at most)"""
        if self.demand is None or self.demand.profile_ids is None:
            return
        self.history.append(self.demand.profile_ids.copy())
        del self.history[:-cfg.MATRIX_HISTORY]
        self._update_restore()

    def clear_history(self):
        self.history = []
        self._update_restore()

    def _update_restore(self):
        self.pushRestore.setEnabled(bool(self.history))
        self.pushRestore.setToolTip(tr('Restore the OD profiles saved before the last change ({count} previous '
                                       'versions kept, {most} at most, during the session)').format(
            count=len(self.history), most=cfg.MATRIX_HISTORY))

    def restore(self):
        """OD profiles as saved before the last change (of the shape of the matrix: rows and columns added or removed
        since then follow the matrix)"""
        if not self.history or self.demand is None:
            return
        self.demand.profile_ids = self.history.pop()
        self._update_restore()
        self._fill()
        uiu.report(tr('Previous OD profiles restored.'), 'ok')
        self.changed.emit()
