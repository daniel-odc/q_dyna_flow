"""
Phasing of a cycle: one row per ``stop_and_go_id``, a time axis (a tick per unit, a major tick every 10 units) and, in
each row, a green rectangle (go: the links are open) that can be moved and resized with the mouse; the rest of the cycle is
red (the links are closed). Times are in units of the cycle (minutes or seconds), whole numbers.
"""
from qgis.PyQt.QtCore import pyqtSignal, QRect, Qt
from qgis.PyQt.QtGui import QColor, QFont, QIcon, QPainter, QPen
from qgis.PyQt.QtWidgets import QMenu, QWidget

from ...translation import tr
from ... import ui_config as uicfg

GREEN, RED = QColor('#4caf50'), QColor('#e53935')
LEFT, HEADER, ROW = 130, 38, 28                  # width of the column of the ids, height of the axis and of a row (px)
MIN_PIXELS = 6                                   # px per unit at least
EDGE = 5                                         # px: grab zone of the edges of the green rectangle
MAJOR = 10                                       # units between the major ticks


class PhasingWidget(QWidget):
    """
    Rows ``(stop_and_go_id, start, end, inverted)`` over a cycle of `duration` units. `goChanged(id, start, end)` is emitted
    when the user released a rectangle moved or resized; `removeRequested(id)` on the right-click menu of a row
    """
    goChanged = pyqtSignal(str, float, float)
    invertedChanged = pyqtSignal(str, bool)                 # the pattern of a row: go / stop / go (True) or stop / go / stop
    removeRequested = pyqtSignal(str)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.duration, self.unit, self.rows = 0, '', []         # rows: [[id, start, end, inverted]]
        self._available = 400
        self._drag = None                                       # (row, mode, x at the press, start, end)
        self.setMouseTracking(True)
        self._resize()

    # # Data -------------------------------------------------------------------------------------------
    def set_cycle(self, duration, unit, rows):
        """The cycle shown: its duration (units), the name of its unit, the rows (id, start, end, inverted) in units: the window is go, in the middle of stop / go / stop,
        or stop, in the middle of go / stop / go if inverted"""
        self.duration, self.unit, self.rows = int(duration), unit, [[i, float(a), float(b), bool(c)] for i, a, b, c in rows]
        self._drag = None
        self._resize()
        self.update()

    def set_available_width(self, width):
        """Width of the viewport the widget is in: the cycle is stretched to it if it is narrower"""
        self._available = max(width, 200)
        self._resize()
        self.update()

    @property
    def pixels(self):
        """Pixels per unit"""
        return max(MIN_PIXELS, (self._available - LEFT - 12) / self.duration) if self.duration else MIN_PIXELS

    def _resize(self):
        self.setMinimumSize(int(LEFT + self.duration * self.pixels + 12), HEADER + ROW * len(self.rows) + 6)

    def _x(self, unit):
        return LEFT + unit * self.pixels

    # # Painting ---------------------------------------------------------------------------------------
    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing, False)
        text = self.palette().text().color()
        small = QFont(self.font())
        small.setPointSizeF(max(self.font().pointSizeF() - 1, 6))
        painter.setFont(small)
        if not self.duration:
            painter.setPen(text)
            painter.drawText(QRect(0, 0, self.width(), 40), Qt.AlignCenter, tr('Select a cycle.'))
            return
        # # axis: a tick per unit (every few if they are close), a major tick and its number every 10 units
        painter.setPen(text)
        painter.drawText(QRect(4, 0, LEFT - 8, HEADER - 4), Qt.AlignLeft | Qt.AlignBottom, 'stop_and_go_id')
        painter.drawText(QRect(int(self._x(0)), 0, int(self.duration * self.pixels), 12), Qt.AlignLeft | Qt.AlignTop,
                         self.unit)
        step = 1 if self.pixels >= 5 else 5
        for unit in range(0, self.duration + 1):
            x = int(self._x(unit))
            if unit % MAJOR == 0 or unit == self.duration:
                painter.drawLine(x, HEADER - 12, x, HEADER)
                painter.drawText(QRect(x - 20, 12, 40, 14), Qt.AlignHCenter | Qt.AlignTop, str(unit))
            elif unit % step == 0:
                painter.drawLine(x, HEADER - 5, x, HEADER)
        painter.drawLine(int(self._x(0)), HEADER, int(self._x(self.duration)), HEADER)
        # # rows
        for index, (stop_and_go_id, start, end, inverted) in enumerate(self.rows):
            top = HEADER + index * ROW
            painter.setPen(Qt.NoPen)
            if index % 2:
                painter.fillRect(0, top, self.width(), ROW, self.palette().alternateBase())
            painter.setPen(text)
            painter.drawText(QRect(4, top, LEFT - 8, ROW), Qt.AlignLeft | Qt.AlignVCenter,
                             painter.fontMetrics().elidedText(stop_and_go_id, Qt.ElideRight, LEFT - 10))
            track = QRect(int(self._x(0)), top + 4, int(self.duration * self.pixels), ROW - 8)
            outer, middle = ((GREEN, tr('go')), (RED, tr('stop'))) if inverted else ((RED, tr('stop')), (GREEN, tr('go')))
            for first, last, (color, name) in ((0, start, outer), (start, end, middle), (end, self.duration, outer)):
                if last - first <= 0:
                    continue
                rect = QRect(int(self._x(first)), track.top(), int((last - first) * self.pixels), track.height())
                painter.fillRect(rect, color)
                painter.setPen(QColor('white'))
                label = f'{name} {first:g}–{last:g}'
                if rect.width() > painter.fontMetrics().horizontalAdvance(label) + 6:
                    painter.drawText(rect, Qt.AlignCenter, label)
            painter.setPen(QPen(text, 1))
            painter.drawRect(track)

    # # Mouse ------------------------------------------------------------------------------------------
    def _row_at(self, y):
        row = (y - HEADER) // ROW
        return int(row) if 0 <= row < len(self.rows) else -1

    def _hit(self, pos):
        """(row, mode): mode 'left' / 'right' (an edge of the green rectangle), 'move' (its body) or None"""
        row = self._row_at(pos.y())
        if row < 0 or not self.duration:
            return row, None
        _, start, end, _ = self.rows[row]
        left, right = self._x(start), self._x(end)
        if abs(pos.x() - left) <= EDGE:
            return row, 'left'
        if abs(pos.x() - right) <= EDGE:
            return row, 'right'
        return (row, 'move') if left < pos.x() < right else (row, None)

    def mousePressEvent(self, event):
        if event.button() == Qt.LeftButton:
            row, mode = self._hit(event.pos())
            if mode:
                _, start, end, _ = self.rows[row]
                self._drag = (row, mode, event.pos().x(), start, end)

    def mouseMoveEvent(self, event):
        if self._drag is None:
            mode = self._hit(event.pos())[1]
            self.setCursor(Qt.SizeHorCursor if mode in ('left', 'right') else Qt.OpenHandCursor if mode else Qt.ArrowCursor)
            return
        row, mode, x0, start, end = self._drag
        shift = round((event.pos().x() - x0) / self.pixels)
        if mode == 'move':
            width = end - start
            new_start = min(max(start + shift, 0), self.duration - width)
            new_end = new_start + width
        elif mode == 'left':
            new_start, new_end = min(max(start + shift, 0), end - 1), end
        else:
            new_start, new_end = start, max(min(end + shift, self.duration), start + 1)
        self.rows[row][1:3] = [float(new_start), float(new_end)]
        self.setToolTip((tr('stop from {start:g} to {end:g} {unit}') if self.rows[row][3] else
                         tr('go from {start:g} to {end:g} {unit}')).format(start=new_start, end=new_end, unit=self.unit))
        self.update()

    def mouseReleaseEvent(self, event):
        if event.button() == Qt.LeftButton and self._drag is not None:
            row = self._drag[0]
            self._drag = None
            stop_and_go_id, start, end, _ = self.rows[row]
            self.goChanged.emit(stop_and_go_id, start, end)

    def contextMenuEvent(self, event):
        row = self._row_at(event.pos().y())
        if row < 0:
            return
        menu = QMenu(self)
        inverted = self.rows[row][3]
        pattern = menu.addAction(tr('Pattern: stop / go / stop') if inverted else tr('Pattern: go / stop / go'))
        remove = menu.addAction(QIcon(uicfg.icons['remove']), tr('Remove from the cycle'))
        chosen = menu.exec_(event.globalPos())
        if chosen is remove:
            self.removeRequested.emit(self.rows[row][0])
        elif chosen is pattern:
            self.invertedChanged.emit(self.rows[row][0], not inverted)
