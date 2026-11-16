"""
Behavioural curves, linearly interpolated and constant beyond their range. Section types without a
curve keep a factor of 1.
"""
import numpy as np
from scipy.interpolate import RegularGridInterpolator


class SpeedCurves:
    """Route choice: share of the free speed kept as a function of the static density.

    :param table: DataFrame indexed by density, one column per section type.
    """

    def __init__(self, table):
        self.table = table

    def __call__(self, density, section_type):
        factors = np.ones(len(density))
        for value in np.intersect1d(section_type, self.table.columns):
            mask = section_type == value
            factors[mask] = np.interp(density[mask], self.table.index.to_numpy(float),
                                      self.table[value].to_numpy(float))
        return factors


class FlowDensityCurves:
    """Dynamic assignment: factor on flow and speed as a function of (density, share of the direction).

    :param tables: ``{section type: DataFrame}`` indexed by density, columns = direction shares (0 to 1).
    """

    def __init__(self, tables):
        self.tables = tables
        self._interpolators = {t: RegularGridInterpolator((table.index.to_numpy(float),
                                                            table.columns.to_numpy(float)), table.to_numpy(float))
                               for t, table in tables.items()}

    def __call__(self, density, share, section_type):
        factors = np.ones(len(density))
        for value, interpolate in self._interpolators.items():
            mask = section_type == value
            (d0, d1), (s0, s1) = ((axis[0], axis[-1]) for axis in interpolate.grid)
            factors[mask] = interpolate(np.column_stack([np.clip(density[mask], d0, d1),
                                                         np.clip(share[mask], s0, s1)]))
        return factors

    def both_directions(self, density, share, section_type):
        """Factors of the two directions at once: ``share`` (n, 2) -> array (n, 2), the same values as calling the
        curves for each direction, with one interpolation per section type"""
        factors = np.ones(share.shape)
        for value, interpolate in self._interpolators.items():
            mask = section_type == value
            count = int(mask.sum())
            if not count:
                continue
            (d0, d1), (s0, s1) = ((axis[0], axis[-1]) for axis in interpolate.grid)
            points = np.column_stack([np.tile(np.clip(density[mask], d0, d1), 2),
                                      np.clip(share[mask].T.ravel(), s0, s1)])
            factors[mask] = interpolate(points).reshape(2, count).T
        return factors
