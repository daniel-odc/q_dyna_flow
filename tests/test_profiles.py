"""Tests of the demand profiles: generators, grid of the profile options, resampling, moves and deletions."""
import tempfile
import unittest

import numpy as np
import pandas as pd

from q_dyna_flow.engine import Demand, InputDataError, Scenario, config as cfg
from q_dyna_flow.engine import profiles as pf


class ProfilesTest(unittest.TestCase):

    def test_generators(self):
        for kind in cfg.PROFILE_TYPES:
            shares = pf.generate(kind, 12)
            self.assertAlmostEqual(shares.sum(), 1.0, msg=kind)
            self.assertTrue((shares >= 0).all(), kind)
        self.assertEqual(pf.generate('asap', 4).tolist(), [1, 0, 0, 0])
        exponential, gaussian = pf.generate('exponential', 10), pf.generate('gaussian', 10)
        self.assertTrue((np.diff(exponential) < 0).all())                     # decreasing
        self.assertAlmostEqual(gaussian[4], gaussian[5])                        # symmetric
        self.assertGreater(gaussian[4], gaussian[0])
        with self.assertRaises(InputDataError):
            pf.generate('triangle', 3)

    def test_grid(self):
        self.assertEqual(pf.grid({'duration': 1, 'duration_unit': 'h', 'step': 15, 'step_unit': 'min'}),
                         [0, 15, 30, 45])
        self.assertEqual(len(pf.grid({'duration': 5, 'duration_unit': 'min', 'step': 10, 'step_unit': 's'})), 30)
        self.assertEqual(pf.grid({'duration': 65, 'duration_unit': 'min', 'step': 10, 'step_unit': 'min'})[-1], 60)
        for wrong in ({'duration': 5, 'duration_unit': 'min', 'step': 10, 'step_unit': 'min'},
                      {'duration': 0, 'duration_unit': 'min', 'step': 1, 'step_unit': 'min'},
                      {'duration': 10, 'duration_unit': 'h', 'step': 1, 'step_unit': 's'}):
            with self.assertRaises(InputDataError):
                pf.grid(wrong)

    def test_options_of(self):
        profiles = pd.DataFrame([[1.0, 0.0, 0.0]], columns=[0.0, 5.0, 10.0])
        self.assertEqual(pf.options_of(profiles), {'duration': 15.0, 'duration_unit': 'min', 'step': 5.0,
                                                   'step_unit': 'min'})
        seconds = pd.DataFrame([[1.0, 0.0]], columns=[0.0, 0.5])
        self.assertEqual(pf.options_of(seconds)['step_unit'], 's')
        self.assertEqual(pf.options_of(seconds)['step'], 30.0)
        self.assertEqual(pf.options_of(profiles, {'duration': 2, 'duration_unit': 'h'})['step'], 5.0)

    def test_resample(self):
        profiles = pd.DataFrame([[1.0, 0.0], [0.5, 0.5]], columns=[0.0, 10.0])       # 2 x 10 min
        finer = pf.resample(profiles, [0.0, 5.0, 10.0, 15.0])
        self.assertEqual(finer.loc[0].tolist(), [1, 0, 0, 0])                     # ASAP again
        np.testing.assert_allclose(finer.loc[1], [0.25] * 4)
        shorter = pf.resample(profiles, [0.0, 5.0])                              # demand beyond: lost
        self.assertAlmostEqual(shorter.loc[1].sum(), 0.5)

    def test_asap_move_delete(self):
        profiles = pd.DataFrame([[0.5, 0.5], [1.0, 0.0]], columns=[0.0, 1.0])
        ids = pd.DataFrame([[0, 1], [1, 0]], index=[1, 2], columns=[1, 2])
        fixed, fixed_ids, changed = pf.with_asap_first(profiles, ids)
        self.assertTrue(changed)
        self.assertEqual(fixed.loc[0].tolist(), [1, 0])
        self.assertEqual(fixed_ids.to_numpy().tolist(), [[1, 2], [2, 1]])
        moved, moved_ids = pf.move(fixed, fixed_ids, 2, -1)
        self.assertEqual(moved.loc[1].tolist(), [1, 0])
        self.assertEqual(moved_ids.to_numpy().tolist(), [[2, 1], [1, 2]])
        same, _ = pf.move(moved, moved_ids, 1, -1)                              # profile 0 stays first
        self.assertTrue(same.equals(moved))
        kept, kept_ids = pf.delete(moved, moved_ids, 1)
        self.assertEqual(len(kept), 2)
        self.assertEqual(kept_ids.to_numpy().tolist(), [[1, 0], [0, 1]])

    def test_single_column_and_options_saved(self):
        demand = Demand(None, pd.DataFrame([[0.0, 5.0], [0.0, 0.0]], index=[1, 2], columns=[1, 2]),
                        pd.DataFrame([[1.0]], columns=[0.0]))
        np.testing.assert_allclose(demand.per_step(1.0, 3), [[1.0, 0.0, 0.0]])  # one column: ASAP
        folder = tempfile.mkdtemp()
        options = {'duration': 2.0, 'duration_unit': 'h', 'step': 10.0, 'step_unit': 'min'}
        Scenario('p', profile_options=options).save(folder)
        self.assertEqual(Scenario.load(folder, build_network=False).profile_options, options)


if __name__ == '__main__':
    unittest.main()
