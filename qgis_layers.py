# -*- coding: utf-8 -*-
"""
/***************************************************************************
 QDynaFlow
 QGIS layers: sources, loading, memory layers from GeoDataFrames, styling, map point picker
                              -------------------
    Project     :   QDynaFlow
    Version     :   0.1
    Date        :   2026-09-30
    Author      :   OpenDC
    Email       :   info@open-dc.com
 ***************************************************************************/
"""
from contextlib import contextmanager
from pathlib import Path

import numpy as np
import pandas as pd
from qgis.core import (NULL, Qgis, QgsCategorizedSymbolRenderer, QgsClassificationJenks, QgsCoordinateReferenceSystem,
                       QgsCoordinateTransform, QgsDateTimeRange, QgsFeature, QgsField, QgsGeometry,
                       QgsGraduatedSymbolRenderer, QgsInterval, QgsMapLayer, QgsPalLayerSettings, QgsProject,
                       QgsVectorLayerSimpleLabeling, QgsProviderRegistry, QgsRendererRange, QgsStyle, QgsSymbol,
                       QgsTemporalNavigationObject, QgsUnitTypes, QgsVectorLayer, QgsVectorLayerTemporalProperties,
                       QgsWkbTypes, QgsLinearlyInterpolatedDiagramRenderer, QgsVectorLayerJoinInfo,
                       QgsExpressionContextUtils, QgsLineSymbol, QgsMarkerLineSymbolLayer, QgsMarkerSymbol,
                       QgsMapLayerLegendUtils, QgsProperty, QgsRuleBasedLabeling, QgsSimpleLineSymbolLayer, QgsSymbolLayer, QgsSimpleMarkerSymbolLayer,
                       QgsRendererCategory, QgsSingleSymbolRenderer, QgsLayerTreeGroup, QgsRuleBasedRenderer,
                       QgsExpression, QgsFeatureRequest, QgsRectangle)
from qgis.gui import QgsMapToolEmitPoint
from qgis.PyQt.QtCore import QDateTime, pyqtSignal, Qt, QVariant
from qgis.PyQt.QtGui import QColor

from .engine import config as cfg
from .engine.network import find_column
from .translation import tr
from . import plugin_settings
from . import ui_config as uicfg

LINE_WIDTH = 1.2        # mm
EMPTY_LINE_WIDTH = 0.3  # mm, line of a cell without people (video)
EMPTY_LINE_COLOR = '#8c8c8c'


# # Sources ---------------------------------------------------------------------
def _decode(source):
    return QgsProviderRegistry.instance().decodeUri('ogr', source)


def is_file_layer(layer):
    """True for a vector layer read from a file (shapefile, GeoPackage...)"""
    return layer.providerType() == 'ogr' and Path(_decode(layer.source())['path']).is_file()


def layer_source(layer):
    """Source of a file layer as read by the engine: 'path' or 'path|layername=name'"""
    parts = _decode(layer.source())
    return parts['path'] + (f'|layername={parts["layerName"]}' if parts.get('layerName') else '')


def absolute_source(source, root):
    """Source with its path made absolute (relative paths are relative to the project folder)"""
    path, bar, layer = source.partition('|')
    return f'{(Path(root) / path).resolve().as_posix()}{bar}{layer}'


DERIVED = 'q_dyna_flow/derived'         # custom property of the layers made from an input file (a filtered view of the
                                        # network...): they are not the layer of the file for `find_layers`


def find_layers(source):
    """Layers of the QGIS project reading the source (empty if not loaded), but the derived ones"""
    path, _, layer = source.partition('|')
    found = []
    for candidate in QgsProject.instance().mapLayers().values():
        if isinstance(candidate, QgsVectorLayer) and candidate.providerType() == 'ogr' and \
                not candidate.customProperty(DERIVED):
            parts = _decode(candidate.source())
            if Path(parts['path']).resolve() == Path(path).resolve() and \
                    (not layer or parts.get('layerName') == layer.partition('=')[2]):
                found.append(candidate)
    return found


def find_layer(source):
    """Layer of the QGIS project reading the source (None if not loaded)"""
    return next(iter(find_layers(source)), None)


def lock_fid(layer):
    """The feature id field of a layer (primary key, `fid` of a GeoPackage) not editable: in the attribute table and
    in the forms, the section keeps the id the messages of the plugin refer to"""
    fields = layer.fields()
    indexes = {*layer.primaryKeyAttributes(), fields.lookupField(cfg.f_fid)} - {-1}
    form = layer.editFormConfig()
    for index in indexes:
        form.setReadOnly(index, True)
    layer.setEditFormConfig(form)


INPUTS, RESULTS = 'inputs', 'results'      # subgroups of the layer group of the plugin


def _group(parent, name):
    """Direct child group `name` of a layer tree group (created on top, ticked, if it is not there)"""
    group = next((node for node in parent.children() if isinstance(node, QgsLayerTreeGroup) and node.name() == name),
                 None)
    if group is None:
        group = parent.insertGroup(0, name)
    return group


def _group_name():
    return str(plugin_settings.get('layer_group')).strip() or plugin_settings.DEFAULTS['layer_group']


_batch = None                   # ids of the layers shown by the action in progress (see `showing`)


@contextmanager
def showing():
    """The layers loaded or shown inside the block belong to one action: each of them unticks the other layers of the
    plugin (setting `untick_other_layers`) but not those of the block"""
    global _batch
    outer = _batch
    _batch = set() if outer is None else outer
    try:
        yield
    finally:
        _batch = outer


OVERLAY = 'q_dyna_flow/overlay'      # custom property of the layers drawn over the others (stop signs...): never unticked by them


def untick_others(layer):
    """Setting `untick_other_layers` on: the other layers of the layer group of the plugin (inputs and results) with the
    same geometry type (lines, points, polygons) are unticked, but the layers shown by the same action (`showing`) and
    the overlays (`OVERLAY`): the nodes stay on the map when a network attribute is shown"""
    if not plugin_settings.get('untick_other_layers'):
        return
    keep = {layer.id()}
    if _batch is not None:
        _batch.add(layer.id())
        keep = set(_batch)
    group = QgsProject.instance().layerTreeRoot().findGroup(_group_name())
    geometry = layer.geometryType() if isinstance(layer, QgsVectorLayer) else None
    for node in (group.findLayers() if group is not None else []):
        other = node.layer()
        if node.layerId() not in keep and isinstance(other, QgsVectorLayer) and other.geometryType() == geometry \
                and not other.customProperty(OVERLAY):
            node.setItemVisibilityChecked(False)


def add_layer(layer, kind, exclusive=True):
    """Layer added to the QGIS project, in the subgroup `kind` (INPUTS or RESULTS) of the layer group of the plugin
    (setting `layer_group`, 'QDynaFlow' by default): the groups are created if they are not in the project. The other
    layers of the group are unticked (setting `untick_other_layers`) unless not `exclusive`"""
    project = QgsProject.instance()
    project.addMapLayer(layer, False)
    group = _group(_group(project.layerTreeRoot(), _group_name()), kind)
    node = group.insertLayer(0, layer)
    parent = node                                       # the layer is ticked, with its groups: it is added to be seen
    while parent is not None and parent is not project.layerTreeRoot():
        parent.setItemVisibilityChecked(True)
        parent = parent.parent()
    if exclusive:
        untick_others(layer)
    return layer


def load_layer(source, style=None):
    """
    Layer reading the source (named after its file or GeoPackage layer), added to the QGIS project if not loaded
    :param style: .qml file applied if the layer has no default style (.qml next to the file, GeoPackage style)
    :return: layer (None if the source cannot be read)
    """
    layer = find_layer(source)
    if layer is None:
        path, _, name = source.partition('|layername=')
        layer = QgsVectorLayer(source, name or Path(path).stem, 'ogr')
        if not layer.isValid():
            return None
        if style and not layer.loadDefaultStyle()[1]:
            layer.loadNamedStyle(style)
        lock_fid(layer)
        add_layer(layer, INPUTS)
    return layer


def remove_layers(name):
    QgsProject.instance().removeMapLayers([l.id() for l in QgsProject.instance().mapLayersByName(name)])


def remove_file_layers(path):
    """Removes the layers reading a file (before it is rewritten)"""
    QgsProject.instance().removeMapLayers([l.id() for l in QgsProject.instance().mapLayers().values()
                                           if l.providerType() == 'ogr' and
                                           Path(_decode(l.source())['path']).resolve() == Path(path).resolve()])


def project_layers(folder, geometry=QgsWkbTypes.LineGeometry):
    """Layers of a geometry type in the QGIS project read from a file of `folder` (lines: the network layers of a
    QDynaFlow project, points: its OD-node layers)"""
    return [layer for layer in QgsProject.instance().mapLayers().values()
            if isinstance(layer, QgsVectorLayer) and layer.geometryType() == geometry
            and is_file_layer(layer)
            and Path(_decode(layer.source())['path']).resolve().parent == Path(folder).resolve()]


def network_layers(folder):
    """Network layers of a QDynaFlow project loaded in QGIS (line layers of its layers folder)"""
    return project_layers(folder, QgsWkbTypes.LineGeometry)


def make_visible(layer, exclusive=True):
    """A layer of the project ticked in the layers panel, with its groups: what an action of the plugin shows on the map
    is always in view (a layer not in the project is added to it, in the group of the plugin); the other layers of the
    plugin are unticked (setting `untick_other_layers`) unless not `exclusive`"""
    if layer is None:
        return
    root = QgsProject.instance().layerTreeRoot()
    node = root.findLayer(layer.id())
    if node is None:
        add_layer(layer, INPUTS, exclusive=False)
        node = root.findLayer(layer.id())
    parent = node
    while parent is not None and parent is not root:
        parent.setItemVisibilityChecked(True)
        parent = parent.parent()
    if exclusive:
        untick_others(layer)


def tick_only(layer, others):
    """Ticks `layer` (if any) in the layers panel, with its groups, and unticks the `others`"""
    root = QgsProject.instance().layerTreeRoot()
    for other in others:
        node = root.findLayer(other.id())
        if node is not None and (layer is None or other.id() != layer.id()):
            node.setItemVisibilityChecked(False)
    make_visible(layer)


def show_only(layer, others, canvas):
    """Ticks `layer` in the layers panel, unticks the `others` and zooms the canvas to `layer`"""
    tick_only(layer, others)
    zoom_to(layer, canvas)


def zoom_to(layer, canvas):
    """Zooms the canvas to the extent of `layer` (which does not have to be in the project)"""
    transform = QgsCoordinateTransform(layer.crs(), canvas.mapSettings().destinationCrs(), QgsProject.instance())
    extent = transform.transformBoundingBox(layer.extent())
    extent.scale(1.05)
    canvas.setExtent(extent)
    canvas.refresh()



def ensure_visible(layers, canvas, margin=1.4):
    """The map moved to the features of the layers (their subset, if any) only if they are not all in view already:
    the zoom of the user is kept otherwise"""
    box = QgsRectangle()
    for layer in layers:
        transform = QgsCoordinateTransform(layer.crs(), canvas.mapSettings().destinationCrs(), QgsProject.instance())
        for feature in layer.getFeatures(QgsFeatureRequest().setNoAttributes()):
            if feature.hasGeometry() and not feature.geometry().isEmpty():
                box.combineExtentWith(transform.transformBoundingBox(feature.geometry().boundingBox()))
    if box.isNull() or canvas.extent().contains(box):
        return
    box.scale(margin)
    canvas.setExtent(box)
    canvas.refresh()


# # Edition of the network layers -----------------------------------------------
QVARIANT_TYPES = {int: QVariant.LongLong, float: QVariant.Double, str: QVariant.String}


def _field_indexes(layer, fields):
    """{standard field: index of the field in the layer (case insensitive)}; the fields missing are added
    (type of cfg.FIELD_TYPES); the layer must be in edition"""
    names = [f.name() for f in layer.fields()]
    missing = [field for field in fields if find_column(names, field) is None]
    if missing:
        for field in missing:                   # in the edit buffer
            layer.addAttribute(QgsField(field, QVARIANT_TYPES[cfg.FIELD_TYPES.get(field, str)]))
        layer.updateFields()
        names = [f.name() for f in layer.fields()]
    return {field: names.index(find_column(names, field)) for field in fields}


def _commit(layer, edit):
    """Runs `edit()` in an edition session of the layer, then saves the layer (rolled back on error)"""
    started = not layer.isEditable() and layer.startEditing()
    try:
        result = edit()
    except Exception:
        if started:
            layer.rollBack()
        raise
    if not layer.commitChanges():
        errors = '; '.join(layer.commitErrors())
        layer.rollBack()
        raise OSError(tr('{layer} not saved: {errors}').format(layer=layer.name(), errors=errors))
    return result


def set_values(layer, feature_ids, values):
    """Sets `values` ({standard field: value}) on the features `feature_ids` of the layer and saves it"""
    def edit():
        indexes = _field_indexes(layer, values)
        changes = {indexes[field]: value for field, value in values.items()}
        for fid in feature_ids:
            layer.changeAttributeValues(fid, changes)
        return len(feature_ids)
    return _commit(layer, edit)


def _reversed_geometry(geometry):
    """Copy of a line geometry with all its vertices reversed (multi-part: the parts too)"""
    if geometry.isMultipart():
        parts = [_reversed_geometry(QgsGeometry(part.clone())) for part in geometry.constGet()]
        return QgsGeometry.collectGeometry(parts[::-1])
    return QgsGeometry(geometry.constGet().reversed())


def _vertices(geometry):
    return tuple((round(p.x(), 9), round(p.y(), 9)) for p in geometry.vertices())


def add_opposite_links(layer, feature_ids, id_field=cfg.f_id):
    """
    A link in the opposite direction added for each of the features `feature_ids` of a line layer (saved): same
    attribute values, all the vertices reversed. The links that already have their opposite (a link with the reversed
    vertices) get none. The id (numeric, if the link has one) of a new link is the next free one, so that the ids stay unique.
    :return: (number of links added, number of links that already had their opposite)
    """
    def edit():
        features = {feature.id(): feature for feature in layer.getFeatures()}
        existing = {_vertices(feature.geometry()) for feature in features.values() if feature.hasGeometry()}
        id_index = layer.fields().lookupField(find_column([f.name() for f in layer.fields()], id_field) or '')
        used = []
        if id_index >= 0:
            for feature in features.values():
                try:
                    used.append(int(feature[id_index]))
                except (TypeError, ValueError):
                    pass
        next_id = max(used, default=-1) + 1
        skipped, new = 0, []
        for fid in feature_ids:
            source = features.get(fid)
            if source is None or not source.hasGeometry():
                continue
            geometry = _reversed_geometry(source.geometry())
            if _vertices(geometry) in existing:
                skipped += 1
                continue
            existing.add(_vertices(geometry))
            feature = QgsFeature(layer.fields())
            attributes = list(source.attributes())
            for index in layer.primaryKeyAttributes():
                attributes[index] = NULL            # new feature id
            if id_index >= 0 and id_index not in layer.primaryKeyAttributes() and not _missing(attributes[id_index]):
                attributes[id_index] = next_id
                next_id += 1
            feature.setAttributes(attributes)
            feature.setGeometry(geometry)
            new.append(feature)
        if new and not layer.addFeatures(new):
            raise OSError(tr('The opposite links could not be added.'))
        return len(new), skipped
    return _commit(layer, edit)


def _missing(value):
    return value is None or value == NULL or (isinstance(value, str) and not value.strip())


def count_missing(layer, fields, status_field=cfg.f_status):
    """Number of features with a missing value in one of `fields` (a field not in the layer: missing everywhere),
    features ignored by their status left out"""
    layer_fields = layer.fields()
    indexes = [layer_fields.indexOf(field) for field in fields]
    status = layer_fields.indexOf(status_field)

    def is_missing(index):
        """Expression: the value of the field is NULL (or blank, for a text field)"""
        column = QgsExpression.quotedColumnRef(layer_fields.at(index).name())
        blank = f" OR trim({column}) = ''" if layer_fields.at(index).type() == QVariant.String else ''
        return f'{column} IS NULL{blank}'

    conditions = [is_missing(status)] if status >= 0 else []
    if all(index >= 0 for index in indexes):                   # (a field not in the layer: missing everywhere)
        conditions.append('(' + ' OR '.join(map(is_missing, indexes)) + ')' if indexes else 'FALSE')
    request = QgsFeatureRequest().setFlags(QgsFeatureRequest.NoGeometry).setNoAttributes()
    if conditions:
        request.setFilterExpression(' AND '.join(f'({condition})' for condition in conditions))       # evaluated by QGIS (a loop in Python takes seconds)
    return sum(1 for _ in layer.getFeatures(request))


def fill_missing(layer, defaults, type_field=cfg.f_type):
    """
    Sets the missing values (NULL or empty) of the features with the default of their link type, and saves the layer
    :param defaults: {link type: {field: value}}
    :param type_field: field of the link types
    :return: (values set, features whose type has no defaults)
    """
    fields = sorted({field for values in defaults.values() for field in values})

    def edit():
        indexes = _field_indexes(layer, [type_field, *fields])
        set_count, unknown = 0, 0
        for feature in layer.getFeatures():
            link_type = feature[indexes[type_field]]
            values = defaults.get(int(link_type)) if not _missing(link_type) else None
            if values is None:
                unknown += 1
                continue
            changes = {indexes[field]: value for field, value in values.items()
                       if value is not None and _missing(feature[indexes[field]])}
            if changes:
                layer.changeAttributeValues(feature.id(), changes)
                set_count += len(changes)
        return set_count, unknown
    return _commit(layer, edit)


# # GeoDataFrame -> memory layer ------------------------------------------------
def _field_type(dtype):
    if pd.api.types.is_bool_dtype(dtype) or pd.api.types.is_integer_dtype(dtype):
        return QVariant.LongLong
    return QVariant.Double if pd.api.types.is_float_dtype(dtype) else QVariant.String


def _value(value, text):
    """Attribute value of a cell: None for NaN, python scalar, or text (lists...)"""
    if value is None or (np.isscalar(value) and pd.isna(value)):
        return None
    return str(value) if text else value.item() if isinstance(value, np.generic) else value


def frame_to_memory_layer(frame, name, replace=False):
    """
    Memory layer of a GeoDataFrame, added to the QGIS project
    :param replace: remove the layers with the same name first
    """
    if replace:
        remove_layers(name)
    geometry_type = frame.geom_type.dropna().iloc[0] if frame.geometry.notna().any() else 'LineString'
    layer = QgsVectorLayer(geometry_type, name, 'memory')
    if frame.crs is not None:
        layer.setCrs(QgsCoordinateReferenceSystem.fromWkt(frame.crs.to_wkt()))
    attributes = frame.drop(columns=frame.geometry.name)
    types = {c: _field_type(attributes[c].dtype) for c in attributes.columns}
    layer.dataProvider().addAttributes([QgsField(str(c), t) for c, t in types.items()])
    layer.updateFields()
    features = []
    for wkb, values in zip(frame.geometry.to_wkb(), attributes.itertuples(index=False)):
        feature = QgsFeature(layer.fields())
        geometry = QgsGeometry()
        if wkb is not None:
            geometry.fromWkb(wkb)
        feature.setGeometry(geometry)
        feature.setAttributes([_value(v, t == QVariant.String) for v, t in zip(values, types.values())])
        features.append(feature)
    layer.dataProvider().addFeatures(features)
    layer.updateExtents()
    add_layer(layer, RESULTS)
    return layer


# # Styling -----------------------------------------------------------------------
def _line_symbol(layer):
    symbol = QgsSymbol.defaultSymbol(layer.geometryType())
    symbol.setWidth(LINE_WIDTH)
    return symbol


def style_los(layer, field, los_steps, unit):
    """Colours of the levels of service of a density field (``unit``: density unit shown in the legend)"""
    bounds = [0.0, *los_steps, max(100.0, los_steps[-1] * 2)]
    ranges = []
    for label, color, low, high in zip(cfg.LOS_LABELS, uicfg.los_colors, bounds[:-1], bounds[1:]):
        symbol = _line_symbol(layer)
        symbol.setColor(QColor(color))
        ranges.append(QgsRendererRange(low, high, symbol, f'{label} ({low:g} - {high:g} {unit})'))
    layer.setRenderer(QgsGraduatedSymbolRenderer(field, ranges))
    layer.triggerRepaint()


# # Moving dots of the video (schematic): beside the coloured line, one dotted line per direction of flow, the pattern sliding
# #     along the link at a speed that follows the level of service: no Python call per cell, the offset of the pattern is
# #     the layer variable DOTS_VARIABLE (the frame number) times a constant of the symbol
DOTS_VARIABLE = 'qdf_dots_t'
DOTS_SPACING = 3.0              # mm between two dots
DOTS_ADVANCE = 1.0              # mm per frame at free speed (a third of the spacing: the motion is seen forward, no wagon wheel effect)
DOTS_OFFSET = 1.6               # mm from the line, to the right of the direction of the flow
DOTS_WIDTH = 0.8                # mm
DOTS_COLOR = '#262626'
DOTS_SPEED = (1.0, 0.85, 0.7, 0.5, 0.35, 0.2, 0.1)     # share of the free speed at the levels of service A to F, Q
DOTS_STATES = {1: (1,), 2: (-1,), 3: (1, -1)}           # flow in direction 1 / 2 / both: sides of the dotted lines
DOTS_STATE_STEP = 10            # category of a cell with dots: level + DOTS_STATE_STEP x state


def _dots_layer(side, speed):
    """Dotted line beside a link: `side` 1 to the right of the drawing direction (flow in direction 1, dots going along it),
    -1 to the left (direction 2, dots coming back); `speed`: share of the free speed"""
    dots = QgsSimpleLineSymbolLayer(QColor(DOTS_COLOR), DOTS_WIDTH)
    dots.setPenStyle(Qt.CustomDashLine)
    dots.setUseCustomDashPattern(True)
    dots.setCustomDashVector([0.01, DOTS_SPACING - 0.01])
    dots.setPenCapStyle(Qt.RoundCap)
    dots.setOffset(side * DOTS_OFFSET)
    dots.setDataDefinedProperty(QgsSymbolLayer.PropertyDashPatternOffset, QgsProperty.fromExpression(
        f'{-side} * ((@{DOTS_VARIABLE} * {DOTS_ADVANCE * speed:.4f}) % {DOTS_SPACING})'))
    return dots


def style_los_or_empty(layer, expression, los_steps, unit, dots=None):
    """
    Level of service (index 0 = A...) expression (video): a cell without value (NULL: nobody, or a population or a
    density under the accuracy of the simulation, a connector) has no colour, only the thin line of the network
    :param dots: None; ``cfg.k_cars`` (one way links: dots along the drawing direction) or ``cfg.k_ped`` (two ways) to add the
        moving dots: the expression then gives the level + ``DOTS_STATE_STEP`` x the state of the flows (1: direction 1, 2:
        direction 2, 3: both)
    """
    bounds = [0.0, *los_steps, max(100.0, los_steps[-1] * 2)]
    categories, more = [], []
    for index, (label, color, low, high) in enumerate(zip(cfg.LOS_LABELS, uicfg.los_colors, bounds[:-1], bounds[1:])):
        symbol = _line_symbol(layer)
        symbol.setColor(QColor(color))
        text = f'{label} ({low:g} - {high:g} {unit})'
        if dots is None:
            categories.append(QgsRendererCategory(index, symbol, text))
            continue
        for state, sides in DOTS_STATES.items():
            if dots == cfg.k_cars and state != 1:           # (one way links)
                continue
            with_dots = symbol.clone()
            for side in sides:
                with_dots.appendSymbolLayer(_dots_layer(side, DOTS_SPEED[min(index, len(DOTS_SPEED) - 1)]))
            (categories if state == 1 else more).append(
                QgsRendererCategory(index + DOTS_STATE_STEP * state, with_dots, text))
    raw = QgsSymbol.defaultSymbol(layer.geometryType())
    raw.setWidth(EMPTY_LINE_WIDTH)
    raw.setColor(QColor(EMPTY_LINE_COLOR))
    categories.append(QgsRendererCategory('', raw, tr('Nobody')))           # all the other values (NULL)
    node = QgsProject.instance().layerTreeRoot().findLayer(layer.id())      # the legend lists one entry per level
    if node is not None:                    # (set before the renderer, which rebuilds the legend: set after, it is not seen)
        if more:
            QgsMapLayerLegendUtils.setLegendNodeOrder(node, list(range(len(categories))))
        else:
            node.removeCustomProperty('legend/node-order')
    layer.setRenderer(QgsCategorizedSymbolRenderer(expression, categories + more))
    layer.triggerRepaint()


def apply_base_style(layer, style):
    """Base style of the layer: its own default style (.qml next to the file, GeoPackage style), else `style`"""
    if not layer.loadDefaultStyle()[1]:
        layer.loadNamedStyle(style)
    lock_fid(layer)
    layer.triggerRepaint()
    layer.emitStyleChanged()


CHECK_COLORS = {'error': '#d32f2f', 'warning': '#f57c00'}      # links to check: red, orange
CHECK_WIDTH = 1.6


def style_links_to_check(layer, errors, warnings, labels):
    """Links with errors in red, with warnings in orange (feature ids, red first), the others a thin grey line
    (`labels`: {'error', 'warning', 'other': legend text}); the labels of the layer are hidden"""
    root = QgsRuleBasedRenderer.Rule(None)

    def add(color, width, expression, label):
        symbol = QgsSymbol.defaultSymbol(layer.geometryType())
        symbol.setWidth(width)
        symbol.setColor(QColor(color))
        root.appendChild(QgsRuleBasedRenderer.Rule(symbol, 0, 0, expression, label))

    errors, warnings = set(errors), set(warnings) - set(errors)
    if errors:
        add(CHECK_COLORS['error'], CHECK_WIDTH, f"$id IN ({', '.join(map(str, sorted(errors)))})", labels['error'])
    if warnings:
        add(CHECK_COLORS['warning'], CHECK_WIDTH, f"$id IN ({', '.join(map(str, sorted(warnings)))})", labels['warning'])
    add(EMPTY_LINE_COLOR, EMPTY_LINE_WIDTH, 'ELSE', labels['other'])
    layer.setRenderer(QgsRuleBasedRenderer(root))
    layer.setLabelsEnabled(False)
    layer.triggerRepaint()
    layer.emitStyleChanged()


# # Totals of the OD matrix joined to the OD-node layer ---------------------------------------------------
TOTALS_PROPERTY = 'q_dyna_flow/od_totals_layer'     # custom property of the OD-node layer: id of its totals table
TOTALS_PREFIX = 'qdf_'                              # joined fields: qdf_emitted, qdf_attracted, qdf_total


def _remove_totals_joins(layer, keep=None):
    """Joins of the totals removed (also those left by a previous session, whose table is gone), except `keep`"""
    for join in list(layer.vectorJoins()):
        if join.prefix() == TOTALS_PREFIX and join.joinLayerId() != keep:
            layer.removeJoin(join.joinLayerId())


def join_od_totals(layer, id_field, totals):
    """
    Totals of the matrix joined to an OD-node layer (not written in it): a memory table (od_id, emitted,
    attracted, total), not shown in the layer tree, joined on `id_field` with the prefix TOTALS_PREFIX; the largest
    totals as layer variables (qdf_max_emitted, qdf_max_attracted, qdf_max_total) for the sizes of the styles
    :param totals: DataFrame, index = OD ids, columns emitted, attracted
    :return: number of features of the layer with a total (> 0)
    """
    project = QgsProject.instance()
    table = project.mapLayer(layer.customProperty(TOTALS_PROPERTY) or '')
    _remove_totals_joins(layer, keep=table.id() if table is not None else None)
    totals = totals.assign(total=totals['emitted'] + totals['attracted'])
    for column in ('emitted', 'attracted', 'total'):
        largest = float(totals[column].max()) if not totals.empty else 0.0
        QgsExpressionContextUtils.setLayerVariable(layer, f'{TOTALS_PREFIX}max_{column}', largest or 1.0)
    if table is None:
        table = QgsVectorLayer('None?field=od_id:integer&field=emitted:double&field=attracted:double'
                               '&field=total:double', f'{layer.name()} totals', 'memory')
        project.addMapLayer(table, False)
        layer.setCustomProperty(TOTALS_PROPERTY, table.id())
    provider = table.dataProvider()
    provider.truncate()
    features = []
    for od_id, row in totals.iterrows():
        feature = QgsFeature(table.fields())
        feature.setAttributes([int(od_id), float(row['emitted']), float(row['attracted']), float(row['total'])])
        features.append(feature)
    provider.addFeatures(features)
    table.updateExtents()
    _remove_totals_joins(layer)                      # joined again: values read again
    join = QgsVectorLayerJoinInfo()
    join.setJoinLayer(table)
    join.setJoinFieldName('od_id')
    join.setTargetFieldName(id_field)
    join.setPrefix(TOTALS_PREFIX)
    join.setUsingMemoryCache(True)
    layer.addJoin(join)
    total = layer.fields().indexOf(f'{TOTALS_PREFIX}total')
    return sum(1 for f in layer.getFeatures() if not _missing(f[total]) and f[total] > 0) if total >= 0 else 0


def remove_od_totals(layer):
    """Joins of the totals removed (their table too)"""
    table_id = layer.customProperty(TOTALS_PROPERTY)
    _remove_totals_joins(layer)
    if table_id:
        if QgsProject.instance().mapLayer(table_id) is not None:
            QgsProject.instance().removeMapLayer(table_id)
        layer.removeCustomProperty(TOTALS_PROPERTY)


def apply_od_style(layer, style):
    """Style of the OD nodes from the joined totals (symbology and diagrams of the .qml; diagrams sized up to the
    largest total)"""
    layer.setDiagramRenderer(None)
    message, ok = layer.loadNamedStyle(style, QgsMapLayer.StyleCategory.Symbology |
                                       QgsMapLayer.StyleCategory.Diagrams)
    if not ok:
        raise OSError(message)
    renderer = layer.diagramRenderer()
    if isinstance(renderer, QgsLinearlyInterpolatedDiagramRenderer):
        field = layer.fields().indexOf(f'{TOTALS_PREFIX}total')
        largest = max((v for v in layer.uniqueValues(field) if not _missing(v)), default=0) if field >= 0 else 0
        renderer = renderer.clone()
        renderer.setUpperValue(float(largest) or 1.0)
        layer.setDiagramRenderer(renderer)
    layer.triggerRepaint()
    layer.emitStyleChanged()


def _limit_scale(settings, max_scale):
    settings.scaleVisibility = True
    settings.minimumScale, settings.maximumScale = float(max_scale), 0.0        # minimum: most zoomed out


def set_label_expression(layer, expression=None, max_scale=None):
    """Labels of the layer (simple, or by rules: those of a .qml) showing `expression` (None: as they are) only below the
    scale 1:`max_scale` (None: as they are)"""
    labeling = layer.labeling()
    if isinstance(labeling, QgsVectorLayerSimpleLabeling):
        settings = QgsPalLayerSettings(labeling.settings())
        if expression:
            settings.fieldName, settings.isExpression = expression, True
        if max_scale:
            _limit_scale(settings, max_scale)
        layer.setLabeling(QgsVectorLayerSimpleLabeling(settings))
    elif isinstance(labeling, QgsRuleBasedLabeling) and max_scale:
        labeling = labeling.clone()
        for rule in labeling.rootRule().children():
            settings = QgsPalLayerSettings(rule.settings())
            _limit_scale(settings, max_scale)
            rule.setSettings(settings)
        layer.setLabeling(labeling)


def label_values(layer, expression, max_scale=None, merge_lines=False):
    """Labels of `expression` as the network attributes have them (the label style of the Network tab), shown only below
    the scale 1:`max_scale`; `merge_lines`: the connected lines with the same label (the cells of a section showing the
    value of the section) get a single label"""
    renderer = layer.renderer().clone()                 # (loading the labels of a .qml loads its symbology too)
    message, ok = layer.loadNamedStyle(uicfg.attribute_styles[cfg.f_speed], QgsMapLayer.StyleCategory.Labeling)
    layer.setRenderer(renderer)
    if not ok:
        raise OSError(message)
    set_label_expression(layer, expression, max_scale)
    if merge_lines and isinstance(layer.labeling(), QgsVectorLayerSimpleLabeling):      # one label per run of
        settings = QgsPalLayerSettings(layer.labeling().settings())                        # connected lines of the same text
        line_settings = settings.lineSettings()
        line_settings.setMergeLines(True)
        settings.setLineSettings(line_settings)
        layer.setLabeling(QgsVectorLayerSimpleLabeling(settings))
    layer.setLabelsEnabled(True)
    layer.triggerRepaint()


def style_routes(layer, color='#d62728', width=1.2, arrow=4.0):
    """Red lines with an arrow head at their end (the geometry of a route goes from its origin to its destination)"""
    line = QgsSimpleLineSymbolLayer(QColor(color), width)
    line.setPenCapStyle(Qt.RoundCap)
    line.setPenJoinStyle(Qt.RoundJoin)
    head = QgsSimpleMarkerSymbolLayer(Qgis.MarkerShape.ArrowHeadFilled, arrow, 0, Qgis.ScaleMethod.ScaleDiameter,
                                      QColor(color), QColor(color))
    marker = QgsMarkerLineSymbolLayer(True)
    marker.setPlacement(Qgis.MarkerLinePlacement.LastVertex)
    marker.setSubSymbol(QgsMarkerSymbol([head]))
    layer.setRenderer(QgsSingleSymbolRenderer(QgsLineSymbol([line, marker])))
    layer.triggerRepaint()


def _with_raw_fallback(renderer, raw):
    """Rule based renderer of a graduated or categorized `renderer` with, for the features that none of its classes shows
    (no value), the symbology of the `raw` renderer: a link without value stays on the map as in the raw network"""
    converted = QgsRuleBasedRenderer.convertFromRenderer(renderer)
    if converted is None:
        return renderer
    fallback = QgsRuleBasedRenderer.Rule(None, 0, 0, 'ELSE', tr('No value'))
    if isinstance(raw, QgsRuleBasedRenderer):
        for child in raw.rootRule().children():
            fallback.appendChild(child.clone())
    elif raw.symbol() is not None:
        fallback.appendChild(QgsRuleBasedRenderer.Rule(raw.symbol().clone()))
    converted.rootRule().appendChild(fallback)
    return converted


def apply_attribute_style(layer, style, field, labels=None, decimals=2, label_expression=None, max_scale=None,
                          base_style=None):
    """
    Symbology and labels of a .qml file (other settings of the layer kept), on `field`:
    graduated (colours or sizes): as many classes as in the .qml (fewer if fewer distinct values), their bounds
    computed from the layer values, shown with `decimals`;
    categorized: only the categories of the values of `labels` ({value: label}), labelled with them.
    The labels of the .qml (if any) show `label_expression`, below the scale 1:`max_scale` (None: as in the .qml)
    `base_style`: the raw style of the network (see `apply_base_style`): the features without value keep it
    :return: number of classes (0: no value to show)
    """
    raw = None
    if base_style:
        apply_base_style(layer, base_style)
        raw = layer.renderer().clone()
    message, ok = layer.loadNamedStyle(style, QgsMapLayer.StyleCategory.Symbology |
                                       QgsMapLayer.StyleCategory.Labeling)
    if not ok:
        raise OSError(message)
    if label_expression:
        set_label_expression(layer, label_expression, max_scale)
    renderer = layer.renderer()
    if isinstance(renderer, QgsGraduatedSymbolRenderer):
        renderer.setClassAttribute(field)
        index = layer.fields().indexOf(field)
        values = {value for value in layer.uniqueValues(index) if not _missing(value)} if index >= 0 else set()
        method = renderer.classificationMethod()
        method.setLabelPrecision(decimals)
        method.setLabelTrimTrailingZeroes(True)
        if values:
            sizes = renderer.minSymbolSize(), renderer.maxSymbolSize()     # of the .qml (reset by updateClasses)
            renderer.updateClasses(layer, min(max(len(renderer.ranges()), 1), len(values)))
            if renderer.graduatedMethod() == Qgis.GraduatedMethod.Size:
                renderer.setSymbolSizes(*sizes)
        else:
            for _ in range(len(renderer.ranges())):
                renderer.deleteClass(0)
        count = len(renderer.ranges())
    elif isinstance(renderer, QgsCategorizedSymbolRenderer):
        renderer.setClassAttribute(field)
        if labels is not None:
            for index in reversed(range(len(renderer.categories()))):
                value = renderer.categories()[index].value()
                try:
                    value = int(value)
                except (TypeError, ValueError):
                    pass
                if value in labels:
                    renderer.updateCategoryLabel(index, f'{value} - {labels[value]}')
                else:
                    renderer.deleteCategory(index)
        count = len(renderer.categories())
    else:
        count = 1
    if raw is not None and isinstance(layer.renderer(), (QgsGraduatedSymbolRenderer, QgsCategorizedSymbolRenderer)):
        layer.setRenderer(_with_raw_fallback(layer.renderer(), raw))
    layer.triggerRepaint()
    layer.emitStyleChanged()
    return count


def style_graduated(layer, field, classes=5, ramp='Reds'):
    """Natural breaks (Jenks) classes of a field"""
    renderer = QgsGraduatedSymbolRenderer(field)
    renderer.setSourceSymbol(_line_symbol(layer))
    renderer.setClassificationMethod(QgsClassificationJenks())
    renderer.updateClasses(layer, classes)
    renderer.updateColorRamp(QgsStyle.defaultStyle().colorRamp(ramp))
    layer.setRenderer(renderer)
    layer.triggerRepaint()


def set_temporal(layer, canvas, time_step, duration):
    """
    Animates the layer with the QGIS temporal controller: features shown at the time of their `cfg.f_time`
    field during one time step
    :param duration: simulated time (s)
    """
    properties = layer.temporalProperties()
    properties.setMode(QgsVectorLayerTemporalProperties.ModeFeatureDateTimeInstantFromField)
    properties.setStartField(cfg.f_time)
    properties.setDurationUnits(QgsUnitTypes.TemporalSeconds)
    properties.setFixedDuration(time_step)
    properties.setIsActive(True)
    start = QDateTime.fromString(cfg.GPKG_START, 'yyyy-MM-dd')
    start.setTimeSpec(Qt.UTC)
    controller = canvas.temporalController()
    if not isinstance(controller, QgsTemporalNavigationObject):
        return
    controller.setTemporalExtents(QgsDateTimeRange(start, start.addSecs(int(duration))))
    controller.setFrameDuration(QgsInterval(time_step))


# # Map tools -----------------------------------------------------------------------
class PointPicker(QgsMapToolEmitPoint):
    """
    Map tool calling `callback(x, y)` with the clicked point in the given CRS (map CRS if None).
    `deactivated` is emitted when another map tool is selected; `finished(True)` when the right button is clicked (the
    user is done), `finished(False)` when Escape is pressed (cancelled).
    """
    finished = pyqtSignal(bool)

    def __init__(self, canvas, crs, callback):
        super().__init__(canvas)
        self.callback = callback
        self.transform = QgsCoordinateTransform(canvas.mapSettings().destinationCrs(),
                                                QgsCoordinateReferenceSystem.fromWkt(crs.to_wkt()) if crs else
                                                canvas.mapSettings().destinationCrs(), QgsProject.instance())
        self.canvasClicked.connect(self._clicked)

    def _clicked(self, point, button):
        if button == Qt.RightButton:
            self.finished.emit(True)
            return
        point = self.transform.transform(point)
        self.callback(point.x(), point.y())

    def keyPressEvent(self, event):
        if event.key() == Qt.Key_Escape:
            event.accept()
            self.finished.emit(False)
        else:
            super().keyPressEvent(event)
