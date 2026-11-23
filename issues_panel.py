# -*- coding: utf-8 -*-
"""
/***************************************************************************
 Q Dyna Flow
 Foldable list of the issues of a layer: shared by the Scenario tab (checks of the layers of the scenario) and the
 Network tab (the same checks, to see them while the network is edited, and the checks of its links)
                              -------------------
    Project     :   QDynaFlow
    Version     :   0.1
    Date        :   2026-11-23
    Author      :   OpenDC
    Email       :   dmarin@open-dc.com
 ***************************************************************************/
"""
import html

from qgis.gui import QgsCollapsibleGroupBox
from qgis.PyQt.QtGui import QIcon
from qgis.PyQt.QtWidgets import QHBoxLayout, QTextEdit, QToolButton, QVBoxLayout, QWidget

from .engine import checks
from . import ui_config as uicfg
from . import ui_utils as uiu
from .translation import tr


class IssuesPanel(QgsCollapsibleGroupBox):
    """
    Foldable box listing the issues of a layer: its title tells the number of errors and warnings (red, orange, green
    without issue), its text lists them (closed at start), and a button fixes some of them (shown when they
    can be fixed)
    :param fix: (tooltip, function) of the fix button
    """

    def __init__(self, parent=None, fix=None):
        super().__init__(parent)
        body = QWidget()            # one child: a foldable box shows all its direct children (the hidden fix button too)
        layout, row = QVBoxLayout(body), QHBoxLayout()
        layout.setContentsMargins(0, 0, 0, 0)
        QVBoxLayout(self).addWidget(body)
        self.fix = QToolButton()
        self.fix.setIcon(QIcon(uicfg.icons['fix']))
        self.fix.setAutoRaise(True)
        if fix is not None:
            self.fix.setToolTip(fix[0])
            self.fix.clicked.connect(fix[1])
        self.fix.hide()
        self.text = QTextEdit()
        self.text.setReadOnly(True)
        self.text.setMaximumHeight(130)
        row.addStretch()
        row.addWidget(self.fix)
        layout.addLayout(row)
        layout.addWidget(self.text)
        self.set_issues([])
        self.setSaveCollapsedState(False)         # (QGIS remembers the fold state of the boxes by name otherwise)
        self.setCollapsed(True)                   # closed: the title says if there are issues

    def set_issues(self, issues, fixable=False):
        """Shows the issues [(level, message, ...)] (the fold state is not changed); the fix button if `fixable`"""
        self.fix.setVisible(fixable)
        errors = sum(issue[0] == checks.ERROR for issue in issues)
        warnings = sum(issue[0] == checks.WARNING for issue in issues)
        uiu.set_box_status(self, tr('Checks: {errors} error(s), {warnings} warning(s)').format(
            errors=errors, warnings=warnings) if errors or warnings else tr('Checks: no issue found'),
            'error' if errors else 'warning' if warnings else 'ok')
        labels = {checks.ERROR: tr('Error: {message}'), checks.WARNING: tr('Warning: {message}'),
                  checks.INFO: tr('Info: {message}')}
        self.text.setHtml(''.join(
            '<p style="margin:0' + (f'; color:{uiu.status_color(issue[0]).name()}' if issue[0] != checks.INFO else '') + '">'
            + html.escape(labels[issue[0]].format(message=issue[1])) + '</p>' for issue in issues))
