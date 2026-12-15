"""Unit tests on small in-memory networks."""
import json
import os
import tempfile
import time
import unittest
from pathlib import Path

import numpy as np
import shapely
import pandas as pd
import geopandas as gpd
import pyogrio
from shapely.geometry import LineString, Point

from q_dyna_flow.engine import (Demand, InputDataError, Network, NoRouteError, NotImplementedYetError, Project,
                                Scenario, Settings,
                                SimulationTimeTooShortError, config as cfg)
from q_dyna_flow.engine import checks, translation, units
from q_dyna_flow.engine.routes import Routes
from q_dyna_flow.engine.network import check_crs, crs_name


def od_nodes(points):
    return Demand.od_nodes_from_layer(gpd.GeoDataFrame({'od_id': range(1, len(points) + 1)},
                                                       geometry=[Point(p) for p in points]))


def network(lines, points, types=None, fr_1w=60.0, one_way=None, names=None, fids=None):
    n = len(lines)
    layer = gpd.GeoDataFrame({'id': range(n), 'type': types or [2] * n, 'width': 1.0, 'max_density': 4.0,
                              'fr_1w': fr_1w, 'fr_2w': 40.0, 'speed': 1.0,
                              'one_way': one_way or [''] * n, 'name': names or [''] * n},
                             geometry=[LineString(line) for line in lines])
    if fids:
        layer[cfg.f_fid] = fids
    return Network.from_layer(layer, od_nodes(points))


def corridor(people=60.0, length=100.0, fr_1w=60.0, names=None, **settings):
    """Connector (1 m) - corridor - connector (1 m) from OD 1 to OD 2."""
    lines = [[(0, 0), (1, 0)], [(1, 0), (1 + length, 0)], [(1 + length, 0), (2 + length, 0)]]
    points = [(0, 0), (2 + length, 0)]
    net = network(lines, points, types=[0, 2, 0], fr_1w=fr_1w, names=names)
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
        layer = gpd.GeoDataFrame({'type': [2], 'nb_lanes': [2], 'throughput': [1800.0], 'speed': [36.0]},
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
            Network.from_layer(layer.drop(columns='nb_lanes'), od_nodes([(0, 0)]), scenario_type=cfg.k_cars)

    def test_checks(self):
        lines = [LineString([(0, 0), (1, 0)]), LineString([(1, 0), (5, 0)]), LineString([(5, 0), (6, 0)])]
        layer = gpd.GeoDataFrame({'id': [1, 2, 3], 'type': [0, 2, 0], 'width': 1.0, 'max_density': 4.0, 'fr_1w': 60.0,
                                  'speed': 1.0}, geometry=lines, crs=2154)
        self.assertEqual(checks.check_input_network(layer, cfg.k_ped, 'EPSG:2154'), [])
        faulty = layer.drop(columns='width').assign(id=[1, 1, 3], type=2, fr_1w=[60.0, -1.0, None])
        faulty.loc[1, 'geometry'] = shapely.MultiLineString([[(1, 0), (2, 0)], [(3, 0), (5, 0)]])
        issues = checks.check_input_network(faulty, cfg.k_ped, 'EPSG:27700')
        self.assertEqual([level for level, _ in issues], ['error'] * 3 + ['warning'] + ['error'])
        self.assertFalse([text for _, text in issues if 'share their id' in text])     # sections named by fid only
        self.assertIn('fr_1w: 2 sections without a positive value (fid: 1, 2)', issues[2][1])        # rows: no fid column
        faulty.insert(0, cfg.f_fid, [10, 11, 12])                                                    # the fid is shown
        self.assertIn('(fid: 11, 12)', checks.check_input_network(faulty, cfg.k_ped, 'EPSG:27700')[2][1])
        ignored = layer.assign(status=['closed', None, None])                                        # a status: information
        self.assertEqual([level for level, _ in checks.check_input_network(ignored, cfg.k_ped, 'EPSG:2154')], [checks.INFO])

        nodes = gpd.GeoDataFrame({'od_id': [1, 2, 2, None]}, geometry=gpd.points_from_xy([0, 10, 20, 10.001], [0] * 4),
                                 crs=2154)
        issues = checks.check_input_od_nodes(nodes, 'EPSG:2154', tolerance=0.005)
        self.assertEqual([message for _, message in issues],
                         ['1 OD nodes without OD id.', '2 duplicated node IDs: 2.',
                          '2 OD nodes are closer than the node tolerance (0.005 m) (OD ids: 2, ?).'])
        self.assertEqual(checks.check_input_od_nodes(nodes.drop(columns='od_id'))[0][0], checks.ERROR)
        same_place = gpd.GeoDataFrame({'od_id': [1, 1]}, geometry=gpd.points_from_xy([0, 0], [0, 0]), crs=2154)
        self.assertEqual(len(checks.check_input_od_nodes(same_place)), 1)            # duplicates, not too close

    def test_od_id_duplicates(self):
        nodes = gpd.GeoDataFrame({'od_id': [1, 1, 1, 2, 2, 3]}, geometry=gpd.points_from_xy([0, 0, 0, 5, 9, 7], [0] * 6),
                                 crs=2154)
        self.assertEqual(checks.od_id_duplicates(nodes), (3, {2: [(5.0, 0.0), (9.0, 0.0)]}))
        with tempfile.TemporaryDirectory() as folder:
            project = Project.create(folder, crs='EPSG:2154')
            nodes.to_file(project.layers_folder / 'od.gpkg')
            self.assertEqual(project.drop_duplicate_od_nodes('od.gpkg'), 3)
            kept = gpd.read_file(project.layers_folder / 'od.gpkg')
            self.assertEqual((kept['od_id'].tolist(), kept.geometry.x.tolist()), ([1, 2, 3], [0.0, 5.0, 7.0]))

    def test_od_nodes_closer_than_the_tolerance_are_named(self):
        with self.assertRaisesRegex(InputDataError, r'3 OD nodes .* OD ids: 1, 3, 4\.$'):
            network([[(0, 0), (10, 0)]], [(0, 0), (10, 0), (0, 0.001), (0, 0.002)])

    def test_nodes_are_merged_within_tolerance_and_od_nodes_come_first(self):
        net = network([[(0, 0), (10, 0)], [(10.001, 0), (20, 0)], [(10.1, 0), (10.1, 5)]], [(20, 0)])
        self.assertEqual(len(net.nodes), 5)
        np.testing.assert_array_equal(net.sections[cfg.f_node_from], [1, 2, 3])
        np.testing.assert_array_equal(net.sections[cfg.f_node_to], [2, 0, 4])


class ReadLayerTest(unittest.TestCase):

    def test_layer_is_read_once_until_its_file_changes(self):
        from unittest import mock
        from q_dyna_flow.engine import network as network_module
        folder = Path(tempfile.mkdtemp())
        path = folder / 'lines.gpkg'
        gpd.GeoDataFrame({'name': ['a', 'b']}, geometry=[LineString([(0, 0), (1, 0)])] * 2, crs='EPSG:2154').to_file(
            path, driver='GPKG')
        with mock.patch.object(network_module.pyogrio, 'read_dataframe', wraps=pyogrio.read_dataframe) as read:
            first = network_module.read_layer(path, fid=True)
            second = network_module.read_layer(path)
            self.assertEqual(read.call_count, 1)                          # the second call comes from memory
            self.assertEqual(list(first[cfg.f_fid]), [1, 2])
            self.assertNotIn(cfg.f_fid, second.columns)
            second.loc[0, 'name'] = 'changed'                             # a copy: the cache is not affected
            self.assertEqual(list(network_module.read_layer(path)['name']), ['a', 'b'])
            gpd.GeoDataFrame({'name': ['c']}, geometry=[LineString([(0, 0), (1, 0)])], crs='EPSG:2154').to_file(
                path, driver='GPKG')
            self.assertEqual(list(network_module.read_layer(path)['name']), ['c'])      # the file changed: read again
            self.assertEqual(read.call_count, 2)


class RoutesTest(unittest.TestCase):

    def test_corridor(self):
        routes = corridor().route_choice()
        path = routes.paths.iloc[0]
        self.assertEqual(routes.section_lists()[0], [0, 1, 2])
        self.assertAlmostEqual(path[cfg.f_length], 100.0)          # connector sections excluded
        np.testing.assert_allclose(routes.network.sections[cfg.f_static_d1], 60.0)

    def test_routes_layer_follows_the_sections(self):
        """One line per path, made of its sections in the direction of travel, like the merge of the sections"""
        for routes in (corridor().route_choice(),
                       two_routes((5.0, 5.0), one_way=['', '', 'Y']).route_choice()):
            layer, geometry = routes.to_layer(), routes.network.sections.geometry
            self.assertEqual(len(layer), len(routes.paths))
            legs = routes.legs()
            for path, line in zip(layer[cfg.f_path], layer.geometry):
                parts = [geometry[s] if d == 1 else geometry[s].reverse()
                         for s, d in zip(legs.loc[[path], cfg.f_sections], legs.loc[[path], cfg.f_directions])]
                expected = shapely.line_merge(shapely.MultiLineString(parts), directed=True)
                self.assertEqual(line.geom_type, 'LineString')
                self.assertEqual(list(line.coords), list(expected.coords))

    def test_several_iterations_merge_the_same_paths(self):
        """Multi-paths: a path found by several iterations is one path, with the sum of the shares"""
        s = two_routes((5.0, 5.0))
        s.settings = s.settings.replace(route_algorithm='multi_paths', split_coefficients=(0.6, 0.4))
        routes = s.route_choice()
        self.assertEqual(routes.section_lists(), [[2], [2]])
        np.testing.assert_allclose(routes.paths[cfg.f_share], [1.0, 1.0])

    def test_shortest_route_and_one_way(self):
        self.assertEqual(two_routes((5.0, 5.0)).route_choice().section_lists(), [[2], [2]])
        routes = two_routes((5.0, 5.0), one_way=['', '', 'Y']).route_choice()
        self.assertEqual(routes.section_lists()[routes.paths[cfg.f_origin].tolist().index(2)], [1, 0])       # the straight section only goes eastwards

    def test_route_choice_algorithms(self):
        s = two_routes((5.0, 0.0))
        s.network.sections.loc[2, cfg.f_speed] = 0.1                     # the straight section is slow
        self.assertEqual(s.route_choice().section_lists(), [[0, 1]])      # shortest in time
        s.settings = s.settings.replace(shortest_by='distance')
        self.assertEqual(s.route_choice().section_lists(), [[2]])         # shortest in distance
        s.settings = s.settings.replace(route_algorithm='equilibrium')
        with self.assertRaises(NotImplementedYetError):                  # to be added in route_algorithms.ALGORITHMS
            s.route_choice()
        self.assertEqual(Settings.for_type('pedestrians', split_coefficients=(0.5, 0.5)).route_algorithm,
                         'multi_paths')                                  # scenarios saved before the algorithms
        self.assertEqual(Settings.for_type('pedestrians').route_algorithm, 'shortest_path')

    def test_sources_changed_outside_are_read_again(self):
        """Layers of any format (GeoPackage, shapefile, GeoJSON, GeoParquet) edited outside are read again"""
        points = [Point(0, 0), Point(10, 0)]
        lines = [LineString([(0, 0), (5, 4)]), LineString([(5, 4), (10, 0)]), LineString([(0, 0), (10, 0)])]
        matrix = pd.DataFrame([[0.0, 5.0], [0.0, 0.0]], index=[1, 2], columns=[1, 2])

        def write(layer, path):
            if path.suffix == '.parquet':
                try:
                    pyogrio.write_dataframe(layer, path, driver='Parquet')
                except pyogrio.errors.DataSourceError as error:         # (QGIS 3.44.15 for Windows: see Project)
                    self.skipTest(f'this GDAL cannot write Parquet files: {error}')
            else:
                layer.to_file(path)

        for extension in ('.gpkg', '.shp', '.geojson', '.parquet'):
            with self.subTest(extension), tempfile.TemporaryDirectory() as folder:
                folder = Path(folder)
                max_density = 'max_densit' if extension == '.shp' else 'max_density'        # shapefile: 10 characters
                sections = gpd.GeoDataFrame({'id': [0, 1, 2], 'type': [2, 2, 2], 'width': 1.0, max_density: 4.0,
                                             'fr_1w': 60.0, 'fr_2w': 40.0, 'speed': [1.0, 1.0, 0.1], 'one_way': '',
                                             'name': ''}, geometry=lines)
                write(sections, folder / f'net{extension}')
                write(gpd.GeoDataFrame({'od_id': [1, 2]}, geometry=points), folder / f'od{extension}')
                scenario = Scenario('files', layers_folder=folder, demand=Demand(
                    None, matrix, pd.DataFrame([[1.0]], columns=[0.0])),
                    sources={cfg.k_network: f'net{extension}', cfg.k_od_nodes: f'od{extension}',
                             cfg.k_fields: {cfg.f_max_density: max_density}})
                self.assertEqual(scenario.route_choice().section_lists(), [[0, 1]])   # slow line
                network = scenario.network
                scenario.route_choice()
                self.assertIs(scenario.network, network)                 # layers unchanged: not read again
                sections.loc[2, 'speed'] = 5.0                           # layer edited outside: fast straight line
                time.sleep(0.05)
                write(sections, folder / f'net{extension}')
                self.assertTrue(scenario.sources_changed())
                self.assertEqual(scenario.route_choice().section_lists(), [[2]])
                self.assertIsNot(scenario.network, network)
                if extension == '.shp':                                  # only the .dbf (attributes) changed
                    time.sleep(0.05)
                    os.utime(folder / 'net.dbf')
                    self.assertTrue(scenario.sources_changed())
                    scenario.route_choice()
                    self.assertFalse(scenario.sources_changed())
                scenario.settings = scenario.settings.replace(node_tolerance=0.5)    # settings shaping the network
                self.assertTrue(scenario.sources_changed())
                scenario.route_choice()
                self.assertFalse(scenario.sources_changed())
                time.sleep(0.05)                                         # a node of the matrix deleted outside
                write(gpd.GeoDataFrame({'od_id': [2]}, geometry=points[1:]), folder / f'od{extension}')
                with self.assertRaises(InputDataError) as error:
                    scenario.route_choice()
                self.assertIn('1', str(error.exception))
        built = two_routes()                                             # given network, no sources: kept
        network = built.network
        self.assertFalse(built.refresh_sources())
        built.route_choice()
        self.assertIs(built.network, network)
        with self.assertRaises(InputDataError):
            Scenario('nothing', demand=built.demand).route_choice()

    def test_input_files_changed_outside_are_read_again(self):
        with tempfile.TemporaryDirectory() as folder:
            project = Project(folder)
            project.add(corridor(people=60))
            project.save()
            scenario, path = project.scenarios['corridor'], project.scenario_folder('corridor')
            self.assertFalse(project.refresh_scenario('corridor'))              # our own writing is not a change
            self.assertEqual(project.compute_scenario('corridor', dynamic=False).summary['people'], 60.0)
            time.sleep(0.05)                                                    # files edited outside
            pd.DataFrame([[0.0, 90.0], [0.0, 0.0]], index=[1, 2], columns=[1, 2]).to_csv(path / cfg.MATRIX_FILE)
            pd.DataFrame([[0.5, 0.5], [1.0, 0.0]], columns=[0, 15]).to_csv(path / cfg.PROFILES_FILE)
            data = json.loads((path / cfg.SCENARIO_FILE).read_text(encoding='utf-8'))
            data[cfg.k_settings]['time_step'] = 2.0
            (path / cfg.SCENARIO_FILE).write_text(json.dumps(data), encoding='utf-8')
            self.assertTrue(scenario.inputs_changed(path))
            results = project.compute_scenario('corridor', dynamic=False)       # read at run time
            self.assertEqual(results.summary['people'], 90.0)
            self.assertEqual(scenario.settings.time_step, 2.0)
            self.assertEqual(len(scenario.demand.profiles), 2)
            self.assertEqual(scenario.demand.profile_ids.shape, (2, 2))
            self.assertIsNotNone(scenario.network)                              # the network is kept
            self.assertFalse(project.refresh_scenario('corridor'))              # read: not again
            time.sleep(0.05)
            (path / cfg.SCENARIO_FILE).write_text('{not json', encoding='utf-8')
            self.assertIsInstance(project.compute_scenario('corridor', dynamic=False), InputDataError)
        saved = project.scenarios.get('corridor')                               # a scenario never saved keeps its values
        new = Project(tempfile.mkdtemp())
        new.add(corridor(people=60))
        self.assertFalse(new.refresh_scenario('corridor'))

    def test_manual_path(self):
        s = two_routes()
        s.manual_paths = pd.DataFrame({cfg.f_origin: [1], cfg.f_destination: [2], cfg.f_share: [1.0],
                                       cfg.f_profile: [0], cfg.f_via: [[(5.0, 4.0)]]})
        self.assertEqual(s.route_choice().section_lists()[0], [0, 1])

    def test_manual_path_complete_share_and_routes(self):
        s = two_routes()
        manual = pd.DataFrame({cfg.f_origin: [1], cfg.f_destination: [2], cfg.f_share: [0.6], cfg.f_profile: [0],
                               cfg.f_via: [[(5.0, 4.0)]], cfg.f_complete: [False]})
        s.manual_paths = manual
        routes = s.route_choice()                                         # the manual path replaces the paths of the pair
        self.assertEqual([(r, round(p[cfg.f_share], 3)) for r, (_, p) in zip(routes.section_lists(), routes.paths.iterrows())],
                         [([0, 1], 0.6)])
        s.manual_paths = manual.assign(**{cfg.f_complete: [True]})        # the missing 40 % take the path of the algorithm
        routes = s.route_choice()
        paths = routes.paths.assign(sections=routes.section_lists()).sort_values(cfg.f_share, ignore_index=True)
        self.assertEqual([(p['sections'], round(p[cfg.f_share], 3)) for _, p in paths.iterrows()],
                         [([2], 0.4), ([0, 1], 0.6)])
        self.assertAlmostEqual(paths[cfg.f_share].sum(), 1.0)
        routes, network_ = s.manual_routes()
        self.assertEqual(routes[0][1], [0, 1])
        line = Routes.route_line(network_, *routes[0])
        self.assertEqual(list(line.coords), [(0.0, 0.0), (5.0, 4.0), (10.0, 0.0)])
        # a path with the origin and the destination swapped goes the other way along the same sections
        back = s.manual_paths.assign(**{cfg.f_origin: [2], cfg.f_destination: [1]})
        node_of = {1: 0, 2: 1}
        reverse = Routes.manual_routes(network_, node_of, network_.sections[cfg.f_speed].to_numpy(float), back)
        self.assertEqual(reverse[0][1], [1, 0])
        with tempfile.TemporaryDirectory() as tmp:                       # saved and read again, with the column
            s.save(tmp)
            self.assertTrue(Scenario.load(tmp, build_network=False).manual_paths[cfg.f_complete].iloc[0])
            old = pd.read_csv(Path(tmp) / cfg.MANUAL_PATHS_FILE).drop(columns=cfg.f_complete)       # an older file
            old.to_csv(Path(tmp) / cfg.MANUAL_PATHS_FILE, index=False)
            self.assertFalse(Scenario.load(tmp, build_network=False).manual_paths[cfg.f_complete].iloc[0])

    def test_use_forced_routes_setting_and_u_turns(self):
        s = two_routes()
        s.manual_paths = pd.DataFrame({cfg.f_origin: [1], cfg.f_destination: [2], cfg.f_share: [1.0],
                                       cfg.f_profile: [0], cfg.f_via: [[(5.0, 4.0)]]})
        self.assertEqual(s.settings.use_forced_routes, True)                       # the default: as before
        self.assertEqual(s.route_choice().section_lists()[0], [0, 1])
        s.settings = s.settings.replace(use_forced_routes=False)                  # the algorithm only
        self.assertEqual(s.route_choice().section_lists()[0], [2])
        with tempfile.TemporaryDirectory() as tmp:                                # saved with the scenario
            s.save(tmp)
            self.assertFalse(Scenario.load(tmp, build_network=False).settings.use_forced_routes)
        self.assertEqual(Routes.repeated_sections([3, 5, 3, 7, 5]), [3, 5])         # a U-turn: a section twice
        self.assertEqual(Routes.repeated_sections([1, 2, 3]), [])

    def test_manual_path_without_route(self):
        lines, points = [[(0, 0), (10, 0)], [(20, 0), (30, 0)]], [(0, 0), (10, 0), (30, 0)]
        matrix = pd.DataFrame([[0.0, 1.0, 0.0], [0, 0, 0], [0, 0, 0]], index=[1, 2, 3], columns=[1, 2, 3])
        s = Scenario('gap', network=network(lines, points), demand=Demand(od_nodes(points), matrix,
                                                                         pd.DataFrame([[1.0]], columns=[0.0])))
        s.manual_paths = pd.DataFrame({cfg.f_origin: [1, 1, 9], cfg.f_destination: [2, 3, 2], cfg.f_share: [1.0] * 3,
                                       cfg.f_profile: [0] * 3, cfg.f_via: [[], [], []]})
        routes, _ = s.manual_routes()
        self.assertIsNotNone(routes[0])
        self.assertIsNone(routes[1])                                      # OD 3 is not connected
        self.assertIsNone(routes[2])                                      # OD 9 is not an OD node
        with self.assertRaises(NoRouteError):
            s.route_choice()

    def test_no_route(self):
        lines, points = [[(0, 0), (10, 0)], [(20, 0), (30, 0)]], [(0, 0), (10, 0), (30, 0)]
        matrix = pd.DataFrame([[0.5, 1.0, 2.0], [0, 0, 0], [0, 0, 0]], index=[1, 2, 3], columns=[1, 2, 3])
        s = Scenario('gap', network=network(lines, points), demand=Demand(od_nodes(points), matrix,
                                                                         pd.DataFrame([[1.0]], columns=[0.0])))
        with self.assertLogs('q_dyna_flow.engine.routes', 'WARNING') as logs:
            results = s.run(dynamic=False)                       # OD 1 -> 3 not connected, 1 -> 1: warnings
        self.assertIn('1 OD pairs without route, 2 people not assigned: 1 -> 3', logs.output[0])
        self.assertIn('1 OD pairs with the same origin and destination, 0 people not assigned: 1 -> 1', logs.output[1])
        self.assertEqual(list(zip(results.routes.paths[cfg.f_origin], results.routes.paths[cfg.f_destination])),
                         [(1, 2)])
        self.assertEqual([results.summary[key] for key in ('no_route_pairs', 'same_od_pairs', 'people_not_assigned')],
                         [1, 1, 2.5])
        s.demand.matrix.loc[1, 2] = 0.0
        with self.assertRaises(NoRouteError):                    # no OD pair connected: error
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

    def test_blocked_network_names_sections_and_ods(self):
        lines = [[(0, 0), (1, 0)], [(1, 0), (21, 0)], [(21, 0), (22, 0)]]
        points = [(0, 0), (22, 0)]
        net = network(lines, points, types=[0, 2, 0], names=['', 'Hall', ''], fids=[10, 11, 12])
        demand = Demand(od_nodes(points), pd.DataFrame([[0.0, 50.0], [50.0, 0.0]], index=[1, 2], columns=[1, 2]),
                        pd.DataFrame([[1.0, 0.0]], columns=[0.0, 15.0]))
        results = Scenario('blocked', network=net, demand=demand, settings=Settings(simulation_time=1200)).run()
        self.assertTrue(results.dynamic.stuck)
        sections, ods = results.dynamic.blockage()
        self.assertEqual(list(sections.index), [11])      # fid of the layer, not the position of the section  # fid
        self.assertEqual(set(ods.index), {(1, 2), (2, 1)})
        message = dict(results.warnings())[cfg.WARNING_DYNAMIC]
        self.assertIn('11 (Hall)', message)
        self.assertIn('1 -> 2', message)
        self.assertIn('2 -> 1', message)
        self.assertIsNone(corridor().run().dynamic.blockage())

    def test_blocked_cars_are_gridlocked_not_opposite_flows(self):
        lines = [[(0, 0), (1, 0)], [(1, 0), (201, 0)], [(201, 0), (202, 0)]]
        points = [(0, 0), (202, 0)]
        layer = gpd.GeoDataFrame({'id': range(3), 'type': [0, 2, 0], 'nb_lanes': 1, 'throughput': 0.1, 'speed': 36.0,
                                  'name': ['', 'Ring road', ''], 'pop_init': [0.0, 10.0, 0.0]},
                                 geometry=[LineString(line) for line in lines])
        net = Network.from_layer(layer, od_nodes(points), scenario_type=cfg.k_cars)
        demand = Demand(od_nodes(points), pd.DataFrame([[0.0, 5.0], [0.0, 0.0]], index=[1, 2], columns=[1, 2]),
                        pd.DataFrame([[1.0]], columns=[0.0]))
        scenario = Scenario('gridlock', type=cfg.k_cars, network=net, demand=demand,
                            settings=Settings.for_type(cfg.k_cars, simulation_time=600, time_step=1.0))
        results = scenario.run()                      # the vehicles of the road cannot move (flow 0.1 veh/h)
        self.assertTrue(results.dynamic.stuck)
        message = dict(results.warnings())[cfg.WARNING_DYNAMIC]
        self.assertIn('gridlocked', message)
        self.assertNotIn('opposite', message)
        self.assertIn('1 (Ring road)', message)
        self.assertIn('vehicles stuck', message)
        self.assertIn('veh)', message)

    def test_scenarios_order(self):
        with tempfile.TemporaryDirectory() as tmp:
            project = Project.create(Path(tmp) / 'p')
            for name in ('sc_10', 'sc_2', 'sc_1'):
                project.add(Scenario(name))
            project.save()
            self.assertEqual(project.ordered_names(), ['sc_1', 'sc_2', 'sc_10'])        # natural order by default
            project.move('sc_10', -2)
            self.assertEqual(project.ordered_names(), ['sc_10', 'sc_1', 'sc_2'])
            project.move('sc_10', 1)
            self.assertEqual(project.ordered_names(), ['sc_1', 'sc_10', 'sc_2'])
            project.move('sc_2', 5)                                                       # stays in the list
            project.move('sc_1', -1)
            self.assertEqual(project.ordered_names(), ['sc_1', 'sc_10', 'sc_2'])
            self.assertEqual(Project.load(Path(tmp) / 'p').ordered_names(), ['sc_1', 'sc_10', 'sc_2'])   # saved
            project.add(Scenario('a new one'))
            self.assertEqual(project.ordered_names(), ['sc_1', 'sc_10', 'sc_2', 'a new one'])
            project.copy('sc_10', 'copy')
            self.assertEqual(project.ordered_names(), ['sc_1', 'sc_10', 'copy', 'sc_2', 'a new one'])
            project.rename('sc_10', 'renamed')
            project.remove('sc_1')
            self.assertEqual(project.ordered_names(), ['renamed', 'copy', 'sc_2', 'a new one'])

    def test_cars_curves(self):
        from q_dyna_flow.engine import curves
        speed, capacity = 50.0, 1200.0
        jam, critical = curves.cars_jam_density(), curves.cars_critical_density(speed, capacity)
        table = curves.cars_flow_density(speed, capacity)
        k, factor = table.index.to_numpy(), table[1.0].to_numpy()
        self.assertEqual(jam, 1000 / cfg.VEHICLE_LENGTH)
        self.assertTrue((factor[k <= critical] == 1.0).all())
        self.assertEqual(factor[-1], 0.0)                       # stopped at the jam density
        flow = factor * speed * k                               # veh/h/lane = speed x density x factor
        self.assertAlmostEqual(flow.max(), capacity, delta=1)   # the capacity, at the critical density
        self.assertTrue((np.diff(factor[k >= critical]) < 0).all())
        self.assertTrue((table[0.0] == table[1.0]).all())       # one way links: the share of the direction is the same
        bpr = curves.cars_speed_curve(speed, capacity)
        self.assertAlmostEqual(bpr[critical], 1 / 1.15, places=3)      # BPR: 1 / (1 + 0.15 (v / c)^4) at v / c = 1
        self.assertTrue((bpr >= curves.CARS_STATIC_FLOOR).all() and (bpr.diff().dropna() <= 0).all())
        green = curves.cars_flow_density(speed, capacity, model='greenshields')
        self.assertAlmostEqual(np.interp(jam / 2, green.index, green[1.0]), 0.5, places=3)
        with self.assertRaises(ValueError):
            curves.cars_wave_speed(10.0, 5000.0)                # more than the free speed x the jam density

    def test_cars_curve_templates_are_the_generated_curves(self):
        import tempfile
        from q_dyna_flow.engine import curves
        folder = curves.TEMPLATES_DIR / 'cars'
        with tempfile.TemporaryDirectory() as tmp:
            curves.write_cars_curve_files(tmp)
            names = {p.relative_to(tmp).as_posix() for p in Path(tmp).rglob('*.csv')}
            self.assertEqual(names, {p.relative_to(folder).as_posix() for p in folder.rglob('*.csv')})
            for name in names:
                self.assertEqual((folder / name).read_text(), (Path(tmp) / name).read_text(), name)
        dynamic = curves.default_flow_density_tables(cfg.k_cars)
        speed = curves.default_speed_table(cfg.k_cars)
        self.assertEqual(set(dynamic), {1, 2, 3, 4})
        self.assertEqual(set(speed.columns), {1, 2, 3, 4})
        pedestrians, abstracts = curves.default_speed_table(cfg.k_ped), curves.default_speed_table(cfg.k_abstract)
        self.assertTrue(pedestrians.equals(abstracts))             # abstracts: as pedestrians
        self.assertEqual(set(curves.default_flow_density_tables(cfg.k_ped)), {2, 3})
        shown = curves.to_opposite_flows(curves.default_flow_density_tables(cfg.k_ped)[2])
        self.assertEqual(list(shown.columns), [0.0, 50.0, 100.0])  # shares 1, 0.5, 0 of the direction
        self.assertTrue(curves.from_opposite_flows(shown).equals(curves.default_flow_density_tables(cfg.k_ped)[2]))
        self.assertEqual(curves.FlowDensityCurves(dynamic)(np.array([30.0]), np.array([1.0]), np.array([2]))[0].round(3),
                         curves.cars_flow_density(50.0, 1200.0).loc[30.0, 1.0].round(3))

    def test_link_types_added_by_the_user(self):
        """Types added: names and default values (user, project), curves copied or 1, kept in the project file"""
        import tempfile
        from q_dyna_flow.engine import curves, link_types
        with tempfile.TemporaryDirectory() as tmp:
            user, folder = Path(tmp) / 'user', Path(tmp) / 'project'
            link_types.set_user_dir(user)
            try:
                self.assertEqual(link_types.link_types(cfg.k_cars), cfg.LINK_TYPES[cfg.k_cars])
                conf = link_types.add_to_config({}, cfg.k_cars, {**cfg.LINK_TYPES[cfg.k_cars], 7: 'Bus lane'}, [(7, 2)])
                link_types.write_user(conf)
                self.assertEqual(link_types.link_types(cfg.k_cars)[7], 'Bus lane')
                self.assertEqual(link_types.default_values(cfg.k_cars)[7], cfg.DEFAULT_VALUES[cfg.k_cars][2])
                self.assertEqual(link_types.link_types(cfg.k_ped), cfg.LINK_TYPES[cfg.k_ped])       # other type: unchanged
                link_types.add_to_templates(user / 'curves', cfg.k_cars, 7, 2)
                link_types.add_to_templates(user / 'curves', cfg.k_cars, 8, None)
                link_types.add_to_templates(user / 'curves', cfg.k_ped, 6, None)
                for kind in link_types.KINDS:
                    for path in (user / 'curves' / 'cars' / kind).glob('*.csv'):
                        table = curves.read_grid(path, float, int)
                        self.assertTrue(table[7].equals(table[2]), path.name)
                        self.assertTrue((table[8] == 1).all(), path.name)
                self.assertEqual(set(curves.default_flow_density_tables(cfg.k_cars)), {1, 2, 3, 4, 7, 8})
                self.assertTrue((curves.default_flow_density_tables(cfg.k_ped)[6] == 1).all().all())
                project = Project.create(folder, 'p')
                self.assertEqual(project.link_types['cars']['types']['7'], 'Bus lane')
                self.assertTrue((folder / 'curves' / 'cars' / 'static' / 'speed_curves.csv').is_file())
                scenario = Scenario('s', cfg.k_cars)
                self.assertIn(7, scenario.link_defaults)
                link_types.write_user({})                                       # the project keeps its own types
                self.assertEqual(link_types.link_types(cfg.k_cars)[7], 'Bus lane')
                self.assertEqual(Project.load(folder).link_types, project.link_types)
                names = {t: n for t, n in link_types.link_types(cfg.k_cars).items() if t not in (2, 7)}       # delete 2 and 7
                conf = link_types.add_to_config(json.loads(json.dumps(project.link_types)), cfg.k_cars, names, [])
                link_types.set_project(conf, folder)
                self.assertEqual(set(link_types.link_types(cfg.k_cars)), {0, 1, 3, 4})
                self.assertEqual(set(link_types.default_values(cfg.k_cars)), {0, 1, 3, 4})
                link_types.remove_from_templates(folder / 'curves', cfg.k_cars, 2)
                for path in (folder / 'curves' / 'cars' / 'static').glob('*.csv'):
                    self.assertNotIn(2, curves.read_grid(path, float, int).columns)
                scenario.speed_curves = curves.SpeedCurves(curves.default_speed_table(cfg.k_cars))
                link_types.remove_from_scenario(scenario, 3)
                self.assertNotIn(3, scenario.speed_curves.table.columns)
                self.assertNotIn(3, scenario.link_defaults)
            finally:
                link_types.set_user_dir(None)
                link_types.set_project(None)
        self.assertNotIn(7, link_types.link_types(cfg.k_cars))

    def test_network_links_check(self):
        """Errors (attributes, connectors) and warnings (links split for no reason) of a network"""
        def frame(rows, scenario_type):
            geometry = [LineString(r[0]) for r in rows]
            if scenario_type == cfg.k_ped:
                data = {cfg.f_type: [r[1] for r in rows], cfg.f_width: [r[2] for r in rows], cfg.f_max_density: 4.0,
                        cfg.f_fr_1w: 82, cfg.f_speed: 1.0}
            else:
                data = {cfg.f_type: [r[1] for r in rows], cfg.f_nb_lanes: [r[2] for r in rows], cfg.f_throughput: 1200,
                        cfg.f_speed: 50.0}
            return gpd.GeoDataFrame({cfg.f_fid: range(len(rows)), **data}, geometry=geometry)

        od = gpd.GeoDataFrame({cfg.f_od_id: [1]}, geometry=[Point(0, 0)])
        peds = frame([([(0, 0), (10, 0)], 1, 2.0),                    # 0: touches the OD node, not a connector
                      ([(10, 0), (20, 0)], 1, 2.0),                   # 1: same attributes as 0: split for no reason
                      ([(20, 0), (30, 0)], 1, 3.0),                   # 2: the width changes at (20, 0)
                      ([(30, 0), (40, 0)], 1, 3.0),                   # 3: same as 2: split for no reason
                      ([(40, 0), (50, 0)], 1, 3.0),                   # 4, 5: crossroad at (40, 0)
                      ([(40, 0), (40, 10)], 1, np.nan)], cfg.k_ped)   # 5: no width
        issues = {level: ids for level, _, ids in checks.check_network_links(peds, od, cfg.k_ped)}
        errors = [ids for level, _, ids in checks.check_network_links(peds, od, cfg.k_ped) if level == checks.ERROR]
        self.assertEqual(sorted(map(tuple, errors)), [(0,), (5,)])      # the connector error, the width error
        self.assertEqual(sorted(issues[checks.WARNING]), [0, 1, 2, 3])
        with_connector = peds.assign(**{cfg.f_type: [0, 1, 1, 1, 1, 1]})
        no_od = checks.check_network_links(with_connector, od, cfg.k_ped)
        self.assertEqual([ids for level, _, ids in no_od if level == checks.ERROR], [[5]])
        self.assertEqual(sorted(i for level, _, ids in no_od if level == checks.WARNING for i in ids), [2, 3])  # node 10: 0 vs 1 differ
        status = peds.assign(**{cfg.f_status: ['', '', '', 'closed', '', '']})
        self.assertEqual([ids for level, _, ids in checks.check_network_links(status, od, cfg.k_ped)
                          if level == checks.WARNING], [[0, 1]])        # the closed link is not a link
        # cars: a two-way road is two one way links: still a straight road at its middle node
        cars = frame([([(0, 0), (10, 0)], 2, 1), ([(10, 0), (20, 0)], 2, 1),
                      ([(20, 0), (10, 0)], 2, 1), ([(10, 0), (0, 0)], 2, 1)], cfg.k_cars)
        warnings = [ids for level, _, ids in checks.check_network_links(cars, None, cfg.k_cars) if level == checks.WARNING]
        self.assertEqual(sorted(warnings[0]), [0, 1, 2, 3])
        crossroad = frame([([(0, 0), (10, 0)], 2, 1), ([(10, 0), (20, 0)], 2, 1), ([(10, 0), (10, 10)], 2, 1)], cfg.k_cars)
        self.assertEqual(checks.check_network_links(crossroad, None, cfg.k_cars), [])

    def test_unreachable_flow_rate_check(self):
        """Warning for the links whose max density x free speed is less than twice their flow rate: the model cannot
        reach their flow rate (cells holding less than twice what they pass in a step)"""
        def links(scenario_type, **data):
            n = len(next(iter(data.values())))
            geometry = [LineString([(0, 10 * i), (10, 10 * i)]) for i in range(n)]       # separate links
            return gpd.GeoDataFrame({cfg.f_fid: range(n), cfg.f_type: [1] * n, **data}, geometry=geometry)

        def flagged(layer, scenario_type, **options):
            return [ids for level, text, ids in checks.check_network_links(layer, None, scenario_type, **options)
                    if level == checks.WARNING and 'cannot reach' in text]

        # pedestrians: flat ground 4 x 1 m/s >= 2 x 82 ppl/m/min; stairs 3 x 0.5 < 2 x 66 ppl/m/min (1.1 ppl/m/s);
        # 4.4 x 0.5 = 2 x 1.1 (limit, accepted); two-way flow rate higher than one-way; missing speed: not checked
        peds = links(cfg.k_ped, **{cfg.f_width: [1.0] * 5, cfg.f_max_density: [4.0, 3.0, 4.4, 4.0, 3.0],
                                   cfg.f_speed: [1.0, 0.5, 0.5, 0.5, np.nan], cfg.f_fr_1w: [82, 66, 66, 40, 66],
                                   cfg.f_fr_2w: [66, 49, 49, 70, 49]})
        self.assertEqual(flagged(peds, cfg.k_ped), [[1, 3]])
        status = peds.assign(**{cfg.f_status: ['', 'closed', '', '', '']})
        self.assertEqual(flagged(status, cfg.k_ped), [[3]])                     # closed links are not checked
        connector = peds.assign(**{cfg.f_type: [1, 0, 1, 1, 1]})
        self.assertEqual(flagged(connector, cfg.k_ped), [[3]])                  # connectors: no storage limit
        # cars, 7 m vehicles: 50 km/h passes 1800 veh/h/lane, 20 km/h does not (max 2857 / 2 = 1429 veh/h/lane)
        cars = links(cfg.k_cars, **{cfg.f_nb_lanes: [1, 1], cfg.f_speed: [50.0, 20.0], cfg.f_throughput: [1800, 1800]})
        self.assertEqual(flagged(cars, cfg.k_cars), [[1]])
        self.assertEqual(flagged(cars, cfg.k_cars, vehicle_length=4.0), [])     # denser queues: 20 km/h passes 1800

    def test_automatic_time_settings(self):
        """Max simulation time (clearance + longest travel + last entry) x ratio, and a time step that suits the sections"""
        from q_dyna_flow.engine import time_settings as ts
        scenario = corridor(people=60.0, length=100.0, auto_simulation_time=True, auto_time_step=True)
        routes = scenario.route_choice()
        parts = ts.simulation_time_parts(routes, scenario.demand)
        self.assertAlmostEqual(parts['travel'], routes.paths[cfg.f_travel_time].max())
        self.assertAlmostEqual(parts['clearance'], routes.network.sections[cfg.f_static_clearance_time].max())
        self.assertAlmostEqual(parts['entries'], 15.0 * 60.0)               # the profile enters over its 15 min interval
        settings, info = ts.automatic_settings(routes, scenario.demand, scenario.settings)
        self.assertAlmostEqual(info['time'], 1.5 * sum(parts.values()))
        self.assertGreaterEqual(settings.simulation_time, info['time'])
        self.assertLess(settings.simulation_time, info['time'] + settings.time_step + 1e-6)
        self.assertAlmostEqual(settings.simulation_time / settings.time_step, round(settings.simulation_time / settings.time_step))
        self.assertTrue(ts.describe(info, settings))
        manual = scenario.settings.replace(auto_simulation_time=False, auto_time_step=False)
        self.assertEqual(ts.automatic_settings(routes, scenario.demand, manual)[0].time_step, manual.time_step)
        self.assertEqual(ts.automatic_settings(routes, scenario.demand, manual)[0].simulation_time, manual.simulation_time)
        # the run keeps what it computed (the results are read with it) and clears the network
        results = scenario.run()
        self.assertEqual(scenario.settings, results.dynamic.settings)
        self.assertFalse(results.dynamic.stuck)
        self.assertGreater(results.dynamic.clearance_time, 0)

    def test_time_step_choice(self):
        from q_dyna_flow.engine import time_settings as ts
        times = np.array([2.0, 3.5, 4.0, 7.0, 10.0, 30.0] * 20)                        # s to cross the sections
        step, info = ts.suggest_time_step(times, 3600.0, interval=300.0, others=4)
        self.assertAlmostEqual(300.0 / step, round(300.0 / step))                      # the profile interval is whole steps
        self.assertLessEqual(info['error'], ts.TIME_STEP_ERROR)
        self.assertLessEqual(step, times.min() + 1e-9)
        self.assertEqual(info['limited_by'], 'accuracy')
        accurate = [s for s in ts.ROUND_STEPS if s > step and 300.0 % s == 0 and
                    ts.time_step_cost(times, 4, s, 3600.0)[0] <= ts.TIME_STEP_ERROR and s <= info['limit']]
        self.assertEqual(accurate, [])                                                  # no larger step was accurate enough
        big, info = ts.suggest_time_step(np.full(20000, 50.0), 7200.0, interval=300.0, budget=1e7)   # a huge network
        self.assertGreater(big, 2.5)                                                    # larger than accuracy needs
        self.assertEqual(info['limited_by'], 'budget')
        self.assertLessEqual(info['cell_steps'], 1e7)
        self.assertEqual(ts.suggest_time_step(np.full(20000, 5.0), 7200.0, budget=1e7)[1]['limited_by'], 'over budget')
        self.assertEqual(ts.suggest_time_step([], 100.0)[0], ts.DEFAULT_TIME_STEP)
        self.assertEqual(ts.TIME_STEP_ERROR, 0.05)
        self.assertEqual(ts.CELL_STEPS_BUDGET, 2.0e7)
        # never below a second unless asked (short sections), and no upper limit (trains across a continent)
        self.assertEqual(ts.suggest_time_step(np.full(50, 0.3), 600.0)[0], ts.MIN_AUTOMATIC_STEP)
        self.assertEqual(min(ts.ROUND_STEPS), 1.0)
        trains, info = ts.suggest_time_step(np.full(50, 4 * 3600.0), 4 * 24 * 3600.0)
        self.assertGreaterEqual(trains, 3600.0)
        self.assertIn(1800.0, ts.ROUND_STEPS)
        self.assertEqual(ts.suggest_time_step(np.full(50, 7200.0), 86400.0, interval=1800.0)[0], 1800.0)   # divides the interval
        # a time not set by hand is not part of the inputs of a run (it follows them); one set by hand is
        scenario = corridor(auto_simulation_time=True, auto_time_step=True)
        with tempfile.TemporaryDirectory() as folder:
            scenario.save(folder)
            before = scenario.inputs_fingerprint(folder)
            scenario.settings = scenario.settings.replace(time_step=4.0, simulation_time=999.0)
            scenario.save(folder)
            self.assertEqual(scenario.inputs_fingerprint(folder), before)
            scenario.settings = scenario.settings.replace(auto_time_step=False)
            scenario.save(folder)
            self.assertNotEqual(scenario.inputs_fingerprint(folder), before)

    def test_automatic_time_is_extended_if_too_short(self):
        scenario = corridor(people=600.0, fr_1w=20.0, auto_simulation_time=True, auto_time_step=False,
                            simulation_time_ratio=1.0, time_step=1.0, simulation_time=10.0)
        results = scenario.run()                                     # congested: more than the estimate
        self.assertGreater(scenario.settings.simulation_time, 0)
        self.assertFalse(results.dynamic.stuck)
        manual = corridor(people=600.0, fr_1w=20.0, simulation_time=30.0)
        with self.assertRaises(SimulationTimeTooShortError):         # set by hand: kept, the error says so
            manual.run()

    def test_cars_speed_drops_more_on_a_highway_than_on_a_local_road(self):
        """Same density: the faster, higher capacity road (4, highway) is closer to its capacity density than the local
        road (1), so its factor on the speed is lower; read through the curves of the engine, for a road type column"""
        import pandas as pd
        from q_dyna_flow.engine import curves
        plugin = Path(__file__).resolve().parents[1]
        density, local, highway = np.array([20.0, 20.0]), 1, 4
        for static in (pd.read_csv(plugin / 'templates/curves/cars/static/speed_curves.csv', index_col=0),
                       pd.read_csv(plugin / 'templates/curves/cars/static/speed_curves_triangular.csv', index_col=0)):
            static.columns = static.columns.astype(int)
            factors = curves.SpeedCurves(static)(density, np.array([local, highway]))
            self.assertGreater(factors[0], factors[1])
        for name in ('flow_density.csv', 'flow_density_greenshields.csv'):
            table = pd.read_csv(plugin / 'templates/curves/cars/dynamic' / name, index_col=0)
            table.columns = table.columns.astype(int)
            factors = curves.FlowDensityCurves(curves.cars_columns_to_tables(table))(
                density, np.ones(2), np.array([local, highway]))
            self.assertGreaterEqual(factors[0], factors[1])                       # (Greenshields: the same for all)
        triangular = curves.cars_flow_density_table()
        self.assertGreater(triangular.loc[20.0, local], triangular.loc[20.0, highway])
        self.assertGreater(triangular.loc[40.0, local], triangular.loc[40.0, highway])

    def test_cars_curves_one_column_per_road_type(self):
        import tempfile
        from q_dyna_flow.engine import curves
        table = curves.cars_flow_density_table()
        self.assertEqual(list(table.columns), [1, 2, 3, 4])
        tables = curves.cars_columns_to_tables(table)
        self.assertEqual(list(tables[2].columns), list(curves.CARS_SHARES))       # the engine reads the two shares
        self.assertTrue((tables[2][0.0] == tables[2][1.0]).all())
        back = curves.cars_tables_to_columns(tables)
        np.testing.assert_allclose(back.to_numpy(), table.to_numpy(), atol=1e-9)
        # the curve of a type on the rows of the table is the curve of the type itself
        own = curves.cars_flow_density(50.0, 1200.0)
        np.testing.assert_allclose(np.interp(own.index, table.index, table[2]), own[1.0].to_numpy(), atol=1e-4)
        with tempfile.TemporaryDirectory() as tmp:                                # one file per scenario, not per type
            scenario = corridor()
            scenario.type = cfg.k_cars
            scenario.flow_density = curves.FlowDensityCurves(tables)
            scenario.save(tmp)
            self.assertTrue((Path(tmp) / cfg.FLOW_DENSITY_CARS_FILE).is_file())
            self.assertEqual(list(Path(tmp).glob(cfg.FLOW_DENSITY_FILE.format('*'))), [])
            loaded = Scenario.load(tmp, build_network=False)
            self.assertEqual(sorted(loaded.flow_density.tables), [1, 2, 3, 4])
            np.testing.assert_allclose(loaded.flow_density.tables[3][1.0].to_numpy(), tables[3][1.0].to_numpy(), atol=1e-9)
            old = Path(tmp) / cfg.FLOW_DENSITY_FILE.format(2)                      # an older scenario: one file per type
            tables[2].to_csv(old)
            (Path(tmp) / cfg.FLOW_DENSITY_CARS_FILE).unlink()
            self.assertEqual(sorted(Scenario.load(tmp, build_network=False).flow_density.tables), [2])

    def test_cars_run_with_density_curves(self):
        from q_dyna_flow.engine import curves
        lines = [[(0, 0), (1, 0)], [(1, 0), (501, 0)], [(501, 0), (502, 0)]]
        points = [(0, 0), (502, 0)]
        layer = gpd.GeoDataFrame({'id': range(3), 'type': [0, 2, 0], 'nb_lanes': 1, 'throughput': 1200.0, 'speed': 50.0},
                                 geometry=[LineString(line) for line in lines])
        net = Network.from_layer(layer, od_nodes(points), scenario_type=cfg.k_cars)
        demand = Demand(od_nodes(points), pd.DataFrame([[0.0, 100.0], [0.0, 0.0]], index=[1, 2], columns=[1, 2]),
                        pd.DataFrame([[1.0]], columns=[0.0]))
        times = {}
        for dependent in (False, True):
            scenario = Scenario('cars', type=cfg.k_cars, network=net, demand=demand,
                                flow_density=curves.FlowDensityCurves({2: curves.cars_flow_density(50.0, 1200.0)}),
                                settings=Settings.for_type(cfg.k_cars, simulation_time=3600, time_step=1.0,
                                                           density_dependent=dependent))
            results = scenario.run()
            self.assertFalse(results.dynamic.stuck)
            times[dependent] = results.dynamic.clearance_time
        self.assertGreaterEqual(times[True], times[False])      # the congestion slows the vehicles, never speeds them up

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

    def test_compute_then_write(self):
        """The task thread only computes (no PROJ); the results are written afterwards by the main thread"""
        with tempfile.TemporaryDirectory() as folder:
            project = Project(folder)
            project.add(corridor())
            results = project.compute_scenario('corridor')
            self.assertFalse(project.results_folder('corridor').exists())          # nothing written yet
            project.write_results('corridor', results)
            self.assertAlmostEqual(project.summary('corridor')['clearance_time'], 159.0, delta=1)
            self.assertTrue(project.result_path('corridor', cfg.l_dynamic).is_file())
            project.write_results('corridor', project.compute_scenario('corridor', dynamic=False), static_layers=False)
            self.assertEqual([k for k in cfg.RESULT_KINDS if project.result_path('corridor', k).is_file()], [])

    def test_routes_file_optional_and_lighter_above_the_limit(self):
        """'Save route file' unticked: no routes file; above cfg.ROUTES_GEOMETRY_MAX routes: a table without geometry"""
        from unittest import mock
        with tempfile.TemporaryDirectory() as folder:
            project = Project(folder)
            scenario = corridor()
            project.add(scenario)
            self.assertTrue(scenario.settings.save_routes)
            project.write_results('corridor', project.compute_scenario('corridor', dynamic=False))
            self.assertGreater(len(gpd.read_file(project.result_path('corridor', cfg.l_routes)).geometry), 0)
            with mock.patch.object(cfg, 'ROUTES_GEOMETRY_MAX', 0):                  # the one route is "too many"
                project.write_results('corridor', project.compute_scenario('corridor', dynamic=False))
            light = pyogrio.read_dataframe(project.result_path('corridor', cfg.l_routes), read_geometry=False)
            self.assertEqual(len(light), 1)
            self.assertIn(cfg.f_travel_time, light.columns)
            self.assertIsNone(pyogrio.read_info(project.result_path('corridor', cfg.l_routes))['geometry_type'])
            project.scenarios['corridor'].settings = scenario.settings.replace(save_routes=False)
            project.write_results('corridor', project.compute_scenario('corridor', dynamic=False))
            self.assertTrue(project.result_path('corridor', cfg.l_sections).is_file())
            self.assertFalse(project.result_path('corridor', cfg.l_routes).is_file())
            self.assertFalse(project.results_outdated('corridor'))                  # not an input of the run

    def test_static_clearance_time(self):
        """People of a section / its flow rate capacity (seconds); none on the connectors"""
        sections = corridor(people=60).route_choice().network.sections
        inner = sections[sections[cfg.f_type] != cfg.CONNECTOR_TYPE]
        expected = inner[cfg.f_static] / (inner[cfg.f_fr_1w] * inner[cfg.f_size])        # one direction only
        self.assertTrue((inner[cfg.f_static] > 0).any())
        np.testing.assert_allclose(sections.loc[inner.index, cfg.f_static_clearance_time], expected)
        self.assertTrue((sections.loc[sections[cfg.f_type] == cfg.CONNECTOR_TYPE, cfg.f_static_clearance_time] == 0).all())

    def test_warnings_and_outdated_results(self):
        """The warnings of the last run are kept with its results; results older than an input are outdated"""
        with tempfile.TemporaryDirectory() as folder:
            project = Project(folder)
            project.add(corridor())
            project.save()                                                          # (the inputs are the files)
            self.assertFalse(project.results_outdated('corridor'))                  # not run
            project.run()
            self.assertEqual(project.warnings('corridor'), [])
            self.assertFalse(project.results_outdated('corridor'))
            project.add_warning('corridor', cfg.WARNING_DYNAMIC, 'late')
            self.assertEqual(project.warnings('corridor'), [(cfg.WARNING_DYNAMIC, 'late')])
            time.sleep(0.05)
            (project.scenario_folder('corridor') / cfg.SCENARIO_FILE).touch()       # rewritten, not changed
            self.assertFalse(project.results_outdated('corridor'))
            project.scenarios['corridor'].settings = project.scenarios['corridor'].settings.replace(video_speed=20.0)
            project.save(['corridor'])                                              # not an input of a run
            self.assertFalse(project.results_outdated('corridor'))
            project.scenarios['corridor'].settings = project.scenarios['corridor'].settings.replace(time_step=2.0)
            project.save(['corridor'])                                              # an input changed after the run
            self.assertTrue(project.results_outdated('corridor'))
            project.run()                                                           # warnings of the new run only
            self.assertFalse(project.results_outdated('corridor'))
            self.assertEqual(project.warnings('corridor'), [])

    def test_timings_and_results_folder_emptied(self):
        with tempfile.TemporaryDirectory() as folder:
            project = Project(folder)
            project.add(corridor())
            results = project.run()['corridor']
            labels = [label.strip() for label in results.timings]
            for label in ('read the input files', 'route choice', 'paths search', 'dynamic assignment', 'simulation',
                          'write the results', 'write sections'):
                self.assertIn(label, labels)
            self.assertTrue(all(seconds >= 0 for seconds in results.timings.values()))
            stray = project.results_folder('corridor') / 'old.txt'
            stray.write_text('x')
            project.run()                                                   # the folder is emptied, not deleted
            self.assertFalse(stray.exists())
            self.assertTrue(project.result_path('corridor', cfg.l_sections).is_file())

    def test_results_written_as_geopackage_when_gdal_cannot_write_parquet(self):
        from unittest import mock
        from q_dyna_flow.engine import project as project_module
        real = pyogrio.write_dataframe

        def broken(frame, path, driver=None, **options):                # (a build of GDAL that cannot write Parquet)
            if driver == 'Parquet':
                raise pyogrio.errors.DataSourceError("FileWriter::Close() failed with Couldn't serialize thrift")
            return real(frame, path, driver=driver, **options)

        with tempfile.TemporaryDirectory() as folder, mock.patch.object(pyogrio, 'write_dataframe', broken),                 mock.patch.dict(project_module._PARQUET, {'works': None}):
            project = Project(folder)
            project.add(corridor())
            results = project.run()['corridor']
            for kind in cfg.RESULT_KINDS:
                path = project.result_path('corridor', kind)
                self.assertEqual(path.suffix, '.gpkg', kind)
                self.assertTrue(path.is_file())
            dynamic = pyogrio.read_dataframe(project.result_path('corridor', cfg.l_dynamic), read_geometry=False)
            self.assertAlmostEqual(dynamic[cfg.f_pop].max(), 60.0)
            cells = pyogrio.read_dataframe(project.result_path('corridor', cfg.l_cells))
            self.assertEqual(len(cells), len(results.cells))
            self.assertEqual(project.dynamic_steps('corridor'), results.summary['n_steps'])
            project.rename('corridor', 'renamed')                       # the files follow
            self.assertTrue(all(project.result_path('renamed', kind).suffix == '.gpkg' and
                                project.result_path('renamed', kind).is_file() for kind in cfg.RESULT_KINDS))
            self.assertTrue(project.summary_path('renamed').is_file())
            self.assertFalse(project.results_outdated('renamed'))

    def test_steps_of_the_dynamic_table(self):
        with tempfile.TemporaryDirectory() as folder:
            project = Project(folder)
            project.add(corridor())
            results = project.run()['corridor']
            table = pyogrio.read_dataframe(project.result_path('corridor', cfg.l_dynamic), read_geometry=False)
            steps = int(round(table[cfg.f_time].max() / results.scenario.settings.time_step)) + 1
            self.assertEqual(results.summary['n_steps'], steps)
            self.assertEqual(project.dynamic_steps('corridor'), steps)               # from the summary
            summary = project.summary('corridor')
            summary.pop('n_steps')                                                   # results of an older run
            project.summary_path('corridor').write_text(json.dumps(summary), encoding='utf-8')
            self.assertEqual(project.dynamic_steps('corridor'), steps)               # read from the table...
            self.assertEqual(project.summary('corridor')['n_steps'], steps)          # ... and kept
            self.assertIsNone(project.dynamic_steps('unknown') if 'unknown' in project.scenarios else None)

    def test_cells_and_dynamic_tables_keep_ids_and_outputs_only(self):
        tables = corridor().run().tables()
        cells, dynamic = tables[cfg.l_cells], tables[cfg.l_dynamic]
        for table in (cells, dynamic):
            self.assertTrue({cfg.f_cell, cfg.f_section} <= set(table.columns))
            self.assertFalse({cfg.f_type, cfg.f_max_density, cfg.f_fr_1w, cfg.f_length, cfg.f_node_from}
                             & set(table.columns))
        self.assertEqual([c for c in dynamic.columns if c != cfg.f_name], [
            cfg.f_cell, cfg.f_time, cfg.f_section, cfg.f_pop, cfg.f_pop_d1, cfg.f_pop_d2, cfg.f_density, cfg.f_queue,
            cfg.f_flow_rate, cfg.f_flow_rate_d1, cfg.f_flow_rate_d2, cfg.f_speed, cfg.f_speed_d1, cfg.f_speed_d2])
        self.assertFalse({cfg.f_pop_max, cfg.f_pop_max_time, cfg.f_density_max, cfg.f_clearance_time} & set(dynamic.columns))
        self.assertTrue({cfg.f_density_max, cfg.f_clearance_time} <= set(cells.columns))
        self.assertNotIn(cfg.f_speed, cells.columns)

    def test_static_assignment_only(self):
        with tempfile.TemporaryDirectory() as folder:
            project = Project(folder)
            project.add(corridor())
            project.run()
            results = project.run_scenario('corridor', dynamic=False)      # replaces the dynamic results
            self.assertIsNone(results.dynamic)
            summary = project.summary('corridor')
            summary.pop('inputs')                                               # (fingerprint of the inputs)
            self.assertEqual(summary, {'paths': 1.0, 'people': 60.0, 'static_max': 60.0, 'warnings': []})
            written = [kind for kind in cfg.RESULT_KINDS if project.result_path('corridor', kind).is_file()]
            self.assertEqual(written, [cfg.l_sections, cfg.l_routes])

    def test_project_file(self):
        with tempfile.TemporaryDirectory() as folder:
            Project.create(folder, 'study')
            path = Path(folder) / cfg.PROJECT_FILE
            data = json.loads(path.read_text(encoding='utf-8'))
            self.assertEqual(data, {'name': 'study', 'crs': cfg.DEFAULT_CRS, 'client': '', 'description': '', 'order': [],
                                'link_types': {}})
            self.assertTrue((Path(folder) / cfg.LAYERS_DIR).is_dir())
            path.write_text(json.dumps({**data, 'type': 'cars'}), encoding='utf-8')   # older file: key ignored
            project = Project.load(folder)
            project.client = 'client'
            project.save()
            self.assertEqual(Project.load(folder).client, 'client')
            self.assertNotIn('type', json.loads(path.read_text(encoding='utf-8')))

    def test_new_scenario_shows_dots(self):
        """A new scenario has the dots of the video ticked; a saved scenario keeps its value (saved before: no dots)"""
        self.assertTrue(Scenario('a').settings.video_dots)
        self.assertFalse(cfg.Settings.for_type(cfg.k_ped).video_dots)          # (read from a file without the key)
        self.assertEqual(cfg.UI_SCENARIO_TYPES, (cfg.k_ped, cfg.k_cars))       # abstracts: engine only

    def test_section_errors_name_the_fid(self):
        layer = gpd.GeoDataFrame({'fid': [7, 8], 'id': [1, 2], 'type': [1, 1.5], 'width': 1.0, 'max_density': 4.0,
                                  'fr_1w': 60.0, 'speed': 1.0},
                                 geometry=[LineString([(0, 0), (1, 0)]), LineString([(1, 0), (2, 0)])], crs=2154)
        with self.assertRaisesRegex(InputDataError, r'\(fid 8\)'):
            Network.from_layer(layer, od_nodes([(0, 0)]))
        with self.assertRaisesRegex(InputDataError, r'\(fid 7\)'):
            Network.from_layer(layer.assign(type=1, speed=[0.0, 1.0]), od_nodes([(0, 0)]))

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
            self.assertEqual(loaded.scenarios['old'].link_defaults, cfg.DEFAULT_VALUES[cfg.k_ped])    # default
            loaded.scenarios['cars'].link_defaults[2][cfg.f_speed] = 30
            loaded.save(names=['cars'])
            self.assertEqual(Project.load(folder).scenarios['cars'].link_defaults[2][cfg.f_speed], 30)   # int keys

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

    def test_layers(self):
        with tempfile.TemporaryDirectory() as folder:
            project = Project.create(folder, crs='EPSG:2154')
            source = gpd.GeoDataFrame({'LARGEUR': [2.0], 'COMMENT': ['kept']}, geometry=[LineString([(2.35, 48.85),
                                      (2.36, 48.85)])], crs=4326)
            source.to_file(f'{folder}/input.shp')
            name = project.import_layer(f'{folder}/input.shp', 'streets', {cfg.f_width: 'LARGEUR', cfg.f_area: 'LARGEUR'},
                                        {cfg.f_type: 2, cfg.f_width: 9.0})
            imported = gpd.read_file(project.layers_folder / name)
            self.assertEqual((name, crs_name(imported.crs)), ('streets.gpkg', 'EPSG:2154'))     # reprojected
            self.assertEqual(list(imported.columns), [cfg.f_width, cfg.f_area, cfg.f_type, 'COMMENT', 'geometry'])
            self.assertEqual(imported.loc[0, [cfg.f_width, cfg.f_area, cfg.f_type]].tolist(), [2.0, 2.0, 2])  # default
            self.assertEqual(imported['COMMENT'][0], 'kept')                                   # unused if matched
            dropped = gpd.read_file(project.layers_folder / project.import_layer(
                f'{folder}/input.shp', 'streets 2', {cfg.f_width: 'LARGEUR'}, drop=['comment']))
            self.assertEqual(list(dropped.columns), [cfg.f_width, 'geometry'])
            self.assertEqual(project.copy_layer(name, 'streets copy'), 'streets copy.gpkg')
            for kind, scenario_type, fields in ((cfg.k_network, cfg.k_cars, cfg.SECTION_FIELDS[cfg.k_cars]),
                                                (cfg.k_od_nodes, cfg.k_ped, cfg.OD_FIELDS)):
                new = gpd.read_file(project.layers_folder / project.layer_from_template(kind, scenario_type, kind))
                self.assertEqual((crs_name(new.crs), len(new)), ('EPSG:2154', 0))
                self.assertEqual(set(new.columns) - {'geometry'}, set(fields) - {cfg.f_one_way})
            self.assertEqual(project.layer_names(cfg.k_network),
                             ['network.gpkg', 'streets 2.gpkg', 'streets copy.gpkg', 'streets.gpkg'])
            self.assertEqual(project.layer_names(cfg.k_od_nodes), ['od_nodes.gpkg'])
            for invalid in ('streets', 'a/b', ' '):
                with self.subTest(invalid), self.assertRaises(InputDataError):
                    project.check_layer_name(invalid)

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
            gpd.GeoDataFrame({'id': range(3), 'type': [0, 2, 0], 'width': 1.0, 'max_density': 4.0, 'fr_1w': 60.0,
                              'fr_2w': 40.0, 'speed': 1.0},
                             geometry=scenario.network.sections.geometry.to_list()).to_file(layers / 'network.gpkg')
            gpd.GeoDataFrame({'od_id': [1, 2]}, geometry=[Point(0, 0), Point(102, 0)]).to_file(layers / 'od.gpkg')
            scenario.sources = {cfg.k_network: 'network.gpkg', cfg.k_od_nodes: 'od.gpkg'}
            project = Project(folder)
            project.add(scenario)
            project.save()
            scenario.network = None                                 # built from the project layers when run
            self.assertIsNotNone(project.run_scenario('corridor', write=False).routes)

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
