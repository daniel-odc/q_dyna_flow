# -*- coding: utf-8 -*-
"""
/***************************************************************************
 Q Dyna Flow
 UI Static and Dynamic behaviour tabs: speed / density and flow / density curves
                              -------------------
    Project     :   QDynaFlow
    Version     :   0.1
    Date        :   2026-09-30
    Author      :   OpenDC
    Email       :   dmarin@open-dc.com
 ***************************************************************************/
"""
import pandas as pd
from qgis.PyQt.QtGui import QIcon

from .engine import config as cfg, FlowDensityCurves, SpeedCurves, units
from .table_editor import TableEditor
from .tab_00_base import TabBase
from .translation import tr
from . import zDeclarations as zd
from . import ui_utils as uiu

# # New flow / density curve: no reduction up to 0.4 ppl/m2, stopped at 5 ppl/m2
DEFAULT_FLOW_DENSITY = pd.DataFrame([[1.0, 1.0], [1.0, 1.0], [0.0, 0.0]], index=[0.0, 0.4, 5.0], columns=[0.0, 1.0])
# # Titles of the tables, with the density unit of the scenario type
SPEED_TITLE = tr('Share of the free speed kept as a function of the static density (rows, {unit}), one column per '
                 'section type. Types without curve keep their speed.')
FLOW_TITLE = tr('Factor applied to the flow and the speed as a function of the density (rows, {unit}) and of the '
                'share of people walking in the direction (columns, 0 to 1). Used with "Speeds and flow rates '
                'depending on the density" (Run tab, dynamic settings).')


class TabStaticBehaviour(TabBase):
    """
    Static behaviour tab (advanced module): speed / density curves of the route choice
    :param parent: main UI logic (`UiLogic`)
    """
    UI_FILE = 'tab_05_static_behaviour.ui'

    def __init__(self, parent=None):
        super().__init__(parent)

        # # UI widgets:
        self.speed = TableEditor(title=SPEED_TITLE)
        self.layoutSpeed.addWidget(self.speed)

        # # Connect to actions:
        self.speed.changed.connect(self._update_speed)

    def _update_speed(self):
        table = self.speed.frame(float, int)
        self.scenario.speed_curves = SpeedCurves(table) if not table.empty else None
        self.save()

    def _reset_ui(self):
        self.speed.set_frame(None)

    def refresh_ui(self):
        """Shows the speed / density curves of the scenario"""
        super().refresh_ui()
        if self.scenario is None:
            return
        self.speed.labelTitle.setText(SPEED_TITLE.format(unit=units.unit_text(cfg.f_density, self.scenario.type)))
        curves = self.scenario.speed_curves
        self.speed.set_frame(curves.table.rename_axis(tr('density \\ type')) if curves is not None else None)


class TabDynamicBehaviour(TabBase):
    """
    Dynamic behaviour tab (advanced module): flow / density curves of the dynamic assignment, one per section type
    :param parent: main UI logic (`UiLogic`)
    """
    UI_FILE = 'tab_05_dynamic_behaviour.ui'

    def __init__(self, parent=None):
        super().__init__(parent)

        # # UI widgets:
        self.flow = TableEditor(title=FLOW_TITLE)
        self.layoutFlow.addWidget(self.flow)
        self.pushAddType.setIcon(QIcon(zd.icons['add']))
        self.pushRemoveType.setIcon(QIcon(zd.icons['remove']))

        # # Connect to actions:
        self.flow.changed.connect(self._update_flow)
        self.comboType.currentTextChanged.connect(self._show_flow_type)
        self.pushAddType.clicked.connect(self._add_type)
        self.pushRemoveType.clicked.connect(self._remove_type)

    @property
    def _tables(self):
        curves = self.scenario.flow_density
        return curves.tables if curves is not None else {}

    def _update_flow(self):
        section_type = self.comboType.currentText()
        if not section_type:
            return
        tables = dict(self._tables)
        tables[int(section_type)] = self.flow.frame(float, float)
        self.scenario.flow_density = FlowDensityCurves(tables)
        self.save()

    def _show_flow_type(self, section_type):
        self.flow.set_frame(self._tables[int(section_type)].rename_axis(tr('density \\ share'))
                            if section_type else None)

    def _add_type(self):
        text = uiu.ask_text(self, tr('Flow / density curve'), tr('Section type (TYPE field):'))
        if not text or not text.isdigit():
            return
        tables = dict(self._tables)
        tables.setdefault(int(text), DEFAULT_FLOW_DENSITY.copy())
        self.scenario.flow_density = FlowDensityCurves(tables)
        self.save()
        self.refresh_ui(select=text)

    def _remove_type(self):
        section_type = self.comboType.currentText()
        if section_type and uiu.ask_yes_no(self, tr('Remove the flow / density curve of the type {type}?').format(
                type=section_type)):
            tables = {t: table for t, table in self._tables.items() if t != int(section_type)}
            self.scenario.flow_density = FlowDensityCurves(tables) if tables else None
            self.save()
            self.refresh_ui()

    def _reset_ui(self):
        self.comboType.clear()
        self.flow.set_frame(None)

    def refresh_ui(self, select=None):
        """Shows the flow / density curves of the scenario"""
        super().refresh_ui()
        if self.scenario is None:
            return
        self.flow.labelTitle.setText(FLOW_TITLE.format(unit=units.unit_text(cfg.f_density, self.scenario.type)))
        current = select or self.comboType.currentText()
        self.comboType.blockSignals(True)
        self.comboType.clear()
        self.comboType.addItems([str(t) for t in sorted(self._tables)])
        self.comboType.setCurrentText(current)
        self.comboType.blockSignals(False)
        self._show_flow_type(self.comboType.currentText())
