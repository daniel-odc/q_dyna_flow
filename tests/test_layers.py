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
            self.assertEqual(help_dialog.user_guide_url(), 'https://qdynaflow.doc.opendc.app/user_guide_fr.html')
        with mock.patch.object(help_dialog, 'language', return_value='pt'):
            self.assertEqual(help_dialog.user_guide_path().name, 'user_guide_pt.md')
        with mock.patch.object(help_dialog, 'language', return_value='de'):     # (no guide in German)
            self.assertEqual(help_dialog.user_guide_path().name, 'user_guide.md')
            self.assertEqual(help_dialog.user_guide_url(), 'https://qdynaflow.doc.opendc.app/user_guide.html')
        self.assertTrue(help_dialog.user_guide_path().is_file())



class NetworkStyleTest(unittest.TestCase):

    def test_style_of_the_scenario_type(self):
        from q_dyna_flow import ui_config as uicfg
        self.assertTrue(uicfg.network_style('pedestrians').endswith('network_pedestrians.qml'))
        self.assertTrue(uicfg.network_style('cars').endswith('network_cars.qml'))

    def test_pedestrian_links_drawn_by_direction(self):
        """Two-way links (default rule): a dot at each end; one-way links (one_way filled in): an arrow at the end"""
        from qgis.core import QgsExpression, QgsExpressionContext, QgsExpressionContextUtils
        from q_dyna_flow import ui_config as uicfg
        layer = QgsVectorLayer('LineString?field=type:integer&field=status:string&field=one_way:string', 'links',
                               'memory')
        _, ok = layer.loadNamedStyle(uicfg.network_style('pedestrians'))
        self.assertTrue(ok)
        rules = {rule.label(): rule for rule in layer.renderer().rootRule().children()}
        self.assertTrue(rules['Two way'].isElse())

        def marker(rule):
            line = [s for s in rule.symbol().symbolLayers() if s.layerType() == 'MarkerLine'][0]
            return line.subSymbol().symbolLayer(0).shape(), int(line.placements())

        from qgis.core import Qgis
        both_ends = int(Qgis.MarkerLinePlacement.FirstVertex) | int(Qgis.MarkerLinePlacement.LastVertex)
        self.assertEqual(marker(rules['Two way']), (Qgis.MarkerShape.Circle, both_ends))
        self.assertEqual(marker(rules['One way'])[0], Qgis.MarkerShape.ArrowHeadFilled)
        one_way = QgsExpression(rules['One way'].filterExpression())
        context = QgsExpressionContext(QgsExpressionContextUtils.globalProjectLayerScopes(layer))
        for type_, status, value, arrow in ((1, None, '1', True), (1, None, 'yes', True), (1, None, '', False),
                                            (1, None, '  ', False), (1, None, None, False), (0, None, '1', False),
                                            (1, 'closed', '1', False)):
            feature = QgsFeature(layer.fields())
            feature.setAttributes([type_, status, value])
            context.setFeature(feature)
            self.assertEqual(bool(one_way.evaluate(context)), arrow, (type_, status, value))
            self.assertFalse(one_way.hasEvalError(), one_way.evalErrorString())

class DependenciesTest(unittest.TestCase):
    """The libraries the plugin needs, checked when QGIS loads it (dependencies.py)"""

    def test_all_found_in_qgis_and_a_missing_one_reported(self):
        from q_dyna_flow import dependencies
        self.assertEqual(dependencies.missing(), [])
        required = dependencies.REQUIRED
        try:
            dependencies.REQUIRED = required + ('no_such_library_xyz',)
            self.assertEqual(dependencies.missing(), ['no_such_library_xyz'])
        finally:
            dependencies.REQUIRED = required

    def test_all_import_in_qgis_and_a_broken_one_reported(self):
        """An installed library whose import fails (old files left by a QGIS installed over another one)"""
        from q_dyna_flow import dependencies
        self.assertEqual(dependencies.broken(), {})
        imported = dependencies.IMPORTED
        try:
            dependencies.IMPORTED = dict(imported, numpy=('numpy.no_such_module_xyz',))
            errors = dependencies.broken()
            self.assertEqual(list(errors), ['numpy'])
            self.assertIn('no_such_module_xyz', errors['numpy'])
            message = dependencies.MissingDependencies(None, [], errors).message()
            self.assertIn('numpy', message)
            self.assertNotIn('not installed', message)
        finally:
            dependencies.IMPORTED = imported


if __name__ == '__main__':
    unittest.main()
