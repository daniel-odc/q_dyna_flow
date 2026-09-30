"""
Route choice (static assignment).

For each OD pair the demand follows the shortest path in travel time. With several split
coefficients (e.g. 0.5, 0.3, 0.2) the assignment is repeated: after each iteration the speed of the
loaded sections is reduced with the speed/density curves, so that the next iteration may find other
routes. Manual paths, forced through given points, then replace the paths of their OD pair.

Paths are returned as a DataFrame: ``origin``, ``destination`` (OD ids), ``demand`` (of the OD pair),
``share``, ``profile``, ``nodes``, ``sections``, ``directions`` (1 = drawing direction of the section),
``length`` and ``travel_time`` (boundary sections excluded).
"""
import logging

import numpy as np
import pandas as pd
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import dijkstra
from scipy.spatial import cKDTree

from .curves import speed_factors
from .settings import NoRouteError

log = logging.getLogger(__name__)


class Graph:
    """Directed links of the sections (one-way sections only in their drawing direction)."""

    def __init__(self, sections, n_nodes):
        forward = pd.DataFrame({"u": sections["node_from"], "v": sections["node_to"], "section": sections.index})
        backward = forward[~sections["one_way"].to_numpy()].rename(columns={"u": "v", "v": "u"})
        self.links = pd.concat([forward, backward], ignore_index=True)
        self.length = sections["length"].to_numpy()
        self.n_nodes = n_nodes

    def trees(self, speed, origins):
        """Shortest path trees from ``origins``: (predecessor array per origin, {(u, v): section})."""
        links = self.links.assign(cost=self.length[self.links.section] / speed[self.links.section])
        links = links[np.isfinite(links.cost)].sort_values("cost").drop_duplicates(["u", "v"])  # cheapest parallel
        graph = csr_matrix((np.maximum(links.cost, 1e-9), (links.u, links.v)), shape=(self.n_nodes,) * 2)
        _, predecessors = dijkstra(graph, indices=origins, return_predecessors=True)
        return dict(zip(origins, predecessors)), dict(zip(zip(links.u, links.v), links.section))

    @staticmethod
    def path(predecessors, section_of, origin, destination):
        """(nodes, sections) from origin to destination, ``None`` if unreachable."""
        nodes = [destination]
        while nodes[-1] != origin:
            if predecessors[nodes[-1]] < 0:
                return None
            nodes.append(int(predecessors[nodes[-1]]))
        nodes.reverse()
        return nodes, [section_of[link] for link in zip(nodes, nodes[1:])]


def route_choice(sections, n_nodes, od_ids, matrix, profile_ids=None, speed_curves=None, split_coefficients=(1.0,),
                 manual_paths=None, node_xy=None, boundary_type=1):
    """Paths of every OD pair and static assignment (columns added to ``sections``).

    :param od_ids: OD ids in node order (node ``i`` is OD node ``od_ids[i]``).
    :param matrix: DataFrame of demands, index = origin ids, columns = destination ids.
    :param profile_ids: DataFrame of profile numbers with the same layout (default: profile 0).
    :param manual_paths: DataFrame ``origin, destination, share, profile, via`` (list of (x, y) points).
    """
    graph, node_of = Graph(sections, n_nodes), {od: i for i, od in enumerate(od_ids)}
    demand = matrix.stack()
    demand = demand[demand > 1e-5]
    profiles = (profile_ids.stack().reindex(demand.index).fillna(0).astype(int) if profile_ids is not None
                else pd.Series(0, index=demand.index))
    origins = sorted({node_of[o] for o, _ in demand.index})
    free_speed, area, types = (sections[c].to_numpy(float) for c in ("speed", "area", "type"))
    speed, load = free_speed.copy(), sections["pop_init"].to_numpy(float).copy()
    found, no_route = {}, []
    for coefficient in split_coefficients:
        trees, section_of = graph.trees(speed, origins)
        for (o, d), volume in demand.items():
            route = Graph.path(trees[node_of[o]], section_of, node_of[o], node_of[d])
            if route is None:
                no_route.append((o, d))
                continue
            found.setdefault((o, d, tuple(route[1])), [route[0], 0.0])[1] += coefficient
            np.add.at(load, route[1], coefficient * volume)
        loaded = load > 0
        speed[loaded] = free_speed[loaded] * speed_factors(speed_curves, load[loaded] / area[loaded], types[loaded])
    if no_route:
        raise NoRouteError(no_route)
    paths = pd.DataFrame([{"origin": o, "destination": d, "demand": demand[o, d], "share": min(share, 1.0),
                           "profile": profiles[o, d], "nodes": nodes, "sections": list(route)}
                          for (o, d, route), (nodes, share) in found.items()])
    if manual_paths is not None and len(manual_paths):
        paths = _apply_manual_paths(paths, manual_paths, graph, node_of, node_xy, free_speed, demand)
    return _finish(paths, sections, boundary_type)


def _apply_manual_paths(paths, manual_paths, graph, node_of, node_xy, free_speed, demand):
    """Replace the paths of the OD pairs having a manual path (legs follow free-speed shortest paths)."""
    tree, rows = cKDTree(node_xy), []
    for manual in manual_paths.itertuples():
        chain = [node_of[manual.origin], *tree.query(np.asarray(manual.via).reshape(-1, 2))[1],
                 node_of[manual.destination]]
        trees, section_of = graph.trees(free_speed, sorted(set(chain[:-1])))
        nodes, route = [chain[0]], []
        for start, end in zip(chain, chain[1:]):
            leg = Graph.path(trees[start], section_of, start, end)
            if leg is None:
                raise NoRouteError([(manual.origin, manual.destination)])
            nodes, route = nodes + leg[0][1:], route + leg[1]
        rows.append({"origin": manual.origin, "destination": manual.destination,
                     "demand": demand.get((manual.origin, manual.destination), 0.0), "share": manual.share,
                     "profile": manual.profile, "nodes": nodes, "sections": route})
    replaced = paths.set_index(["origin", "destination"]).index.isin(list(zip(manual_paths.origin,
                                                                             manual_paths.destination)))
    return pd.concat([paths[~replaced], pd.DataFrame(rows)], ignore_index=True)


def _finish(paths, sections, boundary_type):
    """Directions, lengths and travel times of the paths; static assignment of the sections."""
    node_from = sections["node_from"].to_numpy()
    paths["directions"] = [list(np.where(node_from[s] == np.asarray(n[:-1]), 1, 2))
                           for n, s in zip(paths.nodes, paths.sections)]
    legs = paths[["sections", "directions"]].explode(["sections", "directions"]).astype(int)
    legs = legs.join(sections[["length", "speed", "type"]], on="sections")
    inner = legs[legs["type"] != boundary_type]
    paths["length"] = inner.groupby(level=0)["length"].sum().reindex(paths.index, fill_value=0.0)
    paths["travel_time"] = (inner["length"] / inner["speed"]).groupby(level=0).sum().reindex(paths.index,
                                                                                          fill_value=0.0)
    legs["volume"] = (paths.demand * paths.share).reindex(legs.index)
    static = legs.pivot_table(index="sections", columns="directions", values="volume", aggfunc="sum")
    for direction in (1, 2):
        sections[f"static_d{direction}"] = static.get(direction, pd.Series(dtype=float)).reindex(
            sections.index, fill_value=0.0).fillna(0.0).to_numpy()
    sections["static"] = sections["static_d1"] + sections["static_d2"]
    u_turns = [i for i, s in enumerate(paths.sections) if any(a == b for a, b in zip(s, s[1:]))]
    if u_turns:
        log.warning("Paths %s go back on the same section (check the manual paths).", u_turns)
    return paths
