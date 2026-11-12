# -*- coding: utf-8 -*-
"""
/***************************************************************************
 Q Dyna Flow
 User interface language: the language of the plugin settings, else of QGIS, if translated
 (i18n/q_dyna_flow_<language>.qm), else English
                              -------------------
    Project     :   QDynaFlow
    Version     :   0.1
    Date        :   2026-11-02
    Author      :   OpenDC
    Email       :   dmarin@open-dc.com
 ***************************************************************************/

Texts of the .ui files are translated by Qt. Texts of the Python code (plugin and engine) are written in English
and wrapped with tr(); those with values are patterns with named fields, formatted after translation:
tr('Scenario "{name}" already exists.').format(name=name). See i18n/update_translations.py to add a language.
"""
from pathlib import Path

from qgis.core import QgsApplication
from qgis.PyQt.QtCore import QCoreApplication, QTranslator

from .engine.translation import set_translator, tr     # noqa: F401  tr: translation of the plugin texts

CONTEXT = 'QDynaFlow'       # Qt context of the Python texts (see i18n/update_translations.py)
I18N_DIR = Path(__file__).parent / 'i18n'

_translator = None


def language():
    """Language code of the plugin: the one of the plugin settings, else the QGIS language"""
    from . import plugin_settings           # imports this module
    return plugin_settings.get('language') or QgsApplication.locale()[:2]


def install():
    """Installs the translation of the language of the plugin settings (default: the QGIS language), if any, for
    Qt (.ui files) and tr(); returns the language. Called before the UI modules are imported, as some of their
    texts are translated at import."""
    global _translator
    language_code = language()
    path = I18N_DIR / f'q_dyna_flow_{language_code}.qm'
    if _translator is None and path.is_file():
        translator = QTranslator()
        if translator.load(str(path)):
            QCoreApplication.installTranslator(translator)
            _translator = translator
    set_translator(lambda text: QCoreApplication.translate(CONTEXT, text))
    return language_code


def uninstall():
    """Removes the translation (plugin unloaded)"""
    global _translator
    if _translator is not None:
        QCoreApplication.removeTranslator(_translator)
        _translator = None
    set_translator(None)
