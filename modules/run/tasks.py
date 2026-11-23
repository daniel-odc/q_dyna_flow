# -*- coding: utf-8 -*-
"""
/***************************************************************************
 Q Dyna Flow
 Background runs of scenarios (QGIS task manager)
                              -------------------
    Project     :   QDynaFlow
    Version     :   0.1
    Date        :   2026-09-30
    Author      :   OpenDC
    Email       :   dmarin@open-dc.com
 ***************************************************************************/
"""
from qgis.core import QgsTask
from qgis.PyQt.QtCore import pyqtSignal

from ... import ui_config as uicfg


class RunTask(QgsTask):
    """
    Runs scenarios one after the other (`Project.compute_scenario`); their results are written by the main thread
    (`Project.write_results`, from the slot of `done`): the writing calls PROJ (pyproj), which crashed QGIS when called
    from this thread while the main thread used PROJ too.
    `run` is executed in a background thread: it must not touch the UI. Emits `done` with
    {name: Results or the error raised} once finished (or cancelled) in the main thread.
    :param project: `Project`
    :param names: scenarios to run
    :param dynamic_layer: write the (large) dynamic layer
    :param dynamic: run the dynamic assignment (else static assignment only)
    :param static_layers: write the static assignment layers (sections and routes)
    """
    done = pyqtSignal(dict)

    def __init__(self, project, names, dynamic_layer=True, dynamic=True, static_layers=True):
        super().__init__(f'{uicfg.app_name}: {", ".join(names)}', QgsTask.CanCancel)
        self.project, self.names, self.dynamic_layer, self.dynamic = project, list(names), dynamic_layer, dynamic
        self.static_layers = static_layers
        self.outcomes = {}

    def run(self):
        for i, name in enumerate(self.names):
            if self.isCanceled():
                return False
            self.setProgress(100 * i / len(self.names))
            try:
                self.outcomes[name] = self.project.compute_scenario(name, dynamic=self.dynamic)
            except Exception as error:      # unexpected errors are reported, not raised in the thread
                self.outcomes[name] = error
        return True

    def finished(self, result):
        self.done.emit(self.outcomes)
