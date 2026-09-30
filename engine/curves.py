"""
Behavioural curves, linearly interpolated and constant beyond their range.

* Speed/density curves (route choice): DataFrame indexed by density, one column per section type,
  values = share of the free speed.
* Flow/density curves (dynamic assignment): ``{type: DataFrame}`` indexed by density, one column per
  share of people walking in the direction, values = factor applied to the flow and the speed.

Section types without curve keep a factor of 1.
"""
import numpy as np
from scipy.interpolate import RegularGridInterpolator


def speed_factors(curves, density, section_type):
    """Share of the free speed for arrays of densities and section types."""
    factors = np.ones(len(density))
    if curves is None:
        return factors
    for value in np.unique(section_type):
        if value in curves.columns:
            mask = section_type == value
            factors[mask] = np.interp(density[mask], curves.index.to_numpy(float), curves[value].to_numpy(float))
    return factors


class FlowDensity:
    """Flow/density factors as a function of (density, direction share) per section type."""

    def __init__(self, tables):
        self.interpolators = {}
        for section_type, table in tables.items():
            grid = (table.index.to_numpy(float), table.columns.to_numpy(float))
            self.interpolators[section_type] = (RegularGridInterpolator(grid, table.to_numpy(float)), grid)

    def __call__(self, density, share, section_type):
        factors = np.ones(len(density))
        for value, (interpolate, (densities, shares)) in self.interpolators.items():
            mask = section_type == value
            points = np.column_stack([np.clip(density[mask], densities[0], densities[-1]),
                                      np.clip(share[mask], shares[0], shares[-1])])
            factors[mask] = interpolate(points)
        return factors
