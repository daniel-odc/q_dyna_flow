"""Unit tests on small in-memory networks."""
import json
import tempfile
import unittest
from pathlib import Path

import numpy as np
import pandas as pd
import geopandas as gpd
import pyogrio
from shapely.geometry import LineString, Point

from q_dyna_flow.engine import (Demand, InputDataError, Network, NoRouteError, Project, Scenario, Settings,
                                SimulationTimeTooShortError, config as cfg)
from q_dyna_flow.engine import translation, units
from q_dyna_flow.engine.network import check_crs, crs_name


def od_nodes(points):
    return Demand.od_nodes_from_layer(gpd.GeoDataFrame({'OD_ID': range(1, len(points) + 1)},
                                                       geometry=[Point(p) for p in points]))


def network(lines, points, types=None, fr_1w=60.0, one_way=None, names=None):
    n = len(lines)
    layer = gpd.GeoDataFrame({'ID': range(n), 'TYPE': types or [2] * n, 'WIDTH': 1.0, 'DENS_LIMIT': 4.0,
                              'FR_LIM_1W': fr_1w, 'FR_LIM_2W': 40.0, 'FREE_SPEED': 1.0,
                              'ONE_WAY': one_way or [''] * n, 'NAME': names or [''] * n},
                             geometry=[LineString(line) for line in lines])
    return Network.from_layer(layer, od_nodes(points))


def corridor(people=60.0, length=100.0, fr_1w=60.0, names=None, **settings):
    """Boundary (1 m) - corridor - boundary (1 m) from OD 1 to OD 2."""
    lines = [[(0, 0), (1, 0)], [(1, 0), (1 + length, 0)], [(1 + length, 0), (2 + length, 0)]]
    points = [(0, 0), (2 + length, 0)]
    net = network(lines, points, types=[1, 2, 1], fr_1w=fr_1w, names=names)
    demand = Demand(od_nodes(points), pd.DataFrame([[0.0, people], [0.0, 0.0]], index=[1, 2], columns=[1, 2]),
                    pd.DataFrame([[1.0, 0.0]], columns=[0.0, 15.0]))
    return Scenario('corridor', network=net, demand=demand, settings=Settings(**settings))


def two_routes(demand=(5.0, 0.0), **options):
    """From (0, 0) to (10, 0): a 12.8 m detour through (5, 4) (sections 0, 1) or a straight line (section 2)."""
    lines = [[(0, 0), (5, 4)], [(5, 4), (10, 0)], [(0, 0), (10, 0)]]
    points = [(0, 0), (10, 0)]
    net = network(lines, points, **options)
    matrix = pd.DataFrame([[0.0, demand[0]], [demand[1], 0.0]], index=[1, 2], columns=[1, 2])
    return Scenario('two routes', network=net,
                    demand=Demand(od_nodes(points), matrix, pd.DataFrame([[1.0, 0.0]], columns=[0.0, 1.0])))


class NetworkTest(unittest.TestCase):

    def test_sections(self):
        s = network([[(0, 0), (3, 4)]], [(0, 0)]).sections
        self.assertAlmostEqual(s[cfg.f_length][0], 5.0)
        self.assertAlmostEqual(s[cfg.f_area][0], 5.0)          # length x width when missing
        self.assertAlmostEqual(s[cfg.f_fr_2w][0], 40.0 / 60)   # internal units: ppl/m/s
        written = units.to_type(s, cfg.k_ped)
        self.assertAlmostEqual(written[cfg.f_fr_2w][0], 40.0)
        self.assertEqual(written[cfg.f_width][0], 1.0)

    def test_cars_units(self):
        layer = gpd.GeoDataFrame({'TYPE': [2], 'NB_LANES': [2], 'THROUGHPUT': [1800.0], 'FREE_SPEED': [36.0]},
                                 geometry=[LineString([(0, 0), (100, 0)])])
        net = Network.from_layer(layer, od_nodes([(0, 0)]), scenario_type=cfg.k_cars, vehicle_length=8.0)
        s = net.sections
        self.assertEqual(s[cfg.f_size][0], 2)                   # lanes
        self.assertAlmostEqual(s[cfg.f_fr_1w][0], 0.5)          # 1800 veh/h/lane = 0.5 veh/s/lane
        self.assertAlmostEqual(s[cfg.f_speed][0], 10.0)         # 36 km/h = 10 m/s
        self.assertAlmostEqual(s[cfg.f_max_density][0], 1 / 8)  # one vehicle every 8 m per lane
        self.assertTrue(s[cfg.f_one_way][0])
        self.assertAlmostEqual(s[cfg.f_area][0], 200.0)         # length x lanes
        written = units.to_type(s, cfg.k_cars)
        self.assertEqual((written[cfg.f_nb_lanes][0], written[cfg.f_throughput][0], written[cfg.f_speed][0]),
                         (2, 1800.0, 36.0))
        self.assertAlmostEqual(written[cfg.f_max_density][0], 125.0)       # veh/km/lane
        self.assertFalse({cfg.f_fr_2w, cfg.f_area, cfg.f_size} & set(written.columns))
        np.testing.assert_allclose(units.to_internal(cfg.CARS_LOS[:1], cfg.f_density, cfg.k_cars), [0.007])
        with self.assertRaises(InputDataError):                             # cars fields required
            Network.from_layer(layer.drop(columns='NB_LANES'), od_nodes([(0, 0)]), scenario_type=cfg.k_cars)

    def test_nodes_are_merged_within_tolerance_and_od_nodes_come_first(self):
        net = network([[(0, 0), (10, 0)], [(10.001, 0), (20, 0)], [(10.1, 0), (10.1, 5)]], [(20, 0)])
        self.assertEqual(len(net.nodes), 5)
        np.testing.assert_array_equal(net.sections[cfg.f_node_from], [1, 2, 3])
        np.testing.assert_array_equal(net.sections[cfg.f_node_to], [2, 0, 4])


class RoutesTest(unittest.TestCase):

    def test_corridor(self):
        routes = corridor().route_choice()
        path = routes.paths.iloc[0]
        self.assertEqual(path[cfg.f_sections], [0, 1, 2])
        self.assertAlmostEqual(path[cfg.f_length], 100.0)          # boundary sections excluded
        np.testing.assert_allclose(routes.network.sections[cfg.f_static_d1], 60.0)

    def test_shortest_route_and_one_way(self):
        self.assertEqual(two_routes((5.0, 5.0)).route_choice().paths[cfg.f_sections].tolist(), [[2], [2]])
        paths = two_routes((5.0, 5.0), one_way=['', '', 'Y']).route_choice().paths.set_index(cfg.f_origin)
        self.assertEqual(paths[cfg.f_sections][2], [1, 0])       # the straight section only goes eastwards

    def test_manual_path(self):
        s = two_routes()
        s.manual_paths = pd.DataFrame({cfg.f_origin: [1], cfg.f_destination: [2], cfg.f_share: [1.0],
                                       cfg.f_profile: [0], cfg.f_via: [[(5.0, 4.0)]]})
        self.assertEqual(s.route_choice().paths[cfg.f_sections][0], [0, 1])

    def test_no_route(self):
        lines, points = [[(0, 0), (10, 0)], [(20, 0), (30, 0)]], [(0, 0), (30, 0)]
        s = Scenario('gap', network=network(lines, points), demand=Demand(od_nodes(points), pd.DataFrame(
            [[0, 1.0], [0, 0]], index=[1, 2], columns=[1, 2]), pd.DataFrame([[1.0]], columns=[0.0])))
        with self.assertRaises(NoRouteError):
            s.route_choice()


class DynamicTest(unittest.TestCase):

    def test_cells(self):
        cells = corridor(time_step=2.0).run().cells
        self.assertEqual(len(cells), 1 + 50 + 1)
        np.testing.assert_allclose(cells.column(cfg.f_capacity_1w)[1:-1], 2.0)     # 60 ppl/m/min over 2 s

    def test_people_are_conserved(self):
        dynamic = corridor(people=60.0).run().dynamic
        self.assertAlmostEqual(dynamic.flow[:, -1].sum() + dynamic.population[-1].sum(), 60.0)

    def test_clearance_time_is_walk_time_plus_discharge_time(self):
        self.assertAlmostEqual(corridor(people=1.0).run().dynamic.clearance_time, 100.0)
        # 60 people at 1 person per second (60 ppl/m/min on 1 m): the last one leaves 59 s after the first
        self.assertAlmostEqual(corridor(people=60.0).run().dynamic.clearance_time, 159.0, delta=1)
        self.assertAlmostEqual(corridor(people=60.0, fr_1w=30.0).run().dynamic.clearance_time, 218.0, delta=2)

    def test_indicators(self):
        results = corridor(people=60.0).run()
        cells = results.cells_layer()
        self.assertAlmostEqual(cells[cfg.f_pop_max][0], 60.0)
        self.assertLessEqual(cells[cfg.f_flow_rate_max].max(), 60.0 + 1e-9)
        self.assertEqual(results.summary['clearance_time'], results.dynamic.clearance_time)

    def test_simulation_time_too_short(self):
        with self.assertRaises(SimulationTimeTooShortError):
            corridor(simulation_time=60).run()

    def test_stop_and_go_delays_the_clearance(self):
        s = corridor(people=1.0, names=['', 'gate', ''])
        s.stop_and_go = pd.DataFrame({cfg.f_name: ['gate'], cfg.f_start: [0.0], cfg.f_end: [np.inf],
                                      cfg.f_stop: [300.0], cfg.f_go: [60.0]})
        self.assertGreater(s.run().dynamic.clearance_time, 300)

    def test_profiles(self):
        demand = Demand(od_nodes([(0, 0)]), pd.DataFrame(), pd.DataFrame([[0.5, 0.5, 0.0], [1.0, 0.0, 0.0]],
                                                                          columns=[0.0, 1.0, 2.0]))
        split = demand.per_step(30, 8)
        np.testing.assert_allclose(split[0], [0.25, 0.25, 0.25, 0.25, 0, 0, 0, 0])
        np.testing.assert_allclose(split[1], [1, 0, 0, 0, 0, 0, 0, 0])          # 100 % leave at once
        np.testing.assert_allclose(demand.per_step(15, 12, smooth=True)[0, :4].sum(), 0.5)


class ProjectTest(unittest.TestCase):

    def test_run_and_result_files(self):
        with tempfile.TemporaryDirectory() as folder:
            project = Project(folder)
            project.add(corridor())
            outcomes = project.run()
            self.assertAlmostEqual(outcomes['corridor'].dynamic.clearance_time, 159.0, delta=1)
            self.assertEqual(project.result_path('corridor', cfg.l_cells).parent,
                             Path(folder) / cfg.SCENARIOS_DIR / 'corridor' / cfg.RESULTS_DIR)
            for kind in (cfg.l_sections, cfg.l_routes, cfg.l_cells):            # GeoParquet
                self.assertGreater(len(gpd.read_file(project.result_path('corridor', kind)).geometry), 0)
            dynamic = pyogrio.read_dataframe(project.result_path('corridor', cfg.l_dynamic), read_geometry=False)
            self.assertNotIn(cfg.f_geometry, dynamic.columns)
            self.assertEqual(list(dynamic.columns[:2]), [cfg.f_cell, cfg.f_time])
            self.assertAlmostEqual(project.summary('corridor')['clearance_time'], 159.0, delta=1)

    def test_static_assignment_only(self):
        with tempfile.TemporaryDirectory() as folder:
            project = Project(folder)
            project.add(corridor())
            project.run()
            results = project.run_scenario('corridor', dynamic=False)      # replaces the dynamic results
            self.assertIsNone(results.dynamic)
            self.assertEqual(project.summary('corridor'), {'paths': 1.0, 'people': 60.0, 'static_max': 60.0})
            written = [kind for kind in cfg.RESULT_KINDS if project.result_path('corridor', kind).is_file()]
            self.assertEqual(written, [cfg.l_sections, cfg.l_routes])

    def test_project_file(self):
        with tempfile.TemporaryDirectory() as folder:
            Project.create(folder, 'study')
            path = Path(folder) / cfg.PROJECT_FILE
            data = json.loads(path.read_text(encoding='utf-8'))
            self.assertEqual(data, {'name': 'study', 'crs': cfg.DEFAULT_CRS, 'client': '', 'description': ''})
            self.assertTrue((Path(folder) / cfg.LAYERS_DIR).is_dir())
            path.write_text(json.dumps({**data, 'type': 'cars'}), encoding='utf-8')   # older file: key ignored
            project = Project.load(folder)
            project.client = 'client'
            project.save()
            self.assertEqual(Project.load(folder).client, 'client')
            self.assertNotIn('type', json.loads(path.read_text(encoding='utf-8')))

    def test_scenario_type(self):
        self.assertEqual(Scenario('a').type, cfg.SCENARIO_TYPES[0])
        with self.assertRaises(InputDataError):
            Scenario('a', type='boats')
        with tempfile.TemporaryDirectory() as folder:
            project = Project(folder)
            project.add(Scenario('cars', type=cfg.k_cars))
            project.copy('cars', 'copy')
            project.add(Scenario('old'))
            project.save()
            path = project.scenario_folder('old') / cfg.SCENARIO_FILE           # older file: pedestrians
            data = json.loads(path.read_text(encoding='utf-8'))
            del data[cfg.k_type]
            path.write_text(json.dumps(data), encoding='utf-8')
            loaded = Project.load(folder)
            self.assertEqual({n: s.type for n, s in loaded.scenarios.items()},
                             {'cars': cfg.k_cars, 'copy': cfg.k_cars, 'old': cfg.k_ped})

    def test_crs(self):
        line = lambda crs: gpd.GeoDataFrame(geometry=[LineString([(0, 0), (1, 0)])], crs=crs)
        check_crs({'a': line(2154), 'b': line('EPSG:2154')}, 'EPSG:2154')
        check_crs({'a': line(None), 'b': line(None)})                          # no project CRS: no CRS accepted
        for layers, crs in (({'a': line(2154), 'b': line(27700)}, ''), ({'a': line(2154), 'b': line(None)}, ''),
                            ({'a': line(None), 'b': line(None)}, 'EPSG:2154'),
                            ({'a': line(27700), 'b': line(27700)}, 'EPSG:2154')):
            with self.subTest(crs=crs, layers=[l.crs for l in layers.values()]), self.assertRaises(InputDataError):
                check_crs(layers, crs)
        with tempfile.TemporaryDirectory() as folder:                           # imported in the project CRS
            line(None).to_file(f'{folder}/net.gpkg')
            project = Project(f'{folder}/project', crs='EPSG:2154')
            imported = project.layers_folder / project.import_layer(f'{folder}/net.gpkg')
            self.assertEqual(crs_name(gpd.read_file(imported).crs), 'EPSG:2154')
        with tempfile.TemporaryDirectory() as folder:                           # no project CRS: CRS of the layers
            Project(folder).save()
            line(2154).to_file(Path(folder) / cfg.LAYERS_DIR / 'net.gpkg')
            self.assertEqual(Project.load(folder).crs, 'EPSG:2154')
            self.assertEqual(json.loads((Path(folder) / cfg.PROJECT_FILE).read_text(encoding='utf-8'))['crs'],
                             'EPSG:2154')

    def test_scenario_names(self):
        project = Project('.')
        project.add(corridor())
        for name in ('corridor', 'results', 'Results', 'a/b', 'a:b', 'a?', 'a.', 'a ', ' ', ''):
            with self.subTest(name), self.assertRaises(InputDataError):
                project.check_name(name)
        project.check_name('sc 01 - variant (2)')

    def test_save_load_rename_remove(self):
        with tempfile.TemporaryDirectory() as folder:
            scenario, layers = corridor(), Path(folder) / cfg.LAYERS_DIR
            layers.mkdir()
            gpd.GeoDataFrame({'ID': range(3), 'TYPE': [1, 2, 1], 'WIDTH': 1.0, 'DENS_LIMIT': 4.0, 'FR_LIM_1W': 60.0,
                              'FR_LIM_2W': 40.0, 'FREE_SPEED': 1.0},
                             geometry=scenario.network.sections.geometry.to_list()).to_file(layers / 'network.gpkg')
            gpd.GeoDataFrame({'OD_ID': [1, 2]}, geometry=[Point(0, 0), Point(102, 0)]).to_file(layers / 'od.gpkg')
            scenario.sources = {cfg.k_network: 'network.gpkg', cfg.k_od_nodes: 'od.gpkg'}
            project = Project(folder)
            project.add(scenario)
            project.save()

            loaded = Project.load(folder)
            self.assertEqual(loaded.scenarios['corridor'].sources[cfg.k_network], 'network.gpkg')
            self.assertAlmostEqual(loaded.run_scenario('corridor').dynamic.clearance_time, 159.0, delta=1)
            loaded.copy('corridor', 'copy')
            loaded.save(names=[])                                   # project file only: copy not saved
            self.assertFalse(loaded.scenario_folder('copy').exists())
            loaded.rename('corridor', 'renamed')
            self.assertIsNotNone(loaded.summary('renamed'))
            self.assertTrue(loaded.result_path('renamed', cfg.l_dynamic).is_file())
            self.assertFalse(loaded.scenario_folder('corridor').exists())
            loaded.save()
            loaded.remove('renamed')
            self.assertEqual(list(Project.load(folder, build_networks=False).scenarios), ['copy'])
            self.assertFalse(loaded.scenario_folder('renamed').exists())


class TranslationTest(unittest.TestCase):

    def tearDown(self):
        translation.set_translator(None)

    def test_messages_are_translated_then_formatted(self):
        project = Project('.')
        project.add(corridor())
        french = {'A scenario named "{name}" already exists.': 'Un scénario nommé « {name} » existe déjà.'}
        translation.set_translator(lambda text: french.get(text, text))
        with self.assertRaisesRegex(InputDataError, 'Un scénario nommé « corridor » existe déjà.'):
            project.check_name('corridor')
        translation.set_translator(None)
        with self.assertRaisesRegex(InputDataError, 'A scenario named "corridor" already exists.'):
            project.check_name('corridor')


if __name__ == '__main__':
    unittest.main()
