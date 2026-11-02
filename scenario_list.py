# -*- coding: utf-8 -*-
"""
/***************************************************************************
 Q Dyna Flow
 UI scenarios list (side widget): selection, creation, copy, renaming, deletion
                              -------------------
    Project     :   QDynaFlow
    Version     :   0.1
    Date        :   2026-09-30
    Author      :   OpenDC
    Email       :   dmarin@open-dc.com
 ***************************************************************************/
"""
from os.path import join

from qgis.PyQt import uic, QtWidgets
from qgis.PyQt.QtCore import Qt
from qgis.PyQt.QtGui import QIcon

from . import zDeclarations as zd
from . import ui_utils as uiu
from .engine import InputDataError, Scenario
from .translation import tr

UI_PATH = join(zd.path_ui, 'scenario_list.ui')
NAME_PADDING = 24       # pixels around a scenario name in the list


class ScenarioList(QtWidgets.QWidget):
    """
    List of the scenarios of the project
    :param parent: main UI logic (`UiLogic`)
    """

    def __init__(self, parent=None):
        super().__init__()
        uic.loadUi(UI_PATH, self)

        # # Attributes:
        self._parent = parent

        # # UI widgets:
        for button, icon in ((self.pushAdd, 'add'), (self.pushCopy, 'copy'), (self.pushRename, 'rename'),
                             (self.pushRemove, 'remove')):
            button.setIcon(QIcon(zd.icons[icon]))

        # # Connect to actions:
        self.pushAdd.clicked.connect(self._add)
        self.pushCopy.clicked.connect(self._copy)
        self.pushRename.clicked.connect(self._rename)
        self.pushRemove.clicked.connect(self._remove)
        self.listScenarios.currentTextChanged.connect(self._select)

    @property
    def project(self):
        return self._parent.project

    def _ask_name(self, title, text=''):
        name = uiu.ask_text(self, title, tr('Scenario name:'), text)
        if not name:
            return None
        try:
            self.project.check_name(name)
        except InputDataError as error:
            uiu.show_message(self, str(error), error=True)
            return None
        return name

    def _add(self):
        name = self._ask_name(tr('New scenario'))
        if name:
            self.project.add(Scenario(name))
            self._parent.update_project(names=[name], current=name)

    def _copy(self):
        current = self._parent.current_name
        name = current and self._ask_name(tr('Copy scenario'), tr('{name} - copy').format(name=current))
        if name:
            self.project.copy(current, name)
            self._parent.update_project(names=[name], current=name)

    def _rename(self):
        current = self._parent.current_name
        name = current and self._ask_name(tr('Rename scenario'), current)
        if name:
            self.project.rename(current, name)
            self._parent.update_project(names=[name], current=name)

    def _remove(self):
        current = self._parent.current_name
        if current and uiu.ask_yes_no(self, tr('Delete the scenario "{name}" and its results?').format(name=current)):
            self.project.remove(current)
            self._parent.update_project(names=[], current=None)

    def _select(self, name):
        if name and name != self._parent.current_name:
            self._parent.select_scenario(name)

    def refresh_ui(self):
        """Refreshes the list from the project"""
        enabled = self.project is not None
        for button in (self.pushAdd, self.pushCopy, self.pushRename, self.pushRemove):
            button.setEnabled(enabled)
        self.listScenarios.blockSignals(True)
        self.listScenarios.clear()
        if enabled:
            self.listScenarios.addItems(list(self.project.scenarios))
            items = self.listScenarios.findItems(self._parent.current_name or '', Qt.MatchExactly)
            if items:
                self.listScenarios.setCurrentItem(items[0])
        self.listScenarios.blockSignals(False)
        self._fit_width()

    def _fit_width(self):
        """Maximum width: the longest scenario name, or the header if wider (the list is widened to it if shown)"""
        names = (self.listScenarios.item(i).text() for i in range(self.listScenarios.count()))
        text = max((self.listScenarios.fontMetrics().horizontalAdvance(name) for name in names), default=0)
        margins = self.layout().contentsMargins()
        width = max(self.layoutHeader.minimumSize().width(),
                    text + NAME_PADDING + 2 * self.listScenarios.frameWidth()
                    + self.listScenarios.verticalScrollBar().sizeHint().width()) + margins.left() + margins.right()
        if width != self.maximumWidth():
            self.setMaximumWidth(width)
            if self._parent.action_scenarios.isChecked():
                self._parent.show_scenarios(True)
