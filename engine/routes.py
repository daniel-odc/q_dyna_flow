"""
Route choice (static assignment).

The route choice algorithm is chosen in the settings (``route_algorithms.ALGORITHMS``): the shortest path in
travel time or in distance, multi-paths (with several split coefficients, e.g. 0.5, 0.3, 0.2, the assignment is
repeated: after each iteration the speed of the loaded sections is reduced with the speed/density curves, so
that the next iterations may find other routes; each iteration carries its share of the demand) or the
equilibrium (not implemented yet). Manual paths, forced through given points, then replace the paths of their
OD pair. OD pairs without route, and the demand from an OD node to itself, are reported (warning,
``Routes.no_route``, ``Routes.same_od``) and not assigned; an error is raised only when no OD pair has a route.
"""
import logging

import numpy as np
import pandas as pd
import geopandas as gpd
import shapely
from scipy.spatial import cKDTree

from . import config as cfg
from .errors import InputDataError, NoRouteError
from .timing import timed
from .translation import tr
from . import route_algorithms

log = logging.getLogger(__name__)


class Routes:
    """Paths of a network and the resulting static assignment.

    ``paths`` is a DataFrame with the columns ``cfg.f_origin``, ``f_destination``, ``f_demand``,
    ``f_share``, ``f_profile``, ``f_nodes``, ``f_sections``, ``f_directions``, ``f_length`` and
    ``f_travel_time`` (lengths and times exclude connector sections). The static assignment is added to
    the network sections (``cfg.f_static``, ``f_static_d1``, ``f_static_d2``). ``no_route`` and ``same_od``:
    ``{(origin, destination): demand}`` of the OD pairs without route and of the OD pairs from an OD node to
    itself (not assigned).
    """
    MAX_PAIRS = 10          # OD pairs listed in a message

    def __init__(self, network, paths, no_route=None, same_od=None):
        self.network = network
        self.paths = paths.reset_index(drop=True)
        self.no_route, self.same_od = dict(no_route or {}), dict(same_od or {})
        self._complete()

    @classmethod
    def compute(cls, network, demand, speed_curves=None, split_coefficients=(1.0,), manual_paths=None,
                algorithm=None, by_distance=False, max_paths=3):
        """Route choice of ``demand`` on ``network`` (see module docstring).

        :param manual_paths: DataFrame ``cfg.f_origin, f_destination, f_share, f_profile, f_via``.
        :param algorithm: key of ``cfg.ROUTE_ALGORITHMS`` (see :mod:`~q_dyna_flow.engine.route_algorithms`); default:
            multi-paths if there are several split coefficients, else the shortest path.
        :param by_distance: shortest path in length (else in travel time).
        :param max_paths: equilibrium: max number of paths per OD pair.
        """
        s, pairs = network.sections, demand.od_pairs()
        node_of = {od: i for i, od in enumerate(demand.ids)}
        unknown = sorted({od for pair in pairs.index for od in pair} - set(node_of))
        if unknown:                         # e.g. nodes deleted from the layer outside the plugin
            raise InputDataError(tr('{count} OD ids with demand are not in the OD-node layer: {ids}.').format(
                count=len(unknown), ids=', '.join(map(str, unknown[:cls.MAX_PAIRS])) +
                (f' (+{len(unknown) - cls.MAX_PAIRS})' if len(unknown) > cls.MAX_PAIRS else '')))
        free_speed = s[cfg.f_speed].to_numpy(float)
        algorithm = algorithm or ('multi_paths' if len(split_coefficients) > 1 else 'shortest_path')
        with timed(tr('paths search')):
            found, no_route = route_algorithms.run(algorithm, network, pairs, node_of, speed_curves,
                                                   tuple(split_coefficients), by_distance, max_paths)
        columns = [cfg.f_origin, cfg.f_destination, cfg.f_demand, cfg.f_share, cfg.f_profile, cfg.f_nodes,
                   cfg.f_sections]
        paths = pd.DataFrame([[o, d, pairs.at[(o, d), cfg.f_demand], min(share, 1.0), pairs.at[(o, d), cfg.f_profile],
                               nodes, list(route)] for (o, d, route), (nodes, share) in found.items()], columns=columns)
        if manual_paths is not None and len(manual_paths):
            paths = cls._manual(paths, manual_paths, network, node_of, free_speed, pairs)
        routed = set(zip(paths[cfg.f_origin], paths[cfg.f_destination]))
        no_route = {pair: float(pairs.at[pair, cfg.f_demand]) for pair in dict.fromkeys(no_route) if pair not in routed}
        if not routed:
            raise NoRouteError(list(no_route))
        same_od = demand.same_od()
        if no_route:
            log.warning(tr('{count} OD pairs without route, {people:,.0f} people not assigned: {pairs}').format(
                count=len(no_route), people=sum(no_route.values()), pairs=cls._listed(no_route)))
        if same_od:
            log.warning(tr('{count} OD pairs with the same origin and destination, {people:,.0f} people not '
                           'assigned: {pairs}').format(count=len(same_od), people=sum(same_od.values()),
                                                       pairs=cls._listed(same_od)))
        with timed(tr('static volumes')):
            return cls(network, paths, no_route, same_od)

    @classmethod
    def _listed(cls, pairs):
        """'1 -> 2, 1 -> 3 (+5)': the first OD pairs"""
        more = f' (+{len(pairs) - cls.MAX_PAIRS})' if len(pairs) > cls.MAX_PAIRS else ''
        return ', '.join(f'{o} -> {d}' for o, d in list(pairs)[:cls.MAX_PAIRS]) + more

    @property
    def not_assigned(self):
        """People of the OD pairs not assigned (without route, or from an OD node to itself)"""
        return sum(self.no_route.values()) + sum(self.same_od.values())

    @staticmethod
    def manual_routes(network, node_of, free_speed, manual_paths):
        """
        Routes forced through points: for each row of ``manual_paths`` (``cfg.f_origin``, ``f_destination``, ``f_via``),
        ``(nodes, sections)`` of the path from its origin to its destination through the via points (each taken to the
        nearest node of the network); the legs follow free-speed shortest paths. ``None`` for a row without route (an OD
        id that is not an OD node, a leg that cannot be travelled).
        """
        nearest = cKDTree(shapely.get_coordinates(network.nodes.geometry.values))
        chains = []
        for manual in manual_paths.to_dict('records'):
            o, d = manual[cfg.f_origin], manual[cfg.f_destination]
            if o not in node_of or d not in node_of:
                chains.append(None)
                continue
            via = np.reshape(manual[cfg.f_via], (-1, 2))
            chains.append([node_of[o], *(nearest.query(via)[1] if len(via) else []), node_of[d]])
        starts = sorted({node for chain in chains if chain for node in chain[:-1]})
        trees, section_of = network.shortest_path_trees(free_speed, starts) if starts else ({}, {})
        routes = []
        for chain in chains:
            nodes, route = (chain[:1] if chain else []), []
            for start, end in zip(chain or [], (chain or [])[1:]):
                leg = network.path(trees[start], section_of, start, end)
                if leg is None:
                    nodes = None
                    break
                nodes, route = nodes + leg[0][1:], route + leg[1]
            routes.append((nodes, route) if chain and nodes is not None else None)
        return routes

    @staticmethod
    def repeated_sections(sections):
        """Sections a path goes through more than once (a U-turn, a loop): the paths may not (the simulation tracks a path
        once in each cell)"""
        seen, repeated = set(), []
        for section in sections:
            if section in seen and section not in repeated:
                repeated.append(section)
            seen.add(section)
        return repeated

    @staticmethod
    def route_line(network, nodes, sections):
        """Line of a route (nodes, sections), from its first node to its last one"""
        geometry = network.sections.geometry.to_numpy()
        node_from = network.sections[cfg.f_node_from].to_numpy()
        directions = np.where(node_from[sections] == np.asarray(nodes[:-1]), 1, 2)
        return shapely.line_merge(shapely.MultiLineString(
            [geometry[s] if d == 1 else geometry[s].reverse() for s, d in zip(sections, directions)]), directed=True)

    @staticmethod
    def _manual(paths, manual_paths, network, node_of, free_speed, pairs):
        """
        Replace the paths of the OD pairs having a manual path (legs follow free-speed shortest paths). With the column
        ``cfg.f_complete`` ticked for an OD pair, the share its manual paths leave to 100 % (the sum of their shares may
        be smaller) is taken by the paths of the algorithm of the pair, in the proportions of their own shares.
        """
        routes = Routes.manual_routes(network, node_of, free_speed, manual_paths)
        missing = [(o, d) for (o, d), route in zip(zip(manual_paths[cfg.f_origin], manual_paths[cfg.f_destination]), routes)
                   if route is None]
        if missing:
            raise NoRouteError(list(dict.fromkeys(missing)))
        rows = []
        for manual, (nodes, route) in zip(manual_paths.to_dict('records'), routes):
            o, d = manual[cfg.f_origin], manual[cfg.f_destination]
            rows.append({cfg.f_origin: o, cfg.f_destination: d, cfg.f_demand: pairs[cfg.f_demand].get((o, d), 0.0),
                         cfg.f_share: manual[cfg.f_share], cfg.f_profile: manual[cfg.f_profile],
                         cfg.f_nodes: nodes, cfg.f_sections: route})
        key = pd.MultiIndex.from_frame(paths[[cfg.f_origin, cfg.f_destination]])
        forced = list(zip(manual_paths[cfg.f_origin], manual_paths[cfg.f_destination]))
        replaced = key.isin(forced)
        completed = []
        if cfg.f_complete in manual_paths.columns:
            ticked = manual_paths[manual_paths[cfg.f_complete].fillna(False).astype(bool)]
            shares = manual_paths.groupby([cfg.f_origin, cfg.f_destination])[cfg.f_share].sum()
            for pair in dict.fromkeys(zip(ticked[cfg.f_origin], ticked[cfg.f_destination])):
                left = 1.0 - float(shares[pair])
                algorithm = paths[key.isin([pair])]
                if left > 1e-9 and len(algorithm):
                    completed.append(algorithm.assign(**{cfg.f_share: algorithm[cfg.f_share] * left}))
        return pd.concat([paths[~replaced], *completed, pd.DataFrame(rows)], ignore_index=True)

    def _complete(self):
        """Directions, lengths and travel times of the paths; static assignment of the sections."""
        paths, s = self.paths, self.network.sections
        node_from = s[cfg.f_node_from].to_numpy()
        paths[cfg.f_directions] = [list(np.where(node_from[route] == np.asarray(nodes[:-1]), 1, 2))
                                   for nodes, route in zip(paths[cfg.f_nodes], paths[cfg.f_sections])]
        legs = self.legs()
        inner = legs[s[cfg.f_type].to_numpy()[legs[cfg.f_sections]] != cfg.CONNECTOR_TYPE]
        length = s[cfg.f_length].to_numpy()[inner[cfg.f_sections]]
        time = length / s[cfg.f_speed].to_numpy()[inner[cfg.f_sections]]
        paths[cfg.f_length] = pd.Series(length, inner.index).groupby(level=0).sum().reindex(paths.index, fill_value=0)
        paths[cfg.f_travel_time] = pd.Series(time, inner.index).groupby(level=0).sum().reindex(paths.index,
                                                                                               fill_value=0)
        volume = (paths[cfg.f_demand] * paths[cfg.f_share]).reindex(legs.index).to_numpy()
        static = legs.assign(**{cfg.f_volume: volume}).pivot_table(index=cfg.f_sections, columns=cfg.f_directions,
                                                        values=cfg.f_volume, aggfunc='sum')
        s[cfg.f_static_d1] = static.get(1, pd.Series(dtype=float)).reindex(s.index).fillna(0.0).to_numpy()
        s[cfg.f_static_d2] = static.get(2, pd.Series(dtype=float)).reindex(s.index).fillna(0.0).to_numpy()
        s[cfg.f_static] = s[cfg.f_static_d1] + s[cfg.f_static_d2]
        # #     clearance time of the static assignment: people / flow rate capacity (bi-directional when the minor
        # #     direction carries more than cfg.TWO_WAY_SHARE of the people, as in the simulation); connectors: none
        minor = np.minimum(s[cfg.f_static_d1], s[cfg.f_static_d2])
        two_way = (minor > cfg.TWO_WAY_SHARE * s[cfg.f_static]).to_numpy()
        capacity = (np.where(two_way, s[cfg.f_fr_2w], s[cfg.f_fr_1w]) * s[cfg.f_size]).astype(float)
        capacity[self.network.is_connector()] = 0.0
        s[cfg.f_static_clearance_time] = np.divide(s[cfg.f_static].to_numpy(), capacity, out=np.zeros(len(s)),
                                                   where=capacity > 0)
        u_turns = [i for i, route in enumerate(paths[cfg.f_sections]) if any(a == b for a, b in zip(route, route[1:]))]
        if u_turns:
            log.warning(tr('Paths {paths} go back on the same section (check the manual paths).').format(
                paths=u_turns))

    def legs(self):
        """One row per (path, section) with its direction; index = path."""
        return self.paths[[cfg.f_sections, cfg.f_directions]].explode([cfg.f_sections, cfg.f_directions]).astype(int)

    @property
    def volumes(self):
        """People of each path."""
        return (self.paths[cfg.f_demand] * self.paths[cfg.f_share]).to_numpy()

    def to_layer(self):
        """GeoDataFrame with one line per path."""
        geometry = self.network.sections.geometry.to_numpy()
        lines = [shapely.line_merge(shapely.MultiLineString(
            [geometry[s] if d == 1 else geometry[s].reverse() for s, d in zip(route, directions)]), directed=True)
            for route, directions in zip(self.paths[cfg.f_sections], self.paths[cfg.f_directions])]
        paths = self.paths.drop(columns=[cfg.f_nodes, cfg.f_sections, cfg.f_directions])
        return gpd.GeoDataFrame(paths.rename_axis(cfg.f_path).reset_index(), geometry=lines, crs=self.network.sections.crs)
