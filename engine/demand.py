"""
Demand: origin/destination nodes, OD matrix and time profiles.

* :class:`ODNodes` - the points where the demand enters or leaves the network,
* :class:`ODMatrix` - number of people per OD pair and the profile used by each pair,
* :class:`DemandProfiles` - share of the OD demand entering the network over time.

OD nodes are identified internally by their *record index* (order in the OD-node layer);
their user identifiers (``OD_ID`` field) are only used in files.
"""
import logging

import numpy as np

from ._numeric import c_round, c_trunc, legacy_float, legacy_int
from .exceptions import InputDataError

log = logging.getLogger(__name__)

MIN_OD_DEMAND = 0.00001   # OD cells below this value are ignored


class ODNodes:
    """Origin / destination points.

    :param user_id: identifiers of the nodes (``OD_ID`` field).
    :param x, y: coordinates.
    """

    def __init__(self, user_id, x, y):
        self.user_id = np.asarray(user_id, dtype=int)
        self.x = np.asarray(x, dtype=float)
        self.y = np.asarray(y, dtype=float)

    def __len__(self):
        return len(self.user_id)

    @classmethod
    def from_geodataframe(cls, frame, id_field="OD_ID"):
        """Build the OD nodes from a point GeoDataFrame."""
        column = next((c for c in frame.columns if c.lower() == id_field.lower()), None)
        if column is None:
            raise InputDataError(f"Field '{id_field}' not found in the OD-node layer.")
        points = [geometry.coords[0] if geometry.geom_type == "Point" else list(geometry.geoms)[0].coords[0]
                  for geometry in frame.geometry.values]
        return cls([legacy_int(value) for value in frame[column].tolist()],
                   [p[0] for p in points], [p[1] for p in points])

    def index_of(self, user_id):
        """Record index of a node from its user id (``-1`` if unknown)."""
        matches = np.flatnonzero(self.user_id == user_id)
        return int(matches[0]) if matches.size else -1


class ODMatrix:
    """Demand and profile id for every OD pair, indexed by OD-node record index."""

    def __init__(self, demand, profile_id):
        self.demand = np.asarray(demand, dtype=float)
        self.profile_id = np.asarray(profile_id, dtype=int)

    @classmethod
    def from_tables(cls, matrix_rows, profile_rows, od_nodes):
        """Build the matrix from the legacy tables (first row / column = OD user ids).

        :param profile_rows: profile id table with the same layout, or ``None`` (all profiles = 0).
        """
        n = len(od_nodes)
        demand = np.zeros((n, n))
        profile_id = np.zeros((n, n), dtype=int)
        use_profiles = profile_rows is not None
        if use_profiles and (len(profile_rows) != len(matrix_rows) or len(profile_rows[0]) != len(matrix_rows[0])):
            log.error("OD matrix and OD profiles do not have the same size (profiles list used instead of OD "
                      "profiles?). All profiles set to 0.")
            use_profiles = False
        header = matrix_rows[0]
        for row_index in range(1, len(matrix_rows)):
            origin = od_nodes.index_of(legacy_int(matrix_rows[row_index][0]))
            if origin == -1:
                raise InputDataError(f"OD node {matrix_rows[row_index][0]} of the OD matrix is not in the OD-node layer.")
            for col_index in range(1, len(header)):
                destination = od_nodes.index_of(legacy_int(header[col_index]))
                if destination == -1:
                    raise InputDataError(f"OD node {header[col_index]} of the OD matrix is not in the OD-node layer.")
                demand[origin, destination] = legacy_float(matrix_rows[row_index][col_index])
                if use_profiles:
                    profile_id[origin, destination] = legacy_int(profile_rows[row_index][col_index])
        return cls(demand, profile_id)

    @property
    def total(self):
        return float(self.demand.sum())

    def pairs(self):
        """(origin, destination) record indexes of the OD pairs with a demand, row by row."""
        origins, destinations = np.nonzero(self.demand > MIN_OD_DEMAND)
        return list(zip(origins.tolist(), destinations.tolist()))


class DemandProfiles:
    """Time profiles of the demand.

    :param times_minutes: start time of each profile interval (minutes).
    :param shares: array (n_profiles, n_intervals): share of the demand entering in each interval.
    :param profile_labels: first column of the profile file (for information only: profiles are
        referenced by their row index, starting at 0).
    """

    def __init__(self, times_minutes, shares, profile_labels=None):
        self.times_minutes = np.asarray(times_minutes, dtype=float)
        self.shares = np.atleast_2d(np.asarray(shares, dtype=float))
        self.profile_labels = profile_labels if profile_labels is not None else list(range(len(self.shares)))

    @classmethod
    def from_table(cls, rows):
        """Build from the legacy profile table (header = times in minutes, first column = labels)."""
        full = [[legacy_float(value) for value in row] for row in rows]
        return cls(full[0][1:], [row[1:] for row in full[1:]], [row[0] for row in full[1:]])

    def __len__(self):
        return len(self.shares)

    @property
    def step_seconds(self):
        """Duration of a profile interval (seconds)."""
        if len(self.times_minutes) < 2:
            raise InputDataError("The demand profile file needs at least two time columns.")
        return c_round(60 * (self.times_minutes[1] - self.times_minutes[0]))

    def check_used(self, used_ids):
        """Raise if a profile id referenced by the OD profiles does not exist."""
        if len(used_ids) and max(used_ids) > len(self) - 1:
            raise InputDataError(f"Profile {max(used_ids)} of the OD profiles is not available in the profile list.")

    def last_entry_time(self, used_ids):
        """Start time (s) of the last interval where a used profile injects demand."""
        used = set(int(i) for i in used_ids)
        rows = [i for i in range(len(self)) if i in used]
        # The legacy scan also includes the label column (index 0 of the full table).
        full = np.column_stack([np.asarray(self.profile_labels, dtype=float), self.shares])
        header = np.concatenate([[0.0], self.times_minutes])
        for column in range(full.shape[1] - 1, -1, -1):
            if full[rows, column].sum() > 0.0001:
                return 60 * header[column]
        return 0.0

    def split(self, time_step, n_steps, smooth=False):
        """Shares per simulation time step: array (n_profiles, n_steps)."""
        step_user = self.step_seconds
        if step_user < time_step:
            raise InputDataError(f"The demand profile time step ({step_user:.0f} s) is shorter than the "
                                 f"simulation time step ({time_step:.0f} s).")
        n_sub = int(c_round(step_user / time_step))
        n_user = self.shares.shape[1]
        split = np.zeros((len(self), n_steps))
        if n_sub == 1:
            columns = min(n_user, n_steps)
            split[:, :columns] = self.shares[:, :columns]
            return split
        for profile in range(len(self)):
            for step in range(n_user):
                share = self.shares[profile, step]
                start = step * n_sub
                if start >= n_steps:
                    break
                indexes = np.arange(start, min(start + n_sub, n_steps))
                if abs(share - 1) < 0.0001:
                    split[profile, indexes] = 0.0
                    split[profile, start] = 1.0
                elif smooth:
                    time_user = step * step_user
                    next_share = self.shares[profile, step + 1] if step < n_user - 1 else 0.0
                    sub = np.arange(start, start + n_sub) * time_step
                    values = (sub - time_user) / step_user * (next_share - share) + share
                    total = values.sum()
                    values = np.zeros(n_sub) if abs(total) < 0.00001 else values / total * share
                    split[profile, indexes] = values[:len(indexes)]
                else:
                    split[profile, indexes] = share / n_sub
        return split


def offset_profiles_with_walk_time(split_profiles, paths, time_step):
    """One profile per path, delayed so that people arrive at the destination following the profile.

    The profile of each path is shifted by ``max walk time - path walk time``. Row ``i`` of the
    returned array is the profile of path ``i``.

    :returns: (per-path profiles array, new last entry time in seconds)
    """
    n_steps = split_profiles.shape[1]
    walk_times = [c_round(path.travel_time) for path in paths]
    max_walk = max([0.0] + [w for w in walk_times if w > 0])
    total_offset = c_trunc(max_walk / time_step)
    if total_offset < 0 or total_offset > n_steps:
        total_offset = 0
    shifted = np.zeros((len(paths), n_steps))
    last_column = 0
    for index, path in enumerate(paths):
        offset = max(0, c_trunc(total_offset - walk_times[index] / time_step))
        source = split_profiles[path.profile_id]
        if offset < n_steps:
            shifted[index, offset:] = source[:n_steps - offset]
        positive = np.flatnonzero(source[:n_steps - offset] > 0.00001)
        if positive.size:
            last_column = max(last_column, int(positive[-1]) + offset)
    log.info("Profiles offset with walk times (max offset %.0f s).", max_walk)
    return shifted, last_column * time_step


__all__ = ["ODNodes", "ODMatrix", "DemandProfiles", "offset_profiles_with_walk_time"]
