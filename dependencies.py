# -*- coding: utf-8 -*-
"""
/***************************************************************************
 QDynaFlow
 Python libraries the plugin needs: checked when QGIS loads the plugin, before anything imports them
                              -------------------
    Project     :   QDynaFlow
    Version     :   0.1
    Date        :   2026-12-15
    Author      :   OpenDC
    Email       :   info@open-dc.com
 ***************************************************************************/

The QGIS installers for Windows ship every library below. On Linux and macOS some may be missing: the plugin then
loads as a single toolbar button and menu entry that list them and say how to install them, instead of failing with
a Python error. This module only imports the standard library and Qt / QGIS, and translates its texts itself (the
plugin translation, translation.py, imports the engine, which needs these libraries).
"""
import importlib
import importlib.util
from pathlib import Path

from qgis.core import Qgis, QgsApplication
from qgis.PyQt.QtCore import QCoreApplication, QTranslator
from qgis.PyQt.QtGui import QIcon
from qgis.PyQt.QtWidgets import QAction, QMessageBox

REQUIRED = ('numpy', 'pandas', 'scipy', 'shapely', 'geopandas', 'pyogrio', 'pyproj', 'matplotlib')
# Modules imported to check that an installed library works: a QGIS installed over an older one can leave files of
# the old version next to the new ones (seen with scipy.spatial on Windows), and the import then fails
IMPORTED = {'scipy': ('scipy.sparse.csgraph', 'scipy.spatial', 'scipy.interpolate')}
CONTEXT = 'QDynaFlow'       # translation.CONTEXT
PLUGIN_DIR = Path(__file__).parent


def missing():
    """Required libraries that are not installed (looked up, not imported)"""
    return [name for name in REQUIRED if importlib.util.find_spec(name) is None]


def broken(names=REQUIRED):
    """Installed libraries among names that fail to import, as {library: error message}"""
    errors = {}
    for name in names:
        for module in (name,) + IMPORTED.get(name, ()):
            try:
                importlib.import_module(module)
            except Exception as error:      # ImportError, but also DLL load or attribute errors of a broken install
                errors[name] = '{}: {}'.format(type(error).__name__, error)
                break
    return errors


def tr(text):
    """Translation of a text of this module (the translator is installed by MissingDependencies)"""
    return QCoreApplication.translate(CONTEXT, text)


class MissingDependencies:
    """Stand-in for the plugin when libraries are missing: a toolbar button and a menu entry that explain it"""

    def __init__(self, iface, names, errors=None):
        """names: libraries not installed; errors: {library: error message} of the installed ones that fail to import"""
        self.iface, self.names, self.errors = iface, names, errors or {}
        self.action = self.translator = None
        path = PLUGIN_DIR / 'i18n' / f'q_dyna_flow_{QgsApplication.locale()[:2]}.qm'
        if path.is_file():
            translator = QTranslator()
            if translator.load(str(path)):
                QCoreApplication.installTranslator(translator)
                self.translator = translator

    def message(self):
        texts = []
        if self.names:
            texts.append(tr('QDynaFlow needs Python libraries that are not installed in this QGIS: {names}.\n\n'
                            'The QGIS installers for Windows include them. On Linux, install them with the packages '
                            'of your distribution (for example python3-geopandas, python3-scipy). On macOS, or if no '
                            'package exists, install them with pip in the Python of QGIS (Plugins > Python Console: '
                            'import subprocess, sys; subprocess.run([sys.executable, "-m", "pip", "install", '
                            '"{names_pip}"])).\n\nThen restart QGIS.').format(
                names=', '.join(self.names), names_pip='", "'.join(self.names)))
        if self.errors:
            texts.append(tr('These Python libraries are installed in this QGIS but fail to load, so their installation '
                            'is damaged: {names}.\n\nThis happens when a new QGIS version is installed over an older '
                            'one without uninstalling it first, leaving files of the old libraries. Uninstall QGIS, '
                            'delete what is left of its folder, then install QGIS again in a new folder.\n\n'
                            'Errors:\n{errors}').format(
                names=', '.join(self.errors),
                errors='\n'.join('{}: {}'.format(name, error) for name, error in self.errors.items())))
        return '\n\n'.join(texts)

    def initGui(self):
        self.action = QAction(QIcon(str(PLUGIN_DIR / 'icon.png')), 'QDynaFlow', self.iface.mainWindow())
        self.action.triggered.connect(self.show)
        self.iface.addToolBarIcon(self.action)
        self.iface.addPluginToMenu('&QDynaFlow', self.action)
        if self.names:
            self.iface.messageBar().pushMessage(
                'QDynaFlow', tr('Missing Python libraries: {names}. Click the QDynaFlow button for help.').format(
                    names=', '.join(self.names)), Qgis.Warning, 15)
        if self.errors:
            self.iface.messageBar().pushMessage(
                'QDynaFlow', tr('Damaged Python libraries: {names}. Click the QDynaFlow button for help.').format(
                    names=', '.join(self.errors)), Qgis.Warning, 15)

    def show(self):
        QMessageBox.warning(self.iface.mainWindow(), 'QDynaFlow', self.message())

    def unload(self):
        if self.action is not None:
            self.iface.removeToolBarIcon(self.action)
            self.iface.removePluginMenu('&QDynaFlow', self.action)
            self.action = None
        if self.translator is not None:
            QCoreApplication.removeTranslator(self.translator)
            self.translator = None
