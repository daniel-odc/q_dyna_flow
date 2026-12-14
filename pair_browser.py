# -*- coding: utf-8 -*-
"""
/***************************************************************************
 QDynaFlow
 Browser of the OD pairs (Results tab, Routes tab): origin and destination search boxes, previous / next buttons
                              -------------------
    Project     :   QDynaFlow
    Version     :   0.1
    Date        :   2026-11-20
    Author      :   OpenDC
    Email       :   dmarin@open-dc.com
 ***************************************************************************/
"""
from qgis.core import QgsExpression
from qgis.PyQt.QtCore import pyqtSignal, QSize, Qt
from qgis.PyQt.QtGui import QIcon
from qgis.PyQt.QtWidgets import QComboBox, QCompleter, QHBoxLayout, QLabel, QToolButton, QVBoxLayout, QWidget

from .engine import config as cfg, units
from .translation import tr
from . import qgis_layers as ql
from . import ui_utils as uiu
from . import ui_config as uicfg

STYLED_PROPERTY = 'q_dyna_flow/routes_styled'      # custom property of the layers of routes styled by `show_pair_routes`


class PairBrowser(QWidget):
    """
    Routes of an OD pair: search the origin and the destination (type to search), or browse the OD pairs one by one
    (cyclic). `chosen(origin, destination)` is emitted when the user chooses a pair.
    """
    chosen = pyqtSignal(int, int)

    def __init__(self, parent=None):
        super().__init__(parent)
        self._pairs = []                        # sorted (origin, destination)
        self.pair = None                        # pair shown

        # # UI widgets:
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        row = QHBoxLayout()
        layout.addLayout(row)
        row.addWidget(QLabel(tr('Show route(s) for:')))
        self.comboOrigin, self.comboDestination = QComboBox(), QComboBox()
        for label, combo, tooltip in ((tr('Origin:'), self.comboOrigin, tr('Origin of the OD pair (type to search)')),
                                      (tr('Destination:'), self.comboDestination,
                                       tr('Destination of the OD pair (type to search)'))):
            combo.setMinimumWidth(70)
            combo.setMaximumWidth(100)
            combo.setToolTip(tooltip)
            combo.setEditable(True)                                     # searchable lists
            combo.setInsertPolicy(QComboBox.NoInsert)
            combo.completer().setFilterMode(Qt.MatchContains)
            combo.completer().setCompletionMode(QCompleter.PopupCompletion)
            combo.lineEdit().setPlaceholderText(tr('Search...'))
            row.addWidget(QLabel(label))
            row.addWidget(combo)
        self.pushPrevious, self.pushNext = QToolButton(), QToolButton()
        for button, icon, tooltip in ((self.pushPrevious, 'previous', tr('Previous OD pair')),
                                      (self.pushNext, 'next', tr('Next OD pair'))):
            button.setIcon(QIcon(uicfg.icons[icon]))
            button.setToolTip(tooltip)
            button.setIconSize(QSize(24, 24))
            button.setAutoRaise(True)
            row.addWidget(button)
        row.addStretch(1)
        self.label = QLabel()
        layout.addWidget(self.label)

        # # Connect to actions:
        self.comboOrigin.activated.connect(self._origin_chosen)
        self.comboDestination.activated.connect(self._destination_chosen)
        self.pushPrevious.clicked.connect(lambda: self.browse(-1))
        self.pushNext.clicked.connect(lambda: self.browse(1))

    @property
    def pairs(self):
        return self._pairs

    def set_pairs(self, pairs):
        """The OD pairs to browse (the pair shown is kept if it is still there)"""
        self._pairs = sorted(pairs)
        if self.pair not in self._pairs:
            self.pair = None
        self._fill_origins()
        if self.pair is not None:
            self.select(self.pair, emit=False)
        uiu.set_enabled([self.pushPrevious, self.pushNext], bool(self._pairs), tr('No OD pair with a route.'))

    def set_text(self, text):
        self.label.setText(text)

    def select(self, pair, emit=True):
        """Origin and destination shown in the search boxes; `chosen` emitted if `emit`"""
        self.pair = pair
        self.comboOrigin.blockSignals(True)
        self.comboOrigin.setCurrentIndex(self.comboOrigin.findData(pair[0]))
        self.comboOrigin.blockSignals(False)
        self._fill_destinations(pair[0])
        self.comboDestination.blockSignals(True)
        self.comboDestination.setCurrentIndex(self.comboDestination.findData(pair[1]))
        self.comboDestination.blockSignals(False)
        if emit:
            self.chosen.emit(*pair)

    def browse(self, step):
        """Previous / next OD pair (cyclic)"""
        if not self._pairs:
            return
        index = self._pairs.index(self.pair) + step if self.pair in self._pairs else 0 if step > 0 else -1
        self.select(self._pairs[index % len(self._pairs)])

    def reset(self, reason=None):
        """No OD pair: the previous / next buttons disabled, `reason` as their tooltip"""
        self._pairs, self.pair = [], None
        self._fill_origins()
        self.label.clear()
        uiu.set_enabled([self.pushPrevious, self.pushNext], False, reason or tr('No OD pair with a route.'))

    def _fill_origins(self):
        self.comboOrigin.blockSignals(True)
        self.comboOrigin.clear()
        for origin in sorted({origin for origin, _ in self._pairs}):
            self.comboOrigin.addItem(str(origin), origin)
        self.comboOrigin.setCurrentIndex(-1)
        self.comboOrigin.blockSignals(False)
        self._fill_destinations(None)

    def _fill_destinations(self, origin):
        """Destinations of the OD pairs of an origin (none if no origin)"""
        self.comboDestination.blockSignals(True)
        self.comboDestination.clear()
        for destination in sorted({d for o, d in self._pairs if o == origin}):
            self.comboDestination.addItem(str(destination), destination)
        self.comboDestination.setCurrentIndex(-1)
        self.comboDestination.blockSignals(False)

    def _origin_chosen(self, *_):
        """Origin chosen: its first destination shown"""
        origin = self.comboOrigin.currentData()
        if origin is None:
            return
        self._fill_destinations(origin)
        self.comboDestination.setCurrentIndex(0)
        self.pair = (origin, self.comboDestination.currentData())
        self.chosen.emit(*self.pair)

    def _destination_chosen(self, *_):
        origin, destination = self.comboOrigin.currentData(), self.comboDestination.currentData()
        if origin is not None and destination is not None:
            self.pair = (origin, destination)
            self.chosen.emit(origin, destination)


def show_pair_routes(layer, pair, scenario_type):
    """Layer of routes (a line per path, fields origin, destination, demand, share): styled once (red arrows, the people
    of each path as label) and limited to an OD pair"""
    if not layer.customProperty(STYLED_PROPERTY):
        unit = units.unit_text(cfg.f_static, scenario_type)
        volume = f'format_number({QgsExpression.quotedColumnRef(cfg.f_demand)} * ' \
                 f'{QgsExpression.quotedColumnRef(cfg.f_share)}, 0)'
        ql.style_routes(layer)
        ql.label_values(layer, volume + (f' || {QgsExpression.quotedString(" " + unit)}' if unit else ''))
        layer.setCustomProperty(STYLED_PROPERTY, True)
    layer.setSubsetString(f'"{cfg.f_origin}" = {pair[0]} AND "{cfg.f_destination}" = {pair[1]}')
    layer.updateExtents()
    layer.triggerRepaint()
