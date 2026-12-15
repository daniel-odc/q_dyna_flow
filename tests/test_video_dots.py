"""Moving dots of the video: style of the video layer, category of the cells (needs QGIS: python-qgis)."""
import os
import unittest
from unittest import mock

os.environ.setdefault('QT_QPA_PLATFORM', 'offscreen')         # (the icons of ui_config are pixmaps: a GUI application)

import numpy as np
from qgis.core import (NULL, QgsApplication, QgsProject, QgsExpression, QgsExpressionContext, QgsExpressionContextUtils, QgsFeature,
                       QgsGeometry, QgsLayerTreeModel, QgsSymbolLayer, QgsVectorLayer)

_app = QgsApplication.instance() or QgsApplication([], True)
_app.initQgis()

from q_dyna_flow import qgis_layers as ql
from q_dyna_flow.engine import config as cfg
from q_dyna_flow.modules.results.results_widgets import VIDEO_FRAME


def category(cell):
    """The expression of the video layer for a cell id"""
    return QgsExpression(f'qdf_video_level({cell})').evaluate()


def cells_layer():
    layer = QgsVectorLayer('LineString?crs=EPSG:2154&field=cell:integer', 'cells', 'memory')
    feature = QgsFeature(layer.fields())
    feature.setGeometry(QgsGeometry.fromWkt('LINESTRING(0 0, 10 0)'))
    feature.setAttributes([0])
    layer.dataProvider().addFeatures([feature])
    return layer


class VideoDotsTest(unittest.TestCase):

    def test_style_without_dots(self):
        layer = cells_layer()
        ql.style_los_or_empty(layer, 'qdf_video_level("cell")', cfg.FRUIN_LOS, 'ppl/sqm')
        categories = layer.renderer().categories()
        self.assertEqual(len(categories), len(cfg.LOS_LABELS) + 1)                    # the levels, nobody
        self.assertTrue(all(c.symbol().symbolLayerCount() == 1 for c in categories))

    def test_style_with_dots(self):
        layer = cells_layer()
        ql.style_los_or_empty(layer, 'qdf_video_level("cell")', cfg.CARS_LOS, 'veh/km/lane', cfg.k_cars)
        categories = layer.renderer().categories()
        self.assertEqual(len(categories), len(cfg.LOS_LABELS) + 1)                    # one way: one state
        level = next(c for c in categories if c.value() == 2 + ql.DOTS_STATE_STEP)
        self.assertEqual(level.symbol().symbolLayerCount(), 2)                        # the colour, the dots
        self.assertEqual(categories[-1].symbol().symbolLayerCount(), 1)                # nobody: no dots
        layer = cells_layer()
        ql.style_los_or_empty(layer, 'qdf_video_level("cell")', cfg.FRUIN_LOS, 'ppl/sqm', cfg.k_ped)
        categories = layer.renderer().categories()
        self.assertEqual(len(categories), len(cfg.LOS_LABELS) * 3 + 1)                # three states of flows
        by_value = {c.value(): c.symbol().symbolLayerCount() for c in categories}
        self.assertEqual([by_value[1 + ql.DOTS_STATE_STEP * state] for state in (1, 2, 3)], [2, 2, 3])
        offsets = [c.symbol().symbolLayer(i).offset() for c in categories if c.value() == 1 + 3 * ql.DOTS_STATE_STEP
                   for i in (1, 2)]
        self.assertEqual(sorted(offsets), [-ql.DOTS_OFFSET, ql.DOTS_OFFSET])          # both sides of the link
        ql.style_los_or_empty(layer, 'qdf_video_level("cell")', cfg.FRUIN_LOS, 'ppl/sqm')       # dots off again
        self.assertEqual(len(layer.renderer().categories()), len(cfg.LOS_LABELS) + 1)

    def test_dots_move_with_the_frame(self):
        """The offset of the dash pattern is a valid expression that changes with the frame (an invalid one is silently
        ignored by QGIS: the dots stay still), forward for the direction 1, backward for the direction 2, slower in a jam"""
        layer = cells_layer()
        ql.style_los_or_empty(layer, 'qdf_video_level("cell")', cfg.FRUIN_LOS, 'ppl/sqm', cfg.k_ped)
        listed = layer.renderer().categories()                  # (kept: the symbols belong to this list)
        categories = {c.value(): c.symbol() for c in listed}

        def offsets(level, state, side_index):
            dots = categories[level + ql.DOTS_STATE_STEP * state].symbolLayer(side_index)
            text = dots.dataDefinedProperties().property(QgsSymbolLayer.PropertyDashPatternOffset).expressionString()
            values = []
            for frame in range(3):                                 # (the pattern wraps after a spacing)
                QgsExpressionContextUtils.setLayerVariable(layer, ql.DOTS_VARIABLE, float(frame))
                context = QgsExpressionContext()
                context.appendScope(QgsExpressionContextUtils.layerScope(layer))
                expression = QgsExpression(text)                   # (a new one: a prepared expression keeps the variable)
                self.assertFalse(expression.hasParserError(), expression.parserErrorString())
                values.append(expression.evaluate(context))
                self.assertFalse(expression.hasEvalError(), expression.evalErrorString())
            return values

        free, jam = offsets(0, 1, 1), offsets(5, 1, 1)
        self.assertTrue(all(b < a for a, b in zip(free, free[1:])), free)               # forward: the offset decreases
        self.assertGreater(free[0] - free[1], jam[0] - jam[1])                          # faster in free flow
        back = offsets(0, 2, 1)
        self.assertTrue(all(b > a for a, b in zip(back, back[1:])), back)               # direction 2: the other way
        self.assertEqual(len({round(v, 6) for v in free}), 3)

    def test_overlays_are_not_unticked(self):
        """The layers shown untick those of the group with the same geometry, but not the overlays (stop signs...)"""
        settings = {'untick_other_layers': True, 'layer_group': 'QDynaFlow'}
        with mock.patch.object(ql.plugin_settings, 'get', lambda key: settings[key]):
            layers = [cells_layer() for _ in range(3)]
            for layer in layers:
                ql.add_layer(layer, ql.INPUTS, exclusive=False)
            layers[1].setCustomProperty(ql.OVERLAY, True)
            ql.make_visible(layers[2])
            root = QgsProject.instance().layerTreeRoot()
            self.assertEqual([root.findLayer(layer.id()).isVisible() for layer in layers], [False, True, True])
        QgsProject.instance().removeMapLayers([layer.id() for layer in layers])

    def test_legend_lists_each_level_once(self):
        """With the dots, each level has three categories (direction 1, 2, both): the Layers panel lists it once"""
        layer = cells_layer()
        QgsProject.instance().addMapLayer(layer)
        model = QgsLayerTreeModel(QgsProject.instance().layerTreeRoot())
        node = model.rootGroup().findLayer(layer.id())
        try:
            labels = len(cfg.LOS_LABELS) + 1                                           # the levels, nobody
            for dots in (cfg.k_ped, None, cfg.k_ped):                                  # dots on, off, on again
                ql.style_los_or_empty(layer, 'qdf_video_level("cell")', cfg.FRUIN_LOS, 'ppl/sqm', dots)
                self.assertEqual(len(model.layerLegendNodes(node)), labels)
        finally:
            QgsProject.instance().removeMapLayer(layer.id())

    def test_category_of_a_cell(self):
        VIDEO_FRAME['values'] = np.array([2.0, np.nan, 5.0])
        VIDEO_FRAME['state'] = np.array([3, 1, 2])
        try:
            VIDEO_FRAME['dots'] = False
            self.assertEqual([category(c) for c in range(3)], [2, NULL, 5])
            VIDEO_FRAME['dots'] = True
            self.assertEqual([category(c) for c in range(3)], [2 + 30, NULL, 5 + 20])
            self.assertEqual(category(7), NULL)                          # not a cell of the frame
        finally:
            VIDEO_FRAME['dots'] = False
            VIDEO_FRAME['values'] = np.zeros(0)


if __name__ == '__main__':
    unittest.main()
