# -*- coding: utf-8 -*-
"""
/***************************************************************************
 Q Dyna Flow
 UI Stop and go tab: sections periodically closed (traffic lights, gates...)
                              -------------------
    Project     :   QDynaFlow
    Version     :   0.1
    Date        :   2026-09-30
    Author      :   OpenDC
    Email       :   dmarin@open-dc.com
 ***************************************************************************/
"""
import numpy as np
import pandas as pd

from .engine import config as cfg
from .table_editor import TableEditor
from .tab_00_base import TabBase
from .translation import tr

COLUMNS = [cfg.f_name, cfg.f_start, cfg.f_end, cfg.f_stop, cfg.f_go]
TIMES = COLUMNS[1:]


class TabStopAndGo(TabBase):
    """
    Stop and go tab: the times are shown in minutes (seconds in the engine)
    :param parent: main UI logic (`UiLogic`)
    """
    UI_FILE = 'tab_07_stop_and_go.ui'

    def __init__(self, parent=None):
        super().__init__(parent)

        # # UI widgets:
        self.rules = TableEditor(title=tr('From start to end (minutes, end "inf" = until the end), the sections with '
                                          'this name are closed during "stop" minutes then open during "go" '
                                          'minutes.'),
                                 grid=False, converters={cfg.f_name: str, **{c: float for c in TIMES}})
        self.rules.columns = COLUMNS
        self.layoutRules.addWidget(self.rules)

        # # Connect to actions:
        self.rules.changed.connect(self._update_scenario)
        self.pushAddRule.clicked.connect(self._add_rule)

    def _update_scenario(self):
        try:
            rules = self.rules.frame()
        except ValueError as error:
            self.rules.labelInfo.setText(tr('Invalid value: {error}').format(error=error))
            return
        self.rules.labelInfo.setText('')
        rules[TIMES] *= 60
        self.scenario.stop_and_go = rules if not rules.empty else None
        self.save()

    def _add_rule(self):
        rules = self.scenario.stop_and_go
        rule = pd.DataFrame([[self.comboNames.currentText(), 0.0, np.inf, 60.0, 60.0]], columns=COLUMNS)
        self.scenario.stop_and_go = rule if rules is None else pd.concat([rules, rule], ignore_index=True)
        self.save()
        self.refresh_ui()

    def _reset_ui(self):
        self.comboNames.clear()
        self.rules.set_frame(None)

    def refresh_ui(self):
        """Shows the stop and go rules of the scenario"""
        super().refresh_ui()
        if self.scenario is None:
            return
        network = self.scenario.network
        self.comboNames.clear()
        if network is not None:
            self.comboNames.addItems(sorted(n for n in network.sections[cfg.f_name].unique() if n))
        rules = self.scenario.stop_and_go
        self.rules.set_frame(rules.assign(**{c: rules[c] / 60 for c in TIMES}) if rules is not None
                             else pd.DataFrame(columns=COLUMNS))
