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
from os.path import dirname, join

from qgis.PyQt import uic, QtWidgets
from qgis.PyQt.QtCore import QTime

from .results_widgets import LABEL_POSITIONS
from ...translation import tr
from ... import ui_config as uicfg

UI_PATH = join(dirname(__file__), 'video_settings.ui')


class VideoSettings(QtWidgets.QDialog):
    """
    Video settings of a scenario: `video_speed`, the time steps shown per second (a step every 1 / video speed seconds),
    `video_start_time` (the time label of the map shows the simulation time from it), `video_label_position` and
    `video_dots` (dots moving along the links).
    `changes` is the dict of the settings once accepted (the caller saves them in the scenario)
    :param parent: widget the dialog belongs to
    :param settings: :class:`~q_dyna_flow.engine.config.Settings` of the scenario
    """

    def __init__(self, parent=None, settings=None):
        super().__init__(parent)
        uic.loadUi(UI_PATH, self)
        from ... import ui_utils as _uiu
        _uiu.cancel_icons(self)
        self.changes = {}
        self.spinSpeed.setValue(float(settings.video_speed))
        start = int(settings.video_start_time)
        self.timeStart.setTime(QTime(start // 3600 % 24, start // 60 % 60, start % 60))
        for key, text in LABEL_POSITIONS:
            self.comboPosition.addItem(tr(text), key)
        self.comboPosition.setCurrentIndex(max(self.comboPosition.findData(settings.video_label_position), 0))
        self.checkDots.setChecked(bool(settings.video_dots))

    def accept(self):
        self.changes = {'video_speed': self.spinSpeed.value(),
                        'video_start_time': QTime(0, 0).secsTo(self.timeStart.time()),
                        'video_label_position': self.comboPosition.currentData(),
                        'video_dots': self.checkDots.isChecked()}
        super().accept()
