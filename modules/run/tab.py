# -*- coding: utf-8 -*-
"""
/***************************************************************************
 QDynaFlow
 UI Run tab: static parameters (route choice), dynamic parameters, runs of one or several scenarios in the background
                              -------------------
    Project     :   QDynaFlow
    Version     :   0.1
    Date        :   2026-09-30
    Author      :   OpenDC
    Email       :   dmarin@open-dc.com
 ***************************************************************************/
"""
import time

import numpy as np
from qgis.core import QgsApplication
from qgis.PyQt.QtCore import Qt
from qgis.PyQt.QtGui import QIcon
from qgis.PyQt.QtWidgets import QAbstractItemView, QApplication, QHeaderView, QSizePolicy, QTableWidgetItem

from ...engine import config as cfg, QDynaFlowError, timing
from ...help_dialog import HelpDialog
from .run_settings import RunSettings
from ...tab_base import TabBase
from .tasks import RunTask
from ...translation import tr
from ... import qgis_layers as ql
from ... import ui_utils as uiu
from ... import ui_config as uicfg

SPLIT_DECIMALS = 2                  # of the split percentages


def equal_split(count):
    """Equal shares (summing to 1) of `count` paths, the last one completing the sum"""
    share = round(1.0 / count, SPLIT_DECIMALS + 2)
    return tuple([share] * (count - 1) + [round(1.0 - share * (count - 1), SPLIT_DECIMALS + 2)])


class TabRun(TabBase):
    """
    Run tab
    :param parent: main UI logic (`UiLogic`)
    """
    UI_FILE = 'tab_run.ui'

    def __init__(self, parent=None):
        super().__init__(parent)

        # # Attributes:
        self.task = None
        self._running = False
        self._filling = False

        # # UI widgets:
        for button in (self.pushRunStatic, self.pushRunDynamic):
            button.setIcon(QIcon(uicfg.icons['run']))
        self.pushCancel.setIcon(QIcon(uicfg.icons['cancel']))
        for button in (self.toolHelp, self.toolHelpAlgorithm, self.toolHelpSplit, self.toolHelpDynamic):
            button.setIcon(QIcon(uicfg.icons['help']))
        self.pushSettings.setIcon(QIcon(uicfg.icons['settings']))
        self.pushScaleSplit.setIcon(QIcon(uicfg.icons['refresh']))
        for index, (key, label) in enumerate(cfg.ROUTE_ALGORITHMS.items()):
            self.comboAlgorithm.addItem(tr(label), key)
            if key in cfg.ROUTE_ALGORITHMS_UNAVAILABLE:                 # greyed: cannot be selected
                item = self.comboAlgorithm.model().item(index)
                item.setFlags(item.flags() & ~Qt.ItemIsEnabled & ~Qt.ItemIsSelectable)
                item.setToolTip(tr('Not implemented yet'))
        self.radioTime.setText(tr(cfg.SHORTEST_BY['time']))
        self.radioDistance.setText(tr(cfg.SHORTEST_BY['distance']))
        self.spinMaxPaths.setMaximum(cfg.MAX_PATHS)
        self.tableSplit.verticalHeader().setVisible(False)
        self.tableSplit.setSelectionMode(QAbstractItemView.NoSelection)
        self.tableSplit.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        self.tableSplit.setVerticalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        self.tableSplit.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.layoutPaths.setStretchFactor(self.widgetSplit, 1)          # the table takes the free width
        for group in (self.groupStatic, self.groupDynamic):             # no extra height
            group.setSizePolicy(QSizePolicy.Preferred, QSizePolicy.Maximum)

        # # Connect to actions:
        self.comboAlgorithm.currentIndexChanged.connect(self._algorithm_changed)
        self.radioTime.toggled.connect(self._shortest_by_changed)
        self.spinMaxPaths.valueChanged.connect(self._max_paths_changed)
        self.tableSplit.itemChanged.connect(self._split_changed)
        self.pushScaleSplit.clicked.connect(self._scale_split)
        self.checkForced.toggled.connect(self._forced_toggled)
        self.checkSaveRoutes.toggled.connect(self._save_routes_toggled)
        self.checkSaveRoutes.setToolTip(tr('Write the routes of the OD pairs in the results (needed to show them in the '
                                           'Results tab). Above {count:,} routes the file is a table without geometry: '
                                           'much lighter, but the routes cannot be shown on the map. Unticked: no routes '
                                           'file').format(count=cfg.ROUTES_GEOMETRY_MAX))
        self.checkStopAndGo.toggled.connect(self._stop_and_go_toggled)          # [stop and go]
        self.pushSettings.clicked.connect(self._open_settings)
        self.toolHelp.clicked.connect(lambda: HelpDialog.show_topic(self, 'run', tr('Run')))
        self.toolHelpAlgorithm.clicked.connect(lambda: HelpDialog.show_topic(self, 'run_route_choice',
                                                                             tr('Route choice')))
        self.toolHelpSplit.clicked.connect(lambda: HelpDialog.show_topic(self, 'run_multi_paths',
                                                                         tr('Split of the demand between the paths')))
        self.toolHelpDynamic.clicked.connect(lambda: HelpDialog.show_topic(self, 'run_dynamic_time',
                                                                           tr('Simulation time step and max time')))
        self.checkMultiple.toggled.connect(self._multiple_toggled)
        self._parent.scenario_list.listScenarios.itemChanged.connect(self._update_dynamic_button)
        self.pushRunStatic.clicked.connect(lambda: self._run(dynamic=False))
        self.pushRunDynamic.clicked.connect(lambda: self._run(dynamic=True))
        self.pushCancel.clicked.connect(self._cancel)

    # # Static parameters ------------------------------------------------------------------------------
    def _replace_settings(self, **changes):
        self.scenario.settings = self.scenario.settings.replace(**changes)
        self.save()
        routes = self._parent.tabs.get('routes')
        if routes is not None:                  # the Routes tab shows the route choice algorithm
            routes.show_algorithm()

    def _algorithm_changed(self):
        """Route choice algorithm: the options of the algorithm shown; multi-paths: at least 2 paths"""
        if self._filling or self.scenario is None:
            return
        algorithm = self.comboAlgorithm.currentData()
        changes = {'route_algorithm': algorithm}
        s = self.scenario.settings
        if algorithm == 'multi_paths' and len(s.split_coefficients) < 2:
            changes['split_coefficients'] = equal_split(max(s.max_paths, 2))
        self._replace_settings(**changes)
        self._show_static()

    def _shortest_by_changed(self, by_time):
        if not self._filling and self.scenario is not None:
            self._replace_settings(shortest_by='time' if by_time else 'distance')

    def _max_paths_changed(self):
        """Max number of paths per OD pair: the split table resized (multi-paths: equal shares), or the setting"""
        if self._filling or self.scenario is None:
            return
        count, s = self.spinMaxPaths.value(), self.scenario.settings
        if s.route_algorithm == 'multi_paths' and count != len(s.split_coefficients):
            self._replace_settings(max_paths=count, split_coefficients=equal_split(count))
        else:
            self._replace_settings(max_paths=count)
        self._show_static()

    def _split_changed(self, item):
        """Percentages of the split edited (always percentages: 20 = 20 %)"""
        if self._filling or self.scenario is None:
            return
        if item.column() == 0:                      # the sum
            return
        shares = list(self.scenario.settings.split_coefficients)
        try:
            text = item.text().replace('%', '').replace(',', '.').strip()
            value = float(text) if text else 0.0
            if value < 0:
                raise ValueError(text)
        except ValueError:
            uiu.report(tr('"{text}" is not a positive percentage.').format(text=item.text()), 'error')
            self._show_static()
            return
        shares[item.column() - 1] = value / 100.0
        self._replace_settings(split_coefficients=tuple(shares))
        self._show_static()

    def _scale_split(self):
        """The shares scaled to sum to 100 %, keeping their proportions"""
        shares = np.array(self.scenario.settings.split_coefficients, dtype=float)
        if shares.sum() <= 0:
            uiu.report(tr('The shares are all 0: nothing to scale.'), 'error')
            return
        scaled = np.round(shares / shares.sum(), SPLIT_DECIMALS + 2)
        scaled[np.argmax(scaled)] += round(1.0 - scaled.sum(), SPLIT_DECIMALS + 2)          # rounding left over
        self._replace_settings(split_coefficients=tuple(float(v) for v in scaled))
        self._show_static()
        uiu.report(tr('The shares of the demand on the paths set to 100 % (from {total} %).').format(
            total=f'{shares.sum() * 100:.2f}'.rstrip('0').rstrip('.')))

    @staticmethod
    def _split_error(scenario):
        """Message if the split of a scenario does not sum to 100 % (multi-paths only), else None"""
        s = scenario.settings
        if s.route_algorithm == 'multi_paths' and not np.isclose(sum(s.split_coefficients), 1.0, atol=1e-4):
            return tr('Scenario {name}: the shares of the demand on the paths must sum to 100 % (now {total} %).'
                      ).format(name=scenario.name, total=f'{sum(s.split_coefficients) * 100:.2f}'.rstrip('0').rstrip('.'))
        return None

    def _save_routes_toggled(self, checked):
        """The routes file written by the runs or not"""
        if self._filling or self.scenario is None:
            return
        self._replace_settings(save_routes=checked)

    def _forced_toggled(self, checked):
        """Forced routes used by the assignment or not"""
        if self._filling or self.scenario is None:
            return
        self._replace_settings(use_forced_routes=checked)

    def _show_static(self):
        """Static parameters of the scenario: options of the algorithm chosen"""
        s = self.scenario.settings
        self._filling = True
        forced = self.scenario.manual_paths is not None and len(self.scenario.manual_paths) > 0
        self.checkForced.setVisible(forced)                         # only if forced routes are defined (Routes tab)
        self.checkForced.setChecked(s.use_forced_routes)
        self.checkSaveRoutes.setChecked(s.save_routes)
        self.comboAlgorithm.setCurrentIndex(max(self.comboAlgorithm.findData(s.route_algorithm), 0))
        (self.radioDistance if s.shortest_by == 'distance' else self.radioTime).setChecked(True)
        multi = s.route_algorithm == 'multi_paths'
        self.spinMaxPaths.setValue(len(s.split_coefficients) if multi else s.max_paths)
        self.tableSplit.setColumnCount(len(s.split_coefficients) + 1)
        self.tableSplit.setRowCount(1)
        self.tableSplit.setHorizontalHeaderLabels([tr('Sum')] + [tr('Path {number}').format(number=i + 1)
                                                                 for i in range(len(s.split_coefficients))])
        percent = lambda share: f'{share * 100:.{SPLIT_DECIMALS}f}'.rstrip('0').rstrip('.') + ' %'
        total = sum(s.split_coefficients)
        item = uiu.read_only(QTableWidgetItem(percent(total)))
        item.setForeground(uiu.status_color('ok' if np.isclose(total, 1.0, atol=1e-4) else 'error'))
        item.setToolTip(tr('Sum of the shares: 100 % expected'))
        self.tableSplit.setItem(0, 0, item)
        for column, share in enumerate(s.split_coefficients):
            self.tableSplit.setItem(0, column + 1, QTableWidgetItem(percent(share)))
        table = self.tableSplit
        table.setFixedHeight(table.horizontalHeader().sizeHint().height() + table.rowHeight(0) + 2 * table.frameWidth())
        self.widgetShortest.setVisible(s.route_algorithm == 'shortest_path')
        self.widgetPaths.setVisible(s.route_algorithm != 'shortest_path')
        self.widgetSplit.setVisible(multi)
        self._filling = False

    # # Dynamic parameters ---------------------------------------------------------------------------
    def _stop_and_go_toggled(self, checked):
        """[stop and go] The stop and go rules applied by the dynamic assignment or not"""
        if self._filling or self.scenario is None:
            return
        self._replace_settings(use_stop_and_go=checked)

    def _show_dynamic(self):
        s = self.scenario.settings
        self._filling = True
        legacy = self.scenario.stop_and_go is not None and len(self.scenario.stop_and_go) > 0      # [stop and go]
        self.checkStopAndGo.setVisible(bool(self.scenario.stop_and_go_plan) or legacy)       # only if defined
        self.checkStopAndGo.setChecked(s.use_stop_and_go)
        self._filling = False

    def _open_settings(self):
        """Advanced settings of the dynamic assignment (dialog), saved once accepted"""
        if self.scenario is None:
            return
        dialog = RunSettings(self, self.scenario)
        if not dialog.exec_():
            return
        rebuild = dialog.settings.vehicle_length != self.scenario.settings.vehicle_length and \
            self.scenario.network is not None
        arrivals = dialog.settings.offset_walk_time != self.scenario.settings.offset_walk_time
        self._replace_settings(**{key: getattr(dialog.settings, key) for key in (
            'los_steps', 'stuck_steps', 'density_dependent', 'smooth_profiles', 'offset_walk_time',
            'vehicle_length', 'time_step', 'simulation_time', 'auto_time_step', 'auto_simulation_time',
            'simulation_time_ratio')})
        if rebuild:                     # the max density of cars sections depends on the vehicle length
            try:
                self.scenario.load_sources(self.project.layers_folder, self.project.crs)
            except (QDynaFlowError, OSError, KeyError, ValueError) as error:
                uiu.show_message(self, tr('Network not valid: {error}').format(error=error), error=True)
        if arrivals:                    # also set in the Profiles tab
            self._parent.update_all_tabs(exclude=self)

    # # Runs ----------------------------------------------------------------
    def _multiple_toggled(self, multiple):
        """Several scenarios: the scenario list gets a tick box per scenario"""
        self._parent.scenario_list.set_multiple(multiple)
        self._update_dynamic_button()

    def _too_large(self, names):
        """[(scenario, OD pairs)] of the scenarios with more OD pairs than the dynamic assignment accepts for now
        (cfg.DYNAMIC_MAX_OD)"""
        scenarios = (self.project.scenarios.get(name) for name in names) if self.project is not None else ()
        pairs = ((scenario.name, scenario.demand.n_pairs()) for scenario in scenarios
                 if scenario is not None and scenario.demand is not None)
        return [(name, count) for name, count in pairs if count > cfg.DYNAMIC_MAX_OD]

    def _too_large_text(self, large):
        return tr('The dynamic assignment is not available for more than {limit} OD pairs yet: {scenarios}.').format(
            limit=cfg.DYNAMIC_MAX_OD, scenarios=', '.join(tr('{name} ({count} OD pairs)').format(name=name, count=count)
                                                         for name, count in large))

    def _update_dynamic_button(self, *_):
        """Run dynamic greyed while a run is going on, or when a scenario to run has too many OD pairs"""
        if self.scenario is None:
            return
        large = self._too_large(self._names())
        if self._running:
            uiu.set_enabled([self.pushRunDynamic], False, tr('Scenarios are running: wait for the end or cancel.'))
        else:
            uiu.set_enabled([self.pushRunDynamic], not large, self._too_large_text(large) if large else '')

    def _names(self):
        """Scenarios to run: the ticked ones (several scenarios), else the current one"""
        if self.checkMultiple.isChecked():
            return self._parent.scenario_list.checked()
        return [self.scenario.name]

    def _run(self, dynamic):
        """Runs the scenarios: the static assignment, then if `dynamic` the dynamic assignment (no dynamic results
        without static ones: the layers of both are written)"""
        if self.scenario is None:
            return
        names = self._names()
        if not names:
            uiu.show_message(self, tr('Tick the scenarios to run in the scenario list.'), error=True)
            return
        large = self._too_large(names) if dynamic else []
        if large:
            uiu.show_message(self, self._too_large_text(large), error=True)
            return
        start = time.perf_counter()
        errors = self._refresh_sources(names)               # the last version of the inputs, before any check
        errors += [self._split_error(self.project.scenarios[name]) for name in names
                   if not any(name in e for e in errors)]
        errors = [error for error in errors if error]
        if errors:
            uiu.show_message(self, '\n'.join(errors), error=True)
            return
        uiu.report(tr('Inputs and layers read: {seconds:.2f} s').format(seconds=time.perf_counter() - start))
        for name in names:                  # the parameters of each scenario are its own (scenario.json)
            uiu.report(self._describe(self.project.scenarios[name]))
            for path in self.project.result_files(name):                # the result files are rewritten
                ql.remove_file_layers(path)
        self.task = RunTask(self.project, names, True, dynamic, True)
        self.task.progressChanged.connect(lambda value: self._show_progress(names, value))
        self.task.done.connect(self._finished)
        self._set_running(True)
        uiu.report(tr('Running {names}...').format(names=', '.join(names)))
        # # the progress bar only (no box): busy for one scenario, which takes long, else one step per scenario
        self.progressBar.setRange(0, 0 if len(names) == 1 else 100)
        self._show_progress(names, 0)
        QgsApplication.taskManager().addTask(self.task)

    def _refresh_sources(self, names):
        """The input files (OD matrix, profiles, curves, settings...) and the network and OD-node layers of the
        scenarios read again if they changed (outside the plugin too): done here, in the main thread, as reading the
        layers calls PROJ; the tabs are refreshed with the new values; messages of the scenarios which cannot be read"""
        errors, changed = [], False
        with uiu.busy(self, tr('Reading the inputs...')):
            for name in names:
                scenario = self.project.scenarios[name]
                try:
                    if self.project.refresh_scenario(name):
                        changed = True
                        uiu.report(tr('Scenario {name}: the input files changed, read again.').format(name=name))
                    built = scenario.network is not None
                    if scenario.refresh_sources():
                        uiu.report((tr('Scenario {name}: the layers changed, network built again.') if built else
                                    tr('Scenario {name}: network built from the layers.')).format(name=name))
                except (QDynaFlowError, OSError, KeyError, ValueError) as error:
                    errors.append(tr('Scenario {name}: {error}').format(name=name, error=error))
        if changed:
            self._parent.update_all_tabs()
        return errors

    def _show_progress(self, names, value):
        """Scenario running, from the progress of the task (one step per scenario), as the text of the progress bar"""
        index = min(int(round(value * len(names) / 100)), len(names) - 1)
        if len(names) > 1:
            self.progressBar.setValue(int(value))
        self.progressBar.setFormat(tr('Running {name} ({index}/{count})...').format(
            name=names[index], index=index + 1, count=len(names)))

    def _cancel(self):
        """The runs stop after the scenario running"""
        if self.task is not None:
            self.task.cancel()
            uiu.report(tr('Stopping after the scenario running...'), 'warning')

    def _set_running(self, running):
        self._running = running
        uiu.set_enabled((self.groupStatic, self.groupDynamic, self.checkMultiple, self.pushRunStatic,
                         self._parent.scenario_list), not running,
                        tr('Scenarios are running: wait for the end or cancel.'))
        self._update_dynamic_button()
        uiu.set_enabled([self.pushCancel], running, tr('No scenario is running.'))
        tabs = self._parent.dlg.tabAll                      # no edition of the scenarios while they run
        for index in range(tabs.count()):
            if tabs.widget(index) is not self._parent.dlg.tabRun:
                tabs.setTabEnabled(index, not running)
                tabs.setTabToolTip(index, tr('Scenarios are running: wait for the end or cancel.') if running else '')
        self.progressBar.setRange(0, 100)
        self.progressBar.setValue(0)
        self.progressBar.setFormat('%p%')

    def _finished(self, outcomes):
        """Keeps the results in memory, reports the runs in the log console (the engine logs the clearance times and
        its own errors) and in a message box (all good, or the warnings and errors); the Run tab stays shown"""
        task, self.task = self.task, None
        self.progressBar.setRange(0, 100)
        outcomes = self._write(task, outcomes)             # the progress bar shows the writing
        self._set_running(False)
        errors, warnings = [], []
        for name, outcome in outcomes.items():
            if isinstance(outcome, Exception):
                message = tr('{name}: failed ({error})').format(name=name, error=outcome)
                if not isinstance(outcome, QDynaFlowError):             # errors of the engine are already logged
                    uiu.report(message, 'error')
                errors.append(message)
                self.project.add_warning(name, cfg.WARNING_BOTH, tr('The last run failed, the results are those of a '
                                                                    'previous run: {error}').format(error=outcome))
                continue
            self._parent.results[name] = outcome
            self._parent.routes[name] = outcome.routes
            if outcome.dynamic is None:
                uiu.report(tr('{name}: static assignment, max {people:,.0f} people on a section').format(
                    name=name, people=outcome.summary[cfg.s_static_max]))
            total = sum(seconds for label, seconds in outcome.timings.items() if not label.startswith(timing.INDENT))
            uiu.report('\n'.join([tr('{name}: execution times (total {total:.1f} s)').format(name=name, total=total),
                                  *(timing.INDENT + line for line in timing.report(outcome.timings))]))
            for _, text in outcome.warnings():
                message = f'{name}: {text}'
                uiu.report(message, 'warning')
                warnings.append(message)
        if not outcomes:
            uiu.report(tr('Cancelled.'), 'warning')
            warnings.append(tr('Cancelled.'))
        self._parent.update_all_tabs(exclude=self)
        self._show_end(errors, warnings)

    def _show_end(self, errors, warnings):
        """Message box at the end of the runs: all good, or the errors and warnings"""
        if errors:
            uiu.show_message(self, '\n\n'.join(errors + warnings), error=True)
        elif warnings:
            uiu.show_warning(self, tr('Done, with warnings:') + '\n\n' + '\n\n'.join(warnings))
        else:
            uiu.show_message(self, tr('All good, go to the Results tab.'))

    def _write(self, task, outcomes):
        """The results written in the main thread (PROJ is called by the writing: not from the task thread); a
        scenario whose results cannot be written is reported as failed"""
        written, count = {}, max(len(outcomes), 1)

        def show(index, name, share):                       # progress bar: writing of scenario `index`
            self.progressBar.setValue(int(100 * (index + share) / count))
            self.progressBar.setFormat(tr('Writing the results of {name} ({index}/{count})...').format(
                name=name, index=index + 1, count=count))
            QApplication.processEvents()

        for index, (name, outcome) in enumerate(outcomes.items()):
            show(index, name, 0.0)
            if not isinstance(outcome, Exception):
                try:
                    self.project.write_results(name, outcome, task.dynamic_layer, task.static_layers,
                                               progress=lambda share, i=index, n=name: show(i, n, share))
                except (OSError, ValueError) as error:
                    outcome = error
            written[name] = outcome
        self.progressBar.setValue(100)
        return written

    @staticmethod
    def _describe(scenario):
        """Parameters of a scenario (those of its scenario.json) as logged at the start of its run"""
        s = scenario.settings
        algorithm = tr(cfg.ROUTE_ALGORITHMS.get(s.route_algorithm, s.route_algorithm))
        if s.route_algorithm == 'shortest_path':
            algorithm += f' ({tr(cfg.SHORTEST_BY[s.shortest_by])})'
        elif s.route_algorithm == 'multi_paths':
            algorithm += ' (' + ' / '.join(f'{c * 100:g} %' for c in s.split_coefficients) + ')'
        step = tr('automatic') if s.auto_time_step else f'{s.time_step:g} s'
        duration = tr('automatic') if s.auto_simulation_time else uiu.format_time(s.simulation_time)
        return tr('{name}: route choice {algorithm}, time step {step}, max simulation time {time}').format(
            name=scenario.name, algorithm=algorithm, step=step, time=duration)

    def refresh_ui(self):
        """Shows the static and dynamic parameters of the scenario (an unavailable algorithm becomes the shortest
        path)"""
        super().refresh_ui()
        if self.scenario is None:
            return
        if self.scenario.settings.route_algorithm in cfg.ROUTE_ALGORITHMS_UNAVAILABLE:
            self._replace_settings(route_algorithm='shortest_path')
        self._show_static()
        self._show_dynamic()
        self._update_dynamic_button()
