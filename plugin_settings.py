# -*- coding: utf-8 -*-
"""
/***************************************************************************
 QDynaFlow
 User settings of the plugin and the "Plugin settings" dialog (menu Settings)
                              -------------------
    Project     :   QDynaFlow
    Version     :   0.1
    Date        :   2026-11-02
    Author      :   OpenDC
    Email       :   info@open-dc.com
 ***************************************************************************/

The settings are saved in <QGIS profile>/q_dyna_flow/user_settings.json: outside the plugin folder, which is
replaced when the plugin is updated. Missing keys take their DEFAULTS value. The language is read before the
interface modules are imported (see translation.install): ui_config must not be imported here.
"""
import json
import logging
from pathlib import Path

from qgis.core import QgsApplication
from qgis.PyQt import uic, QtWidgets
from qgis.PyQt.QtCore import QLocale, QSettings

from .translation import I18N_DIR, tr

PLUGIN_DIR = Path(__file__).parent
SETTINGS_FILE = 'user_settings.json'
DEFAULTS = {
    'theme': '',            # '', 'light' or 'dark' ('': same as QGIS)
    'language': '',         # language code ('': same as QGIS)
    'last_dir': '',         # last folder of the file dialogs
    'advanced_modules': [],     # advanced module tabs shown (keys of the Advanced modules menu)
    'layer_group': 'QDynaFlow',     # group of the layers panel of the layers loaded by the plugin (subgroups inputs, results)
    'max_zoom_labels': 10000,   # labels of the network attributes shown below the scale 1:max_zoom_labels
    'matrix_csv_below': 1000,       # OD matrix and OD profiles: CSV files under this number of OD pairs, else Parquet (Matrix settings)
    'untick_other_layers': True,    # a layer loaded or shown by the plugin unticks the other layers of its group
}
OLD_SETTINGS_GROUP = 'QDynaFlow'      # QGIS user settings group used before this file (moved to it)

log = logging.getLogger(__name__)
_settings = None


def settings_path():
    return Path(QgsApplication.qgisSettingsDirPath()) / 'q_dyna_flow' / SETTINGS_FILE


def _load():
    """Settings of the file (defaults if missing or unreadable); moves the old QGIS user settings to it"""
    path, settings = settings_path(), dict(DEFAULTS)
    try:
        if path.is_file():
            settings.update(json.loads(path.read_text(encoding='utf-8')))
    except (OSError, ValueError) as error:
        log.warning(tr('Settings file {path} not read ({error}): default settings.').format(path=path, error=error))
    qgis_settings = QSettings()
    if OLD_SETTINGS_GROUP in qgis_settings.childGroups():
        settings['last_dir'] = settings['last_dir'] or qgis_settings.value(f'{OLD_SETTINGS_GROUP}/last_dir', '')
        qgis_settings.remove(OLD_SETTINGS_GROUP)
        _save(settings)
    return settings


def _save(settings):
    path = settings_path()
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(settings, indent=2), encoding='utf-8')
    except OSError as error:
        log.warning(tr('Settings not saved in {path}: {error}').format(path=path, error=error))


def get(key):
    global _settings
    if _settings is None:
        _settings = _load()
    return _settings.get(key, DEFAULTS.get(key))


def set(key, value):     # noqa: A001  settings.set(key, value)
    get(key)
    if _settings.get(key) != value:
        _settings[key] = value
        _save(_settings)


# # Theme -----------------------------------------------------------------------------------------
def is_dark():
    """Dark theme chosen, or same as QGIS with a dark QGIS theme"""
    theme = get('theme')
    return theme == 'dark' or (not theme and QgsApplication.instance().palette().window().color().lightness() < 128)


def stylesheet():
    """Style sheet of the dock widget: styles.qss, then styles/<theme>.qss (@STYLES@: styles folder, for the
    images)"""
    files = [PLUGIN_DIR / 'styles.qss'] + ([PLUGIN_DIR / 'styles' / f'{get("theme")}.qss'] if get('theme') else [])
    text = '\n'.join(f.read_text(encoding='utf-8') for f in files if f.is_file())
    return text.replace('@STYLES@', (PLUGIN_DIR / 'styles').as_posix())


# # Language --------------------------------------------------------------------------------------
LANGUAGE_NAMES = {'pt': 'Português (Brasil)'}       # (pt: the Brazilian translation)


def languages():
    """{code: name in the language}: English and the languages with a translation (.qm)"""
    codes = sorted({p.stem.rpartition('_')[2] for p in I18N_DIR.glob('q_dyna_flow_*.qm')} - {'en'})
    return {'en': 'English', **{code: LANGUAGE_NAMES.get(code) or QLocale(code).nativeLanguageName().capitalize()
                                for code in codes}}


# # Dialog ----------------------------------------------------------------------------------------
class PluginSettings(QtWidgets.QDialog):
    """
    Plugin settings dialog: theme and language
    :param parent: main UI logic (`UiLogic`)
    """

    def __init__(self, parent=None):
        super().__init__(parent.dlg)
        uic.loadUi(str(PLUGIN_DIR / 'ui' / 'plugin_settings.ui'), self)
        from . import ui_utils as _uiu
        _uiu.cancel_icons(self)
        self._parent = parent

        # # UI widgets:
        for label, theme in ((tr('Same as QGIS'), ''), (tr('Light'), 'light'), (tr('Dark'), 'dark')):
            self.comboTheme.addItem(label, theme)
        self.comboLanguage.addItem(tr('Same as QGIS'), '')
        for code, name in languages().items():
            self.comboLanguage.addItem(name, code)
        self.comboTheme.setCurrentIndex(max(self.comboTheme.findData(get('theme')), 0))
        self.comboLanguage.setCurrentIndex(max(self.comboLanguage.findData(get('language')), 0))
        self.lineLayerGroup.setText(str(get('layer_group')))
        self.labelPath.setText(tr('Saved in:') + f'\n{settings_path()}')

    def accept(self):
        """Saves the settings: theme applied at once, language at the next start of the plugin"""
        language = self.comboLanguage.currentData()
        changed_language = language != get('language')
        set('theme', self.comboTheme.currentData())
        set('language', language)
        set('layer_group', self.lineLayerGroup.text().strip() or DEFAULTS['layer_group'])
        self._parent.apply_theme()
        super().accept()
        if changed_language:
            QtWidgets.QMessageBox.information(self._parent.dlg, tr('QDynaFlow'), tr(
                'The language will change at the next start of the plugin (Plugin Reloader or QGIS restart).'))
