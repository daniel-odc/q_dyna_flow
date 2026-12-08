# -*- coding: utf-8 -*-
"""
/***************************************************************************
 QDynaFlow
 Input layer of a new scenario: a layer of the project, a copy of one, a file imported or a new empty layer
                              -------------------
    Project     :   QDynaFlow
    Version     :   0.1
    Date        :   2026-11-02
    Author      :   OpenDC
    Email       :   dmarin@open-dc.com
 ***************************************************************************/
"""
from os.path import dirname, join

from qgis.PyQt import uic, QtWidgets

from ...engine import config as cfg, InputDataError
from .import_layer_dialog import ImportLayerDialog
from ...translation import tr
from ... import ui_utils as uiu
from ... import ui_config as uicfg

UI_PATH = join(dirname(__file__), 'layer_choice.ui')


class LayerChoice(QtWidgets.QWidget):
    """
    Choice of the network or OD-node layer of a new scenario, among the layers of the project folder (layers/)
    :param kind: cfg.k_network (lines) or cfg.k_od_nodes (points)
    :param options: options proposed (default: all)
    """
    PROJECT, COPY, IMPORT, NEW = 'project', 'copy', 'import', 'new'

    def __init__(self, kind, parent=None, options=(PROJECT, COPY, IMPORT, NEW)):
        super().__init__(parent)
        uic.loadUi(UI_PATH, self)
        uiu.shrink_buttons(self)

        # # Attributes:
        self.kind = kind
        self.project, self.scenario_type = None, cfg.SCENARIO_TYPES[0]
        # #     file to import and its fields, default values, fields dropped (see ImportLayerDialog)
        self.import_source, self.import_fields, self.import_defaults, self.import_drop = None, {}, {}, []
        self.radios = {self.PROJECT: self.radioProject, self.COPY: self.radioCopy, self.IMPORT: self.radioImport,
                       self.NEW: self.radioNew}
        self.options = options
        self._edited = set()                    # name lines the user edited (no longer follow the default name)
        widgets = {self.PROJECT: (self.radioProject, self.comboProject),
                   self.COPY: (self.radioCopy, self.comboCopy, self.labelCopyAs, self.lineCopyName),
                   self.IMPORT: (self.radioImport, self.pushImport, self.lineImportName),
                   self.NEW: (self.radioNew, self.lineNewName)}
        for option, option_widgets in widgets.items():
            for widget in option_widgets:
                widget.setVisible(option in options)

        # # Connect to actions (a value chosen selects its option):
        self.comboProject.activated.connect(lambda: self.radioProject.setChecked(True))
        self.comboCopy.activated.connect(lambda: self.radioCopy.setChecked(True))
        self.lineCopyName.textEdited.connect(lambda: self.radioCopy.setChecked(True))
        self.lineImportName.textEdited.connect(lambda: self.radioImport.setChecked(True))
        self.lineNewName.textEdited.connect(lambda: self.radioNew.setChecked(True))
        for line in (self.lineCopyName, self.lineImportName, self.lineNewName):
            line.textEdited.connect(lambda _text, line=line: self._edited.add(line))
        self.pushImport.clicked.connect(self._import)

    @property
    def choice(self):
        return next(key for key, radio in self.radios.items() if radio.isChecked())

    def reset(self, project, scenario_type, stem, layer=None):
        """
        Options of a new scenario: the layer of the project `layer` if given (copy of a scenario), else a new layer
        :param stem: default name of the new layers
        """
        self.project, self.scenario_type = project, scenario_type
        self.import_source, self.import_fields, self.import_defaults, self.import_drop = None, {}, {}, []
        names = project.layer_names(self.kind)
        for combo in (self.comboProject, self.comboCopy):
            combo.clear()
            combo.addItems(names)
            if layer in names:
                combo.setCurrentText(layer)
        uiu.set_enabled((self.radioProject, self.comboProject, self.radioCopy, self.comboCopy), bool(names),
                        tr('The project has no layer of this kind.'))
        self._edited.clear()
        for line in (self.lineCopyName, self.lineImportName, self.lineNewName):
            line.clear()
        self.set_stem(stem)
        self.labelInfo.clear()
        choice = self.PROJECT if names and (layer in names or self.NEW not in self.options) else self.NEW
        self.radios[choice if choice in self.options else self.options[-1]].setChecked(True)

    def set_stem(self, stem):
        """Default name of the new layers: the text of the name boxes (editable) until the user edits one; erased, a box
        gives the default name"""
        for line in (self.lineCopyName, self.lineImportName, self.lineNewName):
            line.setPlaceholderText(stem)
            if line not in self._edited:
                line.setText(stem)

    def set_type(self, scenario_type):
        """Scenario type changed: a file matched to the fields of the previous type must be imported again"""
        if scenario_type != self.scenario_type and self.import_source is not None:
            self.import_source, self.import_fields, self.import_defaults, self.import_drop = None, {}, {}, []
            self.labelInfo.clear()
            if self.radioImport.isChecked():
                self.radioNew.setChecked(True)
        self.scenario_type = scenario_type

    @staticmethod
    def _name(line):
        return line.text().strip() or line.placeholderText()

    def _import(self):
        dialog = ImportLayerDialog(self.kind, self.scenario_type, self.project, self)
        if dialog.exec_():
            self.import_source, self.import_fields, self.import_defaults, self.import_drop = \
                dialog.source, dialog.fields, dialog.defaults, dialog.drop
            self.radioImport.setChecked(True)
            uiu.set_status(self.labelInfo, tr('File: {file}').format(file=dialog.description), 'ok')

    def check(self):
        """File name of the layer of the scenario (existing or to create); raise InputDataError if not valid"""
        choice = self.choice
        if choice in (self.PROJECT, self.COPY):
            combo = self.comboProject if choice == self.PROJECT else self.comboCopy
            if not combo.currentText():
                raise InputDataError(tr('The project has no layer of this kind: import or create one.'))
            if choice == self.PROJECT:
                return combo.currentText()
        if choice == self.IMPORT and self.import_source is None:
            raise InputDataError(tr('Select the file to import ("Browse...").'))
        line = {self.COPY: self.lineCopyName, self.IMPORT: self.lineImportName, self.NEW: self.lineNewName}[choice]
        return self.project.check_layer_name(self._name(line))

    def apply(self):
        """Creates the layer if needed (copy, import, new); returns its file name"""
        name, choice = self.check(), self.choice
        if choice == self.COPY:
            return self.project.copy_layer(self.comboCopy.currentText(), name)
        if choice == self.IMPORT:
            return self.project.import_layer(self.import_source, name, self.import_fields, self.import_defaults,
                                             self.import_drop)
        if choice == self.NEW:
            return self.project.layer_from_template(self.kind, self.scenario_type, name)
        return name
