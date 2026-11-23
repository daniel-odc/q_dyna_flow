# -*- coding: utf-8 -*-
"""
/***************************************************************************
 Q Dyna Flow
 UI Static and Dynamic behaviour tabs: speed / density and flow / density curves (buttons, chart, table)
                              -------------------
    Project     :   QDynaFlow
    Version     :   0.1
    Date        :   2026-09-30
    Author      :   OpenDC
    Email       :   dmarin@open-dc.com
 ***************************************************************************/
"""
import re
from pathlib import Path

import pandas as pd
import pyogrio
from qgis.PyQt.QtGui import QIcon
from qgis.PyQt.QtWidgets import QButtonGroup, QRadioButton

from .curves_widgets import CurveChart
from ...engine import config as cfg, curves, FlowDensityCurves, SpeedCurves, units
from ...engine.network import find_column
from ...help_dialog import HelpDialog
from .table_editor import TableEditor
from ...tab_base import TabBase
from ...translation import tr
from ... import qgis_layers as ql
from ... import ui_config as uicfg
from ... import ui_utils as uiu

# # Titles of the tables, with the density unit of the scenario type
SPEED_TITLE = tr('Share of the free speed kept as a function of the static density (rows, {unit}), one column per '
                 'section type. Types without curve keep their speed.')
FLOW_TITLE = tr('Factor applied to the flow and the speed as a function of the density (rows, {unit}) and of the '
                'share of the people walking the other way (columns, %: 0 = one direction only, 50 = as many people '
                'each way). Used with "Speeds and flow rates depending on the density" (Run tab, dynamic settings).')


FLOW_TITLE_CARS = tr('Factor applied to the flow and the speed as a function of the density (rows, {unit}), one column per '
                     'road type. The links are one way: no opposite flow. Used with "Speeds and flow rates depending '
                     'on the density" (Run tab, dynamic settings).')


def network_types(scenario, layers_folder):
    """Section types of the links of the network of the scenario, connectors and ignored links (status) left out
    (None if the network cannot be read)"""
    network = scenario.network
    if network is not None:
        return {int(t) for t in network.sections.loc[~network.is_connector(), cfg.f_type]}
    source = scenario.sources.get(cfg.k_network)
    if not source:
        return None
    path, _, layer = ql.absolute_source(source, layers_folder).partition('|layername=')
    try:
        fields = [f for f in pyogrio.read_info(path, layer=layer.split('|')[0] or None)['fields']]
        mapping = scenario.sources.get(cfg.k_fields) or {}
        type_field = find_column(fields, mapping.get(cfg.f_type) or cfg.f_type)
        status_field = find_column(fields, mapping.get(cfg.f_status) or cfg.f_status)
        if type_field is None:
            return None
        columns = [type_field] + ([status_field] if status_field else [])
        frame = pyogrio.read_dataframe(path, layer=layer.split('|')[0] or None, columns=columns, read_geometry=False)
    except (pyogrio.errors.DataSourceError, pyogrio.errors.DataLayerError, ValueError, OSError):
        return None
    if status_field:
        frame = frame[frame[status_field].isna() | (frame[status_field].astype(str).str.strip() == '')]
    types = pd.to_numeric(frame[type_field], errors='coerce').dropna().astype(int)
    return {int(t) for t in types if t != cfg.CONNECTOR_TYPE}


def clean(table):
    """Table of a curve as the engine needs it: rows (densities) in increasing order without duplicates, columns without
    duplicates (the last of the rows or columns with the same label wins)"""
    table = table.loc[~table.index.duplicated(keep='last')].sort_index()
    return table.loc[:, ~table.columns.duplicated(keep='last')].sort_index(axis=1)


def uncovered_message(text, types, covered):
    """`text` with the section types of the network that have no curve ('' if they all have one)"""
    missing = sorted(t for t in (types or ()) if t not in set(covered))
    return text.format(types=', '.join(map(str, missing))) if missing else ''


class _CurvesTab(TabBase):
    """Behaviour of the two tabs: the row of buttons (default, import, export, help), the warning, the chart of the
    curves and the table of their values"""

    def _setup_curves_ui(self, title, help_topic, help_title):
        self.chart = CurveChart()
        self.layoutChart.addWidget(self.chart)
        self.table = TableEditor(title=title, locked=True)    # the values only: curves loaded with Default / Import
        self.table.pushImport.hide()                    # the buttons of the tab import / export the curves
        self.table.pushExport.hide()
        self.layoutTable.addWidget(self.table)
        self.pushImport.setIcon(QIcon(uicfg.icons['import']))
        self.pushExport.setIcon(QIcon(uicfg.icons['export']))
        self.toolHelp.setIcon(QIcon(uicfg.icons['help']))
        self.toolHelp.clicked.connect(lambda: HelpDialog.show_topic(self, help_topic, help_title))
        self.labelWarning.hide()

    def _warn(self, text):
        self.labelWarning.setText(f'⚠ {text}' if text else '')
        self.labelWarning.setVisible(bool(text))

    def _types(self):
        """Section types of the network of the scenario (None: unknown)"""
        return network_types(self.scenario, self.project.layers_folder) if self.scenario.sources.get(cfg.k_network) \
            else None

    def _type_names(self):
        return {t: f'{t} - {name}' for t, name in uicfg.link_types(self.scenario.type).items()}

    def _read(self, column_type=float):
        """Table of the csv file chosen by the user (None: cancelled or not readable)"""
        path = uiu.select_file(self, tr('Import a csv file'), uicfg.files_filters['csv'])
        if not path:
            return None
        try:
            return curves.read_grid(path, float, column_type)
        except (ValueError, OSError, pd.errors.ParserError, pd.errors.EmptyDataError) as error:
            uiu.report(tr('{path} not read: {error}').format(path=path, error=error), 'error')
            return None


class TabStaticBehaviour(_CurvesTab):
    """
    Static behaviour tab (advanced module): speed / density curves of the route choice, one per section type
    :param parent: main UI logic (`UiLogic`)
    """
    UI_FILE = 'tab_static_behaviour.ui'

    def __init__(self, parent=None):
        super().__init__(parent)

        # # UI widgets:
        self._setup_curves_ui(SPEED_TITLE, 'static_behaviour', tr('Static behaviour'))

        # # Connect to actions:
        self.table.changed.connect(self._update_speed)
        self.pushDefault.clicked.connect(self._default)
        self.pushImport.clicked.connect(self._import)
        self.pushExport.clicked.connect(self._export)

    @property
    def _speed(self):
        curves_ = self.scenario.speed_curves
        return curves_.table if curves_ is not None else None

    def _set_speed(self, table):
        self.scenario.speed_curves = SpeedCurves(table) if table is not None and not table.empty else None
        self.save()
        self.refresh_ui()

    def _update_speed(self):
        table = self.table.frame(float, int)
        self.scenario.speed_curves = SpeedCurves(clean(table)) if not table.empty else None
        self.save()
        self._show_chart_and_warning()

    def _default(self):
        """The curves of the scenario type (templates/curves), once confirmed if there are curves"""
        table = curves.default_speed_table(self.scenario.type)
        if table is None:
            uiu.report(tr('No default curves for this scenario type.'), 'warning')
            return
        if self._speed is not None and not uiu.ask_yes_no(self, tr('Replace the curves with the default ones?')):
            return
        self._set_speed(table)

    def _import(self):
        table = self._read()
        if table is None:
            return
        table.columns = table.columns.astype(int)
        self._set_speed(clean(table))
        uiu.report(tr('{count} curves imported.').format(count=len(table.columns)), 'ok')

    def _export(self):
        if self._speed is None:
            uiu.show_warning(self, tr('No curve to export.'))
            return
        path = uiu.select_file(self, tr('Export as a csv file'), uicfg.files_filters['csv'], save=True)
        if path:
            self._speed.to_csv(path, index_label='')

    def _show_chart_and_warning(self):
        table = self._speed
        self.chart.plot_static(table, units.unit_text(cfg.f_density, self.scenario.type), self._type_names())
        covered = table.columns if table is not None else ()
        self._warn(uncovered_message(tr('Section types of the network without curve (their speed is not reduced): '
                                        '{types}.'), self._types(), covered))

    def _reset_ui(self):
        self.table.set_frame(None)
        self.chart.message('')
        self._warn('')

    def refresh_ui(self):
        """Shows the speed / density curves of the scenario"""
        super().refresh_ui()
        if self.scenario is None:
            return
        self.table.labelTitle.setText(SPEED_TITLE.format(unit=units.unit_text(cfg.f_density, self.scenario.type)))
        table = self._speed
        self.table.set_frame(table.rename_axis(tr('density \\ type')) if table is not None else None)
        self._show_chart_and_warning()


class TabDynamicBehaviour(_CurvesTab):
    """
    Dynamic behaviour tab (advanced module): flow / density curves of the dynamic assignment
    * pedestrians: one curve per section type, a factor as a function of the density and of the share of opposite flow
      (the people walking the other way: 0 % one direction only, 50 % as many people each way); the section type
      shown is chosen with radio buttons;
    * cars: the links are one way, no opposite flow: one column (curve) per road type, as the static curves.
    :param parent: main UI logic (`UiLogic`)
    """
    UI_FILE = 'tab_dynamic_behaviour.ui'

    def __init__(self, parent=None):
        super().__init__(parent)

        # # UI widgets:
        self._setup_curves_ui(FLOW_TITLE, 'dynamic_behaviour', tr('Dynamic behaviour'))
        self.flow = self.table
        self.type_buttons = QButtonGroup(self)          # radio buttons of the section types
        self._type = ''                                 # section type shown ('' if none)

        # # Connect to actions:
        self.flow.changed.connect(self._update_flow)
        self.type_buttons.buttonClicked.connect(lambda button: self._select_type(button.property('type')))
        self.pushDefault.clicked.connect(self._default)
        self.pushImport.clicked.connect(self._import)
        self.pushExport.clicked.connect(self._export)

    @property
    def _tables(self):
        curves_ = self.scenario.flow_density
        return curves_.tables if curves_ is not None else {}

    @property
    def _cars(self):
        """Cars scenario: one way links, no opposite flow, one column per road type"""
        return units.base_type(self.scenario.type) == cfg.k_cars

    def _columns(self):
        """Cars: the table of the curves (one column per road type), None without curve"""
        return curves.cars_tables_to_columns(self._tables) if self._tables else None

    def _set_tables(self, tables, select=None):
        self.scenario.flow_density = FlowDensityCurves(tables) if tables else None
        self.save()
        self.refresh_ui(select=select)

    def _update_flow(self):
        if self._cars:
            self._update_cars()
            return
        section_type = self._type
        if not section_type:
            return
        shown = self.flow.frame(float, float)
        shares = curves.from_opposite_flows(shown.loc[:, (shown.columns >= 0) & (shown.columns <= 100)]) \
            if not shown.empty else shown
        shares = clean(shares)
        if shares.shape[0] < 2 or shares.shape[1] < 2:        # (two densities and two shares at least)
            self._warn(tr('A curve needs two densities (rows) and two shares of opposite flow (columns): not '
                          'applied.'))
            return
        tables = dict(self._tables)
        tables[int(section_type)] = shares
        self._apply(tables)

    def _update_cars(self):
        table = clean(self.flow.frame(float, int))
        if table.shape[0] < 2 or table.shape[1] < 1:
            self._warn(tr('A curve needs two densities (rows): not applied.'))
            return
        self._apply(curves.cars_columns_to_tables(table))

    def _apply(self, tables):
        try:
            self.scenario.flow_density = FlowDensityCurves(tables)
        except ValueError as error:
            self._warn(tr('Curve not applied: {error}').format(error=error))
            return
        self.save()
        self._show_chart_and_warning()

    def _select_type(self, section_type):
        """Pedestrians: curve of a section type shown (chart and table)"""
        self._type = section_type
        table = self._tables.get(int(section_type)) if section_type else None
        self.flow.set_frame(curves.to_opposite_flows(table).rename_axis(tr('density \\ opposite flows (%)'))
                            if table is not None else None)
        self._show_chart_and_warning()

    def _show_chart_and_warning(self):
        unit = units.unit_text(cfg.f_density, self.scenario.type)
        if self._cars:
            table = self._columns()
            self.chart.plot_static(table, unit, self._type_names(), ylabel=tr('Factor on speed and flow'))
            covered = table.columns if table is not None else ()
        else:
            section_type = self._type
            table = self._tables.get(int(section_type)) if section_type else None
            self.chart.plot_dynamic(curves.to_opposite_flows(table) if table is not None else None, unit,
                                    self._type_names().get(int(section_type), section_type) if section_type else '')
            covered = self._tables
        self._warn(uncovered_message(tr('Section types of the network without curve (constant speed and flow '
                                        'rate): {types}.'), self._types(), covered))

    def _default(self):
        """The curves of the scenario type (templates/curves) for all the section types, once confirmed if there
        are curves"""
        tables = curves.default_flow_density_tables(self.scenario.type)
        if not tables:
            uiu.report(tr('No default curves for this scenario type.'), 'warning')
            return
        if self._tables and not uiu.ask_yes_no(self, tr('Replace the curves with the default ones?')):
            return
        self._set_tables(tables, select=str(min(tables)))

    def _import(self):
        """Cars: the curves of a csv file, the densities in the first column and one column per road type.
        Pedestrians: csv files (several at once), the shares of the direction (0 to 1) in the columns; the section
        type is the number after `type_` in the name of the file (`flow_density_type_2.csv`), else the one shown,
        else asked"""
        if self._cars:
            table = self._read(int)
            if table is not None:
                self._set_tables(curves.cars_columns_to_tables(clean(table)))
                uiu.report(tr('{count} curves imported.').format(count=len(table.columns)), 'ok')
            return
        paths = uiu.select_files(self, tr('Import csv files'), uicfg.files_filters['csv'])
        if not paths:
            return
        tables, done = dict(self._tables), []
        for path in paths:
            found = re.search(r'type_(\d+)', Path(path).stem)
            section_type = found.group(1) if found else self._type or (
                uiu.ask_text(self, tr('Flow / density curve'), tr('Section type (TYPE field):'))
                if len(paths) == 1 else None)
            if not section_type or not section_type.isdigit():
                uiu.report(tr('{path}: section type not found (name the file flow_density_type_<type>.csv).').format(
                    path=Path(path).name), 'warning')
                continue
            try:
                tables[int(section_type)] = clean(curves.read_grid(path))
            except (ValueError, OSError, pd.errors.ParserError, pd.errors.EmptyDataError) as error:
                uiu.report(tr('{path} not read: {error}').format(path=path, error=error), 'error')
                continue
            done.append(section_type)
        if done:
            self._set_tables(tables, select=done[0])
            uiu.report(tr('Curves of the section types {types} imported.').format(types=', '.join(done)), 'ok')

    def _export(self):
        if not self._tables:
            uiu.show_warning(self, tr('No curve to export.'))
            return
        path = uiu.select_file(self, tr('Export as a csv file'), uicfg.files_filters['csv'], save=True)
        if not path:
            return
        if self._cars:
            self._columns().to_csv(path, index_label='')
        elif self._type:
            self._tables[int(self._type)].to_csv(path, index_label='')

    def _reset_ui(self):
        self._clear_types()
        self.flow.set_frame(None)
        self.chart.message('')
        self._warn('')

    def _clear_types(self):
        for button in list(self.type_buttons.buttons()):
            self.type_buttons.removeButton(button)
            self.layoutTypeButtons.removeWidget(button)
            button.hide()
            button.deleteLater()
        self._type = ''

    def _fill_types(self, select=None):
        """One radio button per section type of the network or of the curves (greyed when there is no curve: use
        Default or Import), the section type shown selected"""
        types = sorted({*self._tables, *(self._types() or ())})
        names = self._type_names()
        wanted = select or self._type
        self._clear_types()
        layout = self.layoutTypeButtons
        chosen = None
        for index, section_type in enumerate(types):
            button = QRadioButton(names.get(section_type, str(section_type)))
            button.setProperty('type', str(section_type))
            has_curve = section_type in self._tables
            button.setEnabled(has_curve)
            if not has_curve:
                button.setToolTip(tr('No curve for this section type: use Default or Import.'))
            self.type_buttons.addButton(button)
            layout.addWidget(button, index // 3, index % 3)
            if has_curve and (chosen is None or str(section_type) == wanted):
                chosen = button
        if chosen is not None:
            chosen.setChecked(True)
        self._select_type(chosen.property('type') if chosen is not None else '')

    def refresh_ui(self, select=None):
        """Shows the flow / density curves of the scenario"""
        super().refresh_ui()
        if self.scenario is None:
            return
        unit = units.unit_text(cfg.f_density, self.scenario.type)
        self.label_1.setVisible(not self._cars)                 # (the radio buttons of the section types: not for cars)
        if self._cars:
            self.flow.labelTitle.setText(FLOW_TITLE_CARS.format(unit=unit))
            self._clear_types()
            table = self._columns()
            self.flow.set_frame(table.rename_axis(tr('density \\ type')) if table is not None else None)
            self._show_chart_and_warning()
        else:
            self.flow.labelTitle.setText(FLOW_TITLE.format(unit=unit))
            self._fill_types(select)
