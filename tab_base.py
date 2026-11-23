# -*- coding: utf-8 -*-
"""
/***************************************************************************
 Q Dyna Flow
 Base class of the tab sub widgets
                              -------------------
    Project     :   QDynaFlow
    Version     :   0.1
    Date        :   2026-09-30
    Author      :   OpenDC
    Email       :   dmarin@open-dc.com
 ***************************************************************************/
"""
import inspect
from pathlib import Path

from qgis.PyQt import uic, QtWidgets

from .translation import tr
from . import ui_utils as uiu
from . import ui_config as uicfg


class TabBase(QtWidgets.QWidget):
    """
    Tab sub widget: loads its .ui file (UI_FILE: a name in the folder of the class) and gives access to the
    project and the current scenario. Subclasses define UI_FILE and implement `refresh_ui` (and `_reset_ui`).
    :param parent: main UI logic (`UiLogic`)
    """
    UI_FILE = None

    def __init__(self, parent=None):
        super().__init__()
        uic.loadUi(str(Path(inspect.getfile(type(self))).parent / self.UI_FILE), self)
        uiu.cancel_icons(self)
        uiu.shrink_buttons(self)
        self._parent = parent

    @property
    def iface(self):
        return self._parent.iface

    @property
    def project(self):
        return self._parent.project

    @property
    def scenario(self):
        """Current scenario (None if no project or no scenario)"""
        return self._parent.current_scenario

    def save(self):
        """Saves the current scenario after a change made in the tab"""
        if self.scenario is not None:
            self._parent.update_project(names=[self.scenario.name], refresh=False)

    def _reset_ui(self):
        pass

    def refresh_ui(self):
        """Refreshes the UI once the project / scenario has been updated externally"""
        uiu.set_enabled([self], self.scenario is not None, tr('No scenario selected: create or select one in the list.'))
        if self.scenario is None:
            self._reset_ui()
