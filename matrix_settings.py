# -*- coding: utf-8 -*-
"""
/***************************************************************************
 QDynaFlow
 "Matrix settings" dialog (menu Settings): format of the OD matrix and OD profiles files
                              -------------------
    Project     :   QDynaFlow
    Version     :   0.1
    Date        :   2026-12-08
    Author      :   OpenDC
    Email       :   dmarin@open-dc.com
 ***************************************************************************/
"""
from os.path import join

from qgis.PyQt import uic, QtWidgets

from . import plugin_settings
from .engine import config as cfg
from . import ui_config as uicfg

UI_PATH = join(uicfg.path_ui, 'matrix_settings.ui')
SETTING = 'matrix_csv_below'


def apply_settings():
    """The engine writes and converts the OD matrix files according to the setting (plugin start, dialog accepted)"""
    cfg.MATRIX_CSV_BELOW = int(plugin_settings.get(SETTING))


class MatrixSettings(QtWidgets.QDialog):
    """
    Matrix settings: below this number of OD pairs the OD matrix and the OD profiles of a scenario are CSV files, from
    it on Parquet files. The files of a scenario are converted when the scenario is opened.
    :param parent: main UI logic (`UiLogic`)
    """

    def __init__(self, parent=None):
        super().__init__(parent.dlg)
        uic.loadUi(UI_PATH, self)
        from . import ui_utils as _uiu
        _uiu.cancel_icons(self)
        self.spinCsvBelow.setValue(int(plugin_settings.get(SETTING)))

    def accept(self):
        plugin_settings.set(SETTING, self.spinCsvBelow.value())
        apply_settings()
        super().accept()
