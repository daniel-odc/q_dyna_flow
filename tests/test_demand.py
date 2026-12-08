"""Tests of the OD matrix: file import (formats and layouts), shape of the OD profiles, totals, demand checks."""
import tempfile
import unittest
from pathlib import Path

import numpy as np
import pandas as pd
import geopandas as gpd
import pyogrio
from shapely.geometry import LineString, Point

from q_dyna_flow.engine import Demand, InputDataError, config as cfg
from q_dyna_flow.engine import checks
from q_dyna_flow.engine import matrix_files_import as mfi
from q_dyna_flow.engine.matrix_files_import import grid_to_matrix, read_matrix

EXPECTED = pd.DataFrame([[0.0, 10.0, 5.0], [20.0, 0.0, 0.0]], index=[1, 2], columns=[1, 2, 3])


def empty_demand():
    return Demand(None, pd.DataFrame(), pd.DataFrame([[1.0]], columns=[0.0]))


class MatrixImportTest(unittest.TestCase):

    def setUp(self):
        self.folder = Path(tempfile.mkdtemp())

    def write(self, name, text):
        path = self.folder / name
        path.write_text(text, encoding='utf-8')
        return path

    def check(self, matrix):
        pd.testing.assert_frame_equal(matrix.reindex(index=EXPECTED.index, columns=EXPECTED.columns).fillna(0.0),
                                      EXPECTED, check_dtype=False)

    def test_csv_layouts(self):
        long = 'from;to;volume\n1;2;10\n1;3;5\n2;1;20\n'
        self.check(read_matrix(self.write('long.csv', long)))
        self.check(read_matrix(self.write('names.csv', 'Volume,Destination,Origin\n10,2,1\n5,3,1\n20,1,2\n')))
        self.check(read_matrix(self.write('no_header.csv', '1,2,10\n1,3,5\n2,1,12\n2,1,8\n')))   # pair summed
        square = 'from \\ to,1,2,3\n1,0,10,5\n2,20,0,\n'
        self.check(read_matrix(self.write('square.csv', square)))
        self.check(read_matrix(self.write('comma.csv', ';1;2;3\n1;0;10;5\n2;20;0;0\n')))
        matrix = read_matrix(self.write('decimal.csv', ';1;2\n1;0;2,5\n'))
        self.assertEqual(matrix.loc[1, 2], 2.5)

    def test_saved_matrix_reimported(self):
        path = self.folder / cfg.MATRIX_FILE
        EXPECTED.to_csv(path)
        self.check(read_matrix(path))

    def test_excel_and_dbf(self):
        path = self.folder / 'square.xlsx'
        EXPECTED.to_excel(path)
        self.check(read_matrix(path))
        long = EXPECTED.stack().rename('volume').rename_axis(['from', 'to']).reset_index()
        long['from'], long['to'] = long['from'].astype('int32'), long['to'].astype('int32')
        path = self.folder / 'long.dbf'
        pyogrio.write_dataframe(long, path, driver='ESRI Shapefile')
        self.check(read_matrix(path))

    def test_errors(self):
        with self.assertRaises(InputDataError):
            read_matrix(self.write('m.txt', '1,2,3'))
        with self.assertRaises(InputDataError):
            read_matrix(self.write('ids.csv', ',a,2\n1,0,1\n'))
        with self.assertRaises(InputDataError):
            read_matrix(self.write('volume.csv', 'from,to,volume\n1,2,x\n'))
        with self.assertRaises(InputDataError):
            read_matrix(self.write('negative.csv', ',1,2\n1,0,-1\n'))
        with self.assertRaises(InputDataError):
            read_matrix(self.write('twice.csv', ',1,1\n1,0,1\n'))
        with self.assertRaises(InputDataError):
            grid_to_matrix(pd.DataFrame([['']]))

    def test_chosen_columns(self):
        path = self.write('fields.csv', 'DEPUIS;VERS;MATRICE1;MATRICE2\n1;2;99;10\n1;3;99;5\n2;1;99;20\n')
        grid = mfi.read_grid(path)
        self.assertEqual(mfi.column_names(grid), ['DEPUIS', 'VERS', 'MATRICE1', 'MATRICE2'])
        self.assertEqual(mfi.guess_layout(grid), (mfi.COLUMNS, {'from': 0, 'to': 1, 'volume': 2}))
        self.check(mfi.grid_to_matrix(grid, mfi.COLUMNS, {'from': 0, 'to': 1, 'volume': 3}))
        with self.assertRaises(InputDataError):
            mfi.grid_to_matrix(grid, mfi.COLUMNS, {'from': 0, 'to': 0, 'volume': 3})
        demand = empty_demand()
        demand.load_from_file(path, mfi.COLUMNS, {'from': 0, 'to': 1, 'volume': 3})
        self.check(demand.matrix)
        square = mfi.read_grid(self.write('square.csv', ',1,2,3\n1,0,10,5\n2,20,0,0\n'))
        self.assertEqual(mfi.guess_layout(square), (mfi.SQUARE, None))
        self.assertEqual(mfi.column_names(mfi.read_grid(self.write('n.csv', '1,2,10\n'))),
                         ['Column 1', 'Column 2', 'Column 3'])

    def test_load_from_file(self):
        demand = empty_demand()
        demand.load_from_file(self.write('long.csv', 'from,to,volume\n1,2,10\n1,3,5\n2,1,20\n'))
        self.check(demand.matrix)
        self.assertEqual(demand.profile_ids.shape, demand.matrix.shape)
        self.assertEqual(int(demand.profile_ids.to_numpy().sum()), 0)


class MatrixShapeTest(unittest.TestCase):

    def test_profile_ids_follow_the_matrix(self):
        demand = Demand(None, EXPECTED.copy(), pd.DataFrame([[1.0]], columns=[0.0]),
                        pd.DataFrame(1, index=[1, 2], columns=[1, 2]))
        self.assertEqual(demand.profile_ids.shape, (2, 3))
        self.assertEqual(demand.profile_ids.loc[1, 2], 1)
        self.assertEqual(demand.profile_ids.loc[1, 3], 0)                  # new pair: profile 0
        demand.add_od(4, origin=True)
        demand.add_od(5, origin=False)
        self.assertEqual(demand.profile_ids.shape, (3, 4))
        demand.remove_od(1, origin=False)
        self.assertEqual(list(demand.profile_ids.columns), [2, 3, 5])
        self.assertEqual(demand.profile_ids.loc[1, 2], 1)                  # kept
        demand.matrix = pd.DataFrame()
        self.assertIsNone(demand.profile_ids)
        demand.add_od(7)
        self.assertEqual(demand.matrix.shape, (1, 1))

    def test_totals(self):
        demand = Demand(None, EXPECTED.copy(), pd.DataFrame([[1.0]], columns=[0.0]))
        self.assertEqual(demand.total, 35.0)
        self.assertEqual(demand.emitted.to_dict(), {1: 15.0, 2: 20.0})
        demand.set_total(30.0, origin=1)                                    # scaled
        self.assertEqual(demand.matrix.loc[1].tolist(), [0.0, 20.0, 10.0])
        demand.set_total(10.0, destination=3)
        self.assertEqual(demand.matrix[3].tolist(), [10.0, 0.0])
        demand.matrix.loc[2] = 0.0
        demand.set_total(8.0, origin=2)                                     # from 0: evenly, not to itself
        np.testing.assert_array_equal(demand.matrix.loc[2].to_numpy(), [4.0, np.nan, 4.0])     # no record to itself


class DemandCheckTest(unittest.TestCase):

    def test_warnings(self):
        od_nodes = gpd.GeoDataFrame({'od_id': [1, 2, 3]}, geometry=[Point(0, 0), Point(100, 0), Point(50, 50)])
        network = gpd.GeoDataFrame({'type': [0, 2, 0], 'status': ['', '', 'x']},
                                   geometry=[LineString([(0, 0), (10, 0)]), LineString([(10, 0), (90, 0)]),
                                             LineString([(90, 0), (100, 0)])])     # ignored connector: 2 alone
        self.assertEqual(checks.unconnected_od_ids(od_nodes, network), {2, 3})
        matrix = pd.DataFrame(1.0, index=[1, 2, 9], columns=[1, 3])
        messages = [message for _, message in checks.check_demand(matrix, od_nodes, network)]
        self.assertEqual(len(messages), 3, messages)
        self.assertIn('9', messages[0])                                    # origin not in the layer
        self.assertTrue(messages[1].startswith('Origins') and messages[1].endswith(': 2'))   # 2 not connected
        self.assertIn('3', messages[2])                                    # destination 3 not connected
        self.assertEqual(checks.check_demand(pd.DataFrame(1.0, index=[1], columns=[1]), od_nodes, network), [])


if __name__ == '__main__':
    unittest.main()
