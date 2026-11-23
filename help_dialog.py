# -*- coding: utf-8 -*-
"""
/***************************************************************************
 Q Dyna Flow
 Help dialog: a Markdown text (docs/help/<topic>.md, in the language of the plugin if translated)
                              -------------------
    Project     :   QDynaFlow
    Version     :   0.1
    Date        :   2026-11-12
    Author      :   OpenDC
    Email       :   dmarin@open-dc.com
 ***************************************************************************/
"""
from pathlib import Path

from qgis.PyQt import QtWidgets
from qgis.PyQt.QtCore import Qt
from qgis.PyQt.QtGui import QIcon

from .translation import language, tr
from . import ui_config as uicfg

HELP_DIR = Path(uicfg.path_plugin) / 'docs' / 'help'


def help_text(topic):
    """Markdown of a topic: docs/help/<topic>_<language>.md, else docs/help/<topic>.md (None if neither)"""
    for path in (HELP_DIR / f'{topic}_{language()}.md', HELP_DIR / f'{topic}.md'):
        if path.is_file():
            return path.read_text(encoding='utf-8')
    return None


class HelpDialog(QtWidgets.QDialog):
    """
    Window showing a Markdown text (links opened in the browser); not modal: the plugin stays usable
    :param title: window title
    :param markdown: text
    """

    def __init__(self, parent, title, markdown):
        super().__init__(parent)
        self.setWindowTitle(title)
        self.setWindowIcon(QIcon(uicfg.icons['help']))
        self.setAttribute(Qt.WA_DeleteOnClose)
        self.resize(620, 520)
        self.browser = QtWidgets.QTextBrowser(self)
        self.browser.setOpenExternalLinks(True)
        self.browser.setMarkdown(markdown)
        buttons = QtWidgets.QDialogButtonBox(QtWidgets.QDialogButtonBox.Close, self)
        buttons.rejected.connect(self.close)
        layout = QtWidgets.QVBoxLayout(self)
        layout.addWidget(self.browser)
        layout.addWidget(buttons)

    @classmethod
    def show_topic(cls, parent, topic, title=None):
        """Opens the help of a topic (docs/help/<topic>.md); returns the dialog"""
        markdown = help_text(topic) or tr('No help found for "{topic}" (docs/help/{topic}.md).').format(topic=topic)
        dialog = cls(parent, title or tr('Help'), markdown)
        dialog.show()
        return dialog


def help_button(parent, topic, title=None):
    """Tool button with the help icon opening the help of a topic"""
    button = QtWidgets.QToolButton(parent)
    button.setIcon(QIcon(uicfg.icons['help']))
    button.setAutoRaise(True)
    button.setToolTip(tr('Help'))
    button.clicked.connect(lambda: HelpDialog.show_topic(parent, topic, title))
    return button
