"""Demand profiles and behavioural curves."""
import unittest

import numpy as np

from q_dyna_flow.engine import DemandProfiles, FlowDensityTable, SpeedDensityCurves
from q_dyna_flow.engine.exceptions import InputDataError


class DemandProfilesTest(unittest.TestCase):

    def setUp(self):
        # 3 intervals of 1 minute
        self.profiles = DemandProfiles([0, 1, 2], [[0.5, 0.5, 0.0], [1.0, 0.0, 0.0], [0.2, 0.3, 0.5]])

    def test_split_equally(self):
        split = self.profiles.split(time_step=30, n_steps=8)
        np.testing.assert_allclose(split[0], [0.25, 0.25, 0.25, 0.25, 0, 0, 0, 0])
        np.testing.assert_allclose(split[2].sum(), 1.0)

    def test_full_share_enters_at_the_start_of_its_interval(self):
        split = self.profiles.split(time_step=30, n_steps=8)
        np.testing.assert_allclose(split[1], [1, 0, 0, 0, 0, 0, 0, 0])

    def test_smoothing_keeps_interval_totals(self):
        split = self.profiles.split(time_step=15, n_steps=12, smooth=True)
        np.testing.assert_allclose(split[2][:4].sum(), 0.2)
        np.testing.assert_allclose(split[2][4:8].sum(), 0.3)
        self.assertLess(split[2][0], split[2][3])       # increasing towards the next interval

    def test_profile_step_shorter_than_time_step_is_refused(self):
        with self.assertRaises(InputDataError):
            self.profiles.split(time_step=120, n_steps=4)

    def test_last_entry_time_only_counts_used_profiles(self):
        self.assertEqual(self.profiles.last_entry_time([1]), 0.0)
        self.assertEqual(self.profiles.last_entry_time([0]), 60.0)
        self.assertEqual(self.profiles.last_entry_time([0, 2]), 120.0)


class CurvesTest(unittest.TestCase):

    def test_speed_density_interpolation(self):
        curves = SpeedDensityCurves([0, 1, 2], {2: [1.0, 1.0, 0.5]})
        np.testing.assert_allclose(curves.factor([0.5, 1.5, 3.0], [2, 2, 2]), [1.0, 0.75, 0.5])
        np.testing.assert_allclose(curves.factor([1.0], [5]), [0.0])     # no curve for type 5 (legacy)
        np.testing.assert_allclose(SpeedDensityCurves.constant().factor([9.0], [3]), [1.0])

    def test_flow_density_table(self):
        rows = [["TYPE", "2"], ["Density / factor", "0", "1"], ["0", "1", "1"], ["2", "0.5", "0.8"]]
        table = FlowDensityTable.from_table(rows, accuracy=100)
        self.assertEqual(table.table.shape, (201, 101, 3))
        # density 1 (half way) and share 0.5 (half way): bilinear interpolation of the corners
        value = table.lookup(np.array([1.0]), np.array([0.5]), np.array([2]))[0]
        self.assertAlmostEqual(value, (0.75 + 0.9) / 2, places=6)
        # beyond the table: last row; unknown type: factor 1
        self.assertAlmostEqual(table.lookup(np.array([5.0]), np.array([1.0]), np.array([2]))[0], 0.8)
        self.assertEqual(table.lookup(np.array([1.0]), np.array([1.0]), np.array([7]))[0], 1.0)


if __name__ == "__main__":
    unittest.main()
