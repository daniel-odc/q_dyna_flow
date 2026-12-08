# -*- coding: utf-8 -*-
"""
/***************************************************************************
 QDynaFlow
 UI Demand tab: OD matrix, profile of each OD pair and demand profiles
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

import numpy as np
import pandas as pd
from qgis.core import QgsCoordinateTransform, QgsExpression, QgsFeature, QgsFeatureRequest, QgsProject
from qgis.gui import QgsAttributeDialog, QgsAttributeEditorContext
from qgis.PyQt.QtGui import QIcon
from qgis.PyQt.QtWidgets import QButtonGroup, QSizePolicy

from ...edit_tools import SAVE_UNSAVED, EditSession
from ...engine import config as cfg, checks, Demand, InputDataError
from ...engine.network import read_layer
from .matrix_editor import MatrixEditor
from .od_profiles_editor import OdProfilesEditor
from .profiles_editor import ProfilesEditor
from ... import qgis_layers as ql
from ...tab_base import TabBase
from ...translation import tr
from ... import ui_utils as uiu
from ... import ui_config as uicfg

log = logging.getLogger(__name__)
ZOOM_SCALE = 2000           # zoom to an OD node: scale 1:ZOOM_SCALE at most
RAW_STYLE = ''              # node attributes: base style of the OD nodes (others: keys of uicfg.od_node_styles)


class TabDemand(TabBase):
    """
    Demand tab: the OD matrix (saved at each change, `od_matrix.csv` or `.parquet`), the profile of each OD pair (same
    shape as the matrix, `od_profiles.csv` or `.parquet`) and the demand profiles
    :param parent: main UI logic (`UiLogic`)
    """
    UI_FILE = 'tab_demand.ui'

    def __init__(self, parent=None):
        super().__init__(parent)

        # # Attributes:
        self._shown_for = None                  # scenario of the matrix shown
        self._layers = {}                       # {source: (modification time, GeoDataFrame)} read for the checks

        # # UI widgets:
        self.matrix = MatrixEditor(zoom_to=self._zoom_to)
        self.profile_ids = OdProfilesEditor()
        self.profiles = ProfilesEditor()
        self.layoutMatrix.insertWidget(0, self.matrix)          # above the node attributes
        self.layoutProfileIds.addWidget(self.profile_ids)
        self.layoutProfiles.addWidget(self.profiles)
        self.node_styles = QButtonGroup(self)                   # radio buttons: style of the OD nodes on the map
        for radio, kind in ((self.radioNodesRaw, RAW_STYLE), (self.radioNodesTotals, 'totals'),
                            (self.radioNodesOrigins, 'origins'), (self.radioNodesDestinations, 'destinations')):
            radio.setProperty('kind', kind)
            self.node_styles.addButton(radio)

        # #     the foldable boxes are closed at start; the matrix takes the free height when Demand management is
        # #     open, else the bottom spacer pushes everything up
        layout = self.layout()
        self._spacer = next(item.spacerItem() for item in (layout.itemAt(i) for i in reversed(range(layout.count())))
                            if item.spacerItem())
        for box in (self.groupAddNodes, self.groupDemand):
            box.setSaveCollapsedState(False)                    # (QGIS remembers the fold state of the boxes by name)
            box.setCollapsed(True)
        self._demand_toggled(False)
        self.groupDemand.collapsedStateChanged.connect(lambda collapsed: self._demand_toggled(not collapsed))
        self.pushEditNodes.setIcon(QIcon(uicfg.icons['edit']))
        self.pushAddNode.setIcon(QIcon(uicfg.icons['add']))
        self.pushSaveNodes.setIcon(QIcon(uicfg.icons['save']))
        self.edit = EditSession(self.iface.mapCanvas(), 'point', self)      # edition of the OD nodes on the map
        self._unconnected = (None, None)                         # (state of the layers, OD ids not connected)

        # # Connect to actions:
        self.pushEditNodes.clicked.connect(self._edit_clicked)
        self.pushAddNode.clicked.connect(self._add_node_clicked)
        self.pushSaveNodes.clicked.connect(self._save_nodes)
        self.edit.pointDigitized.connect(self._node_digitized)
        self.edit.stateChanged.connect(self._show_edit_state)
        self.matrix.pushFromOdNodes.clicked.connect(self._tables_from_od_nodes)
        self.node_styles.buttonClicked.connect(self._show_node_attributes)
        self.matrix.changed.connect(self._matrix_changed)
        self.matrix.shape_changed.connect(self._shape_changed)
        self.matrix.shown_changed.connect(self._show_profile_ids)
        self.profile_ids.changed.connect(self._od_profiles_changed)
        self.profiles.changed.connect(self._profiles_changed)
        self.profiles.ids_changed.connect(self._show_profile_ids)
        self.profiles.arrivals_changed.connect(self._arrivals_changed)

    def _demand_toggled(self, shown):
        """Demand management open: it takes the free height (the spacer stops expanding); else the spacer does"""
        layout = self.layout()
        layout.setStretchFactor(self.groupDemand, 1 if shown else 0)
        self._spacer.changeSize(20, 0 if shown else 40, QSizePolicy.Minimum,
                                QSizePolicy.Minimum if shown else QSizePolicy.Expanding)
        layout.invalidate()

    # # Changes -----------------------------------------------------------------------------
    def _matrix_changed(self):
        """Matrix changed in its editor (the Demand itself): saved; the OD nodes styled again with the new totals"""
        self._show_checks()
        self.save()
        shown = self.node_styles.checkedButton()
        if shown is not None and shown.property('kind') != RAW_STYLE:
            self._show_node_attributes(shown, quiet=True)

    def _show_node_attributes(self, button, quiet=False):
        """Style of the OD-node layer: raw (totals join removed), or from the totals of the matrix joined to it"""
        source = self._source(cfg.k_od_nodes) if self.scenario is not None else None
        layer = ql.load_layer(source, uicfg.styles['od_nodes']) if source else None
        if layer is None:
            if not quiet:
                uiu.report(tr('The OD-node layer of the scenario is not found.'), 'error')
            return
        ql.make_visible(layer)
        kind = button.property('kind')
        try:
            if kind == RAW_STYLE:
                ql.remove_od_totals(layer)
                layer.setDiagramRenderer(None)
                ql.apply_base_style(layer, uicfg.styles['od_nodes'])
            else:
                demand = self.scenario.demand
                totals = pd.DataFrame({'emitted': demand.emitted, 'attracted': demand.attracted}).fillna(0.0) \
                    if not demand.matrix.empty else pd.DataFrame(columns=['emitted', 'attracted'])
                field = self.scenario.sources.get(cfg.k_od_id_field) or cfg.f_od_id
                if layer.fields().indexOf(field) < 0:
                    uiu.report(tr('Field {field} (OD ids) not found in {layer}.').format(
                        field=field, layer=layer.name()), 'error')
                    return
                shown = ql.join_od_totals(layer, field, totals)
                ql.apply_od_style(layer, uicfg.od_node_styles[kind])
                if not shown and not quiet:     # why nothing is drawn
                    ids = {f[field] for f in layer.getFeatures()}
                    message = tr('The matrix has no volume: no OD node shown.') if demand.total <= 0 else \
                        tr('No OD id of {layer} is in the matrix: no OD node shown.').format(layer=layer.name()) \
                        if not ids & set(totals.index) else \
                        tr('The OD nodes of the matrix have no volume: none shown.')
                    uiu.report(message, 'warning')
                    return
        except OSError as error:
            uiu.report(str(error), 'error')

    def _shape_changed(self):
        """Origins or destinations changed: OD profiles of the same shape (saved with the matrix), checks again"""
        self._show_profile_ids()
        self._show_checks()
        self._update_warnings()

    def _od_profiles_changed(self):
        """OD profiles edited (in the Demand itself): the forced routes of the pairs follow, saved, profiles used checked
        again"""
        forced = self._sync_forced_profiles()
        self._show_checks()
        self.save()
        if forced:
            self._parent.update_all_tabs(exclude=self)              # the Routes tab shows the new profiles

    def _sync_forced_profiles(self):
        """The profile of each forced route (Routes tab) set to the OD profile of its OD pair; True if one changed"""
        manual, demand = self.scenario.manual_paths, self.scenario.demand
        if manual is None or manual.empty or demand is None:
            return False
        profile_ids, current = demand.profile_ids, manual[cfg.f_profile].tolist()
        updated = []
        for origin, destination, profile in zip(manual[cfg.f_origin], manual[cfg.f_destination], current):
            try:
                updated.append(int(profile_ids.at[origin, destination]))
            except (KeyError, ValueError, TypeError):
                updated.append(profile)                             # a pair that is not in the matrix: kept
        if updated == [int(p) for p in current]:
            return False
        manual = manual.copy()
        manual[cfg.f_profile] = updated
        self.scenario.manual_paths = manual
        uiu.report(tr('The profiles of the forced routes follow the OD profiles.'))
        return True

    def _profiles_changed(self):
        """Profiles or their options edited (in the scenario itself): saved; the OD profiles show the undefined
        profiles in red"""
        self.profile_ids.set_demand(self.scenario.demand, self.matrix.subset)
        self.save()

    def _arrivals_changed(self):
        """Departures / arrivals: setting offset_walk_time, shown in the Run tab"""
        self._parent.update_all_tabs(exclude=self)

    def _tables_from_od_nodes(self):
        """Matrix with one row and one column per node of the OD-node layer, blank (button shown while the matrix is
        empty or has no volume); the OD profiles follow (profile 0)"""
        source = self._source(cfg.k_od_nodes)
        layer = self._read(source) if source else None
        if layer is None:
            uiu.show_message(self, tr('The OD-node layer of the scenario is not defined or cannot be read (Scenario '
                                      'tab).'), error=True)
            return
        try:
            nodes = Demand.od_nodes_from_layer(layer, self.scenario.sources.get(cfg.k_od_id_field) or cfg.f_od_id)
            ids = nodes[cfg.f_od_id].tolist()
        except (InputDataError, ValueError) as error:
            uiu.show_message(self, str(error), error=True)
            return
        ids = list(dict.fromkeys(ids))                  # duplicated OD ids: one row and column
        if not ids:
            uiu.show_message(self, tr('The OD-node layer has no OD node.'), error=True)
            return
        self.matrix.remember()
        self.scenario.demand.matrix = pd.DataFrame(np.nan, index=ids, columns=ids)
        self.save()
        self.matrix.set_demand(self.scenario.demand, self.scenario.type, reset=True)
        self._shape_changed()
        uiu.report(tr('Matrix of {count} OD nodes created.').format(count=len(ids)), 'ok')

    # # OD nodes --------------------------------------------------------------------------------
    def _source(self, key):
        source = self.scenario.sources.get(key)
        return ql.absolute_source(source, self.project.layers_folder) if source else None

    @staticmethod
    def _stamp(source):
        """State of the file of a layer source: modification time and size, and size of its pending changes (`-wal`)"""
        path = Path(source.partition('|')[0])
        stat = path.stat()
        wal = Path(f'{path}-wal')
        return stat.st_mtime_ns, stat.st_size, wal.stat().st_size if wal.is_file() else 0

    def _read(self, source):
        """GeoDataFrame of a layer source (read again when its file changed), None if it cannot be read"""
        try:
            modified = self._stamp(source)
            if self._layers.get(source, (None,))[0] != modified:
                self._layers[source] = (modified, read_layer(source))
            return self._layers[source][1]
        except Exception as error:          # noqa: BLE001  any reading error: no check
            log.warning(tr('Layer {layer} not read for the demand checks: {error}').format(layer=source,
                                                                                        error=error))
            return None

    def _update_warnings(self):
        """Origins and destinations not in the OD-node layer, or not connected to the network"""
        demand = self.scenario.demand if self.scenario is not None else None
        messages = []
        if demand is not None and not demand.matrix.empty:
            od_source, network_source = self._source(cfg.k_od_nodes), self._source(cfg.k_network)
            od_nodes = self._read(od_source) if od_source else None
            network = self._read(network_source) if network_source else None
            if od_nodes is None:
                messages.append(tr('The OD-node layer of the scenario is not defined or cannot be read: origins '
                                   'and destinations not checked.'))
            else:
                messages += [message for _, message in checks.check_demand(
                    demand.matrix, od_nodes, network, self.scenario.settings.node_tolerance,
                    self.scenario.sources.get(cfg.k_fields),
                    self.scenario.sources.get(cfg.k_od_id_field) or cfg.f_od_id)]
        self.matrix.set_warnings(messages)

    def _zoom_to(self, od_id):
        """Map centred on an OD node (zoomed in to 1:ZOOM_SCALE at most), flashed; error message or None"""
        source = self._source(cfg.k_od_nodes)
        layer = ql.load_layer(source, uicfg.styles['od_nodes']) if source else None
        if layer is None:
            return tr('The OD-node layer of the scenario is not found.')
        ql.make_visible(layer)
        field = self.scenario.sources.get(cfg.k_od_id_field) or cfg.f_od_id
        request = QgsFeatureRequest().setFilterExpression(f'{QgsExpression.quotedColumnRef(field)} = {int(od_id)}')
        feature = next(layer.getFeatures(request), None)
        if feature is None or not feature.hasGeometry():
            return tr('OD node {id} not found in {layer}.').format(id=od_id, layer=layer.name())
        canvas = self.iface.mapCanvas()
        point = feature.geometry().centroid().asPoint()
        transform = QgsCoordinateTransform(layer.crs(), canvas.mapSettings().destinationCrs(), QgsProject.instance())
        canvas.setCenter(transform.transform(point))
        if canvas.scale() > ZOOM_SCALE:
            canvas.zoomScale(ZOOM_SCALE)
        canvas.refresh()
        canvas.flashFeatureIds(layer, [feature.id()])
        return None

    # # OD nodes added on the map ------------------------------------------------------------
    def _od_layer(self, load=False):
        source = self._source(cfg.k_od_nodes)
        if not source:
            return None
        return ql.load_layer(source, uicfg.styles['od_nodes']) if load else ql.find_layer(source)

    def _od_field(self):
        return self.scenario.sources.get(cfg.k_od_id_field) or cfg.f_od_id

    def _snap_layers(self):
        found = []
        for key in (cfg.k_network, cfg.k_od_nodes):
            source = self._source(key)
            layer = ql.find_layer(source) if source else None
            if layer is not None:
                found.append(layer)
        return found

    def _start_edit(self):
        """The OD nodes in edit mode with the snapping and the + pointer; False (with a message) if it cannot"""
        layer = self._od_layer(load=True)
        if layer is None:
            uiu.show_warning(self, tr('The OD-node layer of the scenario is not found.'))
            return False
        if self.edit.active and self.edit.layer.id() == layer.id():
            self.edit.start(layer, self._snap_layers())
            return True
        with ql.showing():                                      # the OD nodes and the network shown together
            ql.make_visible(layer)
            network = self._source(cfg.k_network)
            if network:
                ql.make_visible(ql.load_layer(network, uicfg.styles['network']))
        if not self.edit.start(layer, self._snap_layers()):
            uiu.show_warning(self, tr('{layer} cannot be edited.').format(layer=layer.name()))
            return False
        index = layer.fields().lookupField(self._od_field())            # the start node: the next free OD id
        try:
            self.spinStartNode.setValue(int(layer.maximumValue(index)) + 1 if index >= 0 else 1)
        except (TypeError, ValueError):
            self.spinStartNode.setValue(1)
        self._parent.iface.setActiveLayer(layer)
        return True

    def _edit_clicked(self, checked):
        """Edit button: the edition started, or given up (once confirmed if nodes were added)"""
        if self.scenario is None:
            return
        if checked:
            if not self._start_edit():
                self.pushEditNodes.setChecked(False)
            return
        if self.edit.layer is not None and self.edit.layer.isModified() and not uiu.ask_yes_no(
                self, tr('Give up the {count} change(s) not saved?').format(count=self._unsaved())):
            self.pushEditNodes.setChecked(True)
            return
        self.edit.stop()

    def _unsaved(self):
        return self.edit.pending

    def _add_node_clicked(self, checked):
        """Add button: a right click on the map adds a node"""
        if self.scenario is None:
            return
        if checked and not self._start_edit():
            self.pushAddNode.setChecked(False)
            return
        self.edit.arm(checked)
        if checked:
            uiu.report(tr('Left click on the map to add a node.'))

    def _node_digitized(self, geometry):
        """A node added at the point clicked (left click): with the next OD id if the box is ticked, else with the attributes table"""
        layer = self.edit.layer
        if layer is None:
            return
        feature = QgsFeature(layer.fields())
        feature.setGeometry(geometry)
        if self.checkIncrementIds.isChecked():
            index = layer.fields().lookupField(self._od_field())
            if index >= 0:
                feature.setAttribute(index, self.spinStartNode.value())
            if not layer.addFeature(feature):
                uiu.report(tr('The node could not be added.'), 'error')
                return
            self.spinStartNode.setValue(self.spinStartNode.value() + 1)
        else:
            feature = self._fill_form(layer, feature)             # the attributes table, as in a QGIS edition
            if feature is None or not layer.addFeature(feature):
                return                                          # (form cancelled)
        layer.triggerRepaint()
        self._show_edit_state()
        uiu.report(tr('Node added ({count} not saved yet).').format(count=self._unsaved()))

    def _fill_form(self, layer, feature):
        """The attributes table of a new feature (as the one of the QGIS tool to add features): the feature filled, None if
        the form was cancelled"""
        context = QgsAttributeEditorContext()
        dialog = QgsAttributeDialog(layer, feature, False, self, True, context)
        dialog.setMode(QgsAttributeEditorContext.AddFeatureMode)
        saved = []
        dialog.attributeForm().featureSaved.connect(saved.append)
        dialog.exec_()
        return QgsFeature(saved[-1]) if saved else None

    def _save_nodes(self):
        """The nodes added saved, the edit mode left; the checks and the styles follow"""
        if not self.edit.active:
            uiu.report(tr('No edition in progress.'), 'warning')
            return
        try:
            with uiu.busy(self, tr('Saving the OD nodes...')):
                count = self.edit.save()
        except OSError as error:
            uiu.report(str(error), 'error')
            uiu.show_warning(self, str(error))
            return
        self._layers.clear()
        self._update_warnings()
        self._update_unconnected()
        shown = self.node_styles.checkedButton()
        if shown is not None:
            self._show_node_attributes(shown, quiet=True)
        uiu.report(tr('{count} nodes added.').format(count=count), 'ok')

    def _show_edit_state(self):
        """Buttons and label following the edition"""
        active = self.edit.active
        for button, checked in ((self.pushEditNodes, active), (self.pushAddNode, self.edit.armed)):
            button.blockSignals(True)
            button.setChecked(checked)
            button.blockSignals(False)
        self.pushSaveNodes.setEnabled(active)
        self.pushSaveNodes.setStyleSheet(SAVE_UNSAVED if active and self.edit.pending else '')      # red: not saved
        self.labelEditNodes.setText(tr('Editing {layer}: {changes}').format(
            layer=self.edit.layer.name(), changes=self.edit.summary()) if active else '')

    def _update_unconnected(self):
        """Warning box: the OD nodes of the layer that are not connected to a connector section of the network"""
        ids = []
        if self.scenario is not None:
            od_source, network_source = self._source(cfg.k_od_nodes), self._source(cfg.k_network)
            if od_source and network_source:
                state = (self.scenario.name, self._stamp_or_none(od_source), self._stamp_or_none(network_source),
                         self.scenario.settings.node_tolerance)
                if self._unconnected[0] != state:
                    od_nodes, network = self._read(od_source), self._read(network_source)
                    found = checks.unconnected_od_ids(od_nodes, network, self.scenario.settings.node_tolerance,
                                                      self.scenario.sources.get(cfg.k_fields), self._od_field()) \
                        if od_nodes is not None and network is not None else set()
                    self._unconnected = (state, sorted(found))
                ids = self._unconnected[1]
        shown = ', '.join(str(i) for i in ids[:40]) + (' ...' if len(ids) > 40 else '')
        self.labelUnconnected.setText(tr('⚠ {count} OD node(s) not connected to a connector section of the network: '
                                         '{ids}').format(count=len(ids), ids=shown))
        self.frameUnconnected.setVisible(bool(ids))

    def _stamp_or_none(self, source):
        try:
            return self._stamp(source)
        except OSError:
            return None

    # # Checks and refresh ---------------------------------------------------------------------
    def _show_checks(self):
        """Profiles used by the OD pairs but not defined, or defined but not used (Profiles and OD profiles tabs)"""
        self.profiles.update_warnings()
        self.profile_ids.update_warnings()

    def _show_profile_ids(self):
        """OD profiles: those of the origins and destinations shown in the matrix when it is shown as a subset"""
        subset = self.matrix.subset
        self.profile_ids.set_demand(self.scenario.demand, subset, tr(
            'Large matrix: OD profiles of the origins and destinations shown in the OD matrix tab.') if subset else '')

    def _reset_ui(self):
        self.frameUnconnected.hide()
        self.matrix.set_demand(None, cfg.k_ped, reset=True)
        self.matrix.set_warnings([])
        self.profile_ids.set_demand(None)
        self.profiles.set_scenario(None)
        self._shown_for = None

    def refresh_ui(self):
        """Shows the demand tables of the scenario"""
        super().refresh_ui()
        if self.scenario is None:
            return
        demand = self.scenario.demand
        other = self._shown_for != self.scenario.name
        if other and self.edit.active:                  # another scenario: its edition cannot go on
            uiu.report(tr('Edition of {layer} stopped: {count} change(s) not saved.').format(
                layer=self.edit.layer.name(), count=self._unsaved()), 'warning')
            self.edit.stop()
        self._shown_for = self.scenario.name
        self.matrix.set_demand(demand, self.scenario.type, reset=other)
        self.profiles.set_scenario(self.scenario)       # first: profile 0 made ASAP if needed (OD profiles follow)
        self._show_profile_ids()
        if other:                                       # another scenario: no node style chosen yet, no history
            self.matrix.clear_history()
            self.profile_ids.clear_history()
            self.node_styles.setExclusive(False)
            for button in self.node_styles.buttons():
                button.setChecked(False)
            self.node_styles.setExclusive(True)
        self._show_checks()
        self._update_warnings()
        self._update_unconnected()
        self._show_edit_state()
