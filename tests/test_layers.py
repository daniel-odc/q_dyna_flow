"""Tests of the QGIS layer helpers (qgis_layers.py), run offscreen."""
import os
import unittest

os.environ.setdefault('QT_QPA_PLATFORM', 'offscreen')

from qgis.core import QgsApplication, QgsFeature, QgsVectorLayer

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


if __name__ == '__main__':
    unittest.main()
