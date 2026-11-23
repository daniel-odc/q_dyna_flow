# -*- coding: utf-8 -*-
"""
/***************************************************************************
 Q Dyna Flow
 "Settings" dialog of the Run tab: advanced settings of the dynamic assignment of the current scenario
                              -------------------
    Project     :   QDynaFlow
    Version     :   0.1
    Date        :   2026-11-13
    Author      :   OpenDC
    Email       :   dmarin@open-dc.com
 ***************************************************************************/
"""
from os.path import dirname, join

from qgis.PyQt import uic, QtWidgets
from qgis.PyQt.QtCore import QRegularExpression
from qgis.PyQt.QtGui import QIcon, QRegularExpressionValidator

from ...engine import config as cfg, QDynaFlowError, time_settings, units
from ...help_dialog import HelpDialog
from ...translation import tr
from ... import ui_utils as uiu
from ... import ui_config as uicfg

UI_PATH = join(dirname(__file__), 'run_settings.ui')
MIN_TIME_STEP = 0.1                 # s: the shortest time step that can be set by hand (the automatic one is 1 s at least)
DURATION = QRegularExpression(r'^\d+:\d{1,2}:\d{1,2}([.,]\d{1,3})?$')


def format_duration(value, milliseconds=False):
    """'H:mm:ss' or 'H:mm:ss.zzz' of a number of seconds (hours without limit)"""
    total = int(round(value * 1000))
    seconds, millis = divmod(total, 1000)
    text = f'{seconds // 3600}:{seconds // 60 % 60:02d}:{seconds % 60:02d}'
    return f'{text}.{millis:03d}' if milliseconds else text


def parse_duration(text):
    """Seconds of 'H:mm:ss' or 'H:mm:ss.zzz' (None if it is not one)"""
    if not DURATION.match(text.strip()).hasMatch():
        return None
    hours, minutes, seconds = text.strip().replace(',', '.').split(':')
    return int(hours) * 3600 + int(minutes) * 60 + float(seconds)


class RunSettings(QtWidgets.QDialog):
    """
    Advanced settings of the dynamic assignment: simulation time step and max simulation time (automatic, or set by hand),
    levels of service, steps before the network is blocked, speeds and
    flow rates depending on the density, smoothing of the profiles, profiles given as arrivals, vehicle length (cars).
    Once accepted, `settings` holds the new settings (the scenario is not changed: the Run tab saves them)
    :param parent: widget
    :param scenario: current scenario
    """

    def __init__(self, parent, scenario):
        super().__init__(parent)
        uic.loadUi(UI_PATH, self)
        from ... import ui_utils as _uiu
        _uiu.cancel_icons(self)
        self.scenario = scenario
        self.settings = scenario.settings
        s = scenario.settings

        # # UI widgets:
        self.toolHelp.setIcon(QIcon(uicfg.icons['help']))
        self.labelScenario.setText(tr('Scenario: {name}').format(name=scenario.name))
        self.lineLos.setText(', '.join(f'{v:g}' for v in s.los_steps))
        self.labelLos.setText(tr('Levels of service A to F ({unit}):').format(
            unit=units.unit_text(cfg.f_density, scenario.type)))
        self.spinStuck.setValue(s.stuck_steps)
        self.checkDensity.setChecked(s.density_dependent)
        uiu.set_enabled([self.checkDensity], scenario.flow_density is not None or s.density_dependent,
                        tr('The scenario has no flow / density curves.'))
        self.checkSmooth.setChecked(s.smooth_profiles)
        self.checkOffset.setChecked(s.offset_walk_time)
        self.spinVehicleLength.setValue(s.vehicle_length)
        for edit in (self.timeStep, self.timeMax):
            edit.setValidator(QRegularExpressionValidator(DURATION, edit))
        self.timeStep.setText(format_duration(s.time_step, True))
        self.timeMax.setText(format_duration(s.simulation_time))
        self._routes = None                         # routes computed for the default buttons (once)
        for button in (self.pushDefaultStep, self.pushDefaultTime):
            button.setIcon(QIcon(uicfg.icons['refresh']))
        self.pushDefaultStep.clicked.connect(lambda: self._default('step'))
        self.pushDefaultTime.clicked.connect(lambda: self._default('time'))
        self._time_step, self._max_time = s.time_step, s.simulation_time        # (kept if the edit is not changed)
        self.checkAutoStep.setChecked(s.auto_time_step)
        self.checkAutoTime.setChecked(s.auto_simulation_time)
        self.spinRatio.setValue(s.simulation_time_ratio)
        self.checkAutoStep.toggled.connect(self._auto_changed)
        self.checkAutoTime.toggled.connect(self._auto_changed)
        self._auto_changed()
        cars = units.base_type(scenario.type) == cfg.k_cars
        for widget in (self.labelVehicleLength, self.spinVehicleLength):
            widget.setVisible(cars)

        self.adjustSize()

        # # Connect to actions:
        self.toolHelp.clicked.connect(lambda: HelpDialog.show_topic(self, 'run_dynamic_settings',
                                                                    tr('Advanced settings of the dynamic assignment')))

    def _entered(self):
        """(time step, max simulation time) of the edits in seconds (None for one that is not a duration)"""
        return parse_duration(self.timeStep.text()), parse_duration(self.timeMax.text())

    def _default(self, which):
        """The time step or the max simulation time back to the automatic one, shown with the values computed now from the
        routes and the demand profiles (the rules of ``engine/time_settings.py``) and ticked Automatic"""
        step, duration = self._entered()
        try:
            with uiu.busy(self, tr('Computing from the routes...')):
                if self._routes is None:
                    self._routes = self.scenario.route_choice()
                settings = self.scenario.settings.replace(
                    auto_time_step=which == 'step' or self.checkAutoStep.isChecked(),
                    auto_simulation_time=which == 'time' or self.checkAutoTime.isChecked(),
                    simulation_time_ratio=self.spinRatio.value(),
                    time_step=step if step else self.settings.time_step, simulation_time=duration or self.settings.simulation_time)
                computed, info = time_settings.automatic_settings(self._routes, self.scenario.demand, settings)
        except (QDynaFlowError, OSError, KeyError, ValueError) as error:
            uiu.show_message(self, tr('The default cannot be computed: {error}').format(error=error), error=True)
            return
        if which == 'step':
            self.timeStep.setText(format_duration(computed.time_step, True))
            self._time_step = computed.time_step
            self.checkAutoStep.setChecked(True)
        else:
            self.timeMax.setText(format_duration(computed.simulation_time))
            self._max_time = computed.simulation_time
            self.checkAutoTime.setChecked(True)
        uiu.report(time_settings.describe(info, computed), 'ok')

    def _auto_changed(self):
        """Automatic values: their edits show the value of the last run and cannot be edited (the ratio is for the max time)"""
        self.timeStep.setEnabled(not self.checkAutoStep.isChecked())
        self.timeMax.setEnabled(not self.checkAutoTime.isChecked())
        self.pushDefaultStep.setEnabled(True)
        self.pushDefaultTime.setEnabled(True)
        self.spinRatio.setEnabled(self.checkAutoTime.isChecked())
        self.labelRatio.setEnabled(self.checkAutoTime.isChecked())

    def accept(self):
        """The settings checked and kept in `settings`"""
        try:
            los = tuple(float(v) for v in self.lineLos.text().replace(';', ',').split(',') if v.strip())
        except ValueError:
            los = ()
        if len(los) != 6:
            uiu.show_message(self, tr('Levels of service: the 6 upper densities of A to F, separated by commas.'),
                             error=True)
            return
        step, duration = self._entered()
        if (step is None and not self.checkAutoStep.isChecked()) or (duration is None and not self.checkAutoTime.isChecked()):
            uiu.show_message(self, tr('The time step and the max simulation time are hours:minutes:seconds (H:mm:ss).'),
                             error=True)
            return
        self.settings = self.scenario.settings.replace(
            los_steps=los, stuck_steps=self.spinStuck.value(), density_dependent=self.checkDensity.isChecked(),
            smooth_profiles=self.checkSmooth.isChecked(), offset_walk_time=self.checkOffset.isChecked(),
            vehicle_length=self.spinVehicleLength.value(), auto_time_step=self.checkAutoStep.isChecked(),
            auto_simulation_time=self.checkAutoTime.isChecked(), simulation_time_ratio=self.spinRatio.value(),
            # the values of the last run are kept unless they were edited (the edits are in milliseconds)
            time_step=max(step, MIN_TIME_STEP) if not self.checkAutoStep.isChecked() else self._time_step,
            simulation_time=max(duration, 1.0) if not self.checkAutoTime.isChecked() else self._max_time)
        super().accept()
