# -*- coding: utf-8 -*-
"""
/***************************************************************************
 Q Dyna Flow
 UI Network tab: network and OD-node layers of the scenario, field mapping, checks
                              -------------------
    Project     :   QDynaFlow
    Version     :   0.1
    Date        :   2026-09-30
    Author      :   OpenDC
    Email       :   dmarin@open-dc.com
 ***************************************************************************/
"""
import logging
from pathlib import Path

from qgis.core import QgsMapLayerProxyModel
from qgis.gui import QgsFieldComboBox
from qgis.PyQt.QtWidgets import QTableWidgetItem

from .engine import config as cfg, QDynaFlowError
from .engine.network import find_column
from . import qgis_layers as ql
from . import ui_utils as uiu
from .tab_00_base import TabBase
from . import zDeclarations as zd

log = logging.getLogger(__name__)

# # Labels of the network attributes in the fields table:
FIELD_LABELS = {cfg.f_id: 'Id', cfg.f_name: 'Name', cfg.f_status: 'Status (disabled if set)',
                cfg.f_type: 'Type (1 = boundary)', cfg.f_width: 'Width (m)', cfg.f_max_density: 'Max density (ppl/m²)',
                cfg.f_fr_1w: 'Flow rate 1 way (ppl/m/min)', cfg.f_fr_2w: 'Flow rate 2 ways (ppl/m/min)',
                cfg.f_speed: 'Free speed (m/s)', cfg.f_area: 'Area (m²)', cfg.f_pop_init: 'Initial population',
                cfg.f_one_way: 'One way (drawing direction)', cfg.f_z_start: 'Z start (m)', cfg.f_z_end: 'Z end (m)'}


class TabNetwork(TabBase):
    """
    Network tab
    :param parent: main UI logic (`UiLogic`)
    """
    UI_FILE = 'tab_02_network.ui'

    def __init__(self, parent=None):
        super().__init__(parent)

        # # UI widgets:
        self.comboNetwork.setFilters(QgsMapLayerProxyModel.LineLayer)
        self.comboOdNodes.setFilters(QgsMapLayerProxyModel.PointLayer)
        self.comboOdId.setLayer(self.comboOdNodes.currentLayer())
        self.tableFields.setColumnCount(2)
        self.tableFields.setHorizontalHeaderLabels(['Attribute', 'Field'])
        self.tableFields.setRowCount(len(FIELD_LABELS))
        self.field_combos = {}
        for row, (column, label) in enumerate(FIELD_LABELS.items()):
            self.tableFields.setItem(row, 0, uiu.read_only(QTableWidgetItem(label)))
            combo = QgsFieldComboBox()
            combo.setAllowEmptyFieldName(True)
            self.tableFields.setCellWidget(row, 1, combo)
            self.field_combos[column] = combo
        self.tableFields.resizeColumnsToContents()

        # # Connect to actions:
        self.comboNetwork.layerChanged.connect(self._network_layer_changed)
        self.comboOdNodes.layerChanged.connect(self._od_layer_changed)
        self.pushApply.clicked.connect(self._apply)
        self.pushLoadLayers.clicked.connect(self.load_layers)
        self.pushShowNodes.clicked.connect(self._show_nodes)

    def _network_layer_changed(self, layer, fields=None):
        """Binds the field combos to the layer and selects the default (or given) fields"""
        fields = fields or {}
        names = [f.name() for f in layer.fields()] if layer is not None else []
        for column, combo in self.field_combos.items():
            combo.setLayer(layer)
            name = fields.get(column) or cfg.FIELDS[column]
            match = find_column(names, name, cfg.FIELD_ALIASES.get(column, ()))
            combo.setField(match or '')

    def _od_layer_changed(self, layer, field=None):
        self.comboOdId.setLayer(layer)
        names = [f.name() for f in layer.fields()] if layer is not None else []
        self.comboOdId.setField(find_column(names, field or cfg.OD_ID_FIELD) or '')

    def _apply(self):
        """Stores the layers and fields in the scenario, then builds the network"""
        network, od_nodes = self.comboNetwork.currentLayer(), self.comboOdNodes.currentLayer()
        if network is None or od_nodes is None:
            uiu.show_message(self, 'Select the network and OD-node layers.', error=True)
            return
        files = [Path(ql.layer_source(layer).partition('|')[0]) if ql.is_file_layer(layer) else None
                 for layer in (network, od_nodes)]
        if any(f is None or f.suffix.lower() != '.gpkg' or f.parent.resolve() != self.project.layers_folder.resolve()
               for f in files):
            uiu.show_message(self, f'The layers must be GeoPackages of the project layers folder '
                                   f'({self.project.layers_folder}).', error=True)
            return
        s = self.scenario
        s.sources = {cfg.k_network: files[0].name, cfg.k_od_nodes: files[1].name,
                     cfg.k_fields: {c: combo.currentField() for c, combo in self.field_combos.items()
                                    if combo.currentField()},
                     cfg.k_od_id_field: self.comboOdId.currentField()}
        s.settings = s.settings.replace(node_tolerance=self.spinTolerance.value())
        self.save()
        self._check()

    def _check(self):
        """Builds the network of the scenario and shows its description (or the error)"""
        try:
            network = self.scenario.load_sources(self.project.layers_folder, self.project.crs)
        except (QDynaFlowError, OSError, KeyError, ValueError) as error:
            self.labelInfo.setStyleSheet('color: red')
            self.labelInfo.setText(f'Network not valid: {error}')
            return False
        sections = network.sections
        boundaries = int(network.is_boundary().sum())
        self.labelInfo.setStyleSheet('color: green')
        self.labelInfo.setText(f'{len(sections)} sections ({boundaries} boundaries), {len(network.nodes)} nodes, '
                               f'{len(self.scenario.demand.od_nodes)} OD nodes, '
                               f'total length {sections[cfg.f_length].sum():.0f} m.')
        self._parent.update_all_tabs(exclude=self)
        return True

    def load_layers(self):
        """Adds the network and OD-node layers of the scenario to the map (with their style)"""
        if self.scenario is None:
            return
        for key, style in ((cfg.k_network, zd.styles['network']), (cfg.k_od_nodes, zd.styles['od_nodes'])):
            source = self.scenario.sources.get(key)
            if source and ql.load_layer(ql.absolute_source(source, self.project.layers_folder), style) is None:
                log.warning('Scenario %s: layer %s not found.', self.scenario.name, source)
        self.refresh_ui()

    def _show_nodes(self):
        if self.scenario.network is None and not self._check():
            return
        nodes = self.scenario.network.nodes.assign(node=lambda frame: frame.index)
        ql.frame_to_memory_layer(nodes, f'{self.scenario.name} - nodes', replace=True)

    def _reset_ui(self):
        self.labelInfo.setText('')

    def refresh_ui(self):
        """Selects the layers and fields of the scenario"""
        super().refresh_ui()
        if self.scenario is None:
            return
        sources, root = self.scenario.sources, self.project.layers_folder
        self.spinTolerance.setValue(self.scenario.settings.node_tolerance)
        for key, combo in ((cfg.k_network, self.comboNetwork), (cfg.k_od_nodes, self.comboOdNodes)):
            layer = ql.find_layer(ql.absolute_source(sources[key], root)) if sources.get(key) else None
            if layer is not None:
                combo.setLayer(layer)
        self._network_layer_changed(self.comboNetwork.currentLayer(), sources.get(cfg.k_fields))
        self._od_layer_changed(self.comboOdNodes.currentLayer(), sources.get(cfg.k_od_id_field))
        if sources.get(cfg.k_network) and self.scenario.network is not None:
            n = self.scenario.network
            self.labelInfo.setStyleSheet('')
            self.labelInfo.setText(f'{len(n.sections)} sections, {len(n.nodes)} nodes.')
        elif sources.get(cfg.k_network):
            self.labelInfo.setStyleSheet('color: orange')
            self.labelInfo.setText('Network not built: click "Apply and check".')
        else:
            self.labelInfo.setStyleSheet('color: orange')
            self.labelInfo.setText('Select the layers of the scenario.')

