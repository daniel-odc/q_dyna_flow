"""
Layer of the sections that have a stop and go id: the network layer of the scenario filtered on the field, with the style
``styles/stop_and_go.qml`` (a circle at the middle of each section with its id). Qt and QGIS code.
"""
from qgis.core import QgsPalLayerSettings, QgsProject, QgsProperty, QgsSymbolLayer, QgsVectorLayer, QgsVectorLayerSimpleLabeling

from ... import qgis_layers as ql
from ... import ui_config as uicfg
from .model import ID_FIELD

PROPERTY = 'q_dyna_flow/stop_and_go_sections'           # custom property of the layer: name of the scenario
PALETTE = ('#e6194b', '#3cb44b', '#4363d8', '#f58231', '#911eb4', '#008080', '#9a6324', '#800000', '#808000', '#000075')
DEFAULT = '#ef6c00'                                     # an id that is in no cycle (the colour of the qml)


def cycle_color(plan, cycle):
    """Colour of a cycle: the same on the map, in the table of cycles (the palette is used again after ten cycles)"""
    names = plan.names()
    return PALETTE[names.index(cycle) % len(PALETTE)] if cycle in names else DEFAULT


def id_colors(plan):
    """{stop_and_go_id: colour of the first cycle it is in}"""
    colors = {}
    for cycle in plan.names():
        for stop_and_go_id in plan.ids(cycle):
            colors.setdefault(stop_and_go_id, cycle_color(plan, cycle))
    return colors


def recolor(layer, colors):
    """The circles and the ids of the layer drawn with the colour of their cycle (`colors`: {id: colour})"""
    quote = lambda text: "'" + str(text).replace("'", "''") + "'"
    expression = (f'coalesce(map_get(map({",".join(quote(i) + "," + quote(c) for i, c in colors.items())}), "{ID_FIELD}"), '
                  f'{quote(DEFAULT)})') if colors else quote(DEFAULT)
    circle = layer.renderer().symbol().symbolLayer(0).subSymbol().symbolLayer(0)
    circle.setDataDefinedProperty(QgsSymbolLayer.PropertyStrokeColor, QgsProperty.fromExpression(expression))
    settings = QgsPalLayerSettings(layer.labeling().settings())
    settings.dataDefinedProperties().setProperty(QgsPalLayerSettings.Color, QgsProperty.fromExpression(expression))
    layer.setLabeling(QgsVectorLayerSimpleLabeling(settings))
    layer.triggerRepaint()
    layer.emitStyleChanged()


def find(scenario_name):
    """The layer of the sections of a scenario, None if it is not in the project"""
    return next((layer for layer in QgsProject.instance().mapLayers().values()
                 if isinstance(layer, QgsVectorLayer) and layer.customProperty(PROPERTY) == scenario_name), None)


def remove(scenario_name):
    layer = find(scenario_name)
    if layer is not None:
        QgsProject.instance().removeMapLayer(layer.id())


def create(scenario_name, source, colors=None):
    """The layer of the sections with an id, read from the `source` of the network layer and added to the project; None if
    the network has no such field (no id set yet) or cannot be read. Replaces the layer of the scenario if there is one"""
    remove(scenario_name)
    layer = QgsVectorLayer(source, f'{scenario_name} - stop and go sections', 'ogr')
    if not layer.isValid() or layer.fields().lookupField(ID_FIELD) < 0:
        return None
    layer.setSubsetString(f'"{ID_FIELD}" IS NOT NULL AND "{ID_FIELD}" <> \'\'')
    layer.loadNamedStyle(uicfg.styles['stop_and_go'])
    recolor(layer, colors or {})
    layer.setCustomProperty(PROPERTY, scenario_name)
    layer.setCustomProperty(ql.DERIVED, True)                # not the network layer of the scenario
    layer.setCustomProperty(ql.OVERLAY, True)                # not unticked by the layers shown
    ql.add_layer(layer, ql.INPUTS, exclusive=False)         # an overlay of the network
    return layer


def is_shown(scenario_name):
    """Whether the layer of a scenario is in the project and ticked"""
    layer = find(scenario_name)
    node = QgsProject.instance().layerTreeRoot().findLayer(layer.id()) if layer is not None else None
    return node is not None and node.isVisible()


def hide(scenario_name):
    layer = find(scenario_name)
    node = QgsProject.instance().layerTreeRoot().findLayer(layer.id()) if layer is not None else None
    if node is not None:
        node.setItemVisibilityChecked(False)
