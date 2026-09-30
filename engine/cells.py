"""
Discretisation of the network for the dynamic assignment.

Each section used by a path is cut into cells of length ``free speed x time step`` (their number is
rounded), so that people walking at free speed cross one cell per time step; cell storage and
densities use this length, the cell geometries are the actual pieces of the section. Boundary
sections and unused sections are a single cell; boundary cells have no storage limit (they stand for
the outside of the network).

The solver works on *entries*: the (cell, path) pairs, i.e. the people of a cell following a given
path, sorted by cell then path, with the entries before and after them on their path.
"""
from dataclasses import dataclass

import numpy as np
import pandas as pd
import shapely
from shapely import ops

from .settings import InputDataError


def build_cells(sections, paths, time_step, boundary_type=1):
    """GeoDataFrame of cells (index = cell id) with their capacities per time step."""
    used = np.zeros(len(sections), dtype=bool)
    used[np.concatenate(paths["sections"].to_numpy())] = True
    boundary = (sections["type"] == boundary_type).to_numpy()
    n_cells = np.where(used & ~boundary, np.round(sections["length"] / (sections["speed"] * time_step)), 1)
    n_cells = np.maximum(n_cells, 1).astype(int)

    cells = sections.loc[sections.index.repeat(n_cells)].rename_axis("section").reset_index()
    sub = cells.groupby("section").cumcount().to_numpy()
    n = n_cells[cells["section"]]
    cells["sub"] = sub
    cells["length"] = cells["speed"] * time_step
    cells["geometry"] = [line if k == 1 else ops.substring(line, i / k, (i + 1) / k, normalized=True)
                         for line, i, k in zip(cells.geometry, sub, n)]
    cells["boundary"] = boundary[cells["section"]]
    cells["surface"] = cells["width"] * cells["length"]
    cells["max_population"] = np.where(cells["boundary"], np.inf, cells["max_density"] * cells["surface"])
    cells["capacity_1w"] = cells["fr_1w"] * cells["width"] * time_step / 60     # people per time step
    cells["capacity_2w"] = cells["fr_2w"] * cells["width"] * time_step / 60
    cells["pop_init"] = cells["pop_init"] / n
    return cells.set_geometry("geometry")


@dataclass
class Entries:
    """(cell, path) pairs sorted by cell then path (arrays of the same length)."""
    cell: np.ndarray
    path: np.ndarray
    direction: np.ndarray       # 1: drawing direction of the section, 2: opposite
    first: np.ndarray           # first cell of its path
    previous: np.ndarray        # entry before on the same path (-1 if first)
    next: np.ndarray            # entry after on the same path (-1 if last)

    @classmethod
    def build(cls, cells, paths):
        legs = paths[["sections", "directions"]].explode(["sections", "directions"]).astype(int)
        legs = legs.rename_axis("path").reset_index()
        legs["leg"] = legs.groupby("path").cumcount()
        cell_ids = cells[["section", "sub"]].rename_axis("cell").reset_index()
        rows = legs.merge(cell_ids, left_on="sections", right_on="section")
        rows["order"] = np.where(rows["directions"] == 1, rows["sub"], -rows["sub"])
        rows = rows.sort_values(["path", "leg", "order"], ignore_index=True)
        same_path = lambda shift: (rows["path"].shift(shift) == rows["path"]).to_numpy()
        previous = np.where(same_path(1), np.arange(len(rows)) - 1, -1)
        following = np.where(same_path(-1), np.arange(len(rows)) + 1, -1)
        if rows.duplicated(["cell", "path"]).any():
            raise InputDataError("A path goes twice through the same cell (U-turn or loop).")

        order = np.lexsort((rows["path"], rows["cell"]))        # final order: by cell, then path
        new_index = np.empty_like(order)
        new_index[order] = np.arange(len(order))
        relink = lambda links: np.where(links[order] >= 0, new_index[np.maximum(links[order], 0)], -1)
        return cls(rows["cell"].to_numpy()[order], rows["path"].to_numpy()[order],
                   rows["directions"].to_numpy()[order], previous[order] == -1, relink(previous), relink(following))
