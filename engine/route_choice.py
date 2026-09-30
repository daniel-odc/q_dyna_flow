"""
Route choice (static assignment).

For each OD pair the demand is assigned to the shortest path in free-flow travel time. With
several *split coefficients* (e.g. ``0.5, 0.3, 0.2``) the assignment is repeated: after each
iteration the section speeds are reduced according to the static density (speed/density
curves), so that the next iteration may find alternative routes; each iteration carries the
corresponding share of the demand.

Manual paths can then replace the computed paths of some OD pairs. The result gives, for each
path, its nodes, sections, length and free-flow travel time (boundary sections excluded) and,
for each section, the static assignment per direction.
"""
import logging
from dataclasses import dataclass, field

import numpy as np

from ._numeric import fmt
from .demand import MIN_OD_DEMAND
from .exceptions import NoRouteError
from .graph import NodeGraph, make_solver
from .paths import Path, length_and_time
from .settings import RouteChoiceSettings

log = logging.getLogger(__name__)


@dataclass
class RouteChoiceResult:
    """Output of :class:`RouteChoice`.

    :param network: the network with node ids and static assignment filled in.
    :param paths: list of :class:`~q_dyna_flow.engine.paths.Path`.
    :param graph: the :class:`~q_dyna_flow.engine.graph.NodeGraph`.
    :param od_nodes: the OD nodes.
    :param warnings: list of warning messages.
    """
    network: object
    paths: list
    graph: object
    od_nodes: object
    warnings: list = field(default_factory=list)

    @property
    def has_u_turn(self):
        return any(path.has_u_turn() for path in self.paths)

    def for_dynamic(self, legacy=True):
        """Network and paths as used by the dynamic assignment.

        In legacy mode the values go through the precision of the intermediate files of the
        original engine (``networkAfterSP.csv`` and ``pathsListFile.csv``) so that results are
        identical.
        """
        network, paths = self.network.copy(), [path.copy() for path in self.paths]
        if legacy:
            for attribute, digits in (("length", 3), ("width", 3), ("area", 3), ("max_density", 3),
                                      ("flow_rate_1w", 2), ("flow_rate_2w", 2), ("free_speed", 2),
                                      ("initial_population", 2), ("z_start", 6), ("z_end", 6)):
                values = getattr(network, attribute)
                setattr(network, attribute, np.array([float(fmt(v, digits)) for v in values]))
            for path in paths:
                path.demand = float(fmt(path.demand, 4))
                path.share = float(fmt(path.share, 3))
                path.length = float(fmt(path.length, 6))
                path.travel_time = float(fmt(path.travel_time, 6))
        return network, paths


class RouteChoice:
    """Static assignment of an OD matrix on a network.

    :param network: :class:`~q_dyna_flow.engine.network.Network` (node ids are computed here).
    :param od_nodes: :class:`~q_dyna_flow.engine.demand.ODNodes`.
    :param od_matrix: :class:`~q_dyna_flow.engine.demand.ODMatrix`.
    :param speed_curves: :class:`~q_dyna_flow.engine.curves.SpeedDensityCurves`.
    :param settings: :class:`~q_dyna_flow.engine.settings.RouteChoiceSettings`.
    :param manual_paths: optional :class:`~q_dyna_flow.engine.manual_paths.ManualPaths`.
    """

    def __init__(self, network, od_nodes, od_matrix, speed_curves, settings=None, manual_paths=None):
        self.network = network
        self.od_nodes = od_nodes
        self.od_matrix = od_matrix
        self.speed_curves = speed_curves
        self.settings = settings or RouteChoiceSettings()
        self.manual_paths = manual_paths
        self.warnings = []

    def run(self):
        """Compute the paths and the static assignment; returns a :class:`RouteChoiceResult`."""
        network, settings = self.network, self.settings
        graph = NodeGraph.build(network, self.od_nodes, settings.node_tolerance)
        for first, second in graph.duplicated_sections(network):
            self._warn(f"Records {first} and {second} of the network join the same nodes: only one of them "
                       "can be used by the routes.")
        solver = make_solver(graph, settings.legacy)
        paths = self._assign(graph, solver)

        if self.manual_paths:
            if self.manual_paths.is_valid():
                self.manual_paths.remap_nodes(graph)
                paths = self.manual_paths.apply(paths, graph, solver, network, self.od_nodes)
                self._update_static_assignment(paths)
                for index, path in enumerate(paths):
                    if path.has_u_turn():
                        self._warn(f"Path {index} (OD {self._od_label(path)}) has a U-turn created by a manual path.")
            else:
                self._warn("A manual path uses an OD node that is not in the OD-node layer: manual paths ignored.")

        for path in paths:
            path.origin_id = int(self.od_nodes.user_id[path.origin])
            path.destination_id = int(self.od_nodes.user_id[path.destination])
        self._compute_directions(paths)
        self._check_od_connections(graph)
        self._remove_boundary_costs(paths)
        log.info("Route choice done: %d paths.", len(paths))
        return RouteChoiceResult(network, paths, graph, self.od_nodes, list(self.warnings))

    # ------------------------------------------------------------------ steps
    def _assign(self, graph, solver):
        network, matrix = self.network, self.od_matrix
        speed = network.free_speed.copy()
        population = network.initial_population.copy()     # the legacy engine starts from POP_INIT
        paths, no_route = [], []
        origins = [o for o in range(len(self.od_nodes)) if np.any(matrix.demand[o] > MIN_OD_DEMAND)]
        for coefficient in self.settings.split_coefficients:
            log.info("Route choice iteration with split coefficient %.2f", coefficient)
            costs = graph.link_costs(network, speed)
            for origin in origins:
                tree = solver.tree(origin, costs)
                for destination in np.flatnonzero(matrix.demand[origin] > MIN_OD_DEMAND):
                    destination = int(destination)
                    demand = float(matrix.demand[origin, destination])
                    route = solver.path(origin, destination, costs, tree)
                    if route is None:
                        no_route.append((origin, destination))
                        continue
                    nodes, sections = route
                    if not sections:
                        self._warn(f"OD {self._od_label_ids(origin, destination)}: origin and destination are the "
                                   "same node, demand ignored.")
                        continue
                    same = next((p for p in paths if p.origin == origin and p.destination == destination
                                 and p.sections == sections), None)
                    if same is not None:
                        same.share = min(same.share + coefficient, 1.0)
                    else:
                        length, time = length_and_time(sections, network)
                        paths.append(Path(origin, destination, demand, coefficient,
                                          int(matrix.profile_id[origin, destination]), nodes, sections, length, time))
                    for section in sections:
                        population[section] += coefficient * demand
            loaded = population > 0.0
            factor = self.speed_curves.factor(population[loaded] / network.area[loaded],
                                              network.section_type[loaded])
            speed[loaded] = factor * network.free_speed[loaded]
        if no_route:
            pairs = sorted(set(no_route))
            raise NoRouteError([(int(self.od_nodes.user_id[o]), int(self.od_nodes.user_id[d])) for o, d in pairs])
        network.static_population = population
        network.actual_speed = speed
        return paths

    def _update_static_assignment(self, paths):
        population = np.zeros(self.network.n)
        for path in paths:
            for section in path.sections:
                population[section] += path.demand * path.share
        self.network.static_population = population

    def _compute_directions(self, paths):
        network = self.network
        network.static_dir1 = np.zeros(network.n)
        network.static_dir2 = np.zeros(network.n)
        for path in paths:
            for position, section in enumerate(path.sections):
                target = network.static_dir1 if path.direction_on(position, network) == 1 else network.static_dir2
                target[section] += path.demand * path.share

    def _check_od_connections(self, graph):
        network, boundary = self.network, self.settings.boundary_type
        for node in range(len(self.od_nodes)):
            for section in np.flatnonzero((network.node_from == node) | (network.node_to == node)):
                if network.section_type[section] != boundary:
                    self._warn(f"Section {section} (user ID = {network.user_id[section]}) is connected to an OD node "
                               f"but is not a boundary (type {network.section_type[section]} instead of {boundary}).")

    def _remove_boundary_costs(self, paths):
        network, boundary = self.network, self.settings.boundary_type
        for path in paths:
            for section in path.sections:
                if network.section_type[section] == boundary:
                    path.length -= network.length[section]
                    path.travel_time -= network.length[section] / network.free_speed[section]

    # ------------------------------------------------------------------ helpers
    def _od_label_ids(self, origin, destination):
        return f"{self.od_nodes.user_id[origin]} to {self.od_nodes.user_id[destination]}"

    def _od_label(self, path):
        return self._od_label_ids(path.origin, path.destination)

    def _warn(self, message):
        log.warning(message)
        self.warnings.append(message)
