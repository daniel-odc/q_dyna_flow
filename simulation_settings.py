# -*- coding: utf-8 -*-
"""
/***************************************************************************
 Q Dyna Flow
 "Simulation settings" dialog (menu Settings): run settings of the current scenario
                              -------------------
    Project     :   QDynaFlow
    Version     :   0.1
    Date        :   2026-11-04
    Author      :   OpenDC
    Email       :   dmarin@open-dc.com
 ***************************************************************************/
"""
from os.path import join

from qgis.PyQt import uic, QtWidgets

from .translation import tr
from . import ui_config as uicfg

UI_PATH = join(uicfg.path_ui, 'simulation_settings.ui')


class SimulationSettings(QtWidgets.QDialog):
    """
    Simulation settings of the current scenario (node tolerance for now)
    :param parent: main UI logic (`UiLogic`), with a current scenario
    """

    def __init__(self, parent=None):
        super().__init__(parent.dlg)
        uic.loadUi(UI_PATH, self)
        from . import ui_utils as _uiu
        _uiu.cancel_icons(self)
        self._parent = parent
        scenario = parent.current_scenario
        self.labelScenario.setText(tr('Scenario: {name}').format(name=scenario.name))
        self.spinTolerance.setValue(scenario.settings.node_tolerance)

    def accept(self):
        """Saves the settings in the scenario; the network is built again if the node tolerance changed"""
        scenario = self._parent.current_scenario
        settings = scenario.settings.replace(node_tolerance=self.spinTolerance.value())
        if settings != scenario.settings:
            scenario.settings = settings
            scenario.network = None
            self._parent.update_project(names=[scenario.name])
        super().accept()
