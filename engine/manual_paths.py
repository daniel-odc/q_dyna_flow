"""
Manual paths: routes forced through intermediate nodes.

A manual path replaces every computed path of its OD pair. It is defined by the OD pair, the
share of the OD demand it carries, a profile id and a list of intermediate nodes. The
coordinates of the intermediate nodes are stored as well, so that node ids can be recovered
when the network (hence the node numbering) changes.
"""
import logging
from dataclasses import dataclass, field

import numpy as np

from ._numeric import fmt, legacy_float, legacy_int
from .exceptions import NoRouteError
from .paths import Path, length_and_time

log = logging.getLogger(__name__)

LIST_SEPARATOR = "_"
XY_SEPARATOR = " "


@dataclass
class ManualPath:
    """A route forced through intermediate nodes (origin / destination = OD-node record indexes)."""
    origin: int
    destination: int
    share: float
    profile_id: int
    nodes: list = field(default_factory=list)
    coordinates: list = field(default_factory=list)


class ManualPaths(list):
    """List of :class:`ManualPath` with file conversion and application to a path list."""

    @classmethod
    def from_table(cls, rows, od_nodes):
        """Legacy table: ``from;to;perc path;profileID;nodes (a_b_c);coordinates (x y_x y)``."""
        paths = cls()
        for row in rows[1:]:
            row = row + [""] * (6 - len(row))
            nodes = [legacy_int(v) for v in row[4].split(LIST_SEPARATOR)] if row[4] else []
            coordinates = []
            for couple in (row[5].split(LIST_SEPARATOR) if row[5] else []):
                xy = couple.split(XY_SEPARATOR)
                coordinates.append((legacy_float(xy[0]), legacy_float(xy[1] if len(xy) > 1 else "")))
            paths.append(ManualPath(od_nodes.index_of(legacy_int(row[0])), od_nodes.index_of(legacy_int(row[1])),
                                    legacy_float(row[2]), legacy_int(row[3]), nodes, coordinates))
        return paths

    def to_table(self, od_nodes):
        """Rows of the legacy file (inverse of :meth:`from_table`)."""
        rows = [["from", "to", "perc path", "profileID", "Intermediate nodes", "Coordinates"]]
        for path in self:
            rows.append([str(od_nodes.user_id[path.origin]), str(od_nodes.user_id[path.destination]),
                         fmt(path.share, 3), str(path.profile_id),
                         LIST_SEPARATOR.join(str(n) for n in path.nodes),
                         LIST_SEPARATOR.join(f"{fmt(x, 6)}{XY_SEPARATOR}{fmt(y, 6)}" for x, y in path.coordinates)])
        return rows

    def is_valid(self):
        """False if an OD node of a manual path is not in the OD-node layer."""
        return all(p.origin >= 0 and p.destination >= 0 for p in self)

    def remap_nodes(self, graph):
        """Update intermediate node ids with the node closest to their stored coordinates."""
        for path in self:
            for k, (x, y) in enumerate(path.coordinates[:len(path.nodes)]):
                distance = np.sqrt((graph.x - x) ** 2 + (graph.y - y) ** 2)
                closest = int(np.argmin(distance))
                if distance[closest] > 1000:
                    log.warning("Manual path nodes are more than 1 km away from the network: check the file.")
                path.nodes[k] = closest

    def apply(self, paths, graph, solver, network, od_nodes):
        """Return the path list where the paths of the manual OD pairs are replaced.

        Each leg between two consecutive nodes of the chain (origin, intermediate nodes,
        destination) follows the free-speed shortest path.
        """
        costs = graph.link_costs(network, network.free_speed)
        replaced, new_paths, no_route = set(), [], []
        for manual in self:
            demand, found = 0.0, False
            for index, path in enumerate(paths):
                if path.origin == manual.origin and path.destination == manual.destination:
                    demand, found = path.demand, True
                    replaced.add(index)
            if not found:
                log.warning("Manual path from %s to %s has no demand in the OD matrix.",
                            od_nodes.user_id[manual.origin], od_nodes.user_id[manual.destination])
            chain = [manual.origin] + [n for n in manual.nodes if n > -1] + [manual.destination]
            nodes, sections, legs = [chain[0]], [], []
            for start, end in zip(chain, chain[1:]):
                leg = solver.path(start, end, costs)
                if leg is None:
                    no_route.append((start, end))
                    continue
                nodes += leg[0][1:]
                sections += leg[1]
                legs.append(length_and_time(leg[1], network))
            length, time = 0.0, 0.0
            for leg_length, leg_time in reversed(legs):     # legs were summed from the last one
                length += leg_length
                time += leg_time
            new_paths.append(Path(manual.origin, manual.destination, demand, manual.share, manual.profile_id,
                                  nodes, sections, length, time))
        if no_route:
            raise NoRouteError(no_route)
        return [p for i, p in enumerate(paths) if i not in replaced] + new_paths
