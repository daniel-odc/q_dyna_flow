# -*- coding: utf-8 -*-
"""
/***************************************************************************
 QDynaFlow
 UI Routes tab: route choice (current routes) and paths forced through points (forced routes)
                              -------------------
    Project     :   QDynaFlow
    Version     :   0.1
    Date        :   2026-09-30
    Author      :   OpenDC
    Email       :   dmarin@open-dc.com
 ***************************************************************************/
"""
import pandas as pd
from qgis.core import QgsCoordinateTransform, QgsProject, QgsRectangle
from qgis.PyQt.QtCore import QSize, QTimer, Qt
from qgis.PyQt.QtGui import QIcon
from qgis.PyQt.QtWidgets import QAbstractItemView, QCheckBox, QFrame, QHBoxLayout, QLabel, QSplitter, QWidget

from ...engine import config as cfg, QDynaFlowError, units
from ...engine.routes import Routes
from .forced_paths import (COL_DESTINATION, COL_ORIGIN, ROLE_DESTINATION, ROLE_ORIGIN, ROLE_VIA, ForcedPathsTable,
                           Wgs84, nearest_node, nearest_via, path_layers, reordered, share_sums, share_warnings)
from ...help_dialog import HelpDialog
from ...pair_browser import PairBrowser, show_pair_routes
from ...tab_base import TabBase
from ...translation import tr
from ... import qgis_layers as ql
from ... import ui_utils as uiu
from ... import ui_config as uicfg

PATH_COLUMNS = [cfg.f_origin, cfg.f_destination, cfg.f_demand, cfg.f_share, cfg.f_profile, cfg.f_length,
                cfg.f_travel_time]
PICK_TOLERANCE = 25             # pixels: distance to a via point to pick it
CHECK_DELAY = 400               # ms after the last change: the routes of the forced paths are checked


class TabRoutes(TabBase):
    """
    Routes tab: the routes of the route choice (current routes) and the paths forced through points (forced routes)
    :param parent: main UI logic (`UiLogic`)
    """
    UI_FILE = 'tab_routes.ui'

    def __init__(self, parent=None):
        super().__init__(parent)

        # # Attributes:
        self.routes_layer = None                # routes of the route choice on the map
        self.picker = None                      # map tool picking a point (OD node, via point)
        self._routes = []                       # route of each forced path (None: no route), see Scenario.manual_routes
        self._network = None                    # network of those routes
        self._complete = set()                  # OD pairs whose missing share is completed by the algorithm
        self._row = -1                          # forced path shown on the map
        self._layers_of = None                  # scenario of the layers of the forced path on the map
        self._action = None                     # picking in progress: {'kind', 'row', ...}
        self._pair_info = {}                    # {(origin, destination): (paths, people)} of the current routes
        self._warnings = []                     # widgets of the warnings of the forced paths
        self._check_timer = QTimer(self)
        self._check_timer.setSingleShot(True)
        self._check_timer.timeout.connect(self._check)

        # # UI widgets:
        self.pairs = PairBrowser()              # as in the Results tab
        self.layoutPairs.addWidget(self.pairs)
        self.forced = ForcedPathsTable()
        self.layoutTable.addWidget(self.forced)
        for button, icon, size in ((self.pushAdd, 'add', 18), (self.pushRemove, 'remove', 18),
                                   (self.pushPrevious, 'previous', 24), (self.pushNext, 'next', 24),
                                   (self.toolHelp, 'help', 18)):
            button.setIcon(QIcon(uicfg.icons[icon]))
            button.setIconSize(QSize(size, size))
            button.setAutoRaise(True)
        self.pushCompute.setIcon(QIcon(uicfg.icons['run']))
        self.labelHint.hide()
        self.tablePaths.setSelectionMode(QAbstractItemView.SingleSelection)
        self.tablePaths.setMaximumHeight(16777215)
        self.tablePaths.setMinimumHeight(90)
        self.forced.setMinimumHeight(110)
        # # the frames can be resized (a splitter between them, a spacer below)
        layout = self.layout()
        splitter = QSplitter(Qt.Vertical)
        for frame in (self.groupCurrent, self.groupForced):
            layout.removeWidget(frame)
            splitter.addWidget(frame)
        splitter.addWidget(QWidget())                       # (the vertical spacer: takes the room the frames do not)
        splitter.setChildrenCollapsible(False)
        for index, stretch in enumerate((1, 1, 0)):
            splitter.setStretchFactor(index, stretch)
        layout.addWidget(splitter, 1)
        self.splitterFrames = splitter

        # # Connect to actions:
        self.toolHelp.clicked.connect(lambda: HelpDialog.show_topic(self, 'routes', tr('Routes')))
        self.pushCompute.clicked.connect(self._compute)
        self.pairs.chosen.connect(lambda origin, destination: self._show_pair((origin, destination)))
        self.tablePaths.itemSelectionChanged.connect(self._select_routes)
        self.pushAdd.clicked.connect(self._add_path)
        self.pushRemove.clicked.connect(self._remove_path)
        self.pushPrevious.clicked.connect(lambda: self._browse(-1))
        self.pushNext.clicked.connect(lambda: self._browse(1))
        self.forced.changed.connect(self._update_manual)
        self.forced.pathSelected.connect(self._path_selected)
        self.forced.pickRequested.connect(self._pick)
        self.forced.reorderRequested.connect(self._reorder)
        self.forced.demandEdited.connect(self._demand_edited)

    # # Route choice algorithm (label) -------------------------------------------------------------
    def show_algorithm(self):
        """Route choice algorithm of the scenario (set in the Run tab)"""
        if self.scenario is None:
            self.labelAlgorithm.clear()
            return
        s = self.scenario.settings
        algorithm = tr(cfg.ROUTE_ALGORITHMS.get(s.route_algorithm, s.route_algorithm))
        if s.route_algorithm == 'shortest_path':
            algorithm += f' ({tr(cfg.SHORTEST_BY[s.shortest_by])})'
        elif s.route_algorithm == 'multi_paths':
            algorithm += ' (' + ' / '.join(f'{c * 100:g} %' for c in s.split_coefficients) + ')'
        self.labelAlgorithm.setText(tr('Route choice algorithm: {algorithm} (parameters in the Run tab).').format(
            algorithm=algorithm))

    def showEvent(self, event):
        """The tab is shown: the algorithm (it may have been changed in the Run tab) and the routes of the forced paths"""
        self.show_algorithm()
        if self.scenario is not None and self.scenario.manual_paths is not None:
            self._check_timer.start(CHECK_DELAY)
        super().showEvent(event)

    # # Current routes ------------------------------------------------------------------------------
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
        self.routes_layer = None                # (made again from these routes)
        self.refresh_ui()
        if self.pairs.pairs:
            self.pairs.select(self.pairs.pairs[0])
        if routes.not_assigned:
            uiu.show_message(self, tr('{people:,.0f} people are not assigned: {no_route} OD pairs without route, '
                                      '{same_od} with the same origin and destination (OD pairs listed in the '
                                      'log).').format(people=routes.not_assigned, no_route=len(routes.no_route),
                                                      same_od=len(routes.same_od)))

    def _routes_layer(self, routes):
        """Layer of the routes on the map (made from the routes if it is not there)"""
        if self.routes_layer is not None:
            try:
                if QgsProject.instance().mapLayer(self.routes_layer.id()) is not None:
                    return self.routes_layer
            except RuntimeError:                # (layer deleted)
                pass
        self.routes_layer = ql.frame_to_memory_layer(routes.to_layer(), tr('{name} - routes').format(
            name=self.scenario.name), replace=True)
        return self.routes_layer

    def _show_pair(self, pair):
        """Routes of an OD pair alone on the map (the layer loaded and ticked)"""
        routes = self._parent.routes.get(self.scenario.name) if self.scenario is not None else None
        if routes is None or pair not in self._pair_info:
            return
        layer = self._routes_layer(routes)
        show_pair_routes(layer, pair, self.scenario.type)
        ql.make_visible(layer)
        paths, people = self._pair_info[pair]
        self.pairs.set_text(tr('OD pair {index} of {count}: {people:,.0f} {unit}, {paths} path(s)').format(
            index=self.pairs.pairs.index(pair) + 1, count=len(self.pairs.pairs), people=people,
            unit=units.unit_text(cfg.f_static, self.scenario.type), paths=paths))

    def _select_routes(self):
        """A path of the table selected: the routes of its OD pair are shown"""
        rows = sorted({index.row() for index in self.tablePaths.selectedIndexes()})
        if rows and self.scenario is not None:
            pair = (int(self.tablePaths.item(rows[0], 0).text()), int(self.tablePaths.item(rows[0], 1).text()))
            if pair in self._pair_info:
                self.pairs.select(pair)

    # # Forced routes: table ------------------------------------------------------------------------
    def _profiles(self):
        demand = self.scenario.demand
        return [int(p) for p in demand.profiles.index] if demand is not None and len(demand.profiles) else [0]

    def _demand_of(self, origin, destination):
        """Full OD demand of a pair (OD matrix), None if the pair is not in the matrix"""
        matrix = self.scenario.demand.matrix if self.scenario is not None and self.scenario.demand is not None else None
        if matrix is None or origin not in matrix.index or destination not in matrix.columns:
            return None
        value = float(matrix.at[origin, destination])
        return None if value != value else value                # NaN: no record

    def _demand_edited(self, row, value):
        """The demand of the OD pair of a row updated: the OD matrix changed accordingly (saved, the other tabs refreshed)"""
        origin, destination = int(self.forced.text(row, COL_ORIGIN)), int(self.forced.text(row, COL_DESTINATION))
        matrix = self.scenario.demand.matrix.copy()
        if origin not in matrix.index or destination not in matrix.columns or value < 0:
            uiu.report(tr('The demand of the OD pair {origin} -> {destination} was not updated (not in the OD matrix, or '
                          'negative).').format(origin=origin, destination=destination), 'warning')
            self.forced.refresh_demands()
            return
        matrix.at[origin, destination] = value
        self.scenario.demand.matrix = matrix
        self.save()
        self.forced.refresh_demands()
        self._parent.update_all_tabs(exclude=self)
        uiu.report(tr('Demand of the OD pair {origin} -> {destination} set to {value:g} in the OD matrix.').format(
            origin=origin, destination=destination, value=value), 'ok')

    def _manual_frame(self):
        """Forced paths of the table (with the OD pairs completed by the algorithm), None if there is none; ValueError
        if a value is not valid"""
        frame = self.forced.frame()
        if frame.empty:
            return None
        frame[cfg.f_complete] = [(o, d) in self._complete for o, d in zip(frame[cfg.f_origin],
                                                                          frame[cfg.f_destination])]
        return frame

    def _update_manual(self):
        """A value of the forced paths changed: saved, warnings and map updated"""
        try:
            frame = self._manual_frame()
        except ValueError as error:
            uiu.report(tr('Invalid value: {error}').format(error=error), 'error')
            return
        self.scenario.manual_paths = frame
        self.save()
        self._update_warnings()
        self._show_path(self._row)
        self._check_timer.start(CHECK_DELAY)
        run = self._parent.tabs.get('run')
        if run is not None:                     # (the Run tab offers `Use forced routes` when there are forced paths)
            run.refresh_ui()

    def _default_path(self):
        """(origin, destination, share, profile) of a new forced path: the OD pair shown in the current routes (else the
        first two OD nodes), the share its forced paths leave to 100 %, the profile of the pair"""
        demand = self.scenario.demand
        ids = list(demand.ids) if demand is not None else []
        pair = self.pairs.pair or ((ids[0], ids[1] if len(ids) > 1 else ids[0]) if ids else (0, 0))
        used = share_sums(self.forced.frame()).get(tuple(pair), 0.0)
        profile = 0
        try:
            profile = int(demand.profile_ids.at[pair[0], pair[1]])
        except (AttributeError, KeyError, ValueError, TypeError):
            pass
        return pair[0], pair[1], (1.0 - used) if used < 1.0 - 1e-6 else 1.0, profile

    def _add_path(self):
        self.forced.add_path(*self._default_path())

    def _remove_path(self):
        row = self.forced.current_path()
        if row >= 0:
            self.forced.remove_path(row)
            self._row = min(row, self.forced.rowCount() - 1)
            if self._row >= 0:
                self.forced.selectRow(self._row)
            else:
                self._clear_path_layers()
            self._label_forced()

    def _browse(self, step):
        """Previous / next forced path (cyclic)"""
        count = self.forced.rowCount()
        if count:
            self.forced.selectRow((self._row + step) % count if self._row >= 0 else 0 if step > 0 else count - 1)

    def _label_forced(self):
        count = self.forced.rowCount()
        self.labelForced.setText(tr('Path {index} of {count}').format(index=self._row + 1, count=count)
                                 if self._row >= 0 and count else tr('{count} forced paths').format(count=count)
                                 if count else '')
        uiu.set_enabled([self.pushPrevious, self.pushNext, self.pushRemove], bool(count),
                        tr('No forced path: add one.'))

    # # Forced routes: warnings ---------------------------------------------------------------------
    def _clear_warnings(self):
        for widget in self._warnings:
            self.layoutWarnings.removeWidget(widget)
            widget.hide()
            widget.deleteLater()
        self._warnings = []

    def _box(self, text, checkbox=None):
        """A warning box (the text, a tick box if given)"""
        box = QFrame()
        box.setStyleSheet('QFrame { border: 1px solid #c77700; border-radius: 3px; background: rgba(255, 165, 0, 35); }'
                          ' QLabel, QCheckBox { border: none; background: transparent; }')
        layout = QHBoxLayout(box)
        layout.setContentsMargins(6, 3, 6, 3)
        label = QLabel('⚠ ' + text)
        label.setWordWrap(True)
        layout.addWidget(label, 1)
        if checkbox is not None:
            layout.addWidget(checkbox)
        self.layoutWarnings.addWidget(box)
        self._warnings.append(box)
        return box

    def _update_warnings(self):
        """Boxes for the OD pairs whose shares do not sum to 100 % (tick box: the share missing is completed by the
        algorithm) and for the forced paths without route or with a U-turn"""
        self._clear_warnings()
        try:
            frame = self.forced.frame()
        except ValueError:
            return
        for origin, destination, total in share_warnings(frame):
            if total < 1.0:
                tick = QCheckBox(tr('Complete share on shortest path'))
                tick.setToolTip(tr('The share missing to 100 % takes the route(s) returned by the route choice '
                                   'algorithm'))
                tick.setChecked((origin, destination) in self._complete)
                tick.toggled.connect(lambda checked, pair=(origin, destination): self._set_complete(pair, checked))
                text = tr('OD {origin} -> {destination}: the shares of the forced paths sum to {total:g} %, not 100 %.')
            else:
                tick = None
                text = tr('OD {origin} -> {destination}: the shares of the forced paths sum to {total:g} %, more than '
                          '100 %.')
            self._box(text.format(origin=origin, destination=destination, total=round(total * 100, 6)), tick)
        for index, route in enumerate(self._routes[:len(frame)]):
            origin, destination = frame[cfg.f_origin].iloc[index], frame[cfg.f_destination].iloc[index]
            if route is None:
                self._box(tr('Path {index} (OD {origin} -> {destination}): no route with its via points.').format(
                    index=index + 1, origin=origin, destination=destination))
            elif Routes.repeated_sections(route[1]):
                self._box(self._uturn_text(index + 1, route))

    @staticmethod
    def _uturn_text(index, route):
        sections = Routes.repeated_sections(route[1])
        return tr('Path {index}: with its via points it goes back through section(s) {sections} (a U-turn): the '
                  'simulation does not allow it, move or delete a via point.').format(
            index=index, sections=', '.join(map(str, sections[:5])) + (' ...' if len(sections) > 5 else ''))

    def _set_complete(self, pair, checked):
        (self._complete.add if checked else self._complete.discard)(pair)
        try:
            self.scenario.manual_paths = self._manual_frame()
        except ValueError:
            return
        self.save()
        self._show_path(self._row)

    def _check(self):
        """Routes of the forced paths looked for (their warnings and their routes on the map)"""
        if self.scenario is None or not self.isVisible():
            return
        try:
            self._manual_frame()
        except ValueError:
            return
        try:
            if self.scenario.network is None:
                with uiu.busy(self, tr('Looking for the forced routes...')):
                    self._routes, self._network = self.scenario.manual_routes()
            else:
                self._routes, self._network = self.scenario.manual_routes()
        except (QDynaFlowError, KeyError, ValueError, OSError) as error:
            uiu.report(tr('Forced routes not checked: {error}').format(error=error), 'warning')
            self._routes, self._network = [], None
        self._update_warnings()
        self._show_path(self._row)

    # # Forced routes: on the map -----------------------------------------------------------------------
    def _crs(self):
        if self.scenario.network is not None:
            return self.scenario.network.sections.crs
        nodes = self.scenario.demand.od_nodes
        return nodes.crs if nodes is not None else None

    def _node_xy(self, od_id):
        nodes = self.scenario.demand.od_nodes
        if nodes is None:
            return None
        match = nodes[nodes[cfg.f_od_id] == od_id]
        return None if match.empty else (float(match.geometry.iloc[0].x), float(match.geometry.iloc[0].y))

    def _path_selected(self, row):
        if row < 0 or self.scenario is None:
            return
        self._row = row
        self._label_forced()
        self._show_path(row, zoom=True)

    def _clear_path_layers(self):
        if self.scenario is not None:
            for name in (tr('{name} - forced path').format(name=self._layers_of or self.scenario.name),
                         tr('{name} - forced route').format(name=self._layers_of or self.scenario.name)):
                ql.remove_layers(name)
        self._layers_of = None

    def _routes_of_pair(self, row, origin, destination):
        """[(line, share, shown)] to draw for the OD pair of a forced path: the path itself, the other forced paths of the
        pair (their routes) and, if the pair is completed by the algorithm, the shortest path for the share missing"""
        routes = []
        frame = self.forced.frame()
        for index in range(len(frame)):
            if (frame[cfg.f_origin].iloc[index], frame[cfg.f_destination].iloc[index]) != (origin, destination):
                continue
            route = self._routes[index] if index < len(self._routes) else None
            if route is not None and self._network is not None:
                routes.append((Routes.route_line(self._network, *route), float(frame[cfg.f_share].iloc[index]),
                               index == row))
        left = 1.0 - share_sums(frame).get((origin, destination), 0.0)
        if (origin, destination) in self._complete and left > 1e-6 and self._network is not None:
            shortest = Routes.manual_routes(
                self._network, {od: i for i, od in enumerate(self.scenario.demand.ids)},
                self._network.sections[cfg.f_speed].to_numpy(float),
                pd.DataFrame({cfg.f_origin: [origin], cfg.f_destination: [destination], cfg.f_via: [[]]}))[0]
            if shortest is not None:
                routes.append((Routes.route_line(self._network, *shortest), left, False))
        return routes

    def _show_path(self, row, zoom=False, labels=None):
        """A forced path on the map (its layers loaded and ticked): its origin and destination nodes, its via points with
        their order, its route, and the other routes of its OD pair (50 % transparent), with their shares
        :param labels: {index of a via point: label} instead of the order (re-ordering)"""
        if self.scenario is None or row < 0 or row >= self.forced.rowCount():
            return
        try:
            origin, destination = int(self.forced.text(row, COL_ORIGIN)), int(self.forced.text(row, COL_DESTINATION))
            via = self.forced.via_points(row)
        except ValueError:
            return
        points = []
        for role, od_id, text in ((ROLE_ORIGIN, origin, tr('Origin {id}')), (ROLE_DESTINATION, destination,
                                                                             tr('Destination {id}'))):
            xy = self._node_xy(od_id)
            if xy is not None:
                points.append((role, text.format(id=od_id), *xy))
        points += [(ROLE_VIA, (labels or {}).get(i, str(i + 1)), x, y) for i, (x, y) in enumerate(via)]
        try:
            routes = self._routes_of_pair(row, origin, destination)
        except (ValueError, KeyError, QDynaFlowError):
            routes = []
        if self._layers_of not in (None, self.scenario.name):
            self._clear_path_layers()
        with ql.showing():                                      # the layers of a path are shown together
            layers = path_layers(self.scenario.name, self._crs(), points, routes)
            self._layers_of = self.scenario.name
            for layer in layers:
                ql.make_visible(layer)
        if zoom:
            self._ensure_visible(layers)

    def _ensure_visible(self, layers):
        """The map moved to show the layers if they are not (all) in view"""
        canvas = self.iface.mapCanvas()
        box = QgsRectangle()
        for layer in layers:
            if layer.featureCount():
                transform = QgsCoordinateTransform(layer.crs(), canvas.mapSettings().destinationCrs(),
                                                   QgsProject.instance())
                box.combineExtentWith(transform.transformBoundingBox(layer.extent()))
        if box.isNull():
            return
        if not canvas.extent().contains(box):
            box.scale(1.4)
            canvas.setExtent(box)
            canvas.refresh()

    # # Forced routes: picking on the map ------------------------------------------------------------------
    def _start_picker(self, callback, hint):
        self._stop_picker()
        canvas = self.iface.mapCanvas()
        self.picker = ql.PointPicker(canvas, self._crs(), callback)
        self.picker.finished.connect(self._picking_finished)
        self.picker.deactivated.connect(self._picker_gone)
        canvas.setMapTool(self.picker)
        self.labelHint.setText(hint)
        self.labelHint.show()

    def _stop_picker(self):
        picker, self.picker = self.picker, None
        if picker is not None:
            try:
                picker.deactivated.disconnect(self._picker_gone)
                self.iface.mapCanvas().unsetMapTool(picker)
            except (RuntimeError, TypeError):
                pass
        self.labelHint.hide()
        self._action = None

    def _picker_gone(self):
        """Another map tool was chosen"""
        self.picker = None
        self.labelHint.hide()
        self._action = None

    def _pick(self, row, kind):
        """Right-click `Pick on map` on the origin, destination or via cell of a forced path"""
        self._row = row
        self._show_path(row, zoom=True)
        if kind == ROLE_VIA:
            self._start_picker(self._picked_via, tr('Click on the map to add via points to path {n} (right-click: done, '
                                                    'Esc: stop).').format(n=row + 1))
        else:
            self._start_picker(self._picked_node, tr('Click on the map near the OD node to use as the {kind} of path '
                                                     '{n} (Esc: cancel).').format(
                kind=tr('origin') if kind == ROLE_ORIGIN else tr('destination'), n=row + 1))
        self._action = {'kind': kind, 'row': row}           # (after the start: it stops the picking in progress)

    def _picked_node(self, x, y):
        action = self._action
        if not action:
            return
        od_id = nearest_node(self.scenario.demand.od_nodes, x, y)
        if od_id is None:
            uiu.report(tr('The scenario has no OD node.'), 'warning')
        else:
            self.forced.set_text(action['row'], COL_ORIGIN if action['kind'] == ROLE_ORIGIN else COL_DESTINATION, od_id)
        self._stop_picker()
        self._show_path(self._row, zoom=True)

    def _picked_via(self, x, y):
        action = self._action
        if not action or action['kind'] != ROLE_VIA:
            return
        row = action['row']
        try:
            via = self.forced.via_points(row) + [(round(x, 3), round(y, 3))]
        except ValueError:
            return
        self.forced.set_via(row, via)
        self._show_path(row)
        self._warn_u_turn(row)

    def _warn_u_turn(self, row):
        """A message box if the via points of a forced path make it go back through a section (a U-turn): the algorithm
        does not allow it"""
        try:
            self._routes, self._network = self.scenario.manual_routes()
        except (QDynaFlowError, KeyError, ValueError, OSError):
            return
        if row < len(self._routes) and self._routes[row] is not None and Routes.repeated_sections(self._routes[row][1]):
            uiu.show_warning(self, self._uturn_text(row + 1, self._routes[row]))
        self._update_warnings()
        self._show_path(row)

    def _reorder(self, row):
        """Right-click `Re-order via points`: the via points are clicked on the map in their new order"""
        via = self.forced.via_points(row)
        if len(via) < 2:
            return
        self._row = row
        self._show_path(row, zoom=True)
        self._start_picker(self._picked_for_order,
                           tr('Click the via points of path {n} on the map in their new order (right-click: apply, '
                              'Esc: cancel).').format(n=row + 1))
        self._action = {'kind': 'reorder', 'row': row, 'via': via, 'picked': []}

    def _picked_for_order(self, x, y):
        action = self._action
        if not action or action['kind'] != 'reorder':
            return
        via, picked = action['via'], action['picked']
        tolerance = PICK_TOLERANCE * self.iface.mapCanvas().mapUnitsPerPixel()
        index = nearest_via(via, x, y, [i for i in range(len(via)) if i not in picked], tolerance)
        if index is None:
            return
        picked.append(index)
        self._show_path(action['row'], labels={i: str(picked.index(i) + 1) if i in picked else '?'
                                               for i in range(len(via))})
        if len(picked) == len(via):
            self._picking_finished(True)

    def _picking_finished(self, done):
        """Right-click (done) or Escape (cancelled) while picking"""
        action = self._action
        self._stop_picker()
        if action and action['kind'] == 'reorder' and done and action['picked']:
            self.forced.set_via(action['row'], reordered(action['via'], action['picked']))
        if action:
            self._show_path(action['row'])
            if action['kind'] == 'reorder' and done:
                self._warn_u_turn(action['row'])

    # # Refresh -----------------------------------------------------------------------------------------
    def _reset_ui(self):
        self._stop_picker()
        self._clear_warnings()
        self._clear_path_layers()
        self.labelAlgorithm.clear()
        self.forced.set_frame(None, [0])
        self.tablePaths.setRowCount(0)
        self.pairs.reset()
        self.labelInfo.setText('')
        self._routes, self._network, self._complete, self._row = [], None, set(), -1

    def refresh_ui(self):
        """Shows the route choice parameters, the last computed paths and the forced paths of the scenario"""
        super().refresh_ui()
        if self.scenario is None:
            return
        if self._layers_of not in (None, self.scenario.name):        # another scenario: its forced path leaves the map
            self._stop_picker()
            self._clear_path_layers()
            self._routes, self._network, self._row = [], None, -1
        self.show_algorithm()
        manual = self.scenario.manual_paths
        if manual is not None and cfg.f_complete not in manual.columns:
            manual = manual.assign(**{cfg.f_complete: False})
        self._complete = {(int(o), int(d)) for o, d, flag in zip(manual[cfg.f_origin], manual[cfg.f_destination],
                                                                 manual[cfg.f_complete]) if flag} \
            if manual is not None else set()
        self.forced.set_frame(manual, self._profiles(), self._demand_of, Wgs84(self._crs()))
        self._label_forced()
        self._update_warnings()
        if manual is not None:
            self._check_timer.start(CHECK_DELAY)
        routes = self._parent.routes.get(self.scenario.name)
        if routes is None:
            self.tablePaths.setRowCount(0)
            self.labelInfo.setText('')
            self._pair_info = {}
            self.pairs.reset()
            return
        paths = routes.paths[PATH_COLUMNS].round(2)
        uiu.fill_table(self.tablePaths, paths.head(cfg.ROUTES_TABLE_MAX))      # (millions of rows take minutes)
        people = routes.paths[cfg.f_demand] * routes.paths[cfg.f_share]
        grouped = people.groupby([routes.paths[cfg.f_origin], routes.paths[cfg.f_destination]])
        self._pair_info = {(int(o), int(d)): (int(count), float(total)) for (o, d), count, total in zip(
            grouped.size().index.to_list(), grouped.size().to_list(), grouped.sum().to_list())}
        self.pairs.set_pairs(self._pair_info)
        self.labelInfo.setText(tr('{paths} paths, {people:,.0f} people').format(
            paths=len(paths), people=paths[cfg.f_demand].mul(paths[cfg.f_share]).sum()) +
            (' ' + tr('(the first {count:,} are listed)').format(count=cfg.ROUTES_TABLE_MAX)
             if len(paths) > cfg.ROUTES_TABLE_MAX else ''))
