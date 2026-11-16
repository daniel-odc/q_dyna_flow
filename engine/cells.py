"""
Discretisation of the network for the dynamic assignment.

Each section used by a path is cut into cells of length ``free speed x time step`` (their number is
rounded), so that people walking at free speed cross one cell per time step; storage and densities use
this length, the cell geometries are the actual pieces of the section. Connector sections and unused
sections are a single cell; connector cells have no storage limit (they stand for the outside). Internal units
(see :mod:`~q_dyna_flow.engine.units`): the surface is length x size, capacities are people per time step.
"""
import numpy as np
from shapely import ops

from . import config as cfg
from .errors import InputDataError
from .translation import tr


class CellNetwork:
    """Cells (GeoDataFrame ``cells``) and the (cell, path) *entries* followed by the simulation.

    Entry arrays, sorted by cell then path: ``cell``, ``path``, ``direction`` (0 = drawing direction,
    1 = opposite), ``first`` (first cell of the path), ``previous`` / ``next`` (entry before / after on
    the same path, -1 if none).
    """

    def __init__(self, routes, time_step):
        self.routes = routes
        self.time_step = time_step
        self.cells = self._build_cells()
        self._build_entries()

    def _build_cells(self):
        s, dt = self.routes.network.sections, self.time_step
        used = np.zeros(len(s), dtype=bool)
        used[self.routes.legs()[cfg.f_sections]] = True
        connector = (s[cfg.f_type] == cfg.CONNECTOR_TYPE).to_numpy()
        n_cells = np.where(used & ~connector, np.round(s[cfg.f_length] / (s[cfg.f_speed] * dt)), 1)
        n_cells = np.maximum(n_cells, 1).astype(int)

        cells = s.loc[s.index.repeat(n_cells)].rename_axis(cfg.f_section).reset_index()
        sub, n = cells.groupby(cfg.f_section).cumcount().to_numpy(), n_cells[cells[cfg.f_section]]
        cells[cfg.f_sub] = sub
        cells[cfg.f_geometry] = [line if k == 1 else ops.substring(line, i / k, (i + 1) / k, normalized=True)
                             for line, i, k in zip(cells.geometry, sub, n)]
        cells[cfg.f_length] = cells[cfg.f_speed] * dt
        cells[cfg.f_connector] = connector[cells[cfg.f_section]]
        cells[cfg.f_surface] = cells[cfg.f_size] * cells[cfg.f_length]
        cells[cfg.f_max_pop] = np.where(cells[cfg.f_connector], np.inf, cells[cfg.f_max_density] * cells[cfg.f_surface])
        cells[cfg.f_capacity_1w] = cells[cfg.f_fr_1w] * cells[cfg.f_size] * dt
        cells[cfg.f_capacity_2w] = cells[cfg.f_fr_2w] * cells[cfg.f_size] * dt
        cells[cfg.f_pop_init] = cells[cfg.f_pop_init] / n
        return cells.set_geometry(cfg.f_geometry)

    def _build_entries(self):
        legs = self.routes.legs().rename_axis(cfg.f_path).reset_index()
        legs[cfg.f_leg] = legs.groupby(cfg.f_path).cumcount()
        cell_ids = self.cells[[cfg.f_section, cfg.f_sub]].rename_axis(cfg.f_cell).reset_index()
        rows = legs.merge(cell_ids, left_on=cfg.f_sections, right_on=cfg.f_section)
        rows[cfg.f_order] = np.where(rows[cfg.f_directions] == 1, rows[cfg.f_sub], -rows[cfg.f_sub])
        rows = rows.sort_values([cfg.f_path, cfg.f_leg, cfg.f_order], ignore_index=True)
        if rows.duplicated([cfg.f_cell, cfg.f_path]).any():
            raise InputDataError(tr('A path goes twice through the same cell (U-turn or loop).'))
        same_path = lambda shift: (rows[cfg.f_path].shift(shift) == rows[cfg.f_path]).to_numpy()
        previous = np.where(same_path(1), np.arange(len(rows)) - 1, -1)
        following = np.where(same_path(-1), np.arange(len(rows)) + 1, -1)

        order = np.lexsort((rows[cfg.f_path], rows[cfg.f_cell]))     # final order: by cell, then path
        rank = np.empty_like(order)
        rank[order] = np.arange(len(order))
        relink = lambda links: np.where(links[order] >= 0, rank[np.maximum(links[order], 0)], -1)
        self.cell = rows[cfg.f_cell].to_numpy()[order]
        self.path = rows[cfg.f_path].to_numpy()[order]
        self.direction = rows[cfg.f_directions].to_numpy()[order] - 1
        self.first = previous[order] == -1
        self._key = self.cell * 2 + self.direction          # cell and direction of each entry, for per_direction
        self.previous, self.next = relink(previous), relink(following)

    def __len__(self):
        return len(self.cells)

    def column(self, name):
        return self.cells[name].to_numpy()

    def per_direction(self, values):
        """Sum of entry values per cell and direction: array (cells, 2)."""
        return np.bincount(self._key, values, 2 * len(self)).reshape(-1, 2)
