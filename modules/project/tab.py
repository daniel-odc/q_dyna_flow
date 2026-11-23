# -*- coding: utf-8 -*-
"""
/***************************************************************************
 Q Dyna Flow
 UI Project tab: project information, "New project" frame (opened from the Project menu)
                              -------------------
    Project     :   QDynaFlow
    Version     :   0.1
    Date        :   2026-09-30
    Author      :   OpenDC
    Email       :   dmarin@open-dc.com
 ***************************************************************************/
"""
from qgis.core import QgsCoordinateReferenceSystem, QgsProject
from qgis.PyQt.QtCore import QLocale

from ...engine import config as cfg
from ...tab_base import TabBase
from ...translation import tr
from ... import ui_utils as uiu


def default_crs():
    """CRS of the QGIS project if projected, else official CRS of the country of the regional settings (Windows,
    not QGIS), else cfg.DEFAULT_CRS"""
    crs = QgsProject.instance().crs()
    if crs.isValid() and not crs.isGeographic():
        return crs
    country = QLocale.system().name().partition('_')[2]         # 'fr_FR' -> 'FR'
    return QgsCoordinateReferenceSystem(cfg.OFFICIAL_CRS.get(country, cfg.DEFAULT_CRS))


class TabProject(TabBase):
    """
    Project tab
    :param parent: main UI logic (`UiLogic`)
    """
    UI_FILE = 'tab_project.ui'

    def __init__(self, parent=None):
        super().__init__(parent)

        # # UI widgets: "New project" frame hidden until opened
        self.groupNew.hide()

        # # Connect to actions:
        self.pushNewFolder.clicked.connect(self._select_new_folder)
        self.pushCreate.clicked.connect(self._create_project)
        self.pushCancel.clicked.connect(self.groupNew.hide)
        self.lineName.editingFinished.connect(self._update_project)
        self.lineClient.editingFinished.connect(self._update_project)
        self.textDescription.textChanged.connect(self._update_project)

    # # New project frame -------------------------------------------------------
    def show_new_project(self):
        """Opens the "New project" frame with the default CRS"""
        self.widgetNewCrs.setCrs(default_crs())
        self.lineNewName.clear()
        self.lineNewFolder.clear()
        self.groupNew.show()

    def _select_new_folder(self):
        folder = uiu.select_folder(self, tr('Folder of the new project (empty folder)'))
        if folder:
            self.lineNewFolder.setText(folder)

    def _create_project(self):
        crs = self.widgetNewCrs.crs()
        if not crs.isValid() or not self.lineNewFolder.text():
            uiu.show_message(self, tr('Select the CRS and the folder of the project.'), error=True)
            return
        if self._parent.create_project(self.lineNewFolder.text(), self.lineNewName.text().strip(), crs.authid()):
            self.groupNew.hide()

    # # Project information -----------------------------------------------------
    def _reset_ui(self):
        for label in (self.labelFolder, self.labelCrs):
            label.setText('')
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
        uiu.set_enabled((self.lineName, self.lineClient, self.textDescription), self.project is not None,
                        tr('No project open: create or open one (Project tab).'))
        if self.project is None:
            self._reset_ui()
            return
        p = self.project
        self.labelFolder.setText(str(p.folder))
        self.labelCrs.setText(QgsCoordinateReferenceSystem(p.crs).userFriendlyIdentifier() if p.crs else '')
        for widget, value in ((self.lineName, p.name), (self.lineClient, p.client)):
            if widget.text() != value:
                widget.setText(value)
        if self.textDescription.toPlainText() != p.description:
            self.textDescription.blockSignals(True)
            self.textDescription.setPlainText(p.description)
            self.textDescription.blockSignals(False)
        self.labelInfo.setText(tr('{count} scenario(s). Select a scenario in the list to edit it.').format(
            count=len(p.scenarios)))
