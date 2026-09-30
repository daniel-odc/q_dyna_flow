"""Unit tests on small in-memory networks."""
import unittest

import numpy as np
import pandas as pd
import geopandas as gpd
from shapely.geometry import LineString, Point

from q_dyna_flow.engine import NoRouteError, Scenario, Settings, SimulationTimeTooShortError, read_sections
from q_dyna_flow.engine.demand import split_profiles
from q_dyna_flow.engine.network import add_nodes, read_od_nodes


def sections(lines, types=None, fr_1w=60.0, one_way=None, names=None):
    n = len(lines)
    return read_sections(gpd.GeoDataFrame({
        "ID": range(n), "TYPE": types or [2] * n, "WIDTH": 1.0, "DENS_LIMIT": 4.0, "FR_LIM_1W": fr_1w,
        "FR_LIM_2W": 40.0, "FREE_SPEED": 1.0, "ONE_WAY": one_way or [""] * n, "NAME": names or [""] * n},
        geometry=[LineString(line) for line in lines]))


def od_nodes(points):
    return read_od_nodes(gpd.GeoDataFrame({"OD_ID": range(1, len(points) + 1)}, geometry=[Point(p) for p in points]))


def corridor(people=60.0, length=100.0, fr_1w=60.0, **settings):
    """Boundary (1 m) - corridor - boundary (1 m) from OD 1 to OD 2, everybody leaving at time 0."""
    lines = [[(0, 0), (1, 0)], [(1, 0), (1 + length, 0)], [(1 + length, 0), (2 + length, 0)]]
    return Scenario(sections(lines, types=[1, 2, 1], fr_1w=fr_1w), od_nodes([(0, 0), (2 + length, 0)]),
                    pd.DataFrame([[0.0, people], [0.0, 0.0]], index=[1, 2], columns=[1, 2]),
                    pd.DataFrame([[1.0, 0.0]], columns=[0.0, 15.0]), settings=Settings(**settings))


class NetworkTest(unittest.TestCase):

    def test_sections(self):
        s = sections([[(0, 0), (3, 4)]])
        self.assertAlmostEqual(s["length"][0], 5.0)
        self.assertAlmostEqual(s["area"][0], 5.0)          # length x width when missing
        self.assertEqual(s["fr_2w"][0], 40.0)

    def test_nodes_are_merged_within_tolerance_and_od_nodes_come_first(self):
        s = sections([[(0, 0), (10, 0)], [(10.001, 0), (20, 0)], [(10.1, 0), (10.1, 5)]])
        xy = add_nodes(s, od_nodes([(20, 0)]), tolerance=0.005)
        self.assertEqual(len(xy), 5)
        np.testing.assert_array_equal(s["node_from"], [1, 2, 3])
        np.testing.assert_array_equal(s["node_to"], [2, 0, 4])


class RouteChoiceTest(unittest.TestCase):

    def test_corridor(self):
        results = corridor().run_route_choice()
        path = results.paths.iloc[0]
        self.assertEqual(path.sections, [0, 1, 2])
        self.assertAlmostEqual(path.length, 100.0)          # boundary sections excluded
        np.testing.assert_allclose(results.sections["static_d1"], 60.0)

    def test_shortest_route_and_one_way(self):
        lines = [[(0, 0), (5, 4), (10, 0)], [(0, 0), (10, 0)]]
        scenario = Scenario(sections(lines), od_nodes([(0, 0), (10, 0)]),
                            pd.DataFrame([[0, 5.0], [5.0, 0]], index=[1, 2], columns=[1, 2]),
                            pd.DataFrame([[1.0, 0.0]], columns=[0.0, 1.0]))
        paths = scenario.run_route_choice().paths
        self.assertEqual(list(paths.sections), [[1], [1]])
        scenario.sections = sections(lines, one_way=["", "Y"])
        paths = scenario.run_route_choice().paths.set_index("origin")
        self.assertEqual(paths.sections[2], [0])            # the straight section can only be walked eastwards

    def test_manual_path(self):
        lines = [[(0, 0), (5, 4)], [(5, 4), (10, 0)], [(0, 0), (10, 0)]]
        scenario = Scenario(sections(lines), od_nodes([(0, 0), (10, 0)]),
                            pd.DataFrame([[0, 5.0], [0, 0]], index=[1, 2], columns=[1, 2]),
                            pd.DataFrame([[1.0, 0.0]], columns=[0.0, 1.0]),
                            manual_paths=pd.DataFrame({"origin": [1], "destination": [2], "share": [1.0],
                                                       "profile": [0], "via": [[(5.0, 4.0)]]}))
        self.assertEqual(scenario.run_route_choice().paths.sections[0], [0, 1])

    def test_no_route(self):
        scenario = Scenario(sections([[(0, 0), (10, 0)], [(20, 0), (30, 0)]]), od_nodes([(0, 0), (30, 0)]),
                            pd.DataFrame([[0, 1.0], [0, 0]], index=[1, 2], columns=[1, 2]),
                            pd.DataFrame([[1.0, 0.0]], columns=[0.0, 1.0]))
        with self.assertRaises(NoRouteError):
            scenario.run_route_choice()


class DynamicTest(unittest.TestCase):

    def test_cells(self):
        results = corridor(time_step=2.0).run()
        self.assertEqual(len(results.cells), 1 + 50 + 1)
        np.testing.assert_allclose(results.cells["capacity_1w"][1:-1], 2.0)     # 60 ppl/m/min over 2 s

    def test_people_are_conserved(self):
        dynamic = corridor(people=60.0).run().dynamic
        exits = dynamic.flow[:, -1].sum()
        self.assertAlmostEqual(exits + dynamic.population[-1].sum(), 60.0)

    def test_clearance_time_is_walk_time_plus_discharge_time(self):
        self.assertAlmostEqual(corridor(people=1.0).run().dynamic.clearance_time, 100.0)
        # 60 people at 1 person per second (60 ppl/m/min on 1 m): the last one leaves 59 s after the first
        self.assertAlmostEqual(corridor(people=60.0).run().dynamic.clearance_time, 159.0, delta=1)
        self.assertAlmostEqual(corridor(people=60.0, fr_1w=30.0).run().dynamic.clearance_time, 218.0, delta=2)

    def test_indicators(self):
        results = corridor(people=60.0).run()
        self.assertAlmostEqual(results.cells["pop_max"][0], 60.0)
        self.assertLessEqual(results.cells["flow_rate_max"].max(), 60.0 + 1e-9)
        self.assertEqual(results.summary["clearance_time"], results.dynamic.clearance_time)

    def test_simulation_time_too_short(self):
        with self.assertRaises(SimulationTimeTooShortError):
            corridor(simulation_time=60).run()

    def test_stop_and_go_delays_the_clearance(self):
        scenario = corridor(people=1.0)
        scenario.sections = sections([[(0, 0), (1, 0)], [(1, 0), (101, 0)], [(101, 0), (102, 0)]],
                                     types=[1, 2, 1], names=["", "gate", ""])
        scenario.stop_and_go = pd.DataFrame({"name": ["gate"], "start": [0.0], "end": [np.inf],
                                             "stop": [300.0], "go": [60.0]})
        self.assertGreater(scenario.run().dynamic.clearance_time, 300)


class ProfilesTest(unittest.TestCase):

    def test_split(self):
        profiles = pd.DataFrame([[0.5, 0.5, 0.0], [1.0, 0.0, 0.0]], columns=[0.0, 1.0, 2.0])
        split = split_profiles(profiles, 30, 8)
        np.testing.assert_allclose(split[0], [0.25, 0.25, 0.25, 0.25, 0, 0, 0, 0])
        np.testing.assert_allclose(split[1], [1, 0, 0, 0, 0, 0, 0, 0])          # 100 % leave at once
        smooth = split_profiles(profiles, 15, 12, smooth=True)
        np.testing.assert_allclose(smooth[0, :4].sum(), 0.5)


if __name__ == "__main__":
    unittest.main()
