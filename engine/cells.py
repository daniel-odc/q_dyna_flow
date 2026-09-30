"""
Discretisation of the network into cells for the dynamic assignment.

Each section used by a path (boundaries excepted) is split into cells of length
``free_speed * time_step``, so that people cross one cell per time step at free speed.
Boundary sections and sections used by no path are kept as a single cell.

The dynamic solver works on *entries*: one entry per (cell, path) pair, i.e. the part of the
population of a cell that follows a given path. Entries are sorted by cell then by path, which
is the order used by the original engine (so that sums are computed in the same order).
"""
import logging

import numpy as np
import shapely
from shapely import ops

from ._numeric import c_round
from .exceptions import InputDataError, UTurnError

log = logging.getLogger(__name__)


class CellNetwork:
    """Cells of a network and the (cell, path) entries of the dynamic solver.

    Cell attributes (numpy arrays, one value per cell): ``section``, ``length``, ``width``,
    ``surface``, ``max_population``, ``max_density``, ``flow_rate_1w`` and ``flow_rate_2w``
    (people per time step), ``free_speed``, ``section_type``, ``initial_population``,
    ``node_from`` / ``node_to`` (only at section ends, else -1), plus ``name`` and ``wkt`` lists.
    """

    def __init__(self, network, paths, time_step, boundary_type=1):
        self.network = network
        self.paths = paths
        self.time_step = time_step
        self.boundary_type = boundary_type
        self._build_cells()
        self.path_cells = [self._path_cells(path) for path in paths]
        self._build_entries()

    # ------------------------------------------------------------------ cells
    def _build_cells(self):
        network, dt = self.network, self.time_step
        used = np.zeros(network.n, dtype=bool)
        for path in self.paths:
            used[path.sections] = True
        records = []
        for s in range(network.n):
            length_2d, length_3d = network.lengths_2d_3d(s)
            dx = network.free_speed[s] * dt
            dx_2d = dx * length_2d / length_3d if abs(length_2d - length_3d) > 0.1 else dx
            if network.section_type[s] == self.boundary_type or not used[s]:
                n_cells = 1
            else:
                n_cells = max(1, int(c_round(length_2d / dx_2d)))
            records.append((s, n_cells, dx, dx_2d))
        self.first_cell = np.zeros(network.n, dtype=int)
        self.n_cells_of_section = np.zeros(network.n, dtype=int)
        section, length, wkt, node_from, node_to, sub_index = [], [], [], [], [], []
        for s, n_cells, dx, dx_2d in records:
            self.first_cell[s] = len(section)
            self.n_cells_of_section[s] = n_cells
            pieces = self._split_geometry(s, n_cells, dx_2d)
            for i in range(n_cells):
                section.append(s)
                length.append(dx)
                sub_index.append(i)
                wkt.append(pieces[i])
                node_from.append(network.node_from[s] if i == 0 else -1)
                node_to.append(network.node_to[s] if i == n_cells - 1 else -1)
        self.section = np.array(section, dtype=int)
        self.sub_index = np.array(sub_index, dtype=int)
        self.length = np.array(length)
        self.wkt = wkt
        self.node_from = np.array(node_from, dtype=int)
        self.node_to = np.array(node_to, dtype=int)
        s = self.section
        self.width = network.width[s]
        self.surface = self.width * self.length
        self.max_density = network.max_density[s]
        self.max_population = self.max_density * self.surface
        self.flow_rate_1w = network.flow_rate_1w[s] * self.width * (self.time_step / 60)
        self.flow_rate_2w = network.flow_rate_2w[s] * self.width * (self.time_step / 60)
        self.free_speed = network.free_speed[s]
        self.section_type = network.section_type[s]
        self.is_boundary = self.section_type == self.boundary_type
        self.initial_population = network.initial_population[s] / self.n_cells_of_section[s]
        self.name = [network.name[i] for i in s]
        log.info("Network split into %d cells.", self.n)

    def _split_geometry(self, s, n_cells, dx_2d):
        """WKT of the cells of a section (visual only: the last cell takes the remainder)."""
        if n_cells == 1:
            return [self.network.wkt[s]]
        line = shapely.LineString(self.network.coords[s][:, :2])
        cuts = [min(i * dx_2d, line.length) for i in range(n_cells)] + [line.length]
        return [shapely.to_wkt(ops.substring(line, cuts[i], cuts[i + 1]), rounding_precision=6)
                for i in range(n_cells)]

    @property
    def n(self):
        return len(self.section)

    # ------------------------------------------------------------------ paths
    def _path_cells(self, path):
        cells = []
        for position, s in enumerate(path.sections):
            first = self.first_cell[s]
            last = first + self.n_cells_of_section[s] - 1
            start_node = path.nodes[position]
            if self.node_from[first] == start_node:
                cells.extend(range(first, last + 1))
            elif self.node_to[last] == start_node:
                cells.extend(range(last, first - 1, -1))
            else:
                raise InputDataError(f"Node {start_node} of a path is not an end of section {s}.")
        return cells

    def _build_entries(self):
        cell, path_index, position, direction = [], [], [], []
        for p, (path, cells) in enumerate(zip(self.paths, self.path_cells)):
            section_directions = [path.direction_on(k, self.network) for k in range(len(path.sections))]
            k = 0
            for s_position, s in enumerate(path.sections):
                for _ in range(self.n_cells_of_section[s]):
                    cell.append(cells[k])
                    path_index.append(p)
                    position.append(k)
                    direction.append(section_directions[s_position])
                    k += 1
        cell, path_index, position = np.array(cell, dtype=int), np.array(path_index, dtype=int), np.array(position)
        order = np.lexsort((position, path_index, cell))
        self.entry_cell = cell[order]
        self.entry_path = path_index[order]
        self.entry_position = position[order]
        self.entry_direction = np.array(direction, dtype=int)[order]
        pairs = self.entry_cell * max(len(self.paths), 1) + self.entry_path
        if len(np.unique(pairs)) != len(pairs):
            raise UTurnError("A path goes twice through the same cell (U-turn or loop): fix the path list.")
        # Previous / next entry of the same path
        lookup = {(int(p), int(k)): e for e, (p, k) in enumerate(zip(self.entry_path, self.entry_position))}
        lengths = [len(c) for c in self.path_cells]
        self.entry_previous = np.array([lookup[(int(p), int(k) - 1)] if k > 0 else -1
                                        for p, k in zip(self.entry_path, self.entry_position)], dtype=int)
        self.entry_next = np.array([lookup[(int(p), int(k) + 1)] if k < lengths[p] - 1 else -1
                                    for p, k in zip(self.entry_path, self.entry_position)], dtype=int)
        self.entry_is_first = self.entry_position == 0
        self.entry_is_last = self.entry_next == -1
        self.first_entry_of_path = np.array([lookup[(p, 0)] for p in range(len(self.paths))], dtype=int)

    @property
    def n_entries(self):
        return len(self.entry_cell)

    def undersized_sections(self, dx):
        """Non-boundary sections shorter than half the reference cell length ``dx``."""
        network = self.network
        mask = (network.section_type != self.boundary_type) & (network.length < dx / 2)
        return np.flatnonzero(mask)
