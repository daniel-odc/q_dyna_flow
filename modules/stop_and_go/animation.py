"""
Stop and go in the animation of the dynamic results: a stop sign at the middle of each section of a stop and go rule
while it is closed (red time), gone while it is open (go time). Qt and QGIS code, used by the Results tab only.
"""
import numpy as np
from qgis.core import (QgsCoordinateReferenceSystem, QgsFeature, QgsField, QgsGeometry, QgsMarkerSymbol, QgsPointXY,
                       QgsProject, QgsRasterMarkerSymbolLayer, QgsRuleBasedRenderer, QgsVectorLayer)
from qgis.PyQt.QtCore import QVariant

from ...engine import config as cfg
from ...translation import tr
from ... import qgis_layers as ql
from ... import ui_config as uicfg
from .model import closed_at, R_ID

PROPERTY = 'q_dyna_flow/stop_and_go_signs'          # custom property of the layer: '<scenario>|<rules>'
FIELD = 'closed'                                    # 1 while the section is closed
SIZE = 7.0                                          # mm


def _rule_sections(network, rule):
    """Positions (in the sections of the network) of the sections a rule applies to: by id, else by name"""
    sections = network.sections
    rule_id = rule.get(R_ID)
    if isinstance(rule_id, str) and rule_id:
        column = cfg.f_stop_and_go_id
        return np.flatnonzero(sections[column].to_numpy() == rule_id) if column in sections.columns else np.zeros(0, int)
    return np.flatnonzero(sections[cfg.f_name].to_numpy() == rule.get(cfg.f_name))


class StopSigns:
    """The layer of the stop signs of a scenario (created when first needed, updated at each time of the animation)"""

    def __init__(self):
        self._state = None              # (layer id, closed sections) shown last: the layer is updated only if it changed
        self._shown = None              # id of the layer made visible (once per layer)

    @staticmethod
    def _key(scenario):
        rules = scenario.stop_and_go_rules()
        return f'{scenario.name}|{None if rules is None else rules.to_csv()}', rules

    @staticmethod
    def _find(prefix):
        return next((layer for layer in QgsProject.instance().mapLayers().values()
                     if isinstance(layer, QgsVectorLayer) and str(layer.customProperty(PROPERTY) or '').split('|')[0] == prefix),
                    None)

    def remove(self, scenario_name):
        """The layer of a scenario removed from the project"""
        layer = self._find(scenario_name)
        if layer is not None:
            QgsProject.instance().removeMapLayer(layer.id())
        self._state, self._shown = None, None

    def clear(self):
        """The layers of the stop signs (of every scenario) removed from the project: the video is cleared or closed"""
        project = QgsProject.instance()
        for layer in [layer for layer in project.mapLayers().values()
                      if isinstance(layer, QgsVectorLayer) and layer.customProperty(PROPERTY)]:
            project.removeMapLayer(layer.id())
        self._state, self._shown = None, None

    def _build(self, scenario, key, rules):
        """The memory layer: a point at the middle of each section of the rules"""
        network = scenario.network
        positions = np.unique(np.concatenate([_rule_sections(network, rule) for rule in rules.to_dict('records')])) \
            if rules is not None and len(rules) else np.zeros(0, int)
        if not len(positions):
            return None
        sections = network.sections
        layer = QgsVectorLayer('Point', f'{scenario.name} - stop and go', 'memory')
        if sections.crs is not None:
            layer.setCrs(QgsCoordinateReferenceSystem.fromWkt(sections.crs.to_wkt()))
        layer.dataProvider().addAttributes([QgsField('section', QVariant.Int), QgsField(FIELD, QVariant.Int)])
        layer.updateFields()
        features = []
        for position in positions:
            middle = sections.geometry.iloc[position].interpolate(0.5, normalized=True)
            feature = QgsFeature(layer.fields())
            feature.setGeometry(QgsGeometry.fromPointXY(QgsPointXY(middle.x, middle.y)))
            feature.setAttributes([int(sections.index[position]), 0])
            features.append(feature)
        layer.dataProvider().addFeatures(features)
        layer.updateExtents()
        symbol = QgsMarkerSymbol.createSimple({})
        raster = QgsRasterMarkerSymbolLayer(uicfg.path_icons['stop_signage'])
        raster.setSize(SIZE)
        symbol.changeSymbolLayer(0, raster)
        root = QgsRuleBasedRenderer.Rule(None)
        root.appendChild(QgsRuleBasedRenderer.Rule(symbol, filterExp=f'"{FIELD}" = 1', label=tr('Stop')))
        layer.setRenderer(QgsRuleBasedRenderer(root))
        layer.setCustomProperty(PROPERTY, key)
        layer.setCustomProperty('positions', ','.join(str(int(p)) for p in positions))
        layer.setCustomProperty(ql.OVERLAY, True)               # not unticked by the layers shown
        ql.add_layer(layer, ql.RESULTS, exclusive=False)        # an overlay of the video
        return layer

    def show(self, scenario, time):
        """The stop signs at a time (s) of the simulation; the layer is created (or built again if the rules changed)
        when needed, removed when the scenario has no rule to show"""
        if scenario is None or scenario.network is None:
            return
        key, rules = self._key(scenario)
        root = QgsProject.instance().layerTreeRoot()
        for other in QgsProject.instance().mapLayers().values():        # the signs of another scenario are hidden
            if isinstance(other, QgsVectorLayer) and other.customProperty(PROPERTY) and \
                    str(other.customProperty(PROPERTY)).split('|')[0] != scenario.name:
                node = root.findLayer(other.id())
                if node is not None:
                    node.setItemVisibilityChecked(False)
        layer = self._find(scenario.name)
        if layer is not None and layer.customProperty(PROPERTY) != key:
            self.remove(scenario.name)
            layer = None
        if layer is None:
            if rules is None:
                return
            layer = self._build(scenario, key, rules)
            if layer is None:
                return
        if self._shown != layer.id():                           # ticked again (it was unticked: another scenario...)
            self._shown = layer.id()
            ql.make_visible(layer, exclusive=False)
        positions = [int(p) for p in str(layer.customProperty('positions')).split(',') if p != '']
        closed = np.zeros(len(positions), dtype=bool)
        for rule in rules.to_dict('records'):
            closed |= np.isin(positions, _rule_sections(scenario.network, rule)) & bool(closed_at(rule, time))
        state = (layer.id(), closed.tobytes())
        if state == self._state:
            return
        self._state = state
        index = layer.fields().lookupField(FIELD)
        ids = [feature.id() for feature in layer.getFeatures()]
        layer.dataProvider().changeAttributeValues({fid: {index: int(value)} for fid, value in zip(ids, closed)})
        layer.triggerRepaint()

