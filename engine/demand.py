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
    :param matrix: demand, index = origin ids, columns = destination ids.
    :param profiles: one row per profile, columns = interval start times (minutes).
    :param profile_ids: profile of each OD pair, same layout as ``matrix`` (default: profile 0).
    """

    def __init__(self, od_nodes, matrix, profiles, profile_ids=None):
        self.od_nodes = od_nodes.reset_index(drop=True) if od_nodes is not None else None
        self.matrix = matrix
        self.profiles = profiles
        self.profile_ids = profile_ids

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

    def od_pairs(self):
        """DataFrame (index = (origin, destination) ids) of the pairs with a demand and their profile; the demand
        from an OD node to itself is left out (see :meth:`same_od`)."""
        demand = self.matrix.stack()
        demand = demand[(demand > cfg.MIN_DEMAND) & (demand.index.get_level_values(0) !=
                                                     demand.index.get_level_values(1))]
        profiles = (self.profile_ids.stack().reindex(demand.index).fillna(0).astype(int)
                    if self.profile_ids is not None else 0)
        return pd.DataFrame({cfg.f_demand: demand, cfg.f_profile: profiles})

    def same_od(self):
        """``{(od, od): demand}`` of the demand from an OD node to itself (no route: not assigned)"""
        demand = self.matrix.stack()
        demand = demand[(demand > cfg.MIN_DEMAND) & (demand.index.get_level_values(0) ==
                                                     demand.index.get_level_values(1))]
        return {pair: float(value) for pair, value in demand.items()}

    def per_step(self, time_step, n_steps, smooth=False):
        """Share of the demand of each profile entering at each time step: array (profiles, steps)."""
        interval = (self.profiles.columns[1] - self.profiles.columns[0]) * 60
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
