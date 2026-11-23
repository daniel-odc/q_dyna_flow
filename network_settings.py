# -*- coding: utf-8 -*-
"""
/***************************************************************************
 Q Dyna Flow
 "Network settings" dialog (menu Settings): link types of the scenario types
                              -------------------
    Project     :   QDynaFlow
    Version     :   0.1
    Date        :   2026-11-23
    Author      :   OpenDC
    Email       :   dmarin@open-dc.com
 ***************************************************************************/

One tab per scenario type (cars, pedestrians): the link types and their description, and the means to add a type, new
or copied from another (its default values and its curves). Applied to the user settings (new projects) and to the
project open (its file and its scenarios): see engine/link_types.py.
"""
import copy
from os.path import join

from qgis.PyQt import uic, QtWidgets
from qgis.PyQt.QtCore import Qt
from qgis.PyQt.QtGui import QBrush, QColor, QIcon

from .engine import config as cfg, link_types, units
from .modules.network.tab import DECIMALS, FIELD_DECIMALS, NO_DEFAULT_FIELDS, PROPERTY_FIELDS
from . import ui_config as uicfg
from . import ui_utils as uiu
from .translation import tr

UI_PATH = join(uicfg.path_ui, 'network_settings.ui')
SOURCE_ROLE = Qt.UserRole + 1           # new rows: link type copied (None: raw new type)
NEW_ROLE = Qt.UserRole + 2              # True on the type cell of the new rows
DEFAULTS_ROLE = Qt.UserRole + 3         # new rows: default values set by the user (None: those of the source)
NEW_COLOR = QColor(255, 244, 214, 120)


class InvalidTypes(ValueError):
    """The types of a page are not valid (`row`: row to select)"""

    def __init__(self, message, row=None):
        super().__init__(message)
        self.row = row


class DefaultsDialog(QtWidgets.QDialog):
    """Default values of a link type (speed...): the table of the Add links frame, without the fields that have no
    default value; the link type is shown, not editable"""

    def __init__(self, base, code, label, values, parent=None):
        super().__init__(parent)
        self.setWindowTitle(tr('Default values'))
        self.base = base
        layout = QtWidgets.QVBoxLayout(self)
        fields = [f for f in PROPERTY_FIELDS if f in cfg.SECTION_FIELDS[base] and f not in NO_DEFAULT_FIELDS]
        self.table = QtWidgets.QTableWidget(1, len(fields) + 1)
        self.widgets = {}
        header = QtWidgets.QTableWidgetItem(uicfg.field_label(cfg.f_type))
        header.setToolTip(uicfg.field_tooltip(cfg.f_type, base))
        self.table.setHorizontalHeaderItem(0, header)
        item = QtWidgets.QTableWidgetItem(f'{code} - {label}' if label else str(code))
        item.setFlags(Qt.ItemIsEnabled)                     # the link type cannot be edited here
        self.table.setItem(0, 0, item)
        for column, field in enumerate(fields, 1):
            header = QtWidgets.QTableWidgetItem(uicfg.field_label(field))
            header.setToolTip(uicfg.field_tooltip(field, base))
            self.table.setHorizontalHeaderItem(column, header)
            decimals = 0 if cfg.FIELD_TYPES.get(field) is int else FIELD_DECIMALS.get(field, DECIMALS)
            if isinstance(decimals, dict):
                decimals = decimals.get(base, DECIMALS)
            widget = uiu.value_widget(cfg.FIELD_TYPES.get(field, str), (values or {}).get(field), decimals)
            widget.setToolTip(uicfg.field_tooltip(field, base))
            self.table.setCellWidget(0, column, widget)
            self.widgets[field] = widget
        self.table.verticalHeader().setVisible(False)
        self.table.setSelectionMode(QtWidgets.QAbstractItemView.NoSelection)
        self.table.resizeColumnsToContents()
        self.table.setFixedHeight(self.table.horizontalHeader().height() + self.table.rowHeight(0) + 8)
        self.table.setVerticalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        layout.addWidget(self.table)
        buttons = QtWidgets.QDialogButtonBox(QtWidgets.QDialogButtonBox.Ok | QtWidgets.QDialogButtonBox.Cancel)
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)
        uiu.cancel_icons(self)
        self.resize(min(self.table.horizontalHeader().length() + 60, 900), self.sizeHint().height())

    def values(self):
        """{field: value} of the fields filled"""
        values = {f: uiu.widget_value(w) for f, w in self.widgets.items()}
        return {f: v for f, v in values.items() if v is not None}


class TypesPage(QtWidgets.QWidget):
    """Link types of a scenario type: table (type, description), and the button adding a type (raw or copy)"""

    def __init__(self, base, parent=None):
        super().__init__(parent)
        self.base = base
        self.types = link_types.link_types(base)            # before the changes
        layout = QtWidgets.QVBoxLayout(self)
        self.deleted = []                                   # types deleted (applied with Apply)
        self.defaults = {}                                  # {type: default values} set by the user
        self.table = QtWidgets.QTableWidget(0, 4)
        self.table.setHorizontalHeaderLabels([uicfg.field_label(cfg.f_type), tr('Description'), tr('Delete'),
                                              tr('Default values')])
        self.table.verticalHeader().setVisible(False)
        self.table.horizontalHeader().setSectionResizeMode(1, QtWidgets.QHeaderView.Stretch)
        self.table.setSelectionBehavior(QtWidgets.QAbstractItemView.SelectRows)
        layout.addWidget(self.table)

        row = QtWidgets.QHBoxLayout()
        self.pushAdd = QtWidgets.QToolButton()
        self.pushAdd.setIcon(QIcon(uicfg.icons['add']))
        self.pushAdd.setToolTip(tr('Add a link type: a new row where the type and the description are to be set'))
        self.radioRaw = QtWidgets.QRadioButton(tr('Raw new type'))
        self.radioRaw.setToolTip(tr('The new type gets the default values of the plugin and curves with a ratio of 1 '
                                    '(no effect of the density)'))
        self.radioCopy = QtWidgets.QRadioButton(tr('Copy from type'))
        self.radioCopy.setToolTip(tr('The new type gets the default values and the curves of the type chosen'))
        self.comboCopy = QtWidgets.QComboBox()
        self.radioRaw.setChecked(True)
        for widget in (self.pushAdd, self.radioRaw, self.radioCopy, self.comboCopy):
            row.addWidget(widget)
        row.addStretch(1)
        layout.addLayout(row)

        self.fill()
        self.radioCopy.toggled.connect(self.comboCopy.setEnabled)
        self.comboCopy.setEnabled(False)
        self.pushAdd.clicked.connect(self.add_row)

    def fill(self):
        self.table.setRowCount(0)
        self.comboCopy.clear()
        for code, name in self.types.items():
            row = self.table.rowCount()
            self.table.insertRow(row)
            number = QtWidgets.QTableWidgetItem(str(code))
            number.setFlags(Qt.ItemIsEnabled | Qt.ItemIsSelectable)
            self.table.setItem(row, 0, number)
            self.table.setItem(row, 1, QtWidgets.QTableWidgetItem(tr(name)))
            self._add_delete_button(row, code != cfg.CONNECTOR_TYPE)
            self._add_defaults_button(row)
            if code != cfg.CONNECTOR_TYPE:
                self.comboCopy.addItem(f'{code} - {tr(name)}', code)
        self.table.resizeColumnToContents(0)
        self.table.resizeColumnToContents(2)
        self.table.resizeColumnToContents(3)

    def _add_defaults_button(self, row):
        """The button opening the default values of the type of a row"""
        button = QtWidgets.QToolButton()
        button.setIcon(QIcon(uicfg.icons['settings']))
        button.setToolTip(tr('Default values of the link type (speed...)'))
        button.clicked.connect(self._defaults_clicked)
        self.table.setCellWidget(row, 3, button)

    def _row_of(self, widget, column):
        return next((r for r in range(self.table.rowCount()) if self.table.cellWidget(r, column) is widget), -1)

    def _defaults_clicked(self):
        """Opens the default values of the type of the row; kept when accepted (saved with Apply)"""
        row = self._row_of(self.sender(), 3)
        if row < 0:
            return
        number, description = self.table.item(row, 0), self.table.item(row, 1)
        new = bool(number.data(NEW_ROLE))
        if new:
            text = number.text().strip()
            code = int(text) if text.isdigit() else None
            values = number.data(DEFAULTS_ROLE)
            if values is None:
                source = number.data(SOURCE_ROLE)
                values = link_types.default_values(self.base).get(
                    source if source is not None else cfg.DEFAULT_LINK_TYPE[self.base], {})
        else:
            code = int(number.text())
            values = self.defaults.get(code, link_types.default_values(self.base).get(code, {}))
        dialog = DefaultsDialog(self.base, code if code is not None else '', description.text().strip(), values, self)
        if dialog.exec_():
            if new:
                number.setData(DEFAULTS_ROLE, dialog.values())
            else:
                self.defaults[code] = dialog.values()

    def _add_delete_button(self, row, enabled=True):
        """The button deleting the type of a row (the connector cannot be deleted)"""
        button = QtWidgets.QToolButton()
        button.setIcon(QIcon(uicfg.icons['remove']))
        button.setEnabled(enabled)
        button.setToolTip(tr('Delete the link type and its curves') if enabled else tr('The connector cannot be deleted'))
        button.clicked.connect(self._delete_clicked)
        self.table.setCellWidget(row, 2, button)

    def _delete_clicked(self):
        """Deletes the row of the button once confirmed (a row added and not applied: at once); the type and its curves
        are deleted when applied"""
        row = self._row_of(self.sender(), 2)
        if row < 0:
            return
        number, description = self.table.item(row, 0), self.table.item(row, 1)
        if not number.data(NEW_ROLE):
            code = int(number.text())
            message = tr('Delete the link type {code} - {name} and its curves (static and dynamic)? The links of this type keep '
                         'their type value. Applied with the Apply button.').format(code=code, name=description.text())
            if not uiu.ask_yes_no(self, message):
                return
            self.deleted.append(code)
            self.defaults.pop(code, None)
            index = self.comboCopy.findData(code)
            if index >= 0:
                self.comboCopy.removeItem(index)
        self.table.removeRow(row)

    def add_row(self):
        """A new row: its type and its description are to be set; the source (raw or copied type) is kept in it"""
        source = self.comboCopy.currentData() if self.radioCopy.isChecked() else None
        row = self.table.rowCount()
        self.table.insertRow(row)
        number = QtWidgets.QTableWidgetItem('')
        number.setData(NEW_ROLE, True)
        number.setData(SOURCE_ROLE, source)
        number.setToolTip(tr('Type to add (a whole number from 1: 0 is the connector)'))
        description = QtWidgets.QTableWidgetItem('')
        for item in (number, description):
            item.setBackground(QBrush(NEW_COLOR))
        self.table.setItem(row, 0, number)
        self.table.setItem(row, 1, description)
        self._add_delete_button(row)
        self._add_defaults_button(row)
        self.table.setCurrentCell(row, 0)
        self.table.editItem(number)

    def values(self):
        """(names {type: name}, additions [(type, copied type or None)], deleted types, default values set
        {type: {field: value}}) of the table; raises `InvalidTypes` if
        there is a duplicate type or description, or a type or description that is not set"""
        names, additions, seen, defaults = {}, [], {}, {}
        for row in range(self.table.rowCount()):
            number, description = self.table.item(row, 0), self.table.item(row, 1)
            text = description.text().strip()
            if number.data(NEW_ROLE):
                try:
                    code = int(number.text().strip())
                except ValueError:
                    raise InvalidTypes(tr('Row {row}: the type must be a whole number.').format(row=row + 1), row)
                if code <= cfg.CONNECTOR_TYPE:
                    raise InvalidTypes(tr('Row {row}: the type must be above {connector} (the connector).').format(
                        row=row + 1, connector=cfg.CONNECTOR_TYPE), row)
                if code in names:
                    raise InvalidTypes(tr('Row {row}: the type {code} is already used.').format(row=row + 1, code=code),
                                       row)
                additions.append((code, number.data(SOURCE_ROLE)))
                if number.data(DEFAULTS_ROLE) is not None:
                    defaults[code] = number.data(DEFAULTS_ROLE)
            else:
                code = int(number.text())
                if code in self.defaults:
                    defaults[code] = self.defaults[code]
                if text == tr(self.types[code]) and link_types.is_builtin(self.base, code):
                    text = self.types[code]                 # name of the plugin: kept as is, translated when shown
            if not text:
                raise InvalidTypes(tr('Row {row}: the description must be set.').format(row=row + 1), row)
            if text.casefold() in seen:
                raise InvalidTypes(tr('Row {row}: the description "{text}" is already used (row {other}).').format(
                    row=row + 1, text=text, other=seen[text.casefold()] + 1), row)
            seen[text.casefold()] = row
            names[code] = text
        return names, additions, list(self.deleted), defaults


class NetworkSettings(QtWidgets.QDialog):
    """
    Network settings: link types of the scenario types
    :param parent: main UI logic (`UiLogic`)
    """
    SCENARIO_TYPES = (cfg.k_cars, cfg.k_ped)

    def __init__(self, parent=None):
        super().__init__(parent.dlg)
        uic.loadUi(UI_PATH, self)
        from . import ui_utils as _uiu
        _uiu.cancel_icons(self)
        self._parent = parent
        self.pages = {}
        for base in self.SCENARIO_TYPES:
            self.pages[base] = TypesPage(base)
            self.tabsTypes.addTab(self.pages[base], QIcon(uicfg.icons['car' if base == cfg.k_cars else 'pedestrian']),
                                  {cfg.k_cars: tr('Cars'), cfg.k_ped: tr('Pedestrians')}[base])
        self.layoutButtons.setStretch(1, 1)                 # Apply on the left, Cancel on the right
        self.pushApply.setIcon(QIcon(uicfg.icons['apply']))
        self.pushApply.clicked.connect(self.apply)
        self.pushCancel.clicked.connect(self.reject)
        user = link_types.user_dir()
        self.labelPath.setText(tr('Saved in:') + f'\n{user}' if user is not None else '')

    def apply(self):
        """Checks the types, saves them (user settings, project) with the curves and default values of the types
        added, and refreshes the tabs"""
        values = {}
        for index, (base, page) in enumerate(self.pages.items()):
            try:
                values[base] = page.values()
            except InvalidTypes as error:
                self.tabsTypes.setCurrentIndex(index)
                if error.row is not None:
                    page.table.selectRow(error.row)
                uiu.show_message(self, str(error), error=True)
                return
        project = self._parent.project
        conf = copy.deepcopy(link_types.config())
        changed = False
        for base, (names, additions, deleted, defaults) in values.items():
            page = self.pages[base]
            changed = changed or bool(additions) or bool(deleted) or bool(defaults) or any(names.get(t) != page.types[t] for t in page.types
                                                                         if t not in deleted)
            link_types.add_to_config(conf, base, names, additions, defaults)
        if not changed:
            self.accept()
            return
        with uiu.busy(self, tr('Saving the link types...')):
            self._save(project, conf, values)
        self.accept()

    def _save(self, project, conf, values):
        """Writes the types (user settings, project), the template curves and the scenarios of the project (their file
        and their curves only)"""
        link_types.write_user(conf)
        roots = [link_types.user_dir() / link_types.CURVES_DIR] if link_types.user_dir() is not None else []
        if project is not None:
            project.link_types = conf
            link_types.set_project(conf, project.folder)
            roots.append(project.folder / link_types.CURVES_DIR)
        affected = set()
        for base, (names, additions, deleted, defaults) in values.items():
            scenarios = [s for s in (project.scenarios.values() if project is not None else ())
                         if units.base_type(s.type) == base]
            for old in deleted:
                for root in roots:
                    link_types.remove_from_templates(root, base, old)
                for scenario in scenarios:
                    link_types.remove_from_scenario(scenario, old)
                    affected.add(scenario.name)
            for new, source in additions:
                for root in roots:
                    link_types.add_to_templates(root, base, new, source)
                for scenario in scenarios:
                    link_types.add_to_scenario(scenario, new, source, defaults.get(new))
                    affected.add(scenario.name)
            for code, values in defaults.items():           # types that were there: their values in the scenarios too
                if code not in dict(additions):
                    for scenario in scenarios:
                        scenario.link_defaults[code] = dict(values)
                        affected.add(scenario.name)
        if project is not None:
            project.save(names=[])
            for name in sorted(affected):
                project.scenarios[name].save(project.scenario_folder(name), curves_only=True)
        self._parent.refresh_ui()
