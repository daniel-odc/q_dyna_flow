"""Tests of the OD matrix and OD profiles files: sparse records, CSV below / Parquet from the threshold, conversion on
load, matrix shown with every OD node."""
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import geopandas as gpd
import numpy as np
import pandas as pd
from shapely.geometry import Point

from q_dyna_flow.engine import Demand, Scenario, config as cfg
from q_dyna_flow.engine import od_files

NAN = np.nan
MATRIX = pd.DataFrame([[NAN, 10.0, 0.0], [20.0, NAN, NAN], [NAN, NAN, NAN]], index=[1, 2, 3], columns=[1, 2, 3])
PROFILE_IDS = pd.DataFrame([[0, 1, 0], [0, 0, 0], [0, 0, 0]], index=[1, 2, 3], columns=[1, 2, 3])      # 1 -> 2 follows 1


def names(folder):
    return sorted(p.name for p in Path(folder).iterdir())


class OdFilesTest(unittest.TestCase):

    def setUp(self):
        self.folder = Path(tempfile.mkdtemp())

    def test_records_only(self):
        """Only the pairs with a record are written: a null volume is a record, a missing pair is not"""
        records = od_files.matrix_records(MATRIX)
        self.assertEqual(records.to_dict('list'), {'origin': [1, 1, 2], 'destination': [2, 3, 1],
                                                   'volume': [10.0, 0.0, 20.0]})
        self.assertEqual(od_files.profile_records(PROFILE_IDS).to_dict('list'),
                         {'origin': [1], 'destination': [2], 'profile_id': [1]})

    def test_round_trip_in_both_formats(self):
        for below, extension in ((100, '.csv'), (2, '.parquet')):
            with self.subTest(extension):
                folder = self.folder / extension[1:]
                od_files.save(folder, MATRIX, PROFILE_IDS, csv_below=below)
                self.assertEqual(names(folder), [f'od_matrix{extension}', f'od_profiles{extension}'])
                matrix, profile_ids = od_files.load(folder, csv_below=below)
                self.assertEqual(matrix.loc[1, 3], 0.0)                         # the record of a null volume
                self.assertTrue(np.isnan(matrix.loc[1, 1]))                     # no record
                self.assertEqual(profile_ids.loc[1, 2], 1)
                self.assertEqual(float(np.nansum(matrix.to_numpy())), 30.0)
                self.assertEqual(int(matrix.notna().sum().sum()), 3)

    def test_columns_of_the_files(self):
        od_files.save(self.folder, MATRIX, PROFILE_IDS, csv_below=2)
        self.assertEqual(list(pd.read_parquet(self.folder / 'od_matrix.parquet', engine='fastparquet').columns),
                         ['origin', 'destination', 'volume'])
        self.assertEqual(list(pd.read_parquet(self.folder / 'od_profiles.parquet', engine='fastparquet').columns),
                         ['origin', 'destination', 'profile_id'])

    def test_threshold_counts_the_od_pairs(self):
        """3 records: CSV below 4, Parquet from 3"""
        self.assertEqual(od_files.wanted_format(3, 4), '.csv')
        self.assertEqual(od_files.wanted_format(3, 3), '.parquet')

    def test_no_record_no_file(self):
        od_files.save(self.folder, MATRIX, PROFILE_IDS, csv_below=100)
        od_files.save(self.folder, MATRIX * np.nan, None, csv_below=100)
        self.assertEqual(names(self.folder), [])
        matrix, profile_ids = od_files.load(self.folder)
        self.assertTrue(matrix.empty)
        self.assertIsNone(profile_ids)

    def test_load_converts_to_parquet_and_deletes_the_csv(self):
        od_files.save(self.folder, MATRIX, PROFILE_IDS, csv_below=100)
        before = od_files.content_hash(self.folder)
        matrix, profile_ids = od_files.load(self.folder, csv_below=2)
        self.assertEqual(names(self.folder), ['od_matrix.parquet', 'od_profiles.parquet'])
        self.assertEqual(int(matrix.notna().sum().sum()), 3)
        self.assertEqual(od_files.content_hash(self.folder), before)             # same records: same fingerprint
        od_files.load(self.folder, csv_below=100)                                # setting raised: back to CSV
        self.assertEqual(names(self.folder), ['od_matrix.csv', 'od_profiles.csv'])
        self.assertEqual(od_files.content_hash(self.folder), before)

    def test_older_csv_grid_converted(self):
        """Files saved by the first versions (a grid, one column per destination, zeros everywhere) are converted"""
        pd.DataFrame([[0.0, 10.0, 5.0], [20.0, 0.0, 0.0]], index=[1, 2], columns=[1, 2, 3]).to_csv(
            self.folder / cfg.MATRIX_FILE)
        pd.DataFrame([[0, 3, 0], [0, 0, 0]], index=[1, 2], columns=[1, 2, 3]).to_csv(self.folder / cfg.PROFILE_IDS_FILE)
        matrix, profile_ids = od_files.load(self.folder, csv_below=2)
        self.assertEqual(names(self.folder), ['od_matrix.parquet', 'od_profiles.parquet'])
        self.assertEqual(matrix.loc[1, 2], 10.0)
        self.assertTrue(np.isnan(matrix.loc[2, 2]))                              # zero of a grid: no record
        self.assertEqual(profile_ids.loc[1, 2], 3)
        matrix, _ = od_files.load(self.folder, csv_below=100)
        self.assertEqual(names(self.folder), ['od_matrix.csv', 'od_profiles.csv'])
        self.assertEqual(list(pd.read_csv(self.folder / 'od_matrix.csv').columns), ['origin', 'destination', 'volume'])

    def test_failed_conversion_keeps_the_old_files(self):
        od_files.save(self.folder, MATRIX, PROFILE_IDS, csv_below=100)
        with mock.patch.object(od_files, '_write_table', side_effect=OSError('read only')), \
                self.assertLogs(od_files.log, 'WARNING'):
            matrix, _ = od_files.load(self.folder, csv_below=2)
        self.assertEqual(names(self.folder), ['od_matrix.csv', 'od_profiles.csv'])
        self.assertEqual(int(matrix.notna().sum().sum()), 3)                     # read as it is

    def test_setting_used_when_not_given(self):
        with mock.patch.object(cfg, 'MATRIX_CSV_BELOW', 2):
            od_files.save(self.folder, MATRIX, PROFILE_IDS)
        self.assertEqual(names(self.folder), ['od_matrix.parquet', 'od_profiles.parquet'])


def nodes(ids):
    return gpd.GeoDataFrame({cfg.f_od_id: ids}, geometry=[Point(i, 0) for i in ids])


class ShownWithEveryNodeTest(unittest.TestCase):

    def test_every_node_is_an_origin_and_a_destination(self):
        demand = Demand(None, MATRIX.loc[[1, 2], [2, 3]].copy(), pd.DataFrame([[1.0]], columns=[0.0]))
        demand.od_nodes = nodes([1, 2, 3, 4])
        self.assertEqual(list(demand.matrix.index), [1, 2, 3, 4])
        self.assertEqual(list(demand.matrix.columns), [1, 2, 3, 4])
        self.assertEqual(demand.matrix.loc[1, 3], 0.0)                           # shown as 0
        self.assertTrue(np.isnan(demand.matrix.loc[4, 4]))                       # blank
        self.assertEqual(demand.profile_ids.shape, (4, 4))
        self.assertEqual(demand.total, 10.0)

    def test_editing_a_blank_cell_creates_a_record(self):
        demand = Demand(nodes([1, 2, 3]), pd.DataFrame(), pd.DataFrame([[1.0]], columns=[0.0]))
        demand.od_nodes = nodes([1, 2, 3])
        self.assertEqual(demand.matrix.shape, (3, 3))
        self.assertEqual(int(demand.matrix.notna().sum().sum()), 0)
        folder = Path(tempfile.mkdtemp())
        od_files.save(folder, demand.matrix, demand.profile_ids)
        self.assertEqual(names(folder), [])                                      # nothing to write
        demand.matrix.at[3, 1] = 7.0
        od_files.save(folder, demand.matrix, demand.profile_ids)
        self.assertEqual(od_files.matrix_records(demand.matrix).to_dict('list'),
                         {'origin': [3], 'destination': [1], 'volume': [7.0]})
        self.assertEqual(names(folder), ['od_matrix.csv'])

    def test_ids_that_are_not_nodes_are_kept_with_records_only(self):
        matrix = pd.DataFrame([[1.0, NAN], [NAN, NAN]], index=[1, 9], columns=[1, 8])
        demand = Demand(None, matrix, pd.DataFrame([[1.0]], columns=[0.0]))
        demand.od_nodes = nodes([1, 2])
        self.assertEqual(list(demand.matrix.index), [1, 2])                      # 9 has no record
        matrix = pd.DataFrame([[1.0, 4.0], [NAN, NAN]], index=[1, 9], columns=[1, 8])
        demand = Demand(None, matrix, pd.DataFrame([[1.0]], columns=[0.0]))
        demand.od_nodes = nodes([1, 2])
        self.assertEqual(list(demand.matrix.columns), [1, 2, 8])                 # 8 has one

    def test_import_drops_the_zeros(self):
        demand = Demand(nodes([1, 2, 3]), pd.DataFrame(), pd.DataFrame([[1.0]], columns=[0.0]))
        path = Path(tempfile.mkdtemp()) / 'square.csv'
        path.write_text(',1,2,3\n1,0,10,5\n2,20,0,0\n', encoding='utf-8')
        demand.load_from_file(path)
        self.assertTrue(np.isnan(demand.matrix.loc[1, 1]))
        self.assertEqual(demand.matrix.loc[1, 2], 10.0)

    def test_totals_ignore_the_blank_cells(self):
        demand = Demand(None, MATRIX.copy(), pd.DataFrame([[1.0]], columns=[0.0]))
        self.assertEqual(demand.emitted.to_dict(), {1: 10.0, 2: 20.0, 3: 0.0})
        self.assertEqual(demand.attracted.to_dict(), {1: 20.0, 2: 10.0, 3: 0.0})
        self.assertEqual(demand.total, 30.0)
        self.assertEqual(len(demand.od_pairs()), 2)                              # the null volume is not a pair


class ScenarioFilesTest(unittest.TestCase):

    def test_scenario_saved_and_loaded_in_parquet(self):
        scenario = Scenario('s', demand=Demand(None, MATRIX.copy(), pd.DataFrame([[1.0]], columns=[0.0]),
                                               PROFILE_IDS.copy()))
        folder = Path(tempfile.mkdtemp())
        with mock.patch.object(cfg, 'MATRIX_CSV_BELOW', 2):
            scenario.save(folder)
            self.assertTrue((folder / 'od_matrix.parquet').is_file())
            self.assertFalse((folder / 'od_matrix.csv').exists())
            loaded = Scenario.load(folder, build_network=False)
        self.assertEqual(loaded.demand.matrix.loc[2, 1], 20.0)
        self.assertEqual(loaded.demand.profile_ids.loc[1, 2], 1)
        self.assertFalse(loaded.inputs_changed(folder))                         # our own conversion is not a change

    def test_conversion_on_load_does_not_change_the_fingerprint(self):
        scenario = Scenario('s', demand=Demand(None, MATRIX.copy(), pd.DataFrame([[1.0]], columns=[0.0]),
                                               PROFILE_IDS.copy()))
        folder = Path(tempfile.mkdtemp())
        scenario.save(folder)                                                    # 3 records: CSV
        before = scenario.inputs_fingerprint(folder)
        with mock.patch.object(cfg, 'MATRIX_CSV_BELOW', 2):
            loaded = Scenario.load(folder, build_network=False)
        self.assertTrue((folder / 'od_matrix.parquet').is_file())
        self.assertEqual(loaded.inputs_fingerprint(folder), before)
        self.assertFalse(loaded.inputs_changed(folder))


if __name__ == '__main__':
    unittest.main()
