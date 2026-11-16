# -*- coding: utf-8 -*-
"""
/***************************************************************************
 Q Dyna Flow
 UI Routes tab: multi-path split, manual paths and route choice
                              -------------------
    Project     :   QDynaFlow
    Version     :   0.1
    Date        :   2026-09-30
    Author      :   OpenDC
    Email       :   dmarin@open-dc.com
 ***************************************************************************/
"""
import pandas as pd
from qgis.PyQt.QtGui import QIcon

from .engine import config as cfg, QDynaFlowError
from .table_editor import TableEditor
from .tab_00_base import TabBase
from .translation import tr
from . import qgis_layers as ql
from . import ui_utils as uiu
from . import zDeclarations as zd

MANUAL_COLUMNS = [cfg.f_origin, cfg.f_destination, cfg.f_share, cfg.f_profile, cfg.f_via]
PATH_COLUMNS = [cfg.f_origin, cfg.f_destination, cfg.f_demand, cfg.f_share, cfg.f_profile, cfg.f_length,
                cfg.f_travel_time]


class TabRoutes(TabBase):
    """
    Routes tab
    :param parent: main UI logic (`UiLogic`)
    """
    UI_FILE = 'tab_06_routes.ui'

    def __init__(self, parent=None):
        super().__init__(parent)

        # # UI widgets:
        self.manual = TableEditor(title=tr('Paths forced through points (x y; x y...) for an OD pair: they replace '
                                           'the computed paths of the pair.'), grid=False,
                                  converters={cfg.f_origin: int, cfg.f_destination: int, cfg.f_share: float,
                                              cfg.f_profile: int, cfg.f_via: uiu.parse_points})
        self.manual.columns = MANUAL_COLUMNS
        self.layoutManual.addWidget(self.manual)
        self.pushPick.setIcon(QIcon(zd.icons['pick']))
        self.picker = None
        self.routes_layer = None

        # # Connect to actions:
        self.manual.changed.connect(self._update_manual)
        self.pushPick.toggled.connect(self._toggle_picker)
        self.pushCompute.clicked.connect(self._compute)
        self.tablePaths.itemSelectionChanged.connect(self._select_routes)

    def _update_manual(self):
        try:
            frame = self.manual.frame()
        except ValueError as error:
            uiu.report(tr('Invalid value: {error}').format(error=error), 'error')
            return
        self.scenario.manual_paths = frame if not frame.empty else None
        self.save()

    def _toggle_picker(self, checked):
        canvas = self.iface.mapCanvas()
        if checked:
            network = self.scenario.network
            self.picker = ql.PointPicker(canvas, network.sections.crs if network is not None else None,
                                         self._add_via_point)
            canvas.setMapTool(self.picker)
            self.picker.deactivated.connect(lambda: self.pushPick.setChecked(False))
        elif self.picker is not None:
            canvas.unsetMapTool(self.picker)
            self.picker = None

    def _add_via_point(self, x, y):
        """Adds the clicked point to the via column of the selected (or last) manual path"""
        table = self.manual.table
        if table.rowCount() == 0:
            self.manual.add_row()
        row = table.currentRow() if table.currentRow() >= 0 else table.rowCount() - 1
        item = table.item(row, MANUAL_COLUMNS.index(cfg.f_via))
        text = item.text() if item is not None else ''
        self.manual.set_cell(row, MANUAL_COLUMNS.index(cfg.f_via), uiu.parse_points(text) + [(round(x, 3), round(y, 3))])

    def _compute(self):
        """Route choice of the scenario: routes shown in the table and on the map"""
        try:
            with uiu.busy(self, tr('Computing the routes...')):
                changed = self.project.refresh_scenario(self.scenario.name)        # the last version of the inputs
                routes = self.scenario.route_choice()
        except (QDynaFlowError, KeyError, ValueError, OSError) as error:
            uiu.show_message(self, tr('Route choice failed: {error}').format(error=error), error=True)
            return
        if changed:
            uiu.report(tr('Scenario {name}: the input files changed, read again.').format(name=self.scenario.name))
            self._parent.update_all_tabs(exclude=self)
        self._parent.routes[self.scenario.name] = routes
        self.routes_layer = ql.frame_to_memory_layer(routes.to_layer(), tr('{name} - routes').format(
            name=self.scenario.name), replace=True)
        self.refresh_ui()
        if routes.not_assigned:
            uiu.show_message(self, tr('{people:,.0f} people are not assigned: {no_route} OD pairs without route, '
                                      '{same_od} with the same origin and destination (OD pairs listed in the '
                                      'log).').format(people=routes.not_assigned, no_route=len(routes.no_route),
                                                      same_od=len(routes.same_od)))

    def _select_routes(self):
        rows = sorted({index.row() for index in self.tablePaths.selectedIndexes()})
        if self.routes_layer is not None:
            try:
                self.routes_layer.selectByExpression(f'"{cfg.f_path}" IN ({", ".join(map(str, rows)) or -1})')
            except RuntimeError:     # layer removed from the project
                self.routes_layer = None

    def _reset_ui(self):
        self.labelAlgorithm.clear()
        self.manual.set_frame(None)
        self.tablePaths.setRowCount(0)
        self.labelInfo.setText('')

    def refresh_ui(self):
        """Shows the route choice parameters and the last computed paths of the scenario"""
        super().refresh_ui()
        if self.scenario is None:
            return
        s = self.scenario.settings
        algorithm = tr(cfg.ROUTE_ALGORITHMS.get(s.route_algorithm, s.route_algorithm))
        if s.route_algorithm == 'shortest_path':
            algorithm += f' ({tr(cfg.SHORTEST_BY[s.shortest_by])})'
        elif s.route_algorithm == 'multi_paths':
            algorithm += ' (' + ' / '.join(f'{c * 100:g} %' for c in s.split_coefficients) + ')'
        self.labelAlgorithm.setText(tr('Route choice algorithm: {algorithm} (parameters in the Run tab).').format(
            algorithm=algorithm))
        self.manual.set_frame(self.scenario.manual_paths if self.scenario.manual_paths is not None
                              else pd.DataFrame(columns=MANUAL_COLUMNS))
        routes = self._parent.routes.get(self.scenario.name)
        if routes is None:
            self.tablePaths.setRowCount(0)
            self.labelInfo.setText('')
            return
        paths = routes.paths[PATH_COLUMNS].round(2)
        uiu.fill_table(self.tablePaths, paths)
        self.labelInfo.setText(tr('{paths} paths, {people:,.0f} people').format(
            paths=len(paths), people=paths[cfg.f_demand].mul(paths[cfg.f_share]).sum()))
