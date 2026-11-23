# -*- coding: utf-8 -*-
"""
/***************************************************************************
 Q Dyna Flow
 Forced paths (Routes tab): table of the paths forced through points, their warnings and their layers on the map
                              -------------------
    Project     :   QDynaFlow
    Version     :   0.1
    Date        :   2026-11-20
    Author      :   OpenDC
    Email       :   dmarin@open-dc.com
 ***************************************************************************/
"""
import numpy as np
import pandas as pd
import shapely
from qgis.core import QgsCoordinateReferenceSystem, QgsCoordinateTransform, QgsFeature, QgsField, QgsGeometry, \
    QgsProject, QgsVectorLayer
from qgis.PyQt.QtCore import pyqtSignal, QVariant, Qt
from qgis.PyQt.QtGui import QIcon
from qgis.PyQt.QtWidgets import QAbstractItemView, QComboBox, QMenu, QTableWidget, QTableWidgetItem

from ...engine import config as cfg
from ...translation import tr
from ... import qgis_layers as ql
from ... import ui_utils as uiu
from ... import ui_config as uicfg

# # Columns of the table (the first one holds the number of the path)
COL_INDEX, COL_ORIGIN, COL_DESTINATION, COL_DEMAND, COL_SHARE, COL_PROFILE, COL_VIA = range(7)
MANUAL_COLUMNS = [cfg.f_origin, cfg.f_destination, cfg.f_share, cfg.f_profile, cfg.f_via, cfg.f_complete]
TOLERANCE = 1e-6                                # shares: 100 % within this
POINT_DECIMALS = 3                              # coordinates of the via points in the network CRS
DEGREE_DECIMALS = 6                             # coordinates shown (WGS84)

# # Roles of the points of a forced path on the map (field `role` of its layer, see styles/manual_path.qml)
ROLE_ORIGIN, ROLE_DESTINATION, ROLE_VIA = 'origin', 'destination', 'via'


# # Warnings ----------------------------------------------------------------------------------------
def share_sums(manual):
    """{(origin, destination): sum of the shares (0 to 1)} of the OD pairs with forced paths"""
    if manual is None or manual.empty:
        return {}
    sums = manual.groupby([cfg.f_origin, cfg.f_destination])[cfg.f_share].sum()
    return {(int(o), int(d)): float(total) for (o, d), total in sums.items()}


def share_warnings(manual):
    """[(origin, destination, sum)] of the OD pairs whose forced paths do not sum to 100 %"""
    return [(o, d, total) for (o, d), total in share_sums(manual).items() if abs(total - 1.0) > TOLERANCE]


def format_share(share):
    """A share (0 to 1) as a percentage: '70%'"""
    return f'{round(float(share) * 100, 6):g}%'


def parse_share(text):
    """'70%', '70 %' or '70' -> 0.7"""
    return float(str(text).replace('%', '').replace(',', '.').strip()) / 100.0


# # Coordinates: the via points are kept in the CRS of the network and shown as (lat, lng) -------------------
class Wgs84:
    """Conversion between the CRS of the network (None: the coordinates are x = lng, y = lat) and WGS84"""

    def __init__(self, crs):
        self.crs = crs
        self._to = self._from = None
        if crs is not None:
            source, target = QgsCoordinateReferenceSystem.fromWkt(crs.to_wkt()), QgsCoordinateReferenceSystem('EPSG:4326')
            self._to = QgsCoordinateTransform(source, target, QgsProject.instance())
            self._from = QgsCoordinateTransform(target, source, QgsProject.instance())

    def lat_lng(self, x, y):
        if self._to is None:
            return y, x
        point = self._to.transform(x, y)
        return point.y(), point.x()

    def xy(self, lat, lng):
        if self._from is None:
            return lng, lat
        point = self._from.transform(lng, lat)
        return point.x(), point.y()

    def format(self, points):
        """[(x, y)] -> 'lat, lng; lat, lng'"""
        return '; '.join('{:.{d}f}, {:.{d}f}'.format(*self.lat_lng(x, y), d=DEGREE_DECIMALS) for x, y in points)

    def parse(self, text):
        """'lat, lng; lat, lng' -> [(x, y)] (ValueError if not valid)"""
        points = []
        for part in str(text).split(';'):
            if part.strip():
                lat, lng = (float(value) for value in part.replace(' ', ',').replace(',,', ',').strip(', ').split(','))
                x, y = self.xy(lat, lng)
                points.append((round(x, POINT_DECIMALS), round(y, POINT_DECIMALS)))
        return points


def nearest_node(od_nodes, x, y):
    """OD id of the OD node nearest to a point (None without OD nodes)"""
    if od_nodes is None or not len(od_nodes):
        return None
    xy = shapely.get_coordinates(od_nodes.geometry.values)
    return int(od_nodes[cfg.f_od_id].to_numpy()[int(np.argmin(np.hypot(xy[:, 0] - x, xy[:, 1] - y)))])


def nearest_via(points, x, y, candidates, tolerance):
    """Index (among `candidates`, indexes of `points`) of the via point nearest to (x, y) within `tolerance`, else None"""
    best = None
    for index in candidates:
        distance = float(np.hypot(points[index][0] - x, points[index][1] - y))
        if distance <= tolerance and (best is None or distance < best[0]):
            best = (distance, index)
    return None if best is None else best[1]


def reordered(points, picked):
    """Via points in the order they were picked, then the others in their order"""
    return [points[i] for i in picked] + [p for i, p in enumerate(points) if i not in picked]


# # Table ------------------------------------------------------------------------------------------
class ForcedPathsTable(QTableWidget):
    """
    Table of the forced paths: number of the path (click: selects the path), origin, destination, demand of the OD pair
    (from the OD matrix, not editable but through the right-click action *Update demand*), share (%), profile (list of
    the profiles of the scenario) and via points (`lat, lng; lat, lng`, WGS84). Right-click on the origin, destination
    or via cell: pick it on the map; on the via cell: delete the via points, re-order them.
    Signals: `changed` (a value was edited), `pathSelected(row)` (the row selected: -1 if none),
    `pickRequested(row, kind)` (`kind`: origin, destination or via), `reorderRequested(row)`,
    `demandEdited(row, value)` (the demand of the OD pair of the row was updated by the user).
    """
    changed = pyqtSignal()
    pathSelected = pyqtSignal(int)
    pickRequested = pyqtSignal(int, str)
    reorderRequested = pyqtSignal(int)
    demandEdited = pyqtSignal(int, float)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.profiles = [0]                     # profile ids offered
        self.demand_of = lambda origin, destination: None       # demand of an OD pair (OD matrix)
        self.wgs84 = Wgs84(None)
        self._filling = False
        self._demand_row = None                 # row whose demand is being updated
        self.setColumnCount(7)
        self.setHorizontalHeaderLabels([tr('#'), tr('Origin'), tr('Destination'), tr('Demand'), tr('Share (%)'),
                                        tr('Profile'), tr('Via points (lat, lng)')])
        self.horizontalHeaderItem(COL_DEMAND).setToolTip(tr('Full OD demand (ie 100%) from the OD matrix'))
        self.verticalHeader().setVisible(False)
        self.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.setSelectionMode(QAbstractItemView.SingleSelection)
        self.setContextMenuPolicy(Qt.CustomContextMenu)
        self.horizontalHeader().setStretchLastSection(True)
        self.setToolTip(tr('Paths forced through points: they replace the paths of the algorithm for their OD pair. '
                           'Click a number to show the path on the map; right-click a cell to pick it on the map'))
        self.itemChanged.connect(self._item_changed)
        self.itemSelectionChanged.connect(lambda: self.pathSelected.emit(self.current_path()))
        self.customContextMenuRequested.connect(self._menu)

    # # Content ------------------------------------------------------------------------------------
    def set_frame(self, manual, profiles, demand_of=None, wgs84=None):
        """Shows the forced paths (DataFrame ``MANUAL_COLUMNS``, None: no path), the profiles offered, the function giving
        the demand of an OD pair and the conversion of the coordinates"""
        self._filling = True
        self.profiles = list(profiles) or [0]
        self.demand_of = demand_of or self.demand_of
        self.wgs84 = wgs84 or self.wgs84
        self._demand_row = None
        self.setRowCount(0)
        for record in (manual.to_dict('records') if manual is not None else []):
            self._add(record[cfg.f_origin], record[cfg.f_destination], record[cfg.f_share], record[cfg.f_profile],
                      record[cfg.f_via])
        self._filling = False

    def add_path(self, origin, destination, share, profile, via=()):
        """A path added at the end and selected"""
        self._filling = True
        row = self._add(origin, destination, share, profile, via)
        self._filling = False
        self.selectRow(row)
        self.changed.emit()
        return row

    def remove_path(self, row):
        self.removeRow(row)
        self._renumber()
        self.changed.emit()

    def _add(self, origin, destination, share, profile, via):
        row = self.rowCount()
        self.insertRow(row)
        number = QTableWidgetItem(str(row + 1))
        uiu.read_only(number)
        number.setBackground(uiu.header_color())
        number.setToolTip(tr('Click to show the path on the map'))
        self.setItem(row, COL_INDEX, number)
        self.setItem(row, COL_ORIGIN, QTableWidgetItem(str(int(origin))))
        self.setItem(row, COL_DESTINATION, QTableWidgetItem(str(int(destination))))
        self.setItem(row, COL_DEMAND, self._demand_item(int(origin), int(destination)))
        self.setItem(row, COL_SHARE, QTableWidgetItem(format_share(share)))
        self.setItem(row, COL_VIA, QTableWidgetItem())
        self._put_via(row, list(via))
        combo = QComboBox()
        for profile_id in self.profiles:
            combo.addItem(str(profile_id), profile_id)
        index = combo.findData(int(profile))
        if index < 0:                                           # (a profile that is not defined (any more): kept)
            combo.addItem(str(int(profile)), int(profile))
            index = combo.count() - 1
        combo.setCurrentIndex(index)
        combo.setFrame(False)
        combo.currentIndexChanged.connect(lambda *_: self._changed())
        self.setCellWidget(row, COL_PROFILE, combo)
        self.resizeColumnsToContents()
        self.horizontalHeader().setStretchLastSection(True)
        return row

    def _demand_item(self, origin, destination):
        demand = self.demand_of(origin, destination)
        item = QTableWidgetItem('' if demand is None else uiu.format_number(demand))
        uiu.read_only(item)
        item.setToolTip(tr('Full OD demand (ie 100%) from the OD matrix') if demand is not None
                        else tr('This OD pair is not in the OD matrix'))
        return item

    def refresh_demands(self):
        """The demand of every row read again from the OD matrix"""
        self._filling = True
        for row in range(self.rowCount()):
            try:
                self.setItem(row, COL_DEMAND, self._demand_item(int(self.text(row, COL_ORIGIN)),
                                                                int(self.text(row, COL_DESTINATION))))
            except ValueError:
                self.setItem(row, COL_DEMAND, self._demand_item(-1, -1))
        self._filling = False

    def _renumber(self):
        for row in range(self.rowCount()):
            self.item(row, COL_INDEX).setText(str(row + 1))

    def _item_changed(self, item):
        if self._filling:
            return
        if item.column() == COL_DEMAND:
            if self._demand_row == item.row():                  # the demand updated by the user: once
                self._demand_row = None
                self._filling = True
                uiu.read_only(item)
                self._filling = False
                try:
                    self.demandEdited.emit(item.row(), float(item.text().replace(',', '.')))
                except ValueError:
                    uiu.report(tr('"{text}" is not a number.').format(text=item.text()), 'error')
                    self.refresh_demands()
            return
        if item.column() == COL_SHARE:                          # always shown as a percentage: '70%'
            try:
                text = format_share(parse_share(item.text()))
            except ValueError:
                text = item.text()
            if text != item.text():
                self._filling = True
                item.setText(text)
                self._filling = False
        if item.column() in (COL_ORIGIN, COL_DESTINATION):
            self.refresh_demands()
        self._changed()

    def _changed(self):
        if not self._filling:
            self.changed.emit()

    def current_path(self):
        rows = {index.row() for index in self.selectedIndexes()}
        return min(rows) if rows else -1

    def text(self, row, column):
        item = self.item(row, column)
        return item.text().strip() if item is not None else ''

    def set_text(self, row, column, text):
        """A cell set (the change is signalled)"""
        self.item(row, column).setText(str(text))

    # # Via points (kept in the network CRS, shown as lat, lng) -----------------------------------------------
    def _put_via(self, row, points):
        """The via points of a row (network CRS) shown; no signal"""
        item = self.item(row, COL_VIA)
        text = self.wgs84.format(points)
        item.setData(Qt.UserRole, (text, [tuple(p) for p in points]))     # (the text shown, the points it stands for)
        item.setText(text)

    def via_points(self, row):
        """Via points of a row (network CRS): the ones kept if the text was not edited, else the text parsed (ValueError
        if it is not valid)"""
        item = self.item(row, COL_VIA)
        shown, points = item.data(Qt.UserRole) or ('', [])
        return list(points) if item.text().strip() == shown else self.wgs84.parse(item.text())

    def set_via(self, row, points):
        """The via points of a row set (network CRS) and signalled"""
        self._filling = True
        self._put_via(row, list(points))
        self._filling = False
        self.changed.emit()

    def frame(self):
        """DataFrame ``MANUAL_COLUMNS`` (the column ``complete``: False) of the paths; ValueError for a value not valid"""
        records = []
        for row in range(self.rowCount()):
            records.append({
                cfg.f_origin: int(self.text(row, COL_ORIGIN)), cfg.f_destination: int(self.text(row, COL_DESTINATION)),
                cfg.f_share: parse_share(self.text(row, COL_SHARE)),
                cfg.f_profile: int(self.cellWidget(row, COL_PROFILE).currentData()),
                cfg.f_via: self.via_points(row), cfg.f_complete: False})
        return pd.DataFrame(records, columns=MANUAL_COLUMNS)

    # # Right-click ----------------------------------------------------------------------------------
    def _menu(self, position):
        item = self.itemAt(position)
        if item is None or item.column() not in (COL_ORIGIN, COL_DESTINATION, COL_DEMAND, COL_VIA):
            return
        row, column = item.row(), item.column()
        self.selectRow(row)
        menu = QMenu(self)
        pick = delete = reorder = update = None
        if column == COL_DEMAND:
            update = menu.addAction(QIcon(uicfg.icons['update']), tr('Update demand'))
            update.setToolTip(tr('Full OD demand (ie 100%) from the OD matrix'))
            update.setEnabled(self.demand_of(int(self.text(row, COL_ORIGIN) or -1),
                                             int(self.text(row, COL_DESTINATION) or -1)) is not None)
        else:
            pick = menu.addAction(QIcon(uicfg.icons['stormy']), tr('Pick on map'))
        if column == COL_VIA:
            delete = menu.addAction(QIcon(uicfg.icons['remove']), tr('Delete via points'))
            reorder = menu.addAction(QIcon(uicfg.icons['move_up']), tr('Re-order via points'))
            delete.setEnabled(bool(self.text(row, COL_VIA)))
            reorder.setEnabled(len(self.via_points(row)) > 1)
        chosen = menu.exec_(self.viewport().mapToGlobal(position))
        if chosen is None:
            return
        if chosen is pick:
            self.pickRequested.emit(row, {COL_ORIGIN: ROLE_ORIGIN, COL_DESTINATION: ROLE_DESTINATION,
                                          COL_VIA: ROLE_VIA}[column])
        elif chosen is delete:
            self.set_via(row, [])
        elif chosen is reorder:
            self.reorderRequested.emit(row)
        elif chosen is update:                                  # the demand cell can be edited once
            cell = self.item(row, COL_DEMAND)
            self._filling = True                                # (the change of the flags is not an edit)
            cell.setFlags(cell.flags() | Qt.ItemIsEditable)
            self._filling = False
            self._demand_row = row
            self.setCurrentItem(cell)
            self.editItem(cell)


# # Layers on the map ---------------------------------------------------------------------------------
STYLE_POINTS = uicfg.styles.get('manual_path')
STYLE_ROUTE = uicfg.styles.get('manual_route')


def _memory_layer(geometry, name, crs, fields, style):
    layer = QgsVectorLayer(f'{geometry}', name, 'memory')
    if crs is not None:
        layer.setCrs(QgsCoordinateReferenceSystem.fromWkt(crs.to_wkt()))
    layer.dataProvider().addAttributes(fields)
    layer.updateFields()
    if style:
        layer.loadNamedStyle(style)
    return layer


def path_layers(scenario_name, crs, points, routes):
    """
    Layers of a forced path on the map (replaced if they are there, ticked): its points (origin, destination, via points
    with their order as label) and the routes of its OD pair (the path itself and the others, 50 % transparent)
    :param points: [(role, label, x, y)]
    :param routes: [(shapely line, share (0 to 1), True for the path shown)]
    :return: (points layer, routes layer)
    """
    names = (tr('{name} - forced path').format(name=scenario_name),
             tr('{name} - forced route').format(name=scenario_name))
    for name in names:
        ql.remove_layers(name)
    point_layer = _memory_layer('Point', names[0], crs, [QgsField('role', QVariant.String),
                                                        QgsField('label', QVariant.String)], STYLE_POINTS)
    features = []
    for role, label, x, y in points:
        feature = QgsFeature(point_layer.fields())
        feature.setGeometry(QgsGeometry.fromWkt(f'POINT({x} {y})'))
        feature.setAttributes([role, label])
        features.append(feature)
    point_layer.dataProvider().addFeatures(features)
    point_layer.updateExtents()
    route_layer = _memory_layer('LineString', names[1], crs, [QgsField('path', QVariant.Int),
                                                             QgsField('share', QVariant.Double),
                                                             QgsField('current', QVariant.Int),
                                                             QgsField('label', QVariant.String)], STYLE_ROUTE)
    features = []
    for index, (line, share, current) in enumerate(routes):
        feature = QgsFeature(route_layer.fields())
        feature.setGeometry(QgsGeometry.fromWkt(line.wkt))
        feature.setAttributes([index, float(share), 1 if current else 0, format_share(share)])
        features.append(feature)
    route_layer.dataProvider().addFeatures(features)
    route_layer.updateExtents()
    with ql.showing():                                  # shown together
        ql.add_layer(route_layer, ql.INPUTS)
        ql.add_layer(point_layer, ql.INPUTS)            # (above the routes)
    return point_layer, route_layer
