# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 IPv6SubnetCalculator contributors
"""Original line artwork, rendered at the display's pixel density by Qt."""
from PyQt6.QtCore import Qt, QSize, QRectF, QPointF
from PyQt6.QtGui import QIcon, QIconEngine, QPainter, QPainterPath, QPen, QColor, QPixmap
from PyQt6.QtWidgets import QApplication
from ui.localized_widgets import QToolButton
from ui.theme import current_colors


class LineIconEngine(QIconEngine):
    def __init__(self, name, colors):
        super().__init__()
        self.name, self.colors = name, dict(colors)

    def clone(self):
        return LineIconEngine(self.name, self.colors)

    def paint(self, painter, rect, mode, state):
        painter.save()
        side = min(rect.width(), rect.height())
        painter.translate(rect.x()+(rect.width()-side)/2, rect.y()+(rect.height()-side)/2)
        painter.scale(side/24, side/24)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        color = self.colors['disabled_text' if mode == QIcon.Mode.Disabled else
                            'muted' if self.name.startswith('sidebar_') else 'accent']
        painter.setPen(QPen(QColor(color), 1.6, Qt.PenStyle.SolidLine,
                            Qt.PenCapStyle.RoundCap, Qt.PenJoinStyle.RoundJoin))
        painter.setBrush(Qt.BrushStyle.NoBrush)

        def line(x1, y1, x2, y2):
            painter.drawLine(QPointF(x1,y1),QPointF(x2,y2))

        def path(points):
            shape = QPainterPath(QPointF(*points[0]))
            for point in points[1:]:shape.lineTo(QPointF(*point))
            painter.drawPath(shape)

        if self.name in ('sidebar_collapse', 'sidebar_expand'):
            painter.drawRoundedRect(QRectF(2.5,4,19,16),1,1)
            line(8,4,8,20)
            path([(16,9),(13,12),(16,15)] if self.name == 'sidebar_collapse'
                 else [(13,9),(16,12),(13,15)])
        elif self.name == 'nav_calculation':
            painter.drawRoundedRect(QRectF(5,2.5,14,19),2,2)
            painter.drawRect(QRectF(8,6,8,4))
            for y in (14,18):
                for x in (8,12,16):line(x,y,x+.2,y)
        elif self.name == 'nav_results':
            painter.drawRoundedRect(QRectF(2.5,4,19,16),1,1)
            line(2.5,9,21.5,9)
            line(9,9,9,20)
            line(2.5,14.5,21.5,14.5)
        elif self.name == 'nav_tools':
            line(3,7,21,7)
            path([(17,3),(21,7),(17,11)])
            line(21,17,3,17)
            path([(7,13),(3,17),(7,21)])
        elif self.name == 'nav_planning':
            painter.drawRoundedRect(QRectF(4,3,16,18),1.5,1.5)
            for y in (7,12,17):
                path([(7,y),(8,y+1),(10,y-1)])
                line(13,y,17,y)
        elif self.name == 'save_as':
            path([(9,21),(3,21),(3,3),(17,3),(21,7),(21,10)])
            painter.drawRect(QRectF(7,3,9,6))
            path([(12,21),(13,17),(19,11),(21.5,13.5),(15.5,19.5),(12,21)])
            line(17.5,12.5,20,15)
        elif self.name == 'random_prefix':
            painter.drawRoundedRect(QRectF(3,3,18,18),3,3)
            painter.setBrush(QColor(color))
            painter.setPen(Qt.PenStyle.NoPen)
            for x,y in ((7,7),(17,7),(12,12),(7,17),(17,17)):
                painter.drawEllipse(QPointF(x,y),1.2,1.2)
        painter.restore()

    def pixmap(self, size, mode, state):
        result = QPixmap(size)
        result.fill(Qt.GlobalColor.transparent)
        painter = QPainter(result)
        self.paint(painter, QRectF(0,0,size.width(),size.height()), mode, state)
        painter.end()
        return result


class LineIconButton(QToolButton):
    def __init__(self, name, tooltip, parent=None, *, compact=False):
        super().__init__(parent)
        self.setObjectName('LineIconButton')
        self.icon_name = name
        self.setFixedSize(40 if compact else 46,40 if compact else 46)
        self.setIconSize(QSize(24 if compact else 28,24 if compact else 28))
        self.setToolTip(tooltip)
        self.setAccessibleName(tooltip)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setFocusPolicy(Qt.FocusPolicy.StrongFocus)
        self.refresh()
        manager = getattr(QApplication.instance(),'theme_manager',None)
        if manager is not None:manager.changed.connect(self.refresh)

    def set_icon_name(self, name):
        self.icon_name = name
        self.refresh()

    def refresh(self, *_):
        self.setIcon(QIcon(LineIconEngine(self.icon_name,current_colors())))

    def keyPressEvent(self, event):
        if event.key() in (Qt.Key.Key_Return,Qt.Key.Key_Enter):
            self.click()
            event.accept()
        else:super().keyPressEvent(event)
