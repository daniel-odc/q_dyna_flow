"""Tests of the QGIS layer helpers (qgis_layers.py), run offscreen."""
import os
import unittest

os.environ.setdefault('QT_QPA_PLATFORM', 'offscreen')

from qgis.core import (QgsApplication, QgsCoordinateReferenceSystem, QgsFeature, QgsGeometry, QgsRectangle,
                       QgsVectorLayer)

_app = QgsApplication.instance() or QgsApplication([], True)

from q_dyna_flow import qgis_layers as ql              # (after the application: it imports qgis.gui)


def layer_with(rows):
    """Memory layer with the fields name (text), status (text), speed and type (numbers)"""
    layer = QgsVectorLayer('NoGeometry?field=name:string&field=status:string&field=speed:double&field=type:integer',
                           'links', 'memory')
    features = []
    for values in rows:
        feature = QgsFeature(layer.fields())
        feature.setAttributes(values)
        features.append(feature)
    layer.dataProvider().addFeatures(features)
    return layer


class CountMissingTest(unittest.TestCase):

    ROWS = [['a', None, 50.0, 1],        # complete
            ['b', None, None, 1],        # speed missing
            ['c', '', 30.0, None],       # type missing
            ['d', 'x', None, None],      # missing but ignored by its status
            [None, None, 10.0, 2],       # the name is not mandatory here
            ['f', '  ', 20.0, 3]]        # blank status: not ignored

    def test_missing_values_of_the_mandatory_fields_not_counted_when_ignored(self):
        layer = layer_with(self.ROWS)
        self.assertEqual(ql.count_missing(layer, ['speed', 'type'], 'status'), 2)
        self.assertEqual(ql.count_missing(layer, ['name'], 'status'), 1)                # blank text counts too
        self.assertEqual(ql.count_missing(layer, ['status'], 'type'), 1)                # only the feature without type counts

    def test_field_not_in_the_layer_is_missing_everywhere(self):
        layer = layer_with(self.ROWS)
        self.assertEqual(ql.count_missing(layer, ['speed', 'nb_lanes'], 'status'), 5)    # all but the ignored one
        self.assertEqual(ql.count_missing(layer, [], 'status'), 0)
        self.assertEqual(ql.count_missing(layer, ['speed'], 'no_status'), 2)             # no status field: nothing ignored


class EnsureVisibleTest(unittest.TestCase):

    def setUp(self):
        from qgis.gui import QgsMapCanvas
        self.canvas = QgsMapCanvas()
        self.canvas.resize(400, 400)
        self.canvas.setDestinationCrs(QgsCoordinateReferenceSystem('EPSG:2154'))
        self.layer = QgsVectorLayer('LineString?crs=EPSG:2154&field=origin:integer', 'routes', 'memory')
        features = []
        for origin, wkt in ((1, 'LINESTRING(10 10, 20 20)'), (2, 'LINESTRING(500 500, 600 600)')):
            feature = QgsFeature(self.layer.fields())
            feature.setAttributes([origin])
            feature.setGeometry(QgsGeometry.fromWkt(wkt))
            features.append(feature)
        self.layer.dataProvider().addFeatures(features)

    def test_zoom_kept_when_the_route_is_in_view(self):
        self.canvas.setExtent(QgsRectangle(0, 0, 100, 100))
        before = self.canvas.extent()
        self.layer.setSubsetString('"origin" = 1')
        ql.ensure_visible([self.layer], self.canvas)
        self.assertEqual(self.canvas.extent(), before)

    def test_map_moved_to_a_route_out_of_view(self):
        self.canvas.setExtent(QgsRectangle(0, 0, 100, 100))
        self.layer.setSubsetString('"origin" = 2')                  # only the route of the pair shown counts
        ql.ensure_visible([self.layer], self.canvas)
        extent = self.canvas.extent()
        self.assertTrue(extent.contains(QgsRectangle(500, 500, 600, 600)))
        self.assertFalse(extent.contains(QgsRectangle(10, 10, 20, 20)))


class PairBrowserTest(unittest.TestCase):

    def test_buttons_disabled_without_pairs_with_the_reason(self):
        from q_dyna_flow.pair_browser import PairBrowser
        browser = PairBrowser()
        browser.reset('Compute the routes first.')
        self.assertFalse(browser.pushNext.isEnabled())
        self.assertTrue(browser.pushPrevious.toolTip().startswith('Compute the routes first.'))
        browser.set_pairs({(1, 2): None, (1, 3): None})
        self.assertTrue(browser.pushNext.isEnabled())
        self.assertEqual(browser.pushNext.toolTip(), 'Next OD pair')



class UserGuideTest(unittest.TestCase):

    def test_user_guide_in_the_language_of_the_plugin_else_english(self):
        from unittest import mock
        from q_dyna_flow import help_dialog
        with mock.patch.object(help_dialog, 'language', return_value='fr'):
            self.assertEqual(help_dialog.user_guide_path().name, 'user_guide_fr.md')
            self.assertEqual(help_dialog.user_guide_url(), 'https://daniel-odc.github.io/q_dyna_flow/user_guide_fr.html')
        with mock.patch.object(help_dialog, 'language', return_value='pt'):     # (no guide in Portuguese yet)
            self.assertEqual(help_dialog.user_guide_path().name, 'user_guide.md')
            self.assertEqual(help_dialog.user_guide_url(), 'https://daniel-odc.github.io/q_dyna_flow/user_guide.html')
        self.assertTrue(help_dialog.user_guide_path().is_file())


if __name__ == '__main__':
    unittest.main()
