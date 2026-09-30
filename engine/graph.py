"""
Graph of the network and shortest path trees.

:class:`NodeGraph` identifies the nodes of the network (section ends closer than a tolerance
are merged; OD nodes come first so that node ``i`` is OD node ``i``) and the directed links.

Two shortest-path solvers are available:

* :class:`LegacyDijkstra` reproduces the original implementation, including its selection rule
  (a vertex only replaces the current candidate if it is more than 1 cost unit - 1 second -
  closer), which can pick a slightly longer route when two routes are almost equivalent;
* :class:`ExactDijkstra` is a standard Dijkstra (scipy) returning true shortest paths.
"""
import logging

import numpy as np
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import dijkstra

from ._numeric import INT_MAX

log = logging.getLogger(__name__)


class NodeGraph:
    """Nodes and directed links of a network.

    Attributes:

    * ``x``, ``y`` - node coordinates (node id = index),
    * ``link_from``, ``link_to``, ``link_section``, ``link_blocked`` - one entry per directed
      link (``blocked`` = travelling against a one-way section).
    """

    def __init__(self, x, y, n_od, link_from, link_to, link_section, link_blocked):
        self.x = np.asarray(x, dtype=float)
        self.y = np.asarray(y, dtype=float)
        self.n_od = n_od
        self.link_from = np.asarray(link_from, dtype=int)
        self.link_to = np.asarray(link_to, dtype=int)
        self.link_section = np.asarray(link_section, dtype=int)
        self.link_blocked = np.asarray(link_blocked, dtype=bool)
        self._link_index = {(f, t): i for i, (f, t) in enumerate(zip(link_from, link_to))}

    @property
    def n_nodes(self):
        return len(self.x)

    @classmethod
    def build(cls, network, od_nodes, tolerance=0.005):
        """Identify the nodes (updating ``network.node_from`` / ``node_to``) and the links."""
        capacity = len(od_nodes) + 2 * network.n
        xs, ys = np.zeros(capacity), np.zeros(capacity)
        n = len(od_nodes)
        xs[:n], ys[:n] = od_nodes.x, od_nodes.y

        def node_at(x, y):
            nonlocal n
            dx, dy = xs[:n] - x, ys[:n] - y
            hits = np.flatnonzero(np.sqrt(dx * dx + dy * dy) < tolerance)
            if hits.size:
                return int(hits[0])
            xs[n], ys[n] = x, y
            n += 1
            return n - 1

        for section in range(network.n):
            xyz = network.coords[section]
            network.node_from[section] = node_at(xyz[0, 0], xyz[0, 1])
            network.node_to[section] = node_at(xyz[-1, 0], xyz[-1, 1])

        # Adjacency lists in the order of the sections, then link resolution in node order: when two
        # sections join the same pair of nodes, the last one written wins (as in the original).
        adjacency = [[] for _ in range(n)]
        for section in range(network.n):
            f, t = network.node_from[section], network.node_to[section]
            adjacency[f].append((t, section))
            if not network.one_way[section]:
                adjacency[t].append((f, section))
        links = {}
        for f in range(n):
            for t, section in adjacency[f]:
                links[(f, t)] = (section, False)
                links[(t, f)] = (section, bool(network.one_way[section]))
        keys = list(links)
        graph = cls(xs[:n], ys[:n], len(od_nodes), [k[0] for k in keys], [k[1] for k in keys],
                    [links[k][0] for k in keys], [links[k][1] for k in keys])
        log.info("Graph: %d nodes (%d OD nodes), %d directed links.", graph.n_nodes, len(od_nodes), len(keys))
        return graph

    def duplicated_sections(self, network):
        """Pairs of sections joining the same two nodes (only one of them can be used by routes)."""
        seen, duplicates = {}, []
        for section in range(network.n):
            key = frozenset((int(network.node_from[section]), int(network.node_to[section])))
            if key in seen:
                duplicates.append((seen[key], section))
            else:
                seen[key] = section
        return duplicates

    def link_costs(self, network, speed):
        """Travel time of every directed link (``-1`` for blocked links, i.e. unusable)."""
        with np.errstate(divide="ignore"):
            cost = network.length[self.link_section] / speed[self.link_section]
        return np.where(self.link_blocked, -1.0, cost)

    def section_between(self, f, t):
        """Section used to go from node ``f`` to node ``t`` (``-1`` if none)."""
        index = self._link_index.get((f, t))
        return -1 if index is None else int(self.link_section[index])


class ShortestPathSolver:
    """Base class: computes shortest path trees on a :class:`NodeGraph` for given link costs."""

    def __init__(self, graph):
        self.graph = graph
        self._cache_key = None
        self._cache = None

    def _prepared(self, costs):
        """Solver-specific structures for a cost vector, cached while the same array is used."""
        if self._cache_key is not costs:
            self._cache_key, self._cache = costs, self._prepare(costs)
        return self._cache

    def _prepare(self, costs):
        return costs

    def tree(self, origin, costs):
        """Return ``(previous_node, previous_section)`` arrays (``-1`` when unreachable)."""
        raise NotImplementedError

    def path(self, origin, destination, costs, tree=None):
        """Nodes and sections from ``origin`` to ``destination`` (``None`` if no route)."""
        previous_node, previous_section = tree if tree is not None else self.tree(origin, costs)
        nodes, sections, node = [destination], [], destination
        while node != origin:
            section = previous_section[node]
            if section == -1:
                return None
            sections.append(int(section))
            node = int(previous_node[node])
            nodes.append(node)
        return nodes[::-1], sections[::-1]


class LegacyDijkstra(ShortestPathSolver):
    """Replica of the original dense Dijkstra (see module docstring)."""

    def _prepare(self, costs):
        graph = self.graph
        n = graph.n_nodes
        cost = np.full((n, n), -1.0)
        section = np.full((n, n), -1, dtype=int)
        cost[graph.link_from, graph.link_to] = costs
        section[graph.link_from, graph.link_to] = graph.link_section
        return cost, section

    def tree(self, origin, costs):
        cost, section = self._prepared(costs)
        n = self.graph.n_nodes
        dist = np.full(n, INT_MAX)
        done = np.zeros(n, dtype=bool)
        previous_node = np.full(n, -1, dtype=int)
        previous_section = np.full(n, -1, dtype=int)
        dist[origin] = 0.0
        for _ in range(n - 1):
            open_dist = np.where(done, np.inf, dist)
            u, bound, start = -1, INT_MAX, 0
            while True:     # sequential scan: keep a vertex if more than 1 unit below the current one
                candidates = np.flatnonzero(open_dist[start:] < bound - 1)
                if not candidates.size:
                    break
                u = start + int(candidates[0])
                bound, start = open_dist[u], u + 1
            if u == -1:
                break
            done[u] = True
            if dist[u] >= INT_MAX - 1:
                continue
            row = cost[u]
            relax = (~done) & (row > 0) & (dist[u] + row < dist)
            dist[relax] = dist[u] + row[relax]
            previous_node[relax] = u
            previous_section[relax] = section[u, relax]
        return previous_node, previous_section


class ExactDijkstra(ShortestPathSolver):
    """Standard Dijkstra on a sparse graph (scipy)."""

    def _prepare(self, costs):
        graph = self.graph
        usable = (costs > 0) & np.isfinite(costs)
        return csr_matrix((costs[usable], (graph.link_from[usable], graph.link_to[usable])),
                          shape=(graph.n_nodes, graph.n_nodes))

    def tree(self, origin, costs):
        graph = self.graph
        matrix = self._prepared(costs)
        _, predecessors = dijkstra(matrix, directed=True, indices=origin, return_predecessors=True)
        previous_node = np.where(predecessors < 0, -1, predecessors)
        previous_section = np.full(graph.n_nodes, -1, dtype=int)
        for node in np.flatnonzero(previous_node >= 0):
            previous_section[node] = graph.section_between(int(previous_node[node]), int(node))
        return previous_node, previous_section


def make_solver(graph, legacy=True):
    """Solver matching the compatibility mode."""
    return LegacyDijkstra(graph) if legacy else ExactDijkstra(graph)
