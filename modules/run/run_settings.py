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
from qgis.PyQt.QtGui import QIcon

from ...engine import config as cfg, units
from ...help_dialog import HelpDialog
from ...translation import tr
from ... import ui_utils as uiu
from ... import ui_config as uicfg

UI_PATH = join(dirname(__file__), 'run_settings.ui')


class RunSettings(QtWidgets.QDialog):
    """
    Advanced settings of the dynamic assignment: levels of service, steps before the network is blocked, speeds and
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
        cars = units.base_type(scenario.type) == cfg.k_cars
        for widget in (self.labelVehicleLength, self.spinVehicleLength):
            widget.setVisible(cars)

        self.adjustSize()

        # # Connect to actions:
        self.toolHelp.clicked.connect(lambda: HelpDialog.show_topic(self, 'run_dynamic_settings',
                                                                    tr('Advanced settings of the dynamic assignment')))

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
        self.settings = self.scenario.settings.replace(
            los_steps=los, stuck_steps=self.spinStuck.value(), density_dependent=self.checkDensity.isChecked(),
            smooth_profiles=self.checkSmooth.isChecked(), offset_walk_time=self.checkOffset.isChecked(),
            vehicle_length=self.spinVehicleLength.value())
        super().accept()
