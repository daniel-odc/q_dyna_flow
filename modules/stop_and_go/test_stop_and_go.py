"""Tests of the stop and go feature (model and effect on the simulation, no Qt):
python -m unittest q_dyna_flow.modules.stop_and_go.test_stop_and_go  (with the Python of QGIS, from the plugins folder)"""
import tempfile
import unittest
from pathlib import Path

import numpy as np
import pandas as pd
import geopandas as gpd
from shapely.geometry import LineString

from q_dyna_flow.engine import Demand, Network, Scenario, config as cfg
from q_dyna_flow.modules.stop_and_go import model as sg
from q_dyna_flow.tests.test_engine import od_nodes


def plan():
    stop_go = sg.StopAndGo()
    stop_go.add_cycle('main', 'min', 120.0, 600.0, 3000.0)
    stop_go.add_links('main', 'gate')
    return stop_go


class ModelTest(unittest.TestCase):

    def test_cycles_and_phasing(self):
        s = plan()
        self.assertEqual(s.names(), ['main'])
        self.assertEqual(s.go_window('main', 'gate'), (0.0, 300.0))                 # open the first half of the cycle
        self.assertFalse(s.add_links('main', 'gate'))                              # already there
        with self.assertRaises(ValueError):
            s.add_cycle('main', 'min', 0, 60)                                      # the name exists
        with self.assertRaises(ValueError):
            s.add_cycle('other', 'min', 0, 30)                                     # shorter than one unit
        with self.assertRaises(ValueError):
            s.add_cycle('other', 's', 100, 60, end=50)                             # ends before it starts
        with self.assertRaises(ValueError):
            s.set_go_window('main', 'gate', 100, 700)                              # out of the cycle
        s.set_go_window('main', 'gate', 60.0, 240.0)
        self.assertEqual(s.go_window('main', 'gate'), (60.0, 240.0))

    def test_rules_close_the_links_outside_the_go_window(self):
        s = plan()
        self.assertEqual(s.rules().to_dict('records'),
                         [{sg.R_ID: 'gate', sg.R_START: 420.0, sg.R_END: 3000.0, sg.R_STOP: 300.0, sg.R_GO: 300.0}])
        s.set_go_window('main', 'gate', 100.0, 400.0)                              # red before and after the go window
        rules = s.rules()
        self.assertEqual(list(rules[sg.R_START]), [120.0, 520.0])                  # cycle start, then end of the go
        self.assertEqual(list(rules[sg.R_STOP]), [100.0, 200.0])
        self.assertEqual(list(rules[sg.R_GO]), [500.0, 400.0])
        s.set_go_window('main', 'gate', 0.0, 600.0)                                # always open: no rule
        self.assertTrue(s.rules().empty)
        s.add_cycle('endless', 's', 0.0, 60.0)                                     # no end: until the end of the simulation
        s.add_links('endless', 'door')
        self.assertTrue(np.isinf(s.rules()[sg.R_END].iloc[0]))

    def test_go_stop_go_pattern(self):
        s = plan()
        s.set_go_window('main', 'gate', 100.0, 400.0)
        self.assertFalse(s.is_inverted('main', 'gate'))
        s.set_inverted('main', 'gate', True)                                       # go / stop / go: red in the window
        self.assertEqual(s.rules().to_dict('records'),
                         [{sg.R_ID: 'gate', sg.R_START: 220.0, sg.R_END: 3000.0, sg.R_STOP: 300.0, sg.R_GO: 300.0}])
        with tempfile.TemporaryDirectory() as folder:
            s.save(folder)
            self.assertTrue(sg.StopAndGo.load(folder).is_inverted('main', 'gate'))
            old = pd.read_csv(Path(folder) / sg.PHASING_FILE).drop(columns=sg.C_INVERTED)       # file of the first version
            old.to_csv(Path(folder) / sg.PHASING_FILE, index=False)
            self.assertFalse(sg.StopAndGo.load(folder).is_inverted('main', 'gate'))
        s.set_inverted('main', 'gate', False)
        self.assertEqual(len(s.rules()), 2)

    def test_storage_and_removal(self):
        s = plan()
        with tempfile.TemporaryDirectory() as folder:
            s.save(folder)
            self.assertEqual({p.name for p in Path(folder).iterdir()}, set(sg.FILES))
            loaded = sg.StopAndGo.load(folder)
            self.assertEqual(loaded.go_window('main', 'gate'), (0.0, 300.0))
            self.assertEqual(loaded.cycle('main')[sg.C_UNIT], 'min')
            loaded.remove_cycle('main')                                            # with its phasing
            loaded.save(folder)
            self.assertEqual(list(Path(folder).iterdir()), [])
            self.assertFalse(sg.StopAndGo.load(folder))


class EditionTest(unittest.TestCase):

    def test_a_cycle_can_be_edited(self):
        s = plan()
        s.set_go_window('main', 'gate', 100.0, 400.0)
        s.edit_cycle('main', 'renamed', 's', 120.0, 300.0, None)                   # shorter: the go window is cut
        self.assertEqual(s.names(), ['renamed'])
        self.assertEqual(s.ids('renamed'), ['gate'])
        self.assertEqual(s.go_window('renamed', 'gate'), (100.0, 300.0))
        self.assertTrue(np.isnan(s.cycle('renamed')[sg.C_END]))
        s.add_cycle('other', 's', 0.0, 60.0)
        with self.assertRaises(ValueError):
            s.edit_cycle('renamed', 'other', 's', 0.0, 60.0)                       # the name exists
        with self.assertRaises(ValueError):
            s.edit_cycle('renamed', 'renamed', 'h', 0.0, 60.0)                     # unknown unit

    def test_inconsistencies(self):
        s = plan()                                                                 # main: 120 s to 3000 s
        s.add_cycle('late', 's', 3000.0, 60.0)                                     # starts when main ends
        s.add_links('late', 'gate')
        self.assertEqual(s.problems({'gate'}), [])                                 # never at the same time
        s.add_cycle('same', 's', 0.0, 60.0)
        s.add_links('same', 'gate')                                                # runs with main: the id is in both
        problems = s.problems({'gate'})
        self.assertEqual(len(problems), 1)
        self.assertIn('main', problems[0])
        self.assertIn('same', problems[0])
        self.assertEqual(len(s.problems({'other'})), 2)                            # and no link has this id
        self.assertEqual(len(s.problems(None)), 1)                                 # network unknown

    def test_closed_at(self):
        rule = {sg.R_START: 100.0, sg.R_END: 400.0, sg.R_STOP: 30.0, sg.R_GO: 60.0}
        times = np.array([0.0, 100.0, 129.0, 130.0, 189.0, 190.0, 410.0])
        self.assertEqual(list(sg.closed_at(rule, times)), [False, True, True, False, False, True, False])


class SimulationTest(unittest.TestCase):

    @staticmethod
    def corridor(ids=('', 'gate', '')):
        lines = [[(0, 0), (1, 0)], [(1, 0), (101, 0)], [(101, 0), (102, 0)]]
        points = [(0, 0), (102, 0)]
        layer = gpd.GeoDataFrame({'id': range(3), 'type': [0, 2, 0], 'width': 1.0, 'max_density': 4.0, 'fr_1w': 60.0,
                                  'fr_2w': 40.0, 'speed': 1.0, 'one_way': '', 'name': '', cfg.f_stop_and_go_id: ids},
                                 geometry=[LineString(line) for line in lines])
        demand = Demand(od_nodes(points), pd.DataFrame([[0.0, 10.0], [0.0, 0.0]], index=[1, 2], columns=[1, 2]),
                        pd.DataFrame([[1.0, 0.0]], columns=[0.0, 15.0]))
        return Scenario('gate', network=Network.from_layer(layer, od_nodes(points)), demand=demand)

    def test_the_network_reads_the_id_field(self):
        self.assertEqual(list(self.corridor().network.sections[cfg.f_stop_and_go_id]), ['', 'gate', ''])
        no_field = self.corridor()                                                 # a layer without the field: no id
        layer_less = Network.from_layer(gpd.GeoDataFrame({'id': [0], 'type': [2], 'width': 1.0, 'max_density': 4.0,
                                                          'fr_1w': 60.0, 'fr_2w': 40.0, 'speed': 1.0, 'one_way': '',
                                                          'name': ''}, geometry=[LineString([(0, 0), (1, 0)])]),
                                        od_nodes([(0, 0)]))
        self.assertEqual(list(layer_less.sections[cfg.f_stop_and_go_id]), [''])
        self.assertIsNotNone(no_field)

    def test_red_time_delays_the_clearance(self):
        free = self.corridor().run().dynamic.clearance_time
        s = self.corridor()
        s.stop_and_go_plan = sg.StopAndGo()
        s.stop_and_go_plan.add_cycle('c', 's', 0.0, 200.0)
        s.stop_and_go_plan.add_links('c', 'gate')
        s.stop_and_go_plan.set_go_window('c', 'gate', 0.0, 20.0)                   # open 20 s, closed 180 s
        delayed = s.run().dynamic.clearance_time
        self.assertGreater(delayed, free + 100)
        s.stop_and_go_plan.add_cycle('d', 's', 0.0, 200.0)
        s.stop_and_go_plan.add_links('d', 'other')                                 # an id no section has: no effect
        s.stop_and_go_plan.remove_links('c', 'gate')
        self.assertAlmostEqual(s.run().dynamic.clearance_time, free)

    def test_the_setting_switches_the_plan_off(self):
        s = self.corridor()
        s.stop_and_go_plan = plan()
        self.assertIsNotNone(s.stop_and_go_rules())
        s.settings = s.settings.replace(use_stop_and_go=False)
        self.assertIsNone(s.stop_and_go_rules())

    def test_the_plan_is_saved_with_the_scenario(self):
        s = self.corridor()
        s.stop_and_go_plan = plan()
        with tempfile.TemporaryDirectory() as folder:
            s.save(folder)
            self.assertTrue((Path(folder) / sg.CYCLES_FILE).is_file())
            self.assertEqual(Scenario.load(folder, build_network=False).stop_and_go_plan.go_window('main', 'gate'),
                             (0.0, 300.0))
        legacy = self.corridor()                                                   # the rules by name still work
        legacy.stop_and_go = pd.DataFrame({cfg.f_name: [''], cfg.f_start: [0.0], cfg.f_end: [np.inf],
                                           cfg.f_stop: [50.0], cfg.f_go: [50.0]})
        legacy.stop_and_go_plan = plan()
        rules = legacy.stop_and_go_rules()
        self.assertEqual(len(rules), 2)
        self.assertEqual(rules[cfg.f_name].iloc[0], '')


if __name__ == '__main__':
    unittest.main()
