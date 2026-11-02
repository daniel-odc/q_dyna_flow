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

from .engine import config as cfg, units, QDynaFlowError
from .engine.network import find_column
from . import qgis_layers as ql
from . import ui_utils as uiu
from .tab_00_base import TabBase
from .translation import tr
from . import zDeclarations as zd

log = logging.getLogger(__name__)

# # Labels of the network attributes in the fields table (followed by the unit of the scenario type):
FIELD_LABELS = {cfg.f_id: tr('Id'), cfg.f_name: tr('Name'), cfg.f_status: tr('Status (disabled if set)'),
                cfg.f_type: tr('Type (1 = boundary)'), cfg.f_width: tr('Width'), cfg.f_nb_lanes: tr('Number of lanes'),
                cfg.f_max_density: tr('Max density'), cfg.f_fr_1w: tr('Flow rate 1 way'),
                cfg.f_fr_2w: tr('Flow rate 2 ways'), cfg.f_throughput: tr('Throughput per lane'),
                cfg.f_speed: tr('Free speed'), cfg.f_area: tr('Area'), cfg.f_pop_init: tr('Initial population'),
                cfg.f_one_way: tr('One way (drawing direction)'), cfg.f_z_start: tr('Z start'),
                cfg.f_z_end: tr('Z end')}
NO_UNIT_LABEL = (cfg.f_nb_lanes,)       # the unit is in the label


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
        self.tableFields.setHorizontalHeaderLabels([tr('Attribute'), tr('Field')])
        self.field_combos, self.fields_type = {}, None
        self._fill_fields(cfg.SCENARIO_TYPES[0])

        # # Connect to actions:
        self.comboNetwork.layerChanged.connect(self._network_layer_changed)
        self.comboOdNodes.layerChanged.connect(self._od_layer_changed)
        self.pushApply.clicked.connect(self._apply)
        self.pushLoadLayers.clicked.connect(self.load_layers)
        self.pushShowNodes.clicked.connect(self._show_nodes)

    def _fill_fields(self, scenario_type):
        """One row per section field of the scenario type, labelled with its unit"""
        self.fields_type = scenario_type
        fields = cfg.SECTION_FIELDS[units.base_type(scenario_type)]
        self.tableFields.setRowCount(len(fields))
        self.field_combos = {}
        for row, column in enumerate(fields):
            label = FIELD_LABELS[column] if column in NO_UNIT_LABEL else \
                units.label(FIELD_LABELS[column], column, scenario_type)
            self.tableFields.setItem(row, 0, uiu.read_only(QTableWidgetItem(label)))
            combo = QgsFieldComboBox()
            combo.setAllowEmptyFieldName(True)
            self.tableFields.setCellWidget(row, 1, combo)
            self.field_combos[column] = combo
        self.tableFields.resizeColumnsToContents()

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
            uiu.show_message(self, tr('Select the network and OD-node layers.'), error=True)
            return
        files = [Path(ql.layer_source(layer).partition('|')[0]) if ql.is_file_layer(layer) else None
                 for layer in (network, od_nodes)]
        if any(f is None or f.suffix.lower() != '.gpkg' or f.parent.resolve() != self.project.layers_folder.resolve()
               for f in files):
            uiu.show_message(self, tr('The layers must be GeoPackages of the project layers folder ({folder}).').format(
                folder=self.project.layers_folder), error=True)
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
            uiu.set_status(self.labelInfo, tr('Network not valid: {error}').format(error=error), 'error')
            return False
        sections = network.sections
        boundaries = int(network.is_boundary().sum())
        uiu.set_status(self.labelInfo, tr('{sections} sections ({boundaries} boundaries), {nodes} nodes, {od_nodes} '
                                          'OD nodes, total length {length:.0f} m.').format(
            sections=len(sections), boundaries=boundaries, nodes=len(network.nodes),
            od_nodes=len(self.scenario.demand.od_nodes), length=sections[cfg.f_length].sum()), 'ok')
        self._parent.update_all_tabs(exclude=self)
        return True

    def load_layers(self):
        """Adds the network and OD-node layers of the scenario to the map (with their style)"""
        if self.scenario is None:
            return
        for key, style in ((cfg.k_network, zd.styles['network']), (cfg.k_od_nodes, zd.styles['od_nodes'])):
            source = self.scenario.sources.get(key)
            if source and ql.load_layer(ql.absolute_source(source, self.project.layers_folder), style) is None:
                log.warning(tr('Scenario {name}: layer {layer} not found.').format(name=self.scenario.name,
                                                                                    layer=source))
        self.refresh_ui()

    def _show_nodes(self):
        if self.scenario.network is None and not self._check():
            return
        nodes = self.scenario.network.nodes.assign(node=lambda frame: frame.index)
        ql.frame_to_memory_layer(nodes, tr('{name} - nodes').format(name=self.scenario.name), replace=True)

    def _reset_ui(self):
        self.labelInfo.setText('')

    def refresh_ui(self):
        """Selects the layers and fields of the scenario"""
        super().refresh_ui()
        if self.scenario is None:
            return
        sources, root = self.scenario.sources, self.project.layers_folder
        if self.scenario.type != self.fields_type:
            self._fill_fields(self.scenario.type)
        self.spinTolerance.setValue(self.scenario.settings.node_tolerance)
        for key, combo in ((cfg.k_network, self.comboNetwork), (cfg.k_od_nodes, self.comboOdNodes)):
            layer = ql.find_layer(ql.absolute_source(sources[key], root)) if sources.get(key) else None
            if layer is not None:
                combo.setLayer(layer)
        self._network_layer_changed(self.comboNetwork.currentLayer(), sources.get(cfg.k_fields))
        self._od_layer_changed(self.comboOdNodes.currentLayer(), sources.get(cfg.k_od_id_field))
        if sources.get(cfg.k_network) and self.scenario.network is not None:
            n = self.scenario.network
            uiu.set_status(self.labelInfo, tr('{sections} sections, {nodes} nodes.').format(
                sections=len(n.sections), nodes=len(n.nodes)))
        elif sources.get(cfg.k_network):
            uiu.set_status(self.labelInfo, tr('Network not built: click "Apply and check".'), 'warning')
        else:
            uiu.set_status(self.labelInfo, tr('Select the layers of the scenario.'), 'warning')

