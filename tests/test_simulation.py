"""Dynamic assignment on small in-memory networks (behaviour and conservation)."""
import unittest

import numpy as np

from q_dyna_flow.engine import (CellNetwork, DynamicAssignment, DynamicSettings, PeakAnalysis, RouteChoice,
                                RouteChoiceSettings, SimulationTimeTooShortError, SpeedDensityCurves)

from .helpers import corridor, everything_at_start, od_matrix


def simulate(demand=60.0, length=100.0, fr_1w=60.0, time_step=1.0, simulation_time=3600.0, legacy=True):
    network, nodes = corridor(length=length, boundary_length=1.0, fr_1w=fr_1w)
    route = RouteChoice(network, nodes, od_matrix(nodes, {(1, 2): demand}), SpeedDensityCurves.constant(),
                        RouteChoiceSettings(legacy=legacy)).run()
    settings = DynamicSettings(simulation_time=simulation_time, time_step=time_step, legacy=legacy)
    network, paths = route.for_dynamic(legacy)
    cells = CellNetwork(network, paths, time_step)
    profiles = everything_at_start().split(time_step, settings.n_time_steps)
    result = DynamicAssignment(cells, profiles, settings, last_entry_time=0.0).run()
    return cells, result


class CellsTest(unittest.TestCase):

    def test_sections_are_split_into_cells_of_free_speed_times_time_step(self):
        cells, _ = simulate(length=100.0, time_step=2.0)
        self.assertEqual(cells.n, 1 + 50 + 1)       # boundaries are not split
        np.testing.assert_allclose(cells.length[1:-1], 2.0)
        np.testing.assert_allclose(cells.max_population[1:-1], 4.0 * 1.0 * 2.0)
        np.testing.assert_allclose(cells.flow_rate_1w[1:-1], 60.0 * 1.0 * 2.0 / 60)     # ppl per step
        self.assertEqual(cells.path_cells[0], list(range(52)))


class SimulationTest(unittest.TestCase):

    def test_people_are_conserved(self):
        cells, result = simulate(demand=60.0)
        exits = result.flow_out[:, -1].sum()
        self.assertAlmostEqual(exits + result.population[-1].sum(), 60.0, places=6)
        self.assertLess(result.population[-1].sum(), 0.001)

    def test_clearance_time_is_walk_time_plus_queue_discharge(self):
        # 60 people through a 1 m wide corridor at 60 ppl/m/min = 1 person per second, 100 m at 1 m/s
        _, result = simulate(demand=60.0, length=100.0, fr_1w=60.0)
        self.assertAlmostEqual(result.clearance_time, 100 + 60, delta=3)

    def test_capacity_drives_the_clearance_time(self):
        _, fast = simulate(demand=120.0, fr_1w=120.0)
        _, slow = simulate(demand=120.0, fr_1w=60.0)
        self.assertAlmostEqual(slow.clearance_time - fast.clearance_time, 60, delta=3)

    def test_simulation_time_too_short(self):
        with self.assertRaises(SimulationTimeTooShortError) as context:
            simulate(simulation_time=60.0)
        self.assertIsNotNone(context.exception.result)

    def test_peak_analysis(self):
        _, result = simulate(demand=60.0)
        analysis = PeakAnalysis.compute(result, np.full(3, 60.0), (0.31, 0.43, 0.72, 1.08, 2.17, 4.0))
        self.assertAlmostEqual(analysis.max_population[0], 60.0)
        self.assertGreater(analysis.clearance_time[-2], analysis.clearance_time[1])
        self.assertTrue(np.all(analysis.max_flow_rate <= 60.0 + 1e-9))


if __name__ == "__main__":
    unittest.main()
