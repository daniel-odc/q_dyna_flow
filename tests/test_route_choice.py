"""Graph building and route choice on small in-memory networks."""
import unittest

import numpy as np

from q_dyna_flow.engine import (ManualPath, ManualPaths, Network, NoRouteError, ODNodes, RouteChoice,
                                RouteChoiceSettings, SpeedDensityCurves)
from q_dyna_flow.engine.graph import NodeGraph

from .helpers import corridor, od_matrix, section_table


def near_tie_network():
    """Two routes from O (0, 0) to D (10, 0): via A = 12.81 m, via B = 12.49 m.

    B is reached at 11.99 m, less than 1 m before D is reached via A: the legacy Dijkstra
    finalises D via A (its selection rule needs a vertex more than 1 unit closer).
    """
    lines = [[(0, 0), (5, 4)], [(5, 4), (10, 0)], [(0, 0), (5, -3.06), (10, 0.5)], [(10, 0.5), (10, 0)]]
    network = Network.from_geodataframe(section_table(lines))
    nodes = ODNodes([1, 2], [0.0, 10.0], [0.0, 0.0])
    return network, nodes


class GraphTest(unittest.TestCase):

    def test_nodes_are_merged_within_tolerance(self):
        lines = [[(0, 0), (10, 0)], [(10.001, 0), (20, 0)], [(10.1, 0), (10.1, 5)]]
        network = Network.from_geodataframe(section_table(lines))
        graph = NodeGraph.build(network, ODNodes([7], [0.0], [0.0]), tolerance=0.005)
        np.testing.assert_array_equal(network.node_from, [0, 1, 3])
        np.testing.assert_array_equal(network.node_to, [1, 2, 4])
        self.assertEqual(graph.n_nodes, 5)

    def test_one_way_sections_are_blocked_backwards(self):
        network = Network.from_geodataframe(section_table([[(0, 0), (10, 0)]], one_way=["Y"]))
        graph = NodeGraph.build(network, ODNodes([1, 2], [0.0, 10.0], [0.0, 0.0]))
        costs = graph.link_costs(network, network.free_speed)
        self.assertEqual(costs[(graph.link_from == 1) & (graph.link_to == 0)][0], -1.0)


class RouteChoiceTest(unittest.TestCase):

    def run_route_choice(self, network, nodes, demand, legacy=True, coefficients=(1.0,), manual=None):
        settings = RouteChoiceSettings(split_coefficients=coefficients, legacy=legacy)
        return RouteChoice(network, nodes, od_matrix(nodes, demand), SpeedDensityCurves.constant(), settings,
                           manual).run()

    def test_corridor(self):
        network, nodes = corridor(length=100, boundary_length=10)
        result = self.run_route_choice(network, nodes, {(1, 2): 100})
        path = result.paths[0]
        self.assertEqual(path.sections, [0, 1, 2])
        self.assertAlmostEqual(path.length, 100.0)              # boundary sections are excluded
        np.testing.assert_allclose(network.static_population, [100, 100, 100])
        np.testing.assert_allclose(network.static_dir1, [100, 100, 100])

    def test_legacy_dijkstra_near_tie(self):
        network, nodes = near_tie_network()
        self.assertEqual(self.run_route_choice(network, nodes, {(1, 2): 1}, legacy=True).paths[0].sections, [0, 1])
        network, nodes = near_tie_network()
        self.assertEqual(self.run_route_choice(network, nodes, {(1, 2): 1}, legacy=False).paths[0].sections, [2, 3])

    def test_no_route(self):
        network = Network.from_geodataframe(section_table([[(0, 0), (10, 0)], [(20, 0), (30, 0)]]))
        nodes = ODNodes([1, 2], [0.0, 30.0], [0.0, 0.0])
        with self.assertRaises(NoRouteError) as context:
            self.run_route_choice(network, nodes, {(1, 2): 1})
        self.assertEqual(context.exception.od_pairs, [(1, 2)])

    def test_manual_path_replaces_computed_paths(self):
        network, nodes = near_tie_network()
        manual = ManualPaths([ManualPath(0, 1, 1.0, 3, nodes=[3], coordinates=[(10.0, 0.5)])])
        result = self.run_route_choice(network, nodes, {(1, 2): 5}, manual=manual)
        self.assertEqual(len(result.paths), 1)
        self.assertEqual(result.paths[0].sections, [2, 3])
        self.assertEqual(result.paths[0].profile_id, 3)
        self.assertEqual(result.paths[0].demand, 5)

    def test_split_coefficients_reuse_identical_paths(self):
        network, nodes = corridor()
        result = self.run_route_choice(network, nodes, {(1, 2): 10}, coefficients=(0.5, 0.3, 0.2))
        self.assertEqual(len(result.paths), 1)
        self.assertAlmostEqual(result.paths[0].share, 1.0)


if __name__ == "__main__":
    unittest.main()
