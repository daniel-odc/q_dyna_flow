# -*- coding: utf-8 -*-
"""
/***************************************************************************
 Q Dyna Flow
 Video settings (Results tab, animated outputs): video speed
                              -------------------
    Project     :   QDynaFlow
    Version     :   0.1
    Date        :   2026-11-16
    Author      :   OpenDC
    Email       :   dmarin@open-dc.com
 ***************************************************************************/
"""
from os.path import join

from qgis.PyQt import uic, QtWidgets
from qgis.PyQt.QtCore import QTime

from .results_widgets import LABEL_POSITIONS
from .translation import tr
from . import plugin_settings
from . import zDeclarations as zd

UI_PATH = join(zd.path_ui, 'video_settings.ui')


class VideoSettings(QtWidgets.QDialog):
    """
    Video settings: `video_speed`, the time steps shown per second (a step every 1 / video speed seconds),
    `video_start_time` (the time label of the map shows the simulation time from it) and `video_label_position`
    :param parent: widget the dialog belongs to
    """

    def __init__(self, parent=None):
        super().__init__(parent)
        uic.loadUi(UI_PATH, self)
        self.spinSpeed.setValue(float(plugin_settings.get('video_speed')))
        start = int(plugin_settings.get('video_start_time'))
        self.timeStart.setTime(QTime(start // 3600 % 24, start // 60 % 60, start % 60))
        for key, text in LABEL_POSITIONS:
            self.comboPosition.addItem(tr(text), key)
        self.comboPosition.setCurrentIndex(max(self.comboPosition.findData(plugin_settings.get('video_label_position')), 0))

    def accept(self):
        plugin_settings.set('video_speed', self.spinSpeed.value())
        plugin_settings.set('video_start_time', QTime(0, 0).secsTo(self.timeStart.time()))
        plugin_settings.set('video_label_position', self.comboPosition.currentData())
        super().accept()
