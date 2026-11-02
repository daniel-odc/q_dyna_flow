# -*- coding: utf-8 -*-
"""
/***************************************************************************
 Q Dyna Flow
 QGIS layers: sources, loading, memory layers from GeoDataFrames, styling, map point picker
                              -------------------
    Project     :   QDynaFlow
    Version     :   0.1
    Date        :   2026-09-30
    Author      :   OpenDC
    Email       :   dmarin@open-dc.com
 ***************************************************************************/
"""
from pathlib import Path

import numpy as np
import pandas as pd
from qgis.core import (QgsClassificationJenks, QgsCoordinateReferenceSystem, QgsCoordinateTransform,
                       QgsDateTimeRange, QgsFeature, QgsField, QgsGeometry, QgsGraduatedSymbolRenderer, QgsInterval,
                       QgsProject, QgsProviderRegistry, QgsRendererRange, QgsStyle, QgsSymbol,
                       QgsTemporalNavigationObject, QgsUnitTypes, QgsVectorLayer, QgsVectorLayerTemporalProperties)
from qgis.gui import QgsMapToolEmitPoint
from qgis.PyQt.QtCore import QDateTime, Qt, QVariant
from qgis.PyQt.QtGui import QColor

from .engine import config as cfg
from . import zDeclarations as zd

LINE_WIDTH = 1.2        # mm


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


def find_layer(source):
    """Layer of the QGIS project reading the source (None if not loaded)"""
    path, _, layer = source.partition('|')
    for candidate in QgsProject.instance().mapLayers().values():
        if isinstance(candidate, QgsVectorLayer) and candidate.providerType() == 'ogr':
            parts = _decode(candidate.source())
            if Path(parts['path']).resolve() == Path(path).resolve() and \
                    (not layer or parts.get('layerName') == layer.partition('=')[2]):
                return candidate
    return None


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
        QgsProject.instance().addMapLayer(layer)
    return layer


def remove_layers(name):
    QgsProject.instance().removeMapLayers([l.id() for l in QgsProject.instance().mapLayersByName(name)])


def remove_file_layers(path):
    """Removes the layers reading a file (before it is rewritten)"""
    QgsProject.instance().removeMapLayers([l.id() for l in QgsProject.instance().mapLayers().values()
                                           if l.providerType() == 'ogr' and
                                           Path(_decode(l.source())['path']).resolve() == Path(path).resolve()])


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
    QgsProject.instance().addMapLayer(layer)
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
    for label, color, low, high in zip(cfg.LOS_LABELS, zd.los_colors, bounds[:-1], bounds[1:]):
        symbol = _line_symbol(layer)
        symbol.setColor(QColor(color))
        ranges.append(QgsRendererRange(low, high, symbol, f'{label} ({low:g} - {high:g} {unit})'))
    layer.setRenderer(QgsGraduatedSymbolRenderer(field, ranges))
    layer.triggerRepaint()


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
    `deactivated` is emitted when another map tool is selected.
    """

    def __init__(self, canvas, crs, callback):
        super().__init__(canvas)
        self.callback = callback
        self.transform = QgsCoordinateTransform(canvas.mapSettings().destinationCrs(),
                                                QgsCoordinateReferenceSystem.fromWkt(crs.to_wkt()) if crs else
                                                canvas.mapSettings().destinationCrs(), QgsProject.instance())
        self.canvasClicked.connect(self._clicked)

    def _clicked(self, point, button):
        point = self.transform.transform(point)
        self.callback(point.x(), point.y())
