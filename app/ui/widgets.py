"""Eigene Anzeige-Elemente."""
from __future__ import annotations

from PySide6.QtCore import QPointF, QRectF, Qt
from PySide6.QtGui import QColor, QFont, QPainter, QPainterPath, QPen
from PySide6.QtWidgets import QSizePolicy, QWidget

from app.money import fmt_eur
from app.ui import theme


class EnergyScale(QWidget):
    """Skala im Stil des Energieausweises: farbiges Band von A+ (grün) bis H (rot), Pfeil markiert den Wert."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.value_cents = 0
        self.limit_cents = 1
        self.caption = ""
        self.setMinimumHeight(86)
        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)

    def set_values(self, value_cents: int, limit_cents: int, caption: str = ""):
        self.value_cents, self.limit_cents, self.caption = value_cents, max(limit_cents, 1), caption
        self.setToolTip(f"{fmt_eur(value_cents)} von {fmt_eur(limit_cents)}")
        self.update()

    def paintEvent(self, _ev):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        w = self.width()
        left, right = 2.0, w - 2.0
        bar_top, bar_h = 34.0, 16.0
        span = right - left
        n = len(theme.SCALE)
        seg = span / n
        # Band
        for i, col in enumerate(theme.SCALE):
            r = QRectF(left + i * seg, bar_top, seg + 0.6, bar_h)
            p.fillRect(r, QColor(col))
        # Grenze (100 %) als Abschluss
        p.setPen(QPen(QColor(theme.INK), 1.5))
        p.drawLine(QPointF(right, bar_top - 4), QPointF(right, bar_top + bar_h + 4))
        # Skalenbeschriftung
        small = QFont(theme.DISPLAY_FONT, 8)
        p.setFont(small)
        p.setPen(QColor(theme.INK_2))
        for frac in (0, 0.5, 1.0):
            x = left + frac * span
            txt = fmt_eur(int(self.limit_cents * frac)).replace(",00 €", " €")
            fm = p.fontMetrics()
            tw = fm.horizontalAdvance(txt)
            tx = min(max(x - tw / 2, left), right - tw)
            p.drawText(QPointF(tx, bar_top + bar_h + 15), txt)
        # Pfeil
        ratio = self.value_cents / self.limit_cents
        x = left + min(ratio, 1.0) * span
        col = QColor(theme.scale_color(ratio))
        label = fmt_eur(self.value_cents).replace(",00 €", " €")
        f = QFont(theme.DISPLAY_FONT, 10)
        f.setWeight(QFont.DemiBold)
        p.setFont(f)
        fm = p.fontMetrics()
        tw = fm.horizontalAdvance(label) + 14
        bx = min(max(x - tw / 2, left), right - tw)
        path = QPainterPath()
        path.addRoundedRect(QRectF(bx, 4, tw, 20), 3, 3)
        tip = QPainterPath()
        tip.moveTo(x - 6, 23)
        tip.lineTo(x + 6, 23)
        tip.lineTo(x, 31)
        tip.closeSubpath()
        p.fillPath(path.united(tip), QColor(theme.INK))
        p.setPen(QColor("#FFFFFF"))
        p.drawText(QRectF(bx, 4, tw, 20), Qt.AlignCenter, label)
        # Markierung im Band
        p.setPen(QPen(QColor(theme.INK), 2))
        p.drawLine(QPointF(x, bar_top), QPointF(x, bar_top + bar_h))
        if self.caption:
            p.setFont(QFont(theme.TEXT_FONT, 8))
            p.setPen(col if ratio >= 0.8 else QColor(theme.INK_2))
            fm = p.fontMetrics()
            p.drawText(QPointF(right - fm.horizontalAdvance(self.caption), bar_top + bar_h + 30), self.caption)
        p.end()

    def sizeHint(self):
        from PySide6.QtCore import QSize
        return QSize(400, 92)


def nice_step(max_cents: int, ticks: int = 4) -> int:
    """Rundes Rasterintervall (1, 2, 2,5 oder 5 × 10^n Euro), so dass höchstens `ticks` Linien nötig sind."""
    if max_cents <= 0:
        return 100_000
    raw = max_cents / ticks
    mag = 100                                   # mindestens 1 €
    while mag * 10 <= raw:
        mag *= 10
    for f in (1, 2, 2.5, 5, 10):
        if mag * f >= raw:
            return int(mag * f)
    return mag * 10


def _axis_text(cents: int) -> str:
    return fmt_eur(cents).replace(",00 €", " €")


class RevenueChart(QWidget):
    """Umsatz je Monat als gruppierte Säulen: Vorjahr (grau) neben dem laufenden Jahr (grün).
    Monate nach dem aktuellen bleiben im laufenden Jahr leer. Beim Überfahren zeigt ein Hinweis die genauen Beträge."""

    PREV = QColor("#A9B7B4")
    CURR = QColor(theme.ACTION)
    LEFT, TOP, BOTTOM, RIGHT = 64, 30, 22, 6

    def __init__(self, parent=None):
        super().__init__(parent)
        self.year = 0
        self.months: list[int] = [0] * 12
        self.prev_months: list[int] = [0] * 12
        self.current_month = 12
        self.hover = -1
        self.setMouseTracking(True)
        self.setMinimumHeight(190)
        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)

    def set_data(self, year: int, months: list[int], prev_months: list[int], current_month: int):
        self.year, self.months, self.prev_months, self.current_month = year, list(months), list(prev_months), current_month
        self.update()

    def visible_months(self) -> list[int | None]:
        """Werte des laufenden Jahres; künftige Monate sind None (nicht 0, denn sie haben noch nicht stattgefunden)."""
        return [c if i < self.current_month else None for i, c in enumerate(self.months)]

    def _plot(self) -> QRectF:
        return QRectF(self.LEFT, self.TOP, self.width() - self.LEFT - self.RIGHT,
                      self.height() - self.TOP - self.BOTTOM)

    def month_at(self, x: float) -> int:
        r = self._plot()
        if not r.left() <= x < r.right():
            return -1
        return min(int((x - r.left()) / (r.width() / 12)), 11)

    def tooltip_text(self, i: int) -> str:
        from app.services.statistics import MONTHS_SHORT
        curr = self.visible_months()[i]
        lines = [MONTHS_SHORT[i], f"{self.year}: {'noch offen' if curr is None else fmt_eur(curr)}",
                 f"{self.year - 1}: {fmt_eur(self.prev_months[i])}"]
        return "\n".join(lines)

    def mouseMoveEvent(self, ev):
        from PySide6.QtWidgets import QToolTip
        i = self.month_at(ev.position().x())
        if i != self.hover:
            self.hover = i
            self.update()
            if i < 0:
                QToolTip.hideText()
            else:
                QToolTip.showText(ev.globalPosition().toPoint(), self.tooltip_text(i), self)

    def leaveEvent(self, _ev):
        self.hover = -1
        self.update()

    def paintEvent(self, _ev):
        from app.services.statistics import MONTHS_SHORT
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        r = self._plot()
        top = max(self.months + self.prev_months + [0])
        step = nice_step(top)
        axis_max = step * max(1, -(-top // step))
        small = QFont(theme.TEXT_FONT, 8)
        p.setFont(small)
        fm = p.fontMetrics()

        # Legende oben links: Farbfeld + Jahr in Textfarbe
        x = r.left()
        for col, label in ((self.PREV, str(self.year - 1)), (self.CURR, str(self.year))):
            p.setPen(Qt.NoPen)
            p.setBrush(col)
            p.drawRoundedRect(QRectF(x, 8, 10, 10), 2, 2)
            p.setPen(QColor(theme.INK_2))
            p.drawText(QPointF(x + 15, 17), label)
            x += 15 + fm.horizontalAdvance(label) + 18

        # Raster: dünne, zurückhaltende Linien mit Beschriftung links
        def y_of(c: int) -> float:
            return r.bottom() - r.height() * c / axis_max
        v = 0
        while v <= axis_max:
            y = y_of(v)
            p.setPen(QPen(QColor(theme.LINE if v == 0 else theme.LINE_SOFT), 1))
            p.drawLine(QPointF(r.left(), y), QPointF(r.right(), y))
            p.setPen(QColor(theme.INK_2))
            t = _axis_text(v)
            p.drawText(QPointF(r.left() - 8 - fm.horizontalAdvance(t), y + fm.ascent() / 2 - 1), t)
            v += step

        band = r.width() / 12
        bar_w = max(3.0, min(18.0, (band - 10) / 2))
        gap = 2.0
        curr = self.visible_months()
        for i in range(12):
            bx = r.left() + i * band
            if i == self.hover:
                p.setPen(Qt.NoPen)
                p.setBrush(QColor(theme.SUNK))
                p.drawRect(QRectF(bx, r.top(), band, r.height()))
            cx = bx + band / 2
            for value, col, left in ((self.prev_months[i], self.PREV, cx - gap / 2 - bar_w),
                                     (curr[i], self.CURR, cx + gap / 2)):
                if not value:
                    continue
                h = max(r.bottom() - y_of(value), 1.0)
                self._bar(p, QRectF(left, r.bottom() - h, bar_w, h), col)
            p.setPen(QColor(theme.INK if i + 1 == self.current_month else theme.INK_2))
            m = MONTHS_SHORT[i]
            p.drawText(QPointF(cx - fm.horizontalAdvance(m) / 2, r.bottom() + 4 + fm.ascent()), m)
        p.end()

    @staticmethod
    def _bar(p: QPainter, rect: QRectF, col: QColor):
        """Säule mit 4 px Rundung nur oben, unten bündig auf der Grundlinie."""
        rad = min(4.0, rect.width() / 2, rect.height())
        path = QPainterPath()
        path.moveTo(rect.left(), rect.bottom())
        path.lineTo(rect.left(), rect.top() + rad)
        path.quadTo(rect.left(), rect.top(), rect.left() + rad, rect.top())
        path.lineTo(rect.right() - rad, rect.top())
        path.quadTo(rect.right(), rect.top(), rect.right(), rect.top() + rad)
        path.lineTo(rect.right(), rect.bottom())
        path.closeSubpath()
        p.setPen(Qt.NoPen)
        p.setBrush(col)
        p.drawPath(path)

    def sizeHint(self):
        from PySide6.QtCore import QSize
        return QSize(600, 200)
