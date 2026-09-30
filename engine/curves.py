"""
Behavioural curves.

* :class:`SpeedDensityCurves` - used by the route choice: share of the free speed kept on a
  section as a function of its (static) density, per section type.
* :class:`FlowDensityTable` - used by the dynamic assignment: factor applied to the flow and
  the speed as a function of the density and of the share of people walking in the same
  direction, per section type. The table is pre-interpolated on a regular grid (0.01 ppl/m2
  and 1 % of direction share by default) as in the original engine.
"""
import logging

import numpy as np

from ._numeric import is_legacy_numeric, legacy_float, legacy_int
from .exceptions import InputDataError

log = logging.getLogger(__name__)


class SpeedDensityCurves:
    """Piecewise-linear speed factors per section type.

    :param density: increasing densities (ppl/m2).
    :param factors: dict ``{type: array of factors}`` (same length as ``density``).
    """

    def __init__(self, density, factors):
        self.density = np.asarray(density, dtype=float)
        self.factors = {int(k): np.asarray(v, dtype=float) for k, v in factors.items()}

    @classmethod
    def from_table(cls, rows):
        """Legacy table: header ``label;type1;type2...``, rows ``density;factor1;factor2...``."""
        types = [legacy_int(value) for value in rows[0][1:]]
        for section_type in types:
            if not 1 <= section_type <= 999:
                raise InputDataError(f"{section_type} is not a valid section type in the speed density curves.")
        data = np.array([[legacy_float(value) for value in row] for row in rows[1:]])
        return cls(data[:, 0], {t: data[:, i + 1] for i, t in enumerate(types)})

    @classmethod
    def constant(cls):
        """Curves that never reduce the speed."""
        return cls([0.0], {})

    def factor(self, density, section_type):
        """Speed factor for each (density, type); types without curve get a factor of 0 (legacy)."""
        density = np.atleast_1d(np.asarray(density, dtype=float))
        section_type = np.broadcast_to(np.asarray(section_type), density.shape)
        result = np.zeros_like(density)
        x = self.density
        for value in np.unique(section_type):
            mask = section_type == value
            if int(value) not in self.factors:
                if self.factors:
                    continue    # no curve for this type: factor 0 (link blocked), as in the legacy engine
                result[mask] = 1.0
                continue
            y = self.factors[int(value)]
            d = density[mask]
            index = np.clip(np.searchsorted(x, d, side="left"), 1, max(len(x) - 1, 1))
            if len(x) == 1:
                result[mask] = y[0]
                continue
            x0, x1, y0, y1 = x[index - 1], x[index], y[index - 1], y[index]
            values = y0 + (d - x0) * (y1 - y0) / (x1 - x0)
            values = np.where(d <= x[0], y[0], values)
            values = np.where(d > x[-1], y[-1], values)
            result[mask] = values
        return result


class FlowDensityTable:
    """Flow/speed reduction factors indexed by [density step, direction share step, section type].

    :param table: array (n_density_steps, accuracy + 1, max_type + 1).
    :param accuracy: number of steps per unit (100 = 0.01 resolution).
    """

    def __init__(self, table, accuracy=100):
        self.table = np.asarray(table, dtype=float)
        self.accuracy = accuracy

    @property
    def max_density(self):
        return (self.table.shape[0] - 1) / self.accuracy

    @classmethod
    def from_table(cls, rows, accuracy=100):
        """Build the interpolated table from the legacy file layout.

        The file contains one block per section type::

            TYPE;<type>
            <label>;<share 0>;...;<share 1>
            <density 0>;<factor>;...;<factor>
            ...
        """
        blocks, max_type, max_density = [], 0, 0.0
        for index, row in enumerate(rows):
            if row and row[0].upper() == "TYPE":
                section_type = legacy_int(row[1] if len(row) > 1 else "")
                if not 1 <= section_type <= 999:
                    raise InputDataError(f"{section_type} is not a valid section type in the flow density curves.")
                blocks.append([section_type, index + 1, None])
                if len(blocks) > 1:
                    blocks[-2][2] = index
                max_type = max(max_type, section_type)
            elif row and is_legacy_numeric(row[0]):
                max_density = max(max_density, legacy_float(row[0]))
        if not blocks:
            raise InputDataError("No 'TYPE' block found in the flow density curves.")
        blocks[-1][2] = len(rows)

        epsilon = 1.0 / (100 * accuracy)    # avoid 4.9999999 being truncated to 4.99
        n_density = int(accuracy * max_density + 1)
        table = np.ones((n_density, accuracy + 1, max_type + 1))
        for section_type, start, end in blocks:
            block = np.array([[legacy_float(value) for value in row] for row in rows[start:end]])
            shares, densities, factors = block[0, 1:], block[1:, 0], block[1:, 1:]
            share_index = (accuracy * (shares + epsilon)).astype(int)
            density_index = (accuracy * (densities + epsilon)).astype(int)
            for i, d_index in enumerate(density_index):
                table[d_index, share_index, section_type] = factors[i]
            # Linear interpolation between the given densities
            for k, s_index in enumerate(share_index):
                for i in range(len(density_index) - 1):
                    i1, i2 = density_index[i], density_index[i + 1]
                    f1, f2 = factors[i, k], factors[i + 1, k]
                    steps = np.arange(i1 + 1, i2)
                    table[steps, s_index, section_type] = f1 + (steps - i1) / (i2 - i1) * (f2 - f1)
            # Then between the given direction shares (from the second density step, as in the original)
            for k in range(len(share_index) - 1):
                s1, s2 = share_index[k], share_index[k + 1]
                steps = np.arange(s1 + 1, s2)
                f1 = table[1:, s1, section_type][:, None]
                f2 = table[1:, s2, section_type][:, None]
                table[1:, s1 + 1:s2, section_type] = f1 + (steps - s1) / (s2 - s1) * (f2 - f1)
        log.info("Flow density table: %d types, max density %.2f ppl/m2.", len(blocks), max_density)
        return cls(table, accuracy)

    def lookup(self, density, share, section_type):
        """Factors for arrays of densities, direction shares (0..1) and section types.

        Densities beyond the table use its last row (the legacy engine printed a warning).
        Types without curves get a factor of 1.
        """
        accuracy = self.accuracy
        epsilon = 1.0 / (10 * accuracy)
        d_index = (accuracy * (np.asarray(density) + epsilon)).astype(int)
        s_index = (accuracy * (np.asarray(share) + epsilon)).astype(int)
        beyond = d_index >= self.table.shape[0]
        if np.any(beyond):
            log.debug("Density beyond the flow density table on %d cells.", int(beyond.sum()))
        d_index = np.minimum(d_index, self.table.shape[0] - 1)
        section_type = np.asarray(section_type)
        valid = section_type < self.table.shape[2]
        result = np.ones(np.shape(d_index))
        result[valid] = self.table[d_index[valid], s_index[valid], section_type[valid]]
        return result
