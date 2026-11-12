# -*- coding: utf-8 -*-
"""
/***************************************************************************
 Q Dyna Flow
 Demand profiles editor (Demand tab): departures / arrivals, duration and time step, profiles in %, chart
                              -------------------
    Project     :   QDynaFlow
    Version     :   0.1
    Date        :   2026-11-12
    Author      :   OpenDC
    Email       :   dmarin@open-dc.com
 ***************************************************************************/
"""
from os.path import join

import numpy as np
import pandas as pd
from matplotlib import rcParams, style as mpl_style
from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg
from matplotlib.figure import Figure
from qgis.PyQt import uic, QtWidgets
from qgis.PyQt.QtCore import Qt, pyqtSignal
from qgis.PyQt.QtGui import QIcon, QKeySequence

from .engine import config as cfg, profiles as pf, InputDataError
from .help_dialog import HelpDialog
from . import plugin_settings
from .translation import tr
from . import ui_utils as uiu
from . import zDeclarations as zd

UI_PATH = join(zd.path_ui, 'profiles_editor.ui')
UNITS = list(cfg.TIME_UNITS)            # largest first
DEFAULT_TYPE = 'uniform'                # type proposed for a new profile


def percent_text(share):
    """'8.33 %' (2 decimals at most)"""
    return f'{share * 100:.2f}'.rstrip('0').rstrip('.') + ' %'


def parse_share(text):
    """Share of a cell text, always a percentage: '20' or '20 %' -> 0.2, '0.5' -> 0.005 (empty: 0); ValueError if
    not a positive number"""
    text = text.replace('%', '').replace('\xa0', '').replace(' ', '').replace(',', '.').strip()
    value = float(text) if text else 0.0
    if value < 0:
        raise ValueError(text)
    return value / 100.0


def profile_warnings(demand):
    """HTML of the warnings on the profiles: used by OD pairs but not defined (red), defined but used by no OD pair
    (orange); '' if none"""
    if demand is None:
        return ''
    count = len(demand.profiles)
    used = set(np.unique(demand.profile_ids.to_numpy()).tolist()) if demand.profile_ids is not None else {0}
    undefined = sorted(p for p in used if p >= count or p < 0)
    unused = sorted(set(range(1, count)) - used)
    lines = []
    if undefined:
        lines.append((uiu.status_color('error').name(), tr('Profiles used in the OD profiles but not defined: '
                                                            '{ids}').format(ids=', '.join(map(str, undefined)))))
    if unused:
        lines.append((uiu.status_color('warning').name(), tr('Profiles defined but used by no OD pair: '
                                                              '{ids}').format(ids=', '.join(map(str, unused)))))
    return '<br>'.join(f'<span style="color:{color}">{text}</span>' for color, text in lines)


class ProfilesEditor(QtWidgets.QWidget):
    """
    Demand profiles of a scenario (changed in place): departures or arrivals (setting offset_walk_time), duration
    and time step (profile options of the scenario: columns of the table), one row per profile (0: ASAP, not
    editable) in %, with the sum of each row; profiles added by type, moved or deleted (right click on their id:
    the OD profiles follow); chart; warnings on the profiles used by the OD pairs.
    Emits `changed` after a change (to save), `ids_changed` when profiles were renumbered (OD profiles changed),
    `arrivals_changed` when departures / arrivals changed.
    """
    changed = pyqtSignal()
    ids_changed = pyqtSignal()
    arrivals_changed = pyqtSignal()

    def __init__(self, parent=None):
        super().__init__(parent)
        uic.loadUi(UI_PATH, self)

        # # Attributes:
        self.scenario = None
        self._filling = False

        # # UI widgets:
        self.table = self.tableProfiles
        for combo in (self.comboDurationUnit, self.comboStepUnit):
            for unit, (label, _) in cfg.TIME_UNITS.items():
                combo.addItem(tr(label), unit)
        for kind, label in cfg.PROFILE_TYPES.items():
            self.comboType.addItem(tr(label), kind)
        self.comboType.setCurrentIndex(max(self.comboType.findData(DEFAULT_TYPE), 0))
        self.pushAdd.setIcon(QIcon(zd.icons['add']))
        self.table.verticalHeader().setContextMenuPolicy(Qt.CustomContextMenu)
        self.figure = Figure(figsize=(5, 2.2), tight_layout=True)
        self.canvas = FigureCanvasQTAgg(self.figure)
        self.canvas.setMinimumHeight(170)
        self.layoutChart.addWidget(self.canvas)
        self.splitter.setStretchFactor(0, 1)
        self.splitter.setStretchFactor(1, 1)
        self.toolHelp.setIcon(QIcon(zd.icons['help']))
        for keys, function in ((QKeySequence.Copy, self.copy), (QKeySequence.Paste, self.paste),
                               (QKeySequence.Delete, self.clear_cells)):
            QtWidgets.QShortcut(keys, self.table, function, context=Qt.WidgetShortcut)
        grey = uiu.status_color('label').name()                 # texts not editable
        for label in (self.labelDuration, self.labelStep, self.labelType):
            label.setStyleSheet(f'color: {grey}')
        for header in (self.table.horizontalHeader(), self.table.verticalHeader()):
            header.setStyleSheet(f'QHeaderView::section {{color: {grey}}}')

        # # Connect to actions:
        self.toolHelp.clicked.connect(lambda: HelpDialog.show_topic(self, 'profiles', tr('Profiles')))
        self.radioArrivals.toggled.connect(self._arrivals_toggled)
        for spin in (self.spinDuration, self.spinStep):
            spin.editingFinished.connect(self._options_changed)
        for combo in (self.comboDurationUnit, self.comboStepUnit):
            combo.currentIndexChanged.connect(self._options_changed)
        self.pushAdd.clicked.connect(self._add)
        self.table.itemChanged.connect(self._item_changed)
        self.table.verticalHeader().customContextMenuRequested.connect(self._header_menu)

    # # Scenario -> widgets --------------------------------------------------------------------------
    @property
    def _profiles(self):
        return self.scenario.demand.profiles

    def set_scenario(self, scenario):
        """Shows the profiles of a scenario (None: empty); a profile 0 which is not ASAP gets one inserted before"""
        self.scenario = scenario
        self.setEnabled(scenario is not None)
        if scenario is None:
            self.table.clear()
            self.table.setRowCount(0)
            self.figure.clear()
            self.canvas.draw()
            return
        demand = scenario.demand
        profiles, ids, changed = pf.with_asap_first(demand.profiles, demand.profile_ids)
        if changed:
            demand.profiles, demand.profile_ids = profiles, ids
            uiu.set_status(self.labelInfo, tr('Profile 0 is the ASAP profile: one was inserted, the other profiles '
                                              'moved to 1, 2... (OD profiles updated).'), 'warning')
            self.changed.emit()
            self.ids_changed.emit()
        else:
            uiu.set_status(self.labelInfo, '')
        self._show_options()
        self._fill()

    def _options(self):
        """Profile options of the scenario (saved or derived from the profiles)"""
        return pf.options_of(self._profiles, self.scenario.profile_options)

    def _show_options(self):
        options = self._options()
        widgets = (self.radioArrivals, self.radioDepartures, self.spinDuration, self.spinStep,
                   self.comboDurationUnit, self.comboStepUnit)
        for widget in widgets:
            widget.blockSignals(True)
        arrivals = self.scenario.settings.offset_walk_time
        (self.radioArrivals if arrivals else self.radioDepartures).setChecked(True)
        self.spinDuration.setValue(options['duration'])
        self.spinStep.setValue(options['step'])
        self.comboDurationUnit.setCurrentIndex(max(self.comboDurationUnit.findData(options['duration_unit']), 0))
        self.comboStepUnit.setCurrentIndex(max(self.comboStepUnit.findData(options['step_unit']), 0))
        self._limit_step_units()
        for widget in widgets:
            widget.blockSignals(False)
        self.labelDuration.setText(tr('Arrivals over') if arrivals else tr('Departures over'))

    def _limit_step_units(self):
        """Time step in the unit of the duration or a smaller one (duration in minutes: minutes or seconds)"""
        largest = UNITS.index(self.comboDurationUnit.currentData())
        model = self.comboStepUnit.model()
        for row, unit in enumerate(UNITS):
            item = model.item(row)
            allowed = row >= largest
            item.setFlags(item.flags() | Qt.ItemIsEnabled if allowed else item.flags() & ~Qt.ItemIsEnabled)
        if UNITS.index(self.comboStepUnit.currentData()) < largest:
            self.comboStepUnit.blockSignals(True)
            self.comboStepUnit.setCurrentIndex(largest)
            self.comboStepUnit.blockSignals(False)

    def _unit_of_step(self):
        return self._options()['step_unit']

    def _fill(self):
        """Table: one row per profile (id as row title), the sum of the row, then one column per interval"""
        self._filling = True
        profiles = self._profiles
        unit = self._unit_of_step()
        factor = 60.0 / cfg.TIME_UNITS[unit][1]          # minutes -> unit of the step
        self.table.clear()
        self.table.setRowCount(len(profiles))
        self.table.setColumnCount(len(profiles.columns) + 1)
        self.table.setHorizontalHeaderLabels([tr('Sum')] + [f'{start * factor:g}' for start in profiles.columns])
        self.table.setVerticalHeaderLabels([str(i) for i in range(len(profiles))])
        self.table.horizontalHeaderItem(0).setToolTip(tr('Sum of the profile: 100 % expected'))
        self.table.verticalHeaderItem(0).setToolTip(tr('Profile 0: ASAP (the whole demand at the start), not '
                                                       'editable'))
        values = profiles.to_numpy(dtype=float)
        for i in range(len(profiles)):
            for j in range(len(profiles.columns)):
                item = QtWidgets.QTableWidgetItem(percent_text(values[i, j]))
                if i == 0:
                    uiu.read_only(item)
                    item.setBackground(uiu.header_color())
                    item.setForeground(uiu.status_color('label'))
                self.table.setItem(i, j + 1, item)
            self._fill_sum(i)
        self.table.resizeColumnsToContents()
        self.labelTable.setText(tr('Profile / {unit} (start of each interval). Values in % (20 = 20 %), 100 % per '
                                   'profile.').format(unit=tr(cfg.TIME_UNITS[unit][0]).lower()))
        self._filling = False
        self._plot()
        self.update_warnings()

    def _fill_sum(self, row):
        filling, self._filling = self._filling, True
        total = float(self._profiles.iloc[row].sum())
        item = uiu.read_only(QtWidgets.QTableWidgetItem(percent_text(total)))
        item.setForeground(uiu.status_color('ok' if np.isclose(total, 1.0) else 'error'))
        self.table.setItem(row, 0, item)
        self._filling = filling

    def _plot(self):
        """Profiles (% per interval) against the time, one line per profile"""
        profiles = self._profiles
        unit = self._unit_of_step()
        factor = 60.0 / cfg.TIME_UNITS[unit][1]
        starts = np.array(profiles.columns, dtype=float) * factor
        step = (starts[1] - starts[0]) if len(starts) > 1 else 1.0
        edges = np.append(starts, starts[-1] + step) if len(starts) else np.array([0.0, 1.0])
        self.figure.clear()
        with mpl_style.context('dark_background' if plugin_settings.is_dark() else 'default'):
            self.figure.set_facecolor(rcParams['figure.facecolor'])
            axes = self.figure.add_subplot(111)
            rows = profiles.to_numpy(dtype=float)[1:]           # profile 0 (ASAP) left out: the scale of the others
            for i, row in enumerate(rows, start=1):
                axes.stairs(row * 100, edges, label=str(i), linewidth=1.5)
            axes.set_xlabel(tr('Time ({unit})').format(unit=unit))
            axes.set_ylabel('%')
            axes.grid(alpha=0.3)
            if len(rows):
                axes.set_ylim(0, max(float(rows.max()) * 100 * 1.1, 1.0))
                axes.legend(title=tr('Profile'), fontsize='small', ncol=max(1, len(rows) // 8), loc='upper right')
            else:
                axes.text(0.5, 0.5, tr('Add a profile to see it here (profile 0: ASAP).'), ha='center', va='center',
                          transform=axes.transAxes, alpha=0.6)
        self.canvas.draw()

    def update_warnings(self):
        """Profiles used by OD pairs but not defined (red), defined but used by no OD pair (orange)"""
        self.labelWarnings.setText(profile_warnings(self.scenario.demand if self.scenario is not None else None))

    # # Changes --------------------------------------------------------------------------------------
    def _arrivals_toggled(self, arrivals):
        """Arrivals: the run offsets the departures by the walk times (setting offset_walk_time)"""
        if self.scenario is None:
            return
        self.scenario.settings = self.scenario.settings.replace(offset_walk_time=arrivals)
        self.labelDuration.setText(tr('Arrivals over') if arrivals else tr('Departures over'))
        self.changed.emit()
        self.arrivals_changed.emit()

    def _options_changed(self):
        """Duration or time step changed: profiles resampled on the new intervals"""
        if self.scenario is None:
            return
        self._limit_step_units()
        options = {'duration': self.spinDuration.value(), 'duration_unit': self.comboDurationUnit.currentData(),
                   'step': self.spinStep.value(), 'step_unit': self.comboStepUnit.currentData()}
        if options == self._options():
            return
        try:
            columns = pf.grid(options)
        except InputDataError as error:
            uiu.set_status(self.labelInfo, str(error), 'error')
            self._show_options()
            return
        current = list(self._profiles.columns)
        if len(columns) != len(current) or not np.allclose(columns, current):
            self.scenario.demand.profiles = pf.resample(self._profiles, columns)
        self.scenario.profile_options = options
        time_step = self.scenario.settings.time_step
        too_short = pf.seconds(options['step'], options['step_unit']) < time_step
        uiu.set_status(self.labelInfo, tr('The time step of the profiles is shorter than the time step of the '
                                          'simulation ({step:g} s).').format(step=time_step) if too_short else
                       tr('{count} intervals: profiles resampled.').format(count=len(columns)),
                       'warning' if too_short else 'ok')
        self._fill()
        self.changed.emit()

    def _item_changed(self, item):
        if self._filling or self.scenario is None:
            return
        row, column = item.row(), item.column()
        if row == 0 or column == 0:
            return
        try:
            share = parse_share(item.text())
        except ValueError:
            uiu.set_status(self.labelInfo, tr('"{text}" is not a positive share or percentage.').format(
                text=item.text()), 'error')
            self._fill()
            return
        self._profiles.iat[row, column - 1] = share
        self._filling = True
        item.setText(percent_text(share))
        self._filling = False
        self._fill_sum(row)
        self._plot()
        uiu.set_status(self.labelInfo, '')
        self.changed.emit()

    def _add(self):
        """Profile of the type chosen, at the end"""
        if self.scenario is None:
            return
        profiles = self._profiles
        shares = pf.generate(self.comboType.currentData(), len(profiles.columns))
        self.scenario.demand.profiles = pd.concat(
            [profiles, pd.DataFrame([shares], columns=profiles.columns)], ignore_index=True)
        self._fill()
        self.table.scrollToBottom()
        uiu.set_status(self.labelInfo, tr('Profile {id} ({type}) added.').format(
            id=len(profiles), type=self.comboType.currentText()), 'ok')
        self.changed.emit()

    def _header_menu(self, position):
        """Move up (not profile 1: profile 0 stays ASAP), move down, delete (not profile 0)"""
        index = self.table.verticalHeader().logicalIndexAt(position)
        count = len(self._profiles) if self.scenario is not None else 0
        if index < 1 or index >= count:
            return
        menu = QtWidgets.QMenu(self)
        menu.addAction(tr('Set to 100 %'), lambda: self._set_to_100(index))
        menu.addSeparator()
        if index >= 2:
            menu.addAction(tr('Move up'), lambda: self._move(index, -1))
        if index < count - 1:
            menu.addAction(tr('Move down'), lambda: self._move(index, 1))
        menu.addAction(QIcon(zd.icons['remove']), tr('Delete profile'), lambda: self._delete(index))
        menu.exec_(self.table.verticalHeader().mapToGlobal(position))

    def _set_to_100(self, index):
        """Profile scaled to sum to 100 %, keeping its distribution"""
        row = self._profiles.iloc[index].to_numpy(dtype=float)
        total = row.sum()
        if total <= 0:
            uiu.set_status(self.labelInfo, tr('Profile {id} is empty: nothing to scale.').format(id=index), 'error')
            return
        self._profiles.iloc[index] = row / total
        self._fill()
        uiu.set_status(self.labelInfo, tr('Profile {id} set to 100 % (from {total}).').format(
            id=index, total=percent_text(total)), 'ok')
        self.changed.emit()

    # # Clipboard ------------------------------------------------------------------------------------
    def _selection(self):
        ranges = self.table.selectedRanges()
        if not ranges or self.scenario is None:
            return None
        return (min(r.topRow() for r in ranges), min(r.leftColumn() for r in ranges),
                max(r.bottomRow() for r in ranges), max(r.rightColumn() for r in ranges))

    def copy(self):
        """Selected cells to the clipboard, tab-separated, as percentages (pasted in a spreadsheet, or here); the Sum
        column is left out"""
        block = self._selection()
        if block is None:
            return
        top, left, bottom, right = block
        left = max(left, 1)                         # column 0: the sums, not copied
        if left > right:
            return
        values = self._profiles.to_numpy(dtype=float)
        text = '\n'.join('\t'.join(f'{values[i, j - 1] * 100:.10g}' for j in range(left, right + 1))
                         for i in range(top, bottom + 1))
        QtWidgets.QApplication.clipboard().setText(text + '\n')
        uiu.set_status(self.labelInfo, tr('{count} cells copied.').format(
            count=(bottom - top + 1) * (right - left + 1)), 'ok')

    def paste(self):
        """Block of the clipboard (percentages, e.g. copied from a spreadsheet) pasted from the current cell (profile
        0, the sums and the cells beyond the table left out)"""
        if self.scenario is None:
            return
        text = QtWidgets.QApplication.clipboard().text().replace('\r\n', '\n').rstrip('\n')
        if not text:
            return
        top, left = max(self.table.currentRow(), 0), max(self.table.currentColumn(), 0)
        values = {}
        for i, line in enumerate(text.split('\n')):
            for j, cell in enumerate(line.split('\t')):
                row, column = top + i, left + j
                if row < 1 or column < 1 or row >= self.table.rowCount() or column >= self.table.columnCount():
                    continue
                try:
                    values[(row, column - 1)] = parse_share(cell)
                except ValueError:
                    uiu.set_status(self.labelInfo, tr('Not pasted: "{text}" is not a positive percentage.').format(
                        text=cell), 'error')
                    return
        if not values:
            return
        for (row, column), share in values.items():
            self._profiles.iat[row, column] = share
        self._fill()
        uiu.set_status(self.labelInfo, tr('{count} cells pasted.').format(count=len(values)), 'ok')
        self.changed.emit()

    def clear_cells(self):
        """Selected cells set to 0 % (profile 0 and the sums left out)"""
        block = self._selection()
        if block is None:
            return
        top, left, bottom, right = block
        for i in range(max(top, 1), bottom + 1):
            for j in range(max(left, 1), right + 1):
                self._profiles.iat[i, j - 1] = 0.0
        self._fill()
        self.changed.emit()

    def _move(self, index, offset):
        demand = self.scenario.demand
        demand.profiles, demand.profile_ids = pf.move(demand.profiles, demand.profile_ids, index, offset)
        self._fill()
        uiu.set_status(self.labelInfo, tr('Profile {old} is now profile {new} (OD profiles updated).').format(
            old=index, new=index + offset), 'ok')
        self.changed.emit()
        self.ids_changed.emit()

    def _delete(self, index):
        demand = self.scenario.demand
        pairs = int((demand.profile_ids.to_numpy() == index).sum()) if demand.profile_ids is not None else 0
        question = tr('Delete profile {id}?').format(id=index)
        if pairs:
            question += '\n' + tr('{count} OD pairs follow it: they will follow profile 0 (ASAP).').format(count=pairs)
        if index < len(demand.profiles) - 1:
            question += '\n' + tr('The next profiles move up by one (OD profiles updated).')
        if not uiu.ask_yes_no(self, question):
            return
        demand.profiles, demand.profile_ids = pf.delete(demand.profiles, demand.profile_ids, index)
        self._fill()
        uiu.set_status(self.labelInfo, tr('Profile {id} deleted.').format(id=index), 'ok')
        self.changed.emit()
        self.ids_changed.emit()
