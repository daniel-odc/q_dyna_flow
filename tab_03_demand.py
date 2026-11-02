# -*- coding: utf-8 -*-
"""
/***************************************************************************
 Q Dyna Flow
 UI Demand tab: OD matrix, profile of each OD pair and demand profiles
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
from . import ui_utils as uiu


class TabDemand(TabBase):
    """
    Demand tab
    :param parent: main UI logic (`UiLogic`)
    """
    UI_FILE = 'tab_03_demand.ui'

    def __init__(self, parent=None):
        super().__init__(parent)

        # # UI widgets:
        self.matrix = TableEditor(title=tr('People from each origin (rows) to each destination (columns), '
                                           'identified by their OD id.'), resizable_columns=True)
        self.profile_ids = TableEditor(title=tr('Demand profile (row number of the Profiles table, from 0) '
                                                'used by each OD pair.'))
        self.profiles = TableEditor(title=tr('One row per profile (numbered from 0), one column per interval '
                                             'labelled by its start time (minutes). Values: share of the OD demand '
                                             'entering during the interval (100 % enters at the start of the '
                                             'interval).'))
        self.layoutMatrix.addWidget(self.matrix)
        self.layoutProfileIds.addWidget(self.profile_ids)
        self.layoutProfiles.addWidget(self.profiles)

        # # Connect to actions:
        self.pushFromOdNodes.clicked.connect(self._tables_from_od_nodes)
        for editor in (self.matrix, self.profile_ids, self.profiles):
            editor.changed.connect(self._update_scenario)

    def _update_scenario(self):
        demand = self.scenario.demand
        demand.matrix = self.matrix.frame(int, int)
        profile_ids = self.profile_ids.frame(int, int).astype(int)
        demand.profile_ids = profile_ids if not profile_ids.empty else None
        demand.profiles = self.profiles.frame(int, float).reset_index(drop=True)
        self._show_checks()
        self.save()

    def _tables_from_od_nodes(self):
        demand = self.scenario.demand
        if demand.od_nodes is None:
            uiu.show_message(self, tr('Define the OD-node layer first (Network tab).'), error=True)
            return
        ids = demand.ids
        empty = pd.DataFrame(0.0, index=ids, columns=ids)
        demand.matrix = empty.add(demand.matrix, fill_value=0).reindex(index=ids, columns=ids).fillna(0.0) \
            if not demand.matrix.empty else empty
        profile_ids = empty.astype(int)
        if demand.profile_ids is not None:
            profile_ids = demand.profile_ids.reindex(index=ids, columns=ids).fillna(0).astype(int)
        demand.profile_ids = profile_ids
        self.save()
        self.refresh_ui()

    def _show_checks(self):
        demand = self.scenario.demand
        total = demand.matrix.to_numpy().sum() if not demand.matrix.empty else 0
        self.labelTotal.setText(tr('Total demand: {total:,.0f} people').format(total=total))
        sums = demand.profiles.sum(axis=1)
        wrong = [str(i) for i, value in sums.items() if not np.isclose(value, 1.0)]
        uiu.set_status(self.profiles.labelInfo, tr('Profiles not summing to 100 %: {profiles}').format(
            profiles=', '.join(wrong)) if wrong else tr('Every profile sums to 100 %.'), 'error' if wrong else 'ok')
        used = set(np.unique(demand.profile_ids)) if demand.profile_ids is not None else {0}
        missing = sorted(p for p in used if p >= len(demand.profiles))
        uiu.set_status(self.profile_ids.labelInfo, tr('Profiles not defined: {profiles}').format(profiles=missing)
                       if missing else '', 'error' if missing else None)

    def _reset_ui(self):
        for editor in (self.matrix, self.profile_ids, self.profiles):
            editor.set_frame(pd.DataFrame())
        self.labelTotal.setText('')

    def refresh_ui(self):
        """Shows the demand tables of the scenario"""
        super().refresh_ui()
        if self.scenario is None:
            return
        demand = self.scenario.demand
        self.matrix.set_frame(demand.matrix.rename_axis(tr('from \\ to')))
        self.profile_ids.set_frame(demand.profile_ids.rename_axis(tr('from \\ to')) if demand.profile_ids is not None
                                   else None)
        self.profiles.set_frame(demand.profiles.rename_axis(tr('profile \\ min')))
        self.pushFromOdNodes.setEnabled(demand.od_nodes is not None)
        self._show_checks()
