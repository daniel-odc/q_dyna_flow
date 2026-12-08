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


FRAME_COLUMNS = [cfg.f_origin, cfg.f_destination, cfg.f_demand, cfg.f_share, cfg.f_profile]
CHUNK = 200_000                 # paths processed at a time (memory)


class PathTable:
    """Paths as a DataFrame (one row per path, ``FRAME_COLUMNS``) and flat arrays: ``counts`` (sections of each path),
    ``sections`` and ``directions`` (1 = drawing direction of the section, 2 = opposite) of all the paths one after the
    other. No Python object per path: millions of paths fit in memory."""

    def __init__(self, frame, counts, sections, directions):
        self.frame = frame.reset_index(drop=True)
        self.counts = np.asarray(counts, dtype=np.int64)
        self.sections, self.directions = np.asarray(sections, dtype=np.int32), np.asarray(directions, dtype=np.int8)

    def __len__(self):
        return len(self.frame)

    def select(self, mask):
        """The paths where the boolean array ``mask`` is True"""
        legs = np.repeat(mask, self.counts)
        return PathTable(self.frame[mask], self.counts[mask], self.sections[legs], self.directions[legs])

    def with_share(self, share):
        return PathTable(self.frame.assign(**{cfg.f_share: share}), self.counts, self.sections, self.directions)

    @staticmethod
    def concat(tables):
        return PathTable(pd.concat([table.frame for table in tables], ignore_index=True),
                         np.concatenate([table.counts for table in tables]),
                         np.concatenate([table.sections for table in tables]),
                         np.concatenate([table.directions for table in tables]))


class Routes:
    """Paths of a network and the resulting static assignment.

    ``paths`` is a DataFrame with the columns ``cfg.f_origin``, ``f_destination``, ``f_demand``,
    ``f_share``, ``f_profile``, ``f_length`` and ``f_travel_time`` (lengths and times exclude connector sections).
    The sections of the paths are flat arrays (``route_counts``: number of sections of each path, ``route_sections``,
    ``route_directions``: 1 = drawing direction of the section, 2 = opposite; see :meth:`section_lists`,
    :meth:`legs`). The static assignment is added to the network sections (``cfg.f_static``, ``f_static_d1``,
    ``f_static_d2``). ``no_route`` and ``same_od``: ``{(origin, destination): demand}`` of the OD pairs without route
    and of the OD pairs from an OD node to itself (not assigned).
    """
    MAX_PAIRS = 10          # OD pairs listed in a message

    def __init__(self, network, paths, no_route=None, same_od=None):
        """:param paths: a :class:`PathTable`"""
        self.network = network
        self.paths = paths.frame
        self.route_counts, self.route_sections, self.route_directions = paths.counts, paths.sections, paths.directions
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
        origins, destinations = (pairs.index.get_level_values(i).to_numpy() for i in (0, 1))
        origin_nodes, destination_nodes = cls._nodes(demand.ids, origins), cls._nodes(demand.ids, destinations)
        unknown = sorted(set(origins[origin_nodes < 0].tolist()) | set(destinations[destination_nodes < 0].tolist()))
        if unknown:                         # e.g. nodes deleted from the layer outside the plugin
            raise InputDataError(tr('{count} OD ids with demand are not in the OD-node layer: {ids}.').format(
                count=len(unknown), ids=', '.join(map(str, unknown[:cls.MAX_PAIRS])) +
                (f' (+{len(unknown) - cls.MAX_PAIRS})' if len(unknown) > cls.MAX_PAIRS else '')))
        free_speed = s[cfg.f_speed].to_numpy(float)
        algorithm = algorithm or ('multi_paths' if len(split_coefficients) > 1 else 'shortest_path')
        volumes = pairs[cfg.f_demand].to_numpy(float)
        with timed(tr('paths search')):
            found, lost = route_algorithms.run(algorithm, network, volumes, origin_nodes, destination_nodes,
                                               speed_curves, tuple(split_coefficients), by_distance, max_paths)
        frame = pd.DataFrame({cfg.f_origin: origins[found.pair], cfg.f_destination: destinations[found.pair],
                              cfg.f_demand: volumes[found.pair], cfg.f_share: np.minimum(found.share, 1.0),
                              cfg.f_profile: pairs[cfg.f_profile].to_numpy()[found.pair]})
        paths = PathTable(frame, found.counts, found.sections, found.directions)
        forced = set()
        if manual_paths is not None and len(manual_paths):
            paths = cls._manual(paths, manual_paths, network, node_of, free_speed, pairs)
            forced = set(zip(manual_paths[cfg.f_origin], manual_paths[cfg.f_destination]))
        no_route = {(o, d): float(volume) for o, d, volume in zip(origins[lost].tolist(), destinations[lost].tolist(),
                                                                  volumes[lost]) if (o, d) not in forced}
        if not len(paths):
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

    @staticmethod
    def _nodes(ids, od_ids):
        """Node number of each OD id (-1: not an OD node); the last node wins if an id is repeated"""
        nodes = pd.Series(np.arange(len(ids)), index=pd.Index(ids))
        nodes = nodes[~nodes.index.duplicated(keep='last')]
        position = nodes.index.get_indexer(od_ids)
        return np.where(position >= 0, nodes.to_numpy()[np.maximum(position, 0)], -1)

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
    def _manual(table, manual_paths, network, node_of, free_speed, pairs):
        """
        Replace the paths of the OD pairs having a manual path (legs follow free-speed shortest paths). With the column
        ``cfg.f_complete`` ticked for an OD pair, the share its manual paths leave to 100 % (the sum of their shares may
        be smaller) is taken by the paths of the algorithm of the pair, in the proportions of their own shares.
        :param table: :class:`PathTable` of the paths of the algorithm
        :return: the :class:`PathTable` with the manual paths
        """
        routes = Routes.manual_routes(network, node_of, free_speed, manual_paths)
        missing = [(o, d) for (o, d), route in zip(zip(manual_paths[cfg.f_origin], manual_paths[cfg.f_destination]), routes)
                   if route is None]
        if missing:
            raise NoRouteError(list(dict.fromkeys(missing)))
        rows, counts, sections, directions = [], [], [], []
        node_from = network.sections[cfg.f_node_from].to_numpy()
        for manual, (nodes, route) in zip(manual_paths.to_dict('records'), routes):
            o, d = manual[cfg.f_origin], manual[cfg.f_destination]
            rows.append({cfg.f_origin: o, cfg.f_destination: d, cfg.f_demand: pairs[cfg.f_demand].get((o, d), 0.0),
                         cfg.f_share: manual[cfg.f_share], cfg.f_profile: manual[cfg.f_profile]})
            route = np.asarray(route, dtype=np.int64)
            counts.append(len(route))
            sections.append(route)
            directions.append(np.where(node_from[route] == np.asarray(nodes[:-1], dtype=np.int64), 1, 2))
        manual_table = PathTable(pd.DataFrame(rows, columns=FRAME_COLUMNS), counts, np.concatenate(sections),
                                 np.concatenate(directions))
        key = pd.MultiIndex.from_frame(table.frame[[cfg.f_origin, cfg.f_destination]])
        forced = list(zip(manual_paths[cfg.f_origin], manual_paths[cfg.f_destination]))
        replaced = key.isin(forced)
        completed = []
        if cfg.f_complete in manual_paths.columns:
            ticked = manual_paths[manual_paths[cfg.f_complete].fillna(False).astype(bool)]
            shares = manual_paths.groupby([cfg.f_origin, cfg.f_destination])[cfg.f_share].sum()
            for pair in dict.fromkeys(zip(ticked[cfg.f_origin], ticked[cfg.f_destination])):
                left = 1.0 - float(shares[pair])
                algorithm = key.isin([pair])
                if left > 1e-9 and algorithm.any():
                    part = table.select(algorithm)
                    completed.append(part.with_share(part.frame[cfg.f_share] * left))
        return PathTable.concat([table.select(~replaced), *completed, manual_table])

    def _chunks(self):
        """(first path, last path + 1) of the groups of paths processed at a time"""
        n = len(self.paths)
        return [(a, min(a + CHUNK, n)) for a in range(0, n, CHUNK)]

    def _offsets(self):
        """Index in the flat arrays of the first section of each path (and the end)"""
        return np.r_[0, np.cumsum(self.route_counts)]

    def _complete(self):
        """Lengths and travel times of the paths; static assignment of the sections."""
        paths, s, counts = self.paths, self.network.sections, self.route_counts
        offsets = self._offsets()
        inner = ~self.network.is_connector()
        with np.errstate(divide='ignore', invalid='ignore'):
            length = np.where(inner, s[cfg.f_length].to_numpy(float), 0.0)
            time = np.where(inner, s[cfg.f_length].to_numpy(float) / s[cfg.f_speed].to_numpy(float), 0.0)
        path_length, path_time = np.zeros(len(paths)), np.zeros(len(paths))
        static = np.zeros((2, len(s)))
        volume = (paths[cfg.f_demand] * paths[cfg.f_share]).to_numpy(float)
        for a, b in self._chunks():
            sections, directions = self.route_sections[offsets[a]:offsets[b]], self.route_directions[offsets[a]:offsets[b]]
            path = np.repeat(np.arange(b - a), counts[a:b])
            path_length[a:b] = np.bincount(path, weights=length[sections], minlength=b - a)
            path_time[a:b] = np.bincount(path, weights=time[sections], minlength=b - a)
            weight = volume[a:b][path]
            for direction in (1, 2):
                here = directions == direction
                static[direction - 1] += np.bincount(sections[here], weights=weight[here], minlength=len(s))
        paths[cfg.f_length], paths[cfg.f_travel_time] = path_length, path_time
        s[cfg.f_static_d1], s[cfg.f_static_d2] = static
        s[cfg.f_static] = s[cfg.f_static_d1] + s[cfg.f_static_d2]
        # #     clearance time of the static assignment: people / flow rate capacity (bi-directional when the minor
        # #     direction carries more than cfg.TWO_WAY_SHARE of the people, as in the simulation); connectors: none
        minor = np.minimum(s[cfg.f_static_d1], s[cfg.f_static_d2])
        two_way = (minor > cfg.TWO_WAY_SHARE * s[cfg.f_static]).to_numpy()
        capacity = (np.where(two_way, s[cfg.f_fr_2w], s[cfg.f_fr_1w]) * s[cfg.f_size]).astype(float)
        capacity[self.network.is_connector()] = 0.0
        s[cfg.f_static_clearance_time] = np.divide(s[cfg.f_static].to_numpy(), capacity, out=np.zeros(len(s)),
                                                   where=capacity > 0)
        u_turns = self._u_turns(offsets)
        if len(u_turns):
            more = f' (+{len(u_turns) - self.MAX_PAIRS})' if len(u_turns) > self.MAX_PAIRS else ''
            log.warning(tr('Paths {paths} go back on the same section (check the manual paths).').format(
                paths=str(u_turns[:self.MAX_PAIRS].tolist()) + more))

    def _u_turns(self, offsets):
        """Paths that go twice in a row through the same section"""
        sections = self.route_sections
        if len(sections) < 2:
            return np.empty(0, np.int64)
        first = np.zeros(len(sections), dtype=bool)
        first[offsets[:-1][self.route_counts > 0]] = True
        twice = np.flatnonzero((sections[1:] == sections[:-1]) & ~first[1:]) + 1
        return np.unique(np.searchsorted(offsets, twice, side='right') - 1)

    def section_lists(self):
        """Sections of each path, as a list of lists"""
        flat, offsets = self.route_sections.tolist(), self._offsets().tolist()
        return [flat[a:b] for a, b in zip(offsets[:-1], offsets[1:])]

    def legs(self):
        """One row per (path, section) with its direction; index = path."""
        return pd.DataFrame({cfg.f_sections: self.route_sections.astype(np.int64),
                             cfg.f_directions: self.route_directions.astype(np.int64)},
                            index=np.repeat(np.arange(len(self.paths)), self.route_counts))

    @property
    def volumes(self):
        """People of each path."""
        return (self.paths[cfg.f_demand] * self.paths[cfg.f_share]).to_numpy()

    def to_layer(self, geometry=True):
        """GeoDataFrame with one line per path: the coordinates of its sections one after the other (a point shared by
        two sections once). Without ``geometry``, the table of the paths only (DataFrame: much lighter)."""
        if not geometry:
            return self.paths.rename_axis(cfg.f_path).reset_index()
        lines_of = self.network.sections.geometry.to_numpy()
        reverse = shapely.reverse(lines_of)
        z = bool(shapely.has_z(lines_of).any())
        offsets, lines = self._offsets(), []
        empty = shapely.from_wkt('LINESTRING EMPTY')
        for a, b in self._chunks():
            counts = self.route_counts[a:b]
            sections, directions = self.route_sections[offsets[a]:offsets[b]], self.route_directions[offsets[a]:offsets[b]]
            merged = np.full(b - a, empty, dtype=object)
            if len(sections):
                coordinates, leg = shapely.get_coordinates(np.where(directions == 1, lines_of[sections], reverse[sections]),
                                                           include_z=z, return_index=True)
                path = np.repeat(np.arange(b - a), counts)[leg]
                new_leg = np.r_[True, leg[1:] != leg[:-1]]
                joint = new_leg & np.r_[False, (coordinates[1:] == coordinates[:-1]).all(axis=1) & (path[1:] == path[:-1])]
                line = shapely.linestrings(coordinates[~joint], indices=path[~joint])
                merged[:len(line)] = line
            lines.append(merged)
        lines = np.concatenate(lines) if lines else np.empty(0, dtype=object)
        return gpd.GeoDataFrame(self.paths.rename_axis(cfg.f_path).reset_index(), geometry=lines,
                                crs=self.network.sections.crs)
