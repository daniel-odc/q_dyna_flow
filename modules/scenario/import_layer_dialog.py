# -*- coding: utf-8 -*-
"""
/***************************************************************************
 Q Dyna Flow
 Import dialog of a network or OD-node layer: file, layer, matching of its fields with the standard fields
                              -------------------
    Project     :   QDynaFlow
    Version     :   0.1
    Date        :   2026-11-02
    Author      :   OpenDC
    Email       :   dmarin@open-dc.com
 ***************************************************************************/
"""
from os.path import dirname, join
from pathlib import Path

import pyogrio
from qgis.PyQt import uic, QtWidgets
from qgis.PyQt.QtCore import Qt
from qgis.PyQt.QtGui import QFont

from ...engine import config as cfg, link_types, units
from ...engine.network import crs_name, find_column
from ...engine.project import GEOMETRIES
from ...translation import tr
from ... import ui_utils as uiu
from ... import ui_config as uicfg

UI_PATH = join(dirname(__file__), 'import_layer.ui')


class ImportLayerDialog(QtWidgets.QDialog):
    """
    Choice of a GIS file and matching of its fields with the standard fields of the scenario type, or default
    values (types of cfg.FIELD_TYPES, initial values of link_types.default_values for cfg.DEFAULT_LINK_TYPE). Once accepted: `source` (file, or
    'file|layername=name'), `fields` ({standard field: field of the file}), `defaults` ({standard field: value})
    and `drop` (fields of the file of the standard fields not kept) for `Project.import_layer`, `description` (file
    and layer)
    :param kind: cfg.k_network (lines) or cfg.k_od_nodes (points)
    """

    def __init__(self, kind, scenario_type, project, parent=None):
        super().__init__(parent)
        uic.loadUi(UI_PATH, self)
        from ... import ui_utils as _uiu
        _uiu.cancel_icons(self)

        # # Attributes:
        self.kind, self.scenario_type, self.project = kind, scenario_type, project
        section_type = units.base_type(scenario_type)
        network = kind == cfg.k_network
        self.standard = cfg.SECTION_FIELDS[section_type] if network else cfg.OD_FIELDS
        self.required = cfg.REQUIRED_FIELDS[section_type] if network else cfg.OD_REQUIRED_FIELDS
        self.geometry_ok = False
        self.source, self.fields, self.defaults, self.drop, self.description = None, {}, {}, [], ''
        link_type = cfg.DEFAULT_LINK_TYPE[section_type]
        initial = {cfg.f_type: link_type, **link_types.default_values(section_type)[link_type]} if network else {}

        # # UI widgets: one row per standard field (label with its unit, field of the file, default value, kept)
        self.setWindowTitle(tr('Import the network layer (lines)') if network else
                            tr('Import the OD-node layer (points)'))
        self.tableFields.setColumnCount(4)
        self.tableFields.setHorizontalHeaderLabels([tr('Standard field'), tr('Field of the file'),
                                                    tr('Default value'), tr('Keep field')])
        self.tableFields.setRowCount(len(self.standard))
        self.combos, self.default_widgets, self.keep = {}, {}, {}
        for row, field in enumerate(self.standard):
            item = uiu.read_only(QtWidgets.QTableWidgetItem(uicfg.field_label(field)))
            item.setToolTip(uicfg.field_tooltip(field, scenario_type))
            if field in self.required:
                font = QFont()
                font.setBold(True)
                item.setFont(font)
            self.tableFields.setItem(row, 0, item)
            combo = QtWidgets.QComboBox()
            combo.currentIndexChanged.connect(self._check)
            self.tableFields.setCellWidget(row, 1, combo)
            self.combos[field] = combo
            widget = uiu.value_widget(cfg.FIELD_TYPES.get(field, str), initial.get(field))
            widget.setToolTip(tr('Value of the field when not given by a field of the file'))
            for signal in ('textChanged', 'valueChanged'):
                if hasattr(widget, signal):
                    getattr(widget, signal).connect(self._check)
            self.tableFields.setCellWidget(row, 2, widget)
            self.default_widgets[field] = widget
            keep, cell = QtWidgets.QCheckBox(), QtWidgets.QWidget()       # centred in its cell
            keep.setChecked(True)
            keep.setEnabled(field not in self.required)
            keep.setToolTip(tr('Required field: always kept') if field in self.required else
                            tr('Untick to leave the field out of the imported layer'))
            keep.toggled.connect(self._check)
            cell_layout = QtWidgets.QHBoxLayout(cell)
            cell_layout.setContentsMargins(0, 0, 0, 0)
            cell_layout.setAlignment(Qt.AlignCenter)
            cell_layout.addWidget(keep)
            self.tableFields.setCellWidget(row, 3, cell)
            self.keep[field] = keep
        self.tableFields.resizeColumnsToContents()
        header = self.tableFields.horizontalHeader()
        header.setStretchLastSection(False)
        header.setSectionResizeMode(0, QtWidgets.QHeaderView.Stretch)        # spare width to the labels
        for widget in (self.labelLayer, self.comboLayer):
            widget.hide()
        self._ok_button().setEnabled(False)

        # # Connect to actions:
        self.pushBrowse.clicked.connect(self._browse)
        self.comboLayer.currentTextChanged.connect(self._read_layer)

    def _ok_button(self):
        return self.buttonBox.button(QtWidgets.QDialogButtonBox.Ok)

    def _browse(self):
        path = uiu.select_file(self, tr('GIS file to import'), uicfg.files_filters['layer'])
        if not path:
            return
        path = Path(path)
        if path.suffix.lower() == '.dbf' and path.with_suffix('.shp').is_file():      # attributes of a shapefile
            path = path.with_suffix('.shp')
        self.lineFile.setText(str(path))
        try:
            layers = [name for name, _ in pyogrio.list_layers(path)]
        except (pyogrio.errors.DataSourceError, OSError) as error:
            layers = []
            uiu.set_status(self.labelInfo, tr('File not read: {error}').format(error=error), 'error')
        self.comboLayer.blockSignals(True)
        self.comboLayer.clear()
        self.comboLayer.addItems(layers)
        self.comboLayer.blockSignals(False)
        for widget in (self.labelLayer, self.comboLayer):
            widget.setVisible(len(layers) > 1)
        self._read_layer()

    def _read_layer(self):
        """Geometry, CRS and fields of the selected layer; standard fields matched by name"""
        path, layer = self.lineFile.text(), self.comboLayer.currentText()
        fields, self.geometry_ok = [], False
        if path and layer:
            try:
                info = pyogrio.read_info(path, layer=layer)
            except (pyogrio.errors.DataSourceError, pyogrio.errors.DataLayerError) as error:
                uiu.set_status(self.labelInfo, tr('Layer not read: {error}').format(error=error), 'error')
            else:
                fields, geometry, crs = list(info['fields']), info['geometry_type'] or '', crs_name(info['crs'])
                self.geometry_ok = GEOMETRIES[self.kind] in geometry
                if not self.geometry_ok:
                    message, level = (tr('This layer has no lines ({geometry}).') if self.kind == cfg.k_network else
                                      tr('This layer has no points ({geometry}).')).format(
                        geometry=geometry or tr('no geometry')), 'error'
                elif not crs:
                    message, level = tr('{count} features, no CRS: the project CRS ({crs}) is assumed.').format(
                        count=info['features'], crs=self.project.crs), 'warning'
                elif crs != self.project.crs:
                    message, level = tr('{count} features in {crs}: reprojected in the project CRS '
                                        '({project}).').format(count=info['features'], crs=crs,
                                                               project=self.project.crs), None
                else:
                    message, level = tr('{count} features in the project CRS ({crs}).').format(
                        count=info['features'], crs=crs), None
                uiu.set_status(self.labelInfo, message, level)
        for field, combo in self.combos.items():
            combo.blockSignals(True)
            combo.clear()
            combo.addItems(['', *fields])
            combo.setCurrentText(find_column(fields, field) or '')
            combo.blockSignals(False)
        self._check()

    def _kept(self, field):
        return self.keep[field].isChecked()

    def _matched(self):
        """{standard field kept: field of the file} (a field of the file may give several standard fields)"""
        return {field: combo.currentText() for field, combo in self.combos.items()
                if combo.currentText() and self._kept(field)}

    def _defaults(self):
        """{standard field kept: default value} of the standard fields not given by a field of the file"""
        values = {field: uiu.widget_value(widget) for field, widget in self.default_widgets.items()
                  if not self.combos[field].currentText() and self._kept(field)}
        return {field: value for field, value in values.items() if value is not None}

    def _dropped(self):
        """Fields of the file matched with standard fields not kept, and not giving a standard field kept"""
        matched = set(self._matched().values())
        return sorted({combo.currentText() for field, combo in self.combos.items()
                       if combo.currentText() and not self._kept(field)} - matched)

    def _check(self):
        matched, defaults = self._matched(), self._defaults()
        for field, widget in self.default_widgets.items():
            widget.setEnabled(field not in matched and self._kept(field))
            self.combos[field].setEnabled(self._kept(field))
        missing = [uicfg.field_label(f) for f in self.required
                   if f not in matched and f not in defaults]
        if not self.lineFile.text():
            uiu.set_status(self.labelCheck, '')
        elif missing:
            uiu.set_status(self.labelCheck, tr('Required fields without field of the file nor default value: '
                                               '{fields}.').format(fields=', '.join(missing)), 'error')
        else:
            uiu.set_status(self.labelCheck, tr('Every required field has a field of the file or a default value.'),
                           'ok')
        self._ok_button().setEnabled(self.geometry_ok and not missing)

    def accept(self):
        path, layer = self.lineFile.text(), self.comboLayer.currentText()
        several = self.comboLayer.count() > 1
        self.source = f'{path}|layername={layer}' if several else path
        self.fields, self.defaults, self.drop = self._matched(), self._defaults(), self._dropped()
        self.description = Path(path).name + (f' ({layer})' if several else '')
        super().accept()
