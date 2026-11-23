# -*- coding: utf-8 -*-
"""
/***************************************************************************
 Q Dyna Flow
 Edition of the network and OD-node layers on the map: snapping on the ends of the links and the OD nodes, a pointer with
 a + symbol that is highlighted over them, digitizing of links (left click: a vertex, right click: the last vertex) and of
 nodes (right click). Used by the Network and Demand tabs.
                              -------------------
    Project     :   QDynaFlow
    Version     :   0.1
    Date        :   2026-11-23
    Author      :   OpenDC
    Email       :   dmarin@open-dc.com
 ***************************************************************************/
"""
from qgis.core import (Qgis, QgsCoordinateTransform, QgsGeometry, QgsPointXY, QgsProject, QgsSnappingConfig,
                       QgsTolerance, QgsWkbTypes)
from qgis.gui import QgsMapTool, QgsRubberBand, QgsVertexMarker
from qgis.PyQt.QtCore import QObject, Qt, pyqtSignal
from qgis.PyQt.QtGui import QColor, QCursor, QPainter, QPen, QPixmap

from .translation import tr

SNAP_PIXELS = 12                                # snapping tolerance
NORMAL, HIGHLIGHT = QColor('#000000'), QColor('#e6007e')
LINE_COLOR = QColor(230, 0, 126, 200)
SAVE_UNSAVED = "QToolButton { background-color: #e53935; border: 1px solid #b71c1c; border-radius: 3px; }"       # style of the save button while edits are not saved (red)


def plus_cursor(color):
    """Mouse pointer: a + symbol (outlined in white to be seen on any background) of the colour"""
    size = 27
    pixmap = QPixmap(size, size)
    pixmap.fill(Qt.transparent)
    painter = QPainter(pixmap)
    middle = size // 2
    for pen in (QPen(QColor('white'), 5), QPen(color, 2)):
        painter.setPen(pen)
        painter.drawLine(2, middle, size - 3, middle)
        painter.drawLine(middle, 2, middle, size - 3)
    painter.end()
    return QCursor(pixmap, middle, middle)


def _snapping_type():
    """Snapping on the vertices (the enum moved in QGIS 3.26)"""
    types = getattr(Qgis, 'SnappingType', None)
    return types.Vertex if types is not None and hasattr(types, 'Vertex') else QgsSnappingConfig.Vertex


def _line_geometry_type():
    geometry = getattr(Qgis, 'GeometryType', None)
    return geometry.Line if geometry is not None and hasattr(geometry, 'Line') else QgsWkbTypes.LineGeometry


class DigitizeTool(QgsMapTool):
    """
    Map tool of the edition: a + pointer, highlighted with a marker over the first or last vertex of a link and over
    an OD node (not over the vertices in between); once `armed` it digitizes:
    * ``mode='line'``: left click adds a vertex, right click adds the last one (`lineDigitized(points)`, map CRS), Escape
      cancels the line, Backspace removes the last vertex;
    * ``mode='point'``: left click adds a point (`pointDigitized(point)`, map CRS).
    The points are those snapped to the ends of the links and the OD nodes when the pointer is over one.
    """
    lineDigitized = pyqtSignal(list)
    pointDigitized = pyqtSignal(QgsPointXY)
    armedChanged = pyqtSignal(bool)

    def __init__(self, canvas, mode='line'):
        super().__init__(canvas)
        self.canvas_ = canvas
        self.mode = mode
        self.armed = False
        self.points = []                                    # vertices of the line being digitized (map CRS)
        self.marker = QgsVertexMarker(canvas)
        self.marker.setIconType(QgsVertexMarker.ICON_BOX)
        self.marker.setIconSize(16)
        self.marker.setPenWidth(3)
        self.marker.setColor(HIGHLIGHT)
        self.marker.hide()
        self.band = QgsRubberBand(canvas, _line_geometry_type())
        self.band.setColor(LINE_COLOR)
        self.band.setWidth(2)
        self.normal_cursor, self.highlight_cursor = plus_cursor(NORMAL), plus_cursor(HIGHLIGHT)

    # # Snapping ---------------------------------------------------------------------------
    def snapped(self, position):
        """Point (map CRS) of the first or last vertex of a link, or of an OD node, under the pixel `position`; None if
        there is none (the vertices between are ignored)"""
        match = self.canvas_.snappingUtils().snapToMap(position)
        if not match.isValid() or not match.hasVertex():
            return None
        layer = match.layer()
        if layer is not None and layer.geometryType() == _line_geometry_type():
            geometry = layer.getFeature(match.featureId()).geometry()
            found, vertex = geometry.vertexIdFromVertexNr(match.vertexIndex())
            if not found or vertex.vertex not in (0, geometry.constGet().vertexCount(vertex.part, vertex.ring) - 1):
                return None
        return QgsPointXY(match.point())

    # # Events -----------------------------------------------------------------------------
    def activate(self):
        super().activate()
        self.canvas_.setCursor(self.normal_cursor)

    def deactivate(self):
        self.marker.hide()
        self.reset()
        self.armed = False
        self.armedChanged.emit(False)
        super().deactivate()

    def reset(self):
        """The line being digitized dropped"""
        self.points = []
        self.band.reset(_line_geometry_type())

    def canvasMoveEvent(self, event):
        point = self.snapped(event.pos())
        self.marker.setVisible(point is not None)
        if point is not None:
            self.marker.setCenter(point)
        self.canvas_.setCursor(self.highlight_cursor if point is not None else self.normal_cursor)
        if self.armed and self.mode == 'line' and self.points:
            self._draw(point or event.mapPoint())

    def canvasPressEvent(self, event):
        if not self.armed:
            return
        point = self.snapped(event.pos()) or QgsPointXY(event.mapPoint())
        if self.mode == 'point':
            if event.button() == Qt.LeftButton:
                self.pointDigitized.emit(point)
            return
        if event.button() == Qt.LeftButton:
            self.points.append(point)
            self._draw(point)
        elif event.button() == Qt.RightButton:
            self.points.append(point)
            points, self.points = self.points, []
            self.band.reset(_line_geometry_type())
            if len(points) >= 2:
                self.lineDigitized.emit(points)

    def keyPressEvent(self, event):
        if event.key() == Qt.Key_Escape:
            event.accept()
            self.reset()
        elif event.key() in (Qt.Key_Backspace, Qt.Key_Delete) and self.points:
            event.accept()
            self.points.pop()
            self._draw(self.points[-1]) if self.points else self.band.reset(_line_geometry_type())
        else:
            super().keyPressEvent(event)

    def _draw(self, moving):
        """The line digitized and the segment to the pointer in the rubber band"""
        self.band.reset(_line_geometry_type())
        for point in [*self.points, moving]:
            self.band.addPoint(point, True)

    def set_armed(self, armed):
        if armed != self.armed:
            self.armed = armed
            self.reset()
            self.armedChanged.emit(armed)


class EditSession(QObject):
    """
    Edition of a layer with the snapping on the layers given and a `DigitizeTool` ('line' or 'point'). `start` puts the
    layer in edit mode, activates the snapping and the tool; `arm` makes the tool digitize; `save` saves the changes and
    leaves the edit mode (`stop` gives them up). The geometries digitized come as `lineDigitized(QgsGeometry)` /
    `pointDigitized(QgsGeometry)` in the CRS of the layer, to be turned into features by the caller.
    """
    lineDigitized = pyqtSignal(QgsGeometry)
    pointDigitized = pyqtSignal(QgsGeometry)
    stateChanged = pyqtSignal()                             # edition started / stopped, tool armed / left

    def __init__(self, canvas, mode='line', parent=None):
        super().__init__(parent)
        self.canvas = canvas
        self.layer = None
        self.tool = DigitizeTool(canvas, mode)
        self.tool.lineDigitized.connect(lambda points: self.lineDigitized.emit(self._geometry(points, line=True)))
        self.tool.pointDigitized.connect(lambda point: self.pointDigitized.emit(self._geometry([point], line=False)))
        self.tool.armedChanged.connect(lambda _: self.stateChanged.emit())
        self._snapping, self._previous_tool = None, None

    # # State ------------------------------------------------------------------------------
    @property
    def active(self):
        return self.layer is not None and self.layer.isEditable()

    @property
    def armed(self):
        return self.tool.armed

    def counts(self):
        """(added, deleted, modified) features of the layer not saved yet (also those changed on the canvas)"""
        buffer = self.layer.editBuffer() if self.layer is not None else None
        if buffer is None:
            return 0, 0, 0
        added = set(buffer.addedFeatures())
        modified = (set(buffer.changedGeometries()) | set(buffer.changedAttributeValues())) - added
        return len(added), len(buffer.deletedFeatureIds()), len(modified)

    @property
    def pending(self):
        """Number of edits not saved"""
        return sum(self.counts())

    def summary(self):
        """The edits not saved, in words: '2 added, 1 deleted' ('no change' if none)"""
        added, deleted, modified = self.counts()
        parts = [text.format(count=count) for count, text in ((added, tr('{count} added')), (deleted, tr('{count} deleted')),
                                                              (modified, tr('{count} modified'))) if count]
        return ', '.join(parts) or tr('no change')

    def _geometry(self, points, line):
        """Geometry in the CRS of the layer of points of the map"""
        transform = QgsCoordinateTransform(self.canvas.mapSettings().destinationCrs(), self.layer.crs(),
                                           QgsProject.instance())
        points = [transform.transform(point) for point in points]
        return QgsGeometry.fromPolylineXY(points) if line else QgsGeometry.fromPointXY(points[0])

    # # Snapping ---------------------------------------------------------------------------
    def _set_snapping(self, layers):
        project = QgsProject.instance()
        self._snapping = project.snappingConfig()
        config = QgsSnappingConfig(project)
        config.setEnabled(True)
        config.setMode(QgsSnappingConfig.AdvancedConfiguration)
        for layer in layers:
            config.setIndividualLayerSettings(layer, QgsSnappingConfig.IndividualLayerSettings(
                True, _snapping_type(), SNAP_PIXELS, QgsTolerance.Pixels))
        project.setSnappingConfig(config)
        self.canvas.snappingUtils().setConfig(config)

    def _restore_snapping(self):
        if self._snapping is not None:
            QgsProject.instance().setSnappingConfig(self._snapping)
            self.canvas.snappingUtils().setConfig(self._snapping)
            self._snapping = None

    # # Edition ----------------------------------------------------------------------------
    def start(self, layer, snap_layers):
        """The layer in edit mode, snapping on `snap_layers` (the ends of their links, their points), tool active;
        False if the layer cannot be edited"""
        if self.active and self.layer.id() == layer.id():
            self.canvas.setMapTool(self.tool)
            return True
        self.stop()
        if not layer.isEditable() and not layer.startEditing():
            return False
        self.layer = layer
        self._set_snapping(snap_layers)
        self._previous_tool = self.canvas.mapTool()
        self.canvas.setMapTool(self.tool)
        layer.editingStopped.connect(self._stopped)
        layer.layerModified.connect(self.stateChanged)           # (edits made on the canvas too: a node deleted...)
        self.stateChanged.emit()
        return True

    def arm(self, armed=True):
        """The tool digitizes (or not)"""
        if armed and self.active:
            self.canvas.setMapTool(self.tool)
        self.tool.set_armed(armed and self.active)

    def save(self):
        """Changes saved, edit mode left; :raise OSError: they could not be saved (the layer stays in edit mode)"""
        if not self.active:
            return 0
        count = self.counts()[0]
        if not self.layer.commitChanges():
            raise OSError(tr('{layer} not saved: {errors}').format(layer=self.layer.name(),
                                                                    errors='; '.join(self.layer.commitErrors())))
        self.stop()
        return count

    def stop(self):
        """Edit mode left without saving, snapping and tool restored"""
        layer, self.layer = self.layer, None
        if layer is not None:
            try:
                layer.editingStopped.disconnect(self._stopped)
                layer.layerModified.disconnect(self.stateChanged)
            except (TypeError, RuntimeError):
                pass
            if layer.isEditable():
                layer.rollBack()
        self.tool.set_armed(False)
        if self.canvas.mapTool() is self.tool:
            self.canvas.unsetMapTool(self.tool)
            if self._previous_tool is not None:
                self.canvas.setMapTool(self._previous_tool)
        self._previous_tool = None
        self._restore_snapping()
        self.stateChanged.emit()

    def _stopped(self):
        """The edit mode was left from QGIS (toolbar)"""
        self.layer = None
        self.stop()
