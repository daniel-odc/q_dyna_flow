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
from qgis.PyQt.QtCore import QEvent, Qt
from qgis.PyQt.QtGui import QIcon

from . import ui_config as uicfg
from . import ui_utils as uiu
from .engine import InputDataError
from .translation import tr

UI_PATH = join(uicfg.path_ui, 'scenario_list.ui')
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
        self.multiple = False               # tick box per scenario (Run tab: run multiple scenarios)
        self._checked = set()               # names ticked

        # # UI widgets:
        for button, icon in ((self.pushAdd, 'add'), (self.pushCopy, 'copy'), (self.pushRename, 'rename'),
                             (self.pushRemove, 'remove')):
            button.setIcon(QIcon(uicfg.icons[icon]))

        # # Connect to actions:
        self.pushAdd.clicked.connect(self._add)
        self.pushCopy.clicked.connect(self._copy)
        self.pushRename.clicked.connect(self._rename)
        self.pushRemove.clicked.connect(self._remove)
        self.listScenarios.currentTextChanged.connect(self._select)
        self.listScenarios.setContextMenuPolicy(Qt.PreventContextMenu)     # the right button opens the menu below,
        self.listScenarios.viewport().installEventFilter(self)              # without selecting the scenario
        self.listScenarios.itemChanged.connect(self._item_ticked)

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
        self._parent.new_scenario()

    def _copy(self):
        if self._parent.current_name:
            self._parent.new_scenario(self._parent.current_name)

    def _rename(self):
        current = self._parent.current_name
        name = current and self._ask_name(tr('Rename scenario'), current)
        if name:
            try:
                self._parent.rename_scenario(current, name)
            except OSError as error:
                uiu.show_message(self, tr('Scenario not renamed: {error}').format(error=error), error=True)

    def _remove(self):
        current = self._parent.current_name
        if current and uiu.ask_yes_no(self, tr('Delete the scenario "{name}" and its results?').format(name=current)):
            self.project.remove(current)
            self._parent.update_project(names=[], current=None)

    def eventFilter(self, source, event):
        """Right-click on a scenario: its menu, without the selection of the scenario (the current one stays)"""
        if source is self.listScenarios.viewport() and hasattr(event, 'button') and event.button() == Qt.RightButton                 and event.type() in (QEvent.MouseButtonPress, QEvent.MouseButtonRelease, QEvent.MouseButtonDblClick):
            if event.type() == QEvent.MouseButtonPress:
                self._menu(event.pos())
            return True
        return super().eventFilter(source, event)

    def _menu(self, position):
        """Right-click on a scenario: move it up or down in the list"""
        item = self.listScenarios.itemAt(position)
        if item is None or self.project is None:
            return
        names = self.project.ordered_names()
        index = names.index(item.text()) if item.text() in names else -1
        menu = QtWidgets.QMenu(self)
        up = menu.addAction(self.style().standardIcon(QtWidgets.QStyle.SP_ArrowUp), tr('Move up'))
        down = menu.addAction(self.style().standardIcon(QtWidgets.QStyle.SP_ArrowDown), tr('Move down'))
        up.setEnabled(index > 0)
        down.setEnabled(0 <= index < len(names) - 1)
        chosen = menu.exec_(self.listScenarios.viewport().mapToGlobal(position))
        if chosen is not None:
            self.move(item.text(), -1 if chosen is up else 1)

    def move(self, name, step):
        """Scenario moved up (-1) or down (1) in the list (the order is saved in the project)"""
        try:
            self.project.move(name, step)
        except OSError as error:
            uiu.show_message(self, tr('Order not saved: {error}').format(error=error), error=True)
        self.refresh_ui()
        self.listScenarios.scrollToItem(self.listScenarios.currentItem())

    def _select(self, name):
        if name and name != self._parent.current_name:
            self._parent.select_scenario(name)

    def set_multiple(self, multiple):
        """Tick box per scenario (the current scenario ticked at first) or not"""
        self.multiple = multiple
        if multiple and not self._checked:
            self._checked = {self._parent.current_name} if self._parent.current_name else set()
        self.refresh_ui()

    def checked(self):
        """Names of the scenarios ticked (in the list order)"""
        names = (self.listScenarios.item(i) for i in range(self.listScenarios.count()))
        return [item.text() for item in names if item.checkState() == Qt.Checked]

    def _item_ticked(self, item):
        if self.multiple:
            (self._checked.add if item.checkState() == Qt.Checked else self._checked.discard)(item.text())

    def refresh_ui(self):
        """Refreshes the list from the project"""
        enabled = self.project is not None
        uiu.set_enabled((self.pushAdd, self.pushCopy, self.pushRename, self.pushRemove), enabled,
                        tr('No project open: create or open one (Project tab).'))
        self.listScenarios.blockSignals(True)
        self.listScenarios.clear()
        if enabled:
            self.listScenarios.addItems(self.project.ordered_names())
            self._checked &= set(self.project.scenarios)
            for i in range(self.listScenarios.count()):
                item = self.listScenarios.item(i)
                if self.multiple:
                    item.setFlags(item.flags() | Qt.ItemIsUserCheckable)
                    item.setCheckState(Qt.Checked if item.text() in self._checked else Qt.Unchecked)
            items = self.listScenarios.findItems(self._parent.current_name or '', Qt.MatchExactly)
            if items:
                self.listScenarios.setCurrentItem(items[0])
        self.listScenarios.blockSignals(False)
        self._fit_width()

    def _fit_width(self):
        """Maximum width: the longest scenario name, or the header if wider (the list is widened to it if shown)"""
        names = (self.listScenarios.item(i).text() for i in range(self.listScenarios.count()))
        text = max((self.listScenarios.fontMetrics().horizontalAdvance(name) for name in names), default=0)
        text += 20 if self.multiple else 0                  # tick boxes
        margins = self.layout().contentsMargins()
        width = max(self.layoutHeader.minimumSize().width(),
                    text + NAME_PADDING + 2 * self.listScenarios.frameWidth()
                    + self.listScenarios.verticalScrollBar().sizeHint().width()) + margins.left() + margins.right()
        if width != self.maximumWidth():
            self.setMaximumWidth(width)
            if self._parent.action_scenarios.isChecked():
                self._parent.show_scenarios(True)
