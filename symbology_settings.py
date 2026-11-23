# -*- coding: utf-8 -*-
"""
/***************************************************************************
 Q Dyna Flow
 "Symbology settings" dialog (menu Settings): map styles of the plugin (user settings, all projects)
                              -------------------
    Project     :   QDynaFlow
    Version     :   0.1
    Date        :   2026-11-04
    Author      :   OpenDC
    Email       :   dmarin@open-dc.com
 ***************************************************************************/
"""
from os.path import join

from qgis.PyQt import uic, QtWidgets

from . import plugin_settings
from . import ui_config as uicfg

UI_PATH = join(uicfg.path_ui, 'symbology_settings.ui')


class SymbologySettings(QtWidgets.QDialog):
    """
    Symbology settings: scale below which the labels of the network attributes are shown (`max_zoom_labels`) and
    whether a layer shown unticks the other layers of the plugin (`untick_other_layers`)
    :param parent: main UI logic (`UiLogic`)
    """

    def __init__(self, parent=None):
        super().__init__(parent.dlg)
        uic.loadUi(UI_PATH, self)
        from . import ui_utils as _uiu
        _uiu.cancel_icons(self)
        self._parent = parent
        self.spinMaxZoomLabels.setValue(int(plugin_settings.get('max_zoom_labels')))
        self.checkUntickOthers.setChecked(bool(plugin_settings.get('untick_other_layers')))

    def accept(self):
        """Saves the settings (user settings); the network attributes shown on the map styled again"""
        if self.spinMaxZoomLabels.value() != plugin_settings.get('max_zoom_labels'):
            plugin_settings.set('max_zoom_labels', self.spinMaxZoomLabels.value())
            self._parent.tabs['network'].restyle_attributes()
        plugin_settings.set('untick_other_layers', self.checkUntickOthers.isChecked())
        super().accept()
