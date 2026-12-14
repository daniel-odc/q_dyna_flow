"""Tests of the Demand tab widgets (OD matrix and OD profiles subsets), the layer name suggested in the Scenario tab,
the stop signs layer, the Stop and go tab without scenario and
the limit of the dynamic assignment. Qt widgets, run offscreen."""
import os
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace

os.environ.setdefault('QT_QPA_PLATFORM', 'offscreen')

import geopandas as gpd
import numpy as np
import pandas as pd
from qgis.core import QgsApplication, QgsProject, QgsVectorLayer
from shapely.geometry import Point

from q_dyna_flow.engine import Demand, config as cfg

_app = QgsApplication.instance() or QgsApplication([], True)

N = 1200                                    # more than cfg.MATRIX_MAX_ROWS: shown as a subset


def nodes(ids):
    return gpd.GeoDataFrame({cfg.f_od_id: ids}, geometry=[Point(i, 0) for i in ids])


def large_demand(shuffled=True):
    ids = list(range(1, N + 1))
    if shuffled:
        ids = list(np.random.default_rng(1).permutation(ids))               # nodes are not in ascending order
    demand = Demand(None, pd.DataFrame(), pd.DataFrame([[1.0]], columns=[0.0]))
    demand.matrix = pd.DataFrame({'origin': [5, 7], 'destination': [9, 1100], 'volume': [3.0, 4.0]}).pivot(
        index='origin', columns='destination', values='volume')
    demand.od_nodes = nodes([int(i) for i in ids])
    return demand


class SubsetTest(unittest.TestCase):

    def test_matrix_shows_the_first_ids_in_ascending_order(self):
        from q_dyna_flow.modules.demand.matrix_editor import MatrixEditor
        demand = large_demand()
        self.assertNotEqual(list(demand.matrix.index[:5]), [1, 2, 3, 4, 5])        # node order
        editor = MatrixEditor()
        editor.set_demand(demand, cfg.k_ped, reset=True)
        self.assertEqual(editor.rows, list(range(1, 101)))
        self.assertEqual(editor.columns, list(range(1, 101)))
        self.assertFalse(editor.frameSubset.isHidden())
        self.assertEqual(editor.table.rowCount(), 101)                              # + the totals
        self.assertEqual(editor.table.item(5, 9).text(), '3')                       # 5 -> 9
        self.assertEqual(editor.table.item(1, 1).text(), '')                        # blank: no record

    def test_matrix_import_shows_the_new_first_ids(self):
        """After an import the widget shows the first 100 x 100 ids of the new matrix, whatever was shown before"""
        from q_dyna_flow.modules.demand.matrix_editor import MatrixEditor
        demand = large_demand()
        editor = MatrixEditor()
        editor.set_demand(demand, cfg.k_ped, reset=True)
        editor.lineOrigins.setText('500')
        editor._show_subset()
        self.assertEqual(editor.rows[0], 500)
        path = Path(tempfile.mkdtemp()) / 'new.csv'
        path.write_text('from,to,volume\n' + '\n'.join(f'{i},{i + 1},{i}' for i in range(2, 1000, 7)) + '\n',
                        encoding='utf-8')
        demand.load_from_file(path)
        editor.set_demand(demand, cfg.k_ped, reset=True)
        self.assertEqual(editor.rows, list(range(1, 101)))
        self.assertEqual(editor.lineOrigins.text(), '')
        self.assertEqual(editor.table.item(2, 3).text(), '2')                       # 2 -> 3 of the file

    def test_od_profiles_has_its_own_search(self):
        from q_dyna_flow.modules.demand.od_profiles_editor import OdProfilesEditor
        demand = large_demand()
        editor = OdProfilesEditor()
        editor.set_demand(demand, reset=True)
        self.assertEqual(editor.rows, list(range(1, 101)))
        self.assertEqual(editor.columns, list(range(1, 101)))
        self.assertFalse(editor.frameSubset.isHidden())
        editor.lineOrigins.setText('500-503')
        editor.lineDestinations.setText('20')
        editor._show_subset()
        self.assertEqual(editor.rows, [500, 501, 502, 503])
        self.assertEqual(editor.columns, list(range(20, 120)))
        self.assertEqual(editor.table.rowCount(), 4)
        editor.set_demand(demand)                                                   # a change elsewhere: window kept
        self.assertEqual(editor.rows, [500, 501, 502, 503])
        editor.set_demand(demand, reset=True)                                       # another scenario: first ids
        self.assertEqual(editor.rows, list(range(1, 101)))
        editor.lineOrigins.setText('9999')
        editor._show_subset()                                                       # not found: window kept
        self.assertEqual(editor.rows, list(range(1, 101)))

    def test_small_matrix_is_shown_whole(self):
        from q_dyna_flow.modules.demand.od_profiles_editor import OdProfilesEditor
        demand = Demand(nodes([1, 2, 3]), pd.DataFrame(), pd.DataFrame([[1.0]], columns=[0.0]))
        demand.od_nodes = nodes([1, 2, 3])
        editor = OdProfilesEditor()
        editor.set_demand(demand, reset=True)
        self.assertTrue(editor.frameSubset.isHidden())
        self.assertEqual((editor.rows, editor.columns), ([1, 2, 3], [1, 2, 3]))


class LayerNameTest(unittest.TestCase):

    def test_suggested_name_is_editable_text(self):
        from q_dyna_flow.modules.scenario.layer_choice import LayerChoice
        project = SimpleNamespace(layer_names=lambda kind: [])
        choice = LayerChoice(cfg.k_network)
        choice.reset(project, cfg.SCENARIO_TYPES[0], 'sc01_network')
        for line in (choice.lineCopyName, choice.lineImportName, choice.lineNewName):
            self.assertEqual(line.text(), 'sc01_network')
        choice.set_stem('sc02_network')                                            # the scenario name changed
        self.assertEqual(choice.lineImportName.text(), 'sc02_network')
        choice.lineImportName.textEdited.emit('sc02_network_v2')                   # edited by the user
        choice.lineImportName.setText('sc02_network_v2')
        choice.set_stem('sc03_network')
        self.assertEqual(choice.lineImportName.text(), 'sc02_network_v2')          # kept
        self.assertEqual(choice.lineNewName.text(), 'sc03_network')                # not edited: follows
        choice.lineImportName.clear()
        self.assertEqual(choice._name(choice.lineImportName), 'sc03_network')      # erased: default name


class StopSignsTest(unittest.TestCase):

    def test_clear_removes_the_stop_sign_layers(self):
        from q_dyna_flow.modules.stop_and_go.animation import PROPERTY, StopSigns
        project = QgsProject.instance()
        for name in ('a', 'b'):
            layer = QgsVectorLayer('Point', f'{name} - stop and go', 'memory')
            layer.setCustomProperty(PROPERTY, f'{name}|rules')
            project.addMapLayer(layer)
        other = QgsVectorLayer('Point', 'other', 'memory')
        project.addMapLayer(other)
        StopSigns().clear()
        self.assertEqual([layer.name() for layer in project.mapLayers().values()], ['other'])
        project.removeAllMapLayers()

    def test_stop_and_go_tab_without_scenario(self):
        """New project: the tab is refreshed with no scenario, its warnings are hidden (was an AttributeError)"""
        from unittest.mock import MagicMock
        from q_dyna_flow.modules.stop_and_go.tab import TabStopAndGo
        fake = SimpleNamespace(scenario=None, labelProblems=MagicMock())
        TabStopAndGo._show_problems(fake)
        fake.labelProblems.setVisible.assert_called_once_with(False)


class DynamicLimitTest(unittest.TestCase):

    def test_number_of_od_pairs_counts_the_demand_not_the_node_to_itself(self):
        matrix = pd.DataFrame([[3.0, 2.0, np.nan], [0.0, 1e-9, 4.0], [np.nan, np.nan, 5.0]], index=[1, 2, 3],
                              columns=[1, 2, 3])
        self.assertEqual(Demand(None, matrix, pd.DataFrame([[1.0]], columns=[0.0])).n_pairs(), 2)     # 1->2, 2->3
        self.assertEqual(Demand(None, pd.DataFrame(), pd.DataFrame([[1.0]], columns=[0.0])).n_pairs(), 0)

    def test_run_tab_refuses_scenarios_over_the_limit(self):
        from q_dyna_flow.modules.run.tab import TabRun
        big = pd.DataFrame(1.0, index=range(1, 40), columns=range(1, 40))              # 39 x 38 pairs = 1482
        scenarios = {'big': SimpleNamespace(name='big', demand=Demand(None, big, pd.DataFrame([[1.0]], columns=[0.0]))),
                     'small': SimpleNamespace(name='small', demand=Demand(
                         None, pd.DataFrame([[0.0, 5.0], [5.0, 0.0]], index=[1, 2], columns=[1, 2]),
                         pd.DataFrame([[1.0]], columns=[0.0])))}
        fake = SimpleNamespace(project=SimpleNamespace(scenarios=scenarios))
        self.assertEqual(TabRun._too_large(fake, ['small']), [])
        self.assertEqual(TabRun._too_large(fake, ['small', 'big']), [('big', 39 * 38)])
        self.assertGreater(39 * 38, cfg.DYNAMIC_MAX_OD)


if __name__ == '__main__':
    unittest.main()
