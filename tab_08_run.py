# -*- coding: utf-8 -*-
"""
/***************************************************************************
 Q Dyna Flow
 UI Run tab: dynamic assignment settings, runs of one or several scenarios in the background
                              -------------------
    Project     :   QDynaFlow
    Version     :   0.1
    Date        :   2026-09-30
    Author      :   OpenDC
    Email       :   dmarin@open-dc.com
 ***************************************************************************/
"""
from qgis.core import QgsApplication
from qgis.PyQt.QtCore import Qt
from qgis.PyQt.QtGui import QIcon
from qgis.PyQt.QtWidgets import QListWidgetItem, QProgressDialog

from .engine import config as cfg, units, QDynaFlowError
from .tab_00_base import TabBase
from .tasks import RunTask
from .translation import tr
from . import qgis_layers as ql
from . import ui_utils as uiu
from . import zDeclarations as zd


class TabRun(TabBase):
    """
    Run tab
    :param parent: main UI logic (`UiLogic`)
    """
    UI_FILE = 'tab_08_run.ui'

    def __init__(self, parent=None):
        super().__init__(parent)

        # # Attributes:
        self.task = None
        self.progress = None                # progress box of the runs

        # # UI widgets:
        for button in (self.pushRunCurrent, self.pushRunChecked):
            button.setIcon(QIcon(zd.icons['run']))
        self.pushCancel.setIcon(QIcon(zd.icons['cancel']))

        # # Connect to actions:
        for spin in (self.spinTimeStep, self.spinSimulationTime, self.spinStuck, self.spinVehicleLength):
            spin.editingFinished.connect(self._update_settings)
        self.lineLos.editingFinished.connect(self._update_settings)
        for check in (self.checkDensity, self.checkSmooth, self.checkOffset):
            check.toggled.connect(self._update_settings)
        self.pushRunCurrent.clicked.connect(lambda: self._run([self.scenario.name]))
        self.pushRunChecked.clicked.connect(lambda: self._run(self._checked()))
        self.pushCancel.clicked.connect(self._cancel)
        self.checkStaticOnly.toggled.connect(lambda checked: self.checkDynamicLayer.setEnabled(not checked))

    def _update_settings(self):
        try:
            los = tuple(float(v) for v in self.lineLos.text().replace(';', ',').split(',') if v.strip())
        except ValueError:
            los = ()
        if len(los) != 6:
            uiu.show_message(self, tr('Levels of service: the 6 upper densities of A to F, separated by commas.'),
                             error=True)
            los = self.scenario.settings.los_steps
        settings = self.scenario.settings.replace(
            time_step=self.spinTimeStep.value(), simulation_time=self.spinSimulationTime.value() * 60,
            los_steps=los, stuck_steps=self.spinStuck.value(), density_dependent=self.checkDensity.isChecked(),
            smooth_profiles=self.checkSmooth.isChecked(), offset_walk_time=self.checkOffset.isChecked(),
            vehicle_length=self.spinVehicleLength.value())
        if settings != self.scenario.settings:
            rebuild = settings.vehicle_length != self.scenario.settings.vehicle_length and \
                self.scenario.network is not None
            self.scenario.settings = settings
            self.save()
            if rebuild:                     # the max density of cars sections depends on the vehicle length
                try:
                    self.scenario.load_sources(self.project.layers_folder, self.project.crs)
                except (QDynaFlowError, OSError, KeyError, ValueError) as error:
                    uiu.show_message(self, tr('Network not valid: {error}').format(error=error), error=True)

    def _checked(self):
        items = (self.listScenarios.item(i) for i in range(self.listScenarios.count()))
        return [item.text() for item in items if item.checkState() == Qt.Checked]

    # # Runs ----------------------------------------------------------------
    def _run(self, names):
        if not names:
            uiu.show_message(self, tr('Check the scenarios to run.'), error=True)
            return
        for name in names:                  # the result files are rewritten
            for path in self.project.result_files(name):
                ql.remove_file_layers(path)
        self.task = RunTask(self.project, names, self.checkDynamicLayer.isChecked(), not self.checkStaticOnly.isChecked())
        self.task.progressChanged.connect(lambda value: self.progressBar.setValue(int(value)))
        self.task.progressChanged.connect(lambda value: self._show_progress(names, value))
        self.task.done.connect(self._finished)
        self._set_running(True)
        uiu.set_status(self.labelStatus, tr('Running {names}...').format(names=', '.join(names)))
        self.progress = QProgressDialog('', tr('Cancel'), 0, 0, self)         # busy bar: one scenario takes long
        self.progress.setWindowTitle(zd.app_name)
        self.progress.setWindowModality(Qt.WindowModal)
        self.progress.setMinimumDuration(0)
        self.progress.canceled.connect(self._cancel)
        self._show_progress(names, 0)
        self.progress.show()
        QgsApplication.taskManager().addTask(self.task)

    def _show_progress(self, names, value):
        """Scenario running, from the progress of the task (one step per scenario)"""
        if self.progress is not None:
            index = min(int(round(value * len(names) / 100)), len(names) - 1)
            self.progress.setLabelText(tr('Running {name} ({index}/{count})...').format(
                name=names[index], index=index + 1, count=len(names)))

    def _cancel(self):
        """The runs stop after the scenario running"""
        if self.task is not None:
            self.task.cancel()
            uiu.set_status(self.labelStatus, tr('Stopping after the scenario running...'), 'warning')

    def _set_running(self, running):
        for widget in (self.groupSettings, self.pushRunCurrent, self.pushRunChecked, self._parent.scenario_list):
            widget.setEnabled(not running)
        self.pushCancel.setEnabled(running)
        self.progressBar.setValue(0)

    def _finished(self, outcomes):
        """Keeps the results in memory, reports the runs and shows the results tab"""
        self.task = None
        if self.progress is not None:
            self.progress.canceled.disconnect(self._cancel)
            self.progress.close()
            self.progress = None
        self._set_running(False)
        lines, failed, warned = [], False, False
        for name, outcome in outcomes.items():
            if isinstance(outcome, Exception):
                failed = True
                lines.append(tr('{name}: failed ({error})').format(name=name, error=outcome))
                continue
            self._parent.results[name] = outcome
            self._parent.routes[name] = outcome.routes
            lines.append(tr('{name}: clearance time {time}').format(
                name=name, time=uiu.format_time(outcome.dynamic.clearance_time)) if outcome.dynamic is not None else
                tr('{name}: static assignment, max {people:,.0f} people on a section').format(
                    name=name, people=outcome.summary['static_max']))
            routes = outcome.routes
            if routes.not_assigned:
                warned = True
                lines.append(tr('{name}: {people:,.0f} people not assigned: {no_route} OD pairs without route, '
                                '{same_od} with the same origin and destination (see the log)').format(
                    name=name, people=routes.not_assigned, no_route=len(routes.no_route),
                    same_od=len(routes.same_od)))
        uiu.set_status(self.labelStatus, '\n'.join(lines) or tr('Cancelled.'),
                       'error' if failed else 'warning' if warned else 'ok')
        self._parent.update_all_tabs(exclude=self)
        if outcomes and not failed:
            self._parent.show_results(list(outcomes)[-1])

    def _reset_ui(self):
        self.listScenarios.clear()

    def refresh_ui(self):
        """Shows the settings of the scenario and the list of the scenarios to run"""
        super().refresh_ui()
        if self.scenario is None:
            return
        checked = set(self._checked()) or {self.scenario.name}
        self.listScenarios.clear()
        for name in uiu.sorted_names(self.project.scenarios):
            item = QListWidgetItem(name)
            item.setFlags(item.flags() | Qt.ItemIsUserCheckable)
            item.setCheckState(Qt.Checked if name in checked else Qt.Unchecked)
            self.listScenarios.addItem(item)
        s = self.scenario.settings
        widgets = (self.spinTimeStep, self.spinSimulationTime, self.spinStuck, self.lineLos, self.checkDensity,
                   self.checkSmooth, self.checkOffset, self.spinVehicleLength)
        for widget in widgets:
            widget.blockSignals(True)
        self.spinTimeStep.setValue(s.time_step)
        self.spinSimulationTime.setValue(s.simulation_time / 60)
        self.spinStuck.setValue(s.stuck_steps)
        self.lineLos.setText(', '.join(f'{v:g}' for v in s.los_steps))
        self.checkDensity.setChecked(s.density_dependent)
        self.checkSmooth.setChecked(s.smooth_profiles)
        self.checkOffset.setChecked(s.offset_walk_time)
        self.spinVehicleLength.setValue(s.vehicle_length)
        for widget in widgets:
            widget.blockSignals(False)
        self.labelLos.setText(tr('Levels of service A to F ({unit}):').format(
            unit=units.unit_text(cfg.f_density, self.scenario.type)))
        for widget in (self.labelVehicleLength, self.spinVehicleLength):
            widget.setVisible(units.base_type(self.scenario.type) == cfg.k_cars)
        self.checkDensity.setEnabled(self.scenario.flow_density is not None or s.density_dependent)
