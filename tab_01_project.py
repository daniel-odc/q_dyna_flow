# -*- coding: utf-8 -*-
"""
/***************************************************************************
 Q Dyna Flow
 UI Project tab: creation, opening, SENSE import, project information
                              -------------------
    Project     :   QDynaFlow
    Version     :   0.1
    Date        :   2026-09-30
    Author      :   OpenDC
    Email       :   dmarin@open-dc.com
 ***************************************************************************/
"""
from .tab_00_base import TabBase


class TabProject(TabBase):
    """
    Project tab
    :param parent: main UI logic (`UiLogic`)
    """
    UI_FILE = 'tab_01_project.ui'

    def __init__(self, parent=None):
        super().__init__(parent)

        # # Connect to actions:
        self.pushNew.clicked.connect(self._parent.new_project)
        self.pushOpen.clicked.connect(self._parent.open_project)
        self.pushImport.clicked.connect(self._parent.import_sense_project)
        self.lineName.editingFinished.connect(self._update_project)
        self.lineClient.editingFinished.connect(self._update_project)
        self.textDescription.textChanged.connect(self._update_project)

    def _reset_ui(self):
        self.labelFolder.setText('...')
        for widget in (self.lineName, self.lineClient, self.textDescription):
            widget.blockSignals(True)
            widget.clear()
            widget.blockSignals(False)
        self.labelInfo.setText('')

    def _update_project(self):
        project = self.project
        values = (self.lineName.text(), self.lineClient.text(), self.textDescription.toPlainText())
        if project is not None and values != (project.name, project.client, project.description):
            project.name, project.client, project.description = values
            self._parent.update_project(names=[])

    def refresh_ui(self):
        """Refreshes the UI once the project has been updated externally"""
        for widget in (self.lineName, self.lineClient, self.textDescription):
            widget.setEnabled(self.project is not None)
        if self.project is None:
            self._reset_ui()
            return
        p = self.project
        self.labelFolder.setText(str(p.folder))
        for widget, value in ((self.lineName, p.name), (self.lineClient, p.client)):
            if widget.text() != value:
                widget.setText(value)
        if self.textDescription.toPlainText() != p.description:
            self.textDescription.blockSignals(True)
            self.textDescription.setPlainText(p.description)
            self.textDescription.blockSignals(False)
        self.labelInfo.setText(f'{len(p.scenarios)} scenario(s). Select a scenario in the list to edit it.')
