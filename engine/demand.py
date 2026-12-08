"""
The demand: OD nodes, OD matrix and time profiles.

A profile table has one row per profile (numbered from 0) and one column per interval, labelled by
its start time in minutes; values are the share of the OD demand entering during the interval. A
share of 100 % enters at once at the start of its interval; other shares are spread evenly over the
interval, or linearly towards the next interval when smoothing.
"""
import numpy as np
import pandas as pd
import geopandas as gpd

from . import config as cfg
from .errors import InputDataError
from .network import find_column
from .translation import tr


class Demand:
    """OD nodes, demand and profiles.

    :param od_nodes: point GeoDataFrame with an id column ``cfg.f_od_id``.
    :param matrix: demand, index = origin ids, columns = destination ids; NaN: the pair has no record (no demand,
        blank cell in the interface), 0: a record of a null demand.
    :param profiles: one row per profile, columns = interval start times (minutes).
    :param profile_ids: profile of each OD pair, same layout as ``matrix`` (default: profile 0).

    ``profile_ids`` always has the shape of the matrix: rows and columns added (profile 0) or removed with those of
    the matrix (None with an empty matrix).

    Giving the OD nodes afterwards (``od_nodes = ...``) shows every node as origin and destination: the matrix gets a
    row and a column for each (blank), and keeps those of the ids that are not nodes only if they have records.
    """

    def __init__(self, od_nodes, matrix, profiles, profile_ids=None):
        self._od_nodes = od_nodes.reset_index(drop=True) if od_nodes is not None else None
        self._profile_ids = profile_ids
        self.matrix = matrix
        self.profiles = profiles

    @property
    def od_nodes(self):
        return self._od_nodes

    @od_nodes.setter
    def od_nodes(self, od_nodes):
        self._od_nodes = od_nodes.reset_index(drop=True) if od_nodes is not None else None
        self.fit_to_nodes()

    def fit_to_nodes(self):
        """Every OD node is a row and a column of the matrix (blank cells: no record); the ids that are not nodes are kept
        if they have records"""
        if self._od_nodes is None or self._od_nodes.empty:
            return
        ids = list(dict.fromkeys(self._od_nodes[cfg.f_od_id].tolist()))
        known, matrix = set(ids), self._matrix
        index = ids + [i for i in matrix.index[matrix.notna().any(axis=1)] if i not in known]
        columns = ids + [i for i in matrix.columns[matrix.notna().any(axis=0)] if i not in known]
        if list(matrix.index) != index or list(matrix.columns) != columns:
            self.matrix = matrix.reindex(index=index, columns=columns).astype(float)

    # # Matrix and profile of each OD pair -----------------------------------------------------------
    @property
    def matrix(self):
        return self._matrix

    @matrix.setter
    def matrix(self, matrix):
        self._matrix = matrix if matrix is not None else pd.DataFrame()
        self._fit_profile_ids()

    @property
    def profile_ids(self):
        return self._profile_ids

    @profile_ids.setter
    def profile_ids(self, profile_ids):
        self._profile_ids = profile_ids
        self._fit_profile_ids()

    def _fit_profile_ids(self):
        """Profile of each OD pair with the rows and columns of the matrix (new pairs: profile 0)"""
        matrix, ids = self._matrix, self._profile_ids
        if matrix.empty:
            self._profile_ids = None
        elif ids is None:
            self._profile_ids = pd.DataFrame(0, index=matrix.index, columns=matrix.columns)
        elif not (ids.index.equals(matrix.index) and ids.columns.equals(matrix.columns)):
            self._profile_ids = ids.reindex(index=matrix.index, columns=matrix.columns).fillna(0).astype(int)

    def load_from_file(self, path, layout=None, columns=None):
        """OD matrix read from a file (formats and layouts: :mod:`~q_dyna_flow.engine.matrix_files_import`); the
        profiles of the OD pairs follow its shape.
        :param layout, columns: layout of the file and its "from, to, volume" columns (None: guessed), see
            :func:`~q_dyna_flow.engine.matrix_files_import.grid_to_matrix`
        :return: the matrix"""
        from .matrix_files_import import read_matrix
        return self._set_imported(read_matrix(path, layout, columns))

    def load_from_grid(self, grid, layout=None, columns=None):
        """OD matrix of a grid already read (:func:`~q_dyna_flow.engine.matrix_files_import.read_grid`)"""
        from .matrix_files_import import grid_to_matrix
        return self._set_imported(grid_to_matrix(grid, layout, columns))

    def _set_imported(self, matrix):
        """Matrix of a file: the zeros are no records (the file lists the pairs that have a demand)"""
        self.matrix = matrix.where(matrix != 0)
        self.fit_to_nodes()
        return self.matrix

    @property
    def emitted(self):
        """Demand from each origin (Series)"""
        return self._matrix.sum(axis=1)

    @property
    def attracted(self):
        """Demand to each destination (Series)"""
        return self._matrix.sum(axis=0)

    @property
    def total(self):
        return float(np.nansum(self._matrix.to_numpy())) if not self._matrix.empty else 0.0

    def n_pairs(self):
        """Number of OD pairs with a demand (the pair from a node to itself left out, see :meth:`same_od`)"""
        matrix = self._matrix
        if matrix.empty:
            return 0
        count = int(np.count_nonzero(matrix.to_numpy(dtype=float) > cfg.MIN_DEMAND))
        common = matrix.index.intersection(matrix.columns)
        if len(common):
            count -= int(np.count_nonzero(np.diag(matrix.loc[common, common].to_numpy(dtype=float)) > cfg.MIN_DEMAND))
        return count

    def set_total(self, total, origin=None, destination=None):
        """Scales the row of an origin (or the column of a destination) so that it sums to ``total``; a row
        summing to 0 gets the total evenly over its pairs (the pair from the node to itself left out)."""
        matrix = self._matrix.astype(float)
        node = origin if origin is not None else destination
        cells = matrix.loc[origin] if origin is not None else matrix[destination]
        current = cells.sum()
        if current > 0:
            values = cells * (total / current)
        else:
            others = [od for od in cells.index if od != node] or list(cells.index)
            values = pd.Series(np.nan, index=cells.index)
            values[others] = total / len(others)
        if origin is not None:
            matrix.loc[origin] = values
        else:
            matrix[destination] = values
        self.matrix = matrix

    def add_od(self, od_id, origin=True):
        """Row (origin) or column (destination) without records for an OD id, at the end (an empty matrix gets the id
        as origin and destination)"""
        matrix = self._matrix.astype(float)
        if matrix.index.empty or matrix.columns.empty:
            matrix = pd.DataFrame(np.nan, index=[od_id], columns=[od_id])
        elif origin:
            matrix.loc[od_id] = np.nan
        else:
            matrix[od_id] = np.nan
        self.matrix = matrix

    def remove_od(self, od_id, origin=True):
        """Row (origin) or column (destination) of an OD id removed"""
        matrix = self._matrix.drop(index=od_id) if origin else self._matrix.drop(columns=od_id)
        self.matrix = matrix if not (matrix.index.empty or matrix.columns.empty) else pd.DataFrame()

    @staticmethod
    def od_nodes_from_layer(layer, id_field=cfg.f_od_id):
        """OD nodes from a point layer."""
        column = find_column(layer.columns, id_field)
        if column is None:
            raise InputDataError(tr('Field {field} not found in the OD-node layer.').format(field=id_field))
        return gpd.GeoDataFrame({cfg.f_od_id: pd.to_numeric(layer[column]).astype(int).to_numpy()},
                                geometry=layer.geometry.centroid.values, crs=layer.crs)

    @property
    def ids(self):
        """OD ids in node order (node ``i`` of the network is OD node ``ids[i]``)."""
        return self.od_nodes[cfg.f_od_id].tolist()

    def _pairs_where(self, same):
        """(rows, columns) of the cells of the matrix with a demand, from an OD node to itself (``same``) or to another
        one, in the order of the rows then the columns"""
        values = self.matrix.to_numpy(dtype=float)
        rows, columns = np.nonzero(values > cfg.MIN_DEMAND)                 # NaN (no record) is False
        equal = self.matrix.index.to_numpy()[rows] == self.matrix.columns.to_numpy()[columns]
        keep = equal if same else ~equal
        return rows[keep], columns[keep]

    def od_pairs(self):
        """DataFrame (index = (origin, destination) ids) of the pairs with a demand and their profile; the demand
        from an OD node to itself is left out (see :meth:`same_od`)."""
        rows, columns = self._pairs_where(False)
        matrix = self.matrix
        index = pd.MultiIndex.from_arrays([matrix.index.to_numpy()[rows], matrix.columns.to_numpy()[columns]],
                                          names=[matrix.index.name, matrix.columns.name])
        profiles = (self.profile_ids.reindex(index=matrix.index, columns=matrix.columns).fillna(0).to_numpy()[
                        rows, columns].astype(int) if self.profile_ids is not None else 0)
        return pd.DataFrame({cfg.f_demand: matrix.to_numpy(dtype=float)[rows, columns], cfg.f_profile: profiles},
                            index=index)

    def same_od(self):
        """``{(od, od): demand}`` of the demand from an OD node to itself (no route: not assigned)"""
        rows, columns = self._pairs_where(True)
        values = self.matrix.to_numpy(dtype=float)[rows, columns]
        return {(o, d): float(v) for o, d, v in zip(self.matrix.index.to_numpy()[rows].tolist(),
                                                   self.matrix.columns.to_numpy()[columns].tolist(), values)}

    def per_step(self, time_step, n_steps, smooth=False):
        """Share of the demand of each profile entering at each time step: array (profiles, steps)."""
        columns = self.profiles.columns
        interval = (columns[1] - columns[0]) * 60 if len(columns) > 1 else time_step     # 1 column: ASAP
        n_sub = int(round(interval / time_step))
        if n_sub < 1:
            raise InputDataError(tr('The profile interval ({interval:.0f} s) is shorter than the time step.').format(
                interval=interval))
        shares = self.profiles.to_numpy(dtype=float)
        if smooth:
            following = np.concatenate([shares[:, 1:], np.zeros((len(shares), 1))], axis=1)
            weights = shares[:, :, None] + np.arange(n_sub) / n_sub * (following - shares)[:, :, None]
            total = weights.sum(axis=2, keepdims=True)
            split = np.divide(weights * shares[:, :, None], total, out=np.zeros_like(weights), where=total > 0)
        else:
            split = np.repeat(shares[:, :, None] / n_sub, n_sub, axis=2)
        split[np.isclose(shares, 1.0)] = np.eye(1, n_sub)
        split = split.reshape(len(shares), -1)[:, :n_steps]
        return np.pad(split, ((0, 0), (0, n_steps - split.shape[1])))

    @staticmethod
    def offset_by_walk_time(per_path, walk_times, time_step):
        """Delay each path profile by ``max walk time - walk time`` (profiles given as arrivals)."""
        delays = np.round((max(walk_times) - np.asarray(walk_times)) / time_step).astype(int)
        shifted = np.zeros_like(per_path)
        for row, delay in enumerate(delays):
            shifted[row, delay:] = per_path[row, :per_path.shape[1] - delay]
        return shifted
