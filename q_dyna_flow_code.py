# -*- coding: utf-8 -*-
"""
/***************************************************************************
 Q Dyna Flow code logic
 Main logic implementation
                              -------------------
    Project     :   Template
    Version     :   0.0
    Date        :   2025-02-28
    Author      :   OpenDC
    Email       :   info@open-dc.com
 ***************************************************************************/

"""
import os
# import time
# from os.path import join
# from qgis.PyQt import QtWidgets, uic
# from qgis.PyQt.QtCore import pyqtSignal
# from qgis.PyQt.QtCore import Qt  #, QTimer
from PyQt5.QtGui import QIcon, QPixmap #, QMovie, QColor
from qgis.PyQt.QtWidgets import QMenuBar, QAction, QFileDialog, QVBoxLayout  #, QWidget, QDialog, QVBoxLayout, QLabel #,QSpinBox
# from qgis.PyQt.QtCore import QCoreApplication # QSettings, QCoreApplication, QTranslator, QLocale

# # Import the main window UI dialogs:
from .q_dyna_flow_dialog import QDynaFlowDialog

# # Import external dialogs if applicable:
from .ui_external_widget import UiExternalWidget

from . import zDeclarations as zd

""" ------------------------------------------------------------
    Plugin main logic
------------------------------------------------------------ """

class UiLogic():
    """
    Class having all the logic implemented from the UI
    """

    def __init__(self, iface=None):
        """
        Constructor
        Signals and definitions in `build_ui`
        """
        self.iface = iface
        self.dlg = QDynaFlowDialog()
        self.menu_items = None  # defined in build_ui
        self.ui_external_widget = None

        self.plugin_path = os.path.abspath(__file__)

        # # # Translation: TO MAKE WORK
        # self.translator = None
        #
        # # # Determine user locale (QGIS stores it in settings; fallback to system)
        # settings = QSettings()
        # # # Examples of possible locale strings: "fr_FR", "fr", "en_US"
        # locale = settings.value("locale/userLocale", QLocale.system().name())
        # lang = locale[0:2]  # keep "fr" from "fr_FR"
        #
        # # # Load MyPlugin_<lang>.qm from i18n/
        # i18n_dir = os.path.join(self.plugin_path, "i18n")
        # qm_path = os.path.join(i18n_dir, f"QDynaFlow_{lang}.qm")
        #
        # if os.path.exists(qm_path):
        #     self.translator = QTranslator()
        #     self.translator.load(qm_path)
        #     QCoreApplication.installTranslator(self.translator)

    def _startup_tests(self):
        """
        Test function to be run straight after the dialog is open to avoid wasting time selecting files
        :return:
        """
        # file_path = join(zd.path_plugin, '_notebooks/data_inputs/Mio_4jours_Part1.xlsx')

        self.build_ui()

        # # Do actions:

    def build_ui(self):
        # print('BUILDING UI...')

        # # Set window icon: DOES NOT WORK
        # self.dlg.setWindowIcon(QIcon(zd.icons['cdvia']))
        # self.dlg.setWindowIcon(QIcon(join(path_zd.icons, 'cdvia-50.png')))

        # # Update UI components:
        layout = self.dlg.mainGrid  # Grid layout in

        # # Add menu actions -------------------------------------------------:
        menu_bar = QMenuBar(self.dlg)
        self.menu_items = {
            'File': [
                {'label': 'Open', 'function': self.menu_open_file, 'icon': zd.icons['file']},
                {'label': 'Quit', 'function': self.menu_quit, 'icon': zd.icons['quit']},
            ],
            'Help': [
                {'label': 'Help', 'function': self.menu_help, 'icon': zd.icons['help']},
                {'label': 'Plugin update', 'function': self.menu_update_plugin, 'icon': zd.icons['refresh']},
            ]
        }

        for label, values in self.menu_items.items():
            menu = menu_bar.addMenu(label)
            for actions in values:
                action = QAction(actions['label'], self.dlg)
                action.triggered.connect(actions['function'])
                menu.addAction(action)
                action.setIcon(QIcon(actions['icon']))

        layout.setMenuBar(menu_bar)

        # # Add footer details ------------------------------------------------:
        self.dlg.footerVersion.setText(zd.footer['version'])
        self.dlg.footerAuthor.setText(zd.footer['author'])
        self.dlg.footerIcon.setPixmap(zd.footer['icon'])

        # # Set frame layout to import other UI components  in frame ----------:
        # self.tabX = None  # Initialised with correct widget depending on raw file: ex: UiMain_tabInfo_cl(iface=self.iface, survey=self.survey)
        # self.tab_layout_xxx = QVBoxLayout(self.dlg.tabX)

        # # Connections -------------------------------------------------------:
        self.dlg.pushExternalWidget.clicked.connect(self.show_external_widget)

        return self.dlg

    # def tr(self, text):
    #     # # Qt plural handling: pass n when the string includes %n
    #     return QCoreApplication.translate('QDynaFlow', text)

    def menu_open_file(self):
        """
        Opens raw file
        :return:
        """
        file_path, _ = QFileDialog.getOpenFileName(self.dlg,
                                                   caption='Select file',
                                                   directory='',
                                                   filter=zd.files_filters
                                                   )
        if file_path:
            # # do something:
            pass
        else:
            pass
        pass

    def menu_quit(self):
        """
        Quit UI
        :return:
        """
        print('closing project TO DO...')
        pass

    def menu_help(self):
        """
        Opens help file
        :return:
        """
        print('opening help TO DO...')
        pass

    def menu_update_plugin(self):
        """
        Downloads the latest plugin version
        """
        print('download plugin version TO DO...')
        pass

    def show_external_widget(self):
        """
        Opens an external widget and pass eventually arg to it
        """
        self.ui_external_widget = UiExternalWidget()
        self.ui_external_widget.show()



