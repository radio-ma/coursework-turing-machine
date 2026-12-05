"""Визуальный виджет бесконечной ленты с плавной анимацией головки."""

from __future__ import annotations

import math

from PySide6.QtCore import Property, QEasingCurve, QPointF, QPropertyAnimation, QRectF, Qt
from PySide6.QtGui import QBrush, QColor, QFont, QPainter, QPen, QPolygonF
from PySide6.QtWidgets import QWidget

from turing_sim.core import MachineStatus, Tape


class TapeWidget(QWidget):
    """Отрисовка окна ячеек бесконечной ленты, индексов и анимированной головки."""

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self._tape: Tape | None = None
        self._state: str = "q0"
        self._status: MachineStatus = MachineStatus.READY
        self._view_offset: int = 0
        self._visual_head: float = 0.0
        self._has_position: bool = False

        self._head_anim = QPropertyAnimation(self, b"headVisualPos", self)
        self._head_anim.setDuration(155)
        self._head_anim.setEasingCurve(QEasingCurve.Type.OutCubic)

        self.setMinimumHeight(140)
        self.setMaximumHeight(156)

    def _get_head_visual_pos(self) -> float:
        return self._visual_head

    def _set_head_visual_pos(self, value: float) -> None:
        self._visual_head = float(value)
        self.update()

    headVisualPos = Property(float, _get_head_visual_pos, _set_head_visual_pos)

    @property
    def animation(self) -> QPropertyAnimation:
        """Объект QPropertyAnimation, управляющий плавным переходом головки."""
        return self._head_anim

    def set_machine_state(
        self,
        tape: Tape,
        state: str,
        status: MachineStatus,
        follow_head: bool = True,
        animate: bool = True,
    ) -> None:
        """Обновить состояние и при необходимости плавно переместить головку."""
        self._tape = tape
        self._state = state
        self._status = status
        if follow_head:
            self._view_offset = 0

        target = float(tape.head_pos)
        if not self._has_position or not animate or abs(target - self._visual_head) > 10.0:
            self._head_anim.stop()
            self._visual_head = target
            self._has_position = True
            self.update()
            return

        if not math.isclose(target, self._visual_head, abs_tol=1e-4):
            self._head_anim.stop()
            self._head_anim.setStartValue(self._visual_head)
            self._head_anim.setEndValue(target)
            self._head_anim.start()
        else:
            self.update()

    def shift_view(self, delta_cells: int) -> None:
        """Сдвинуть видимое окно просмотра ленты вручную."""
        self._view_offset += delta_cells
        self.update()

    def center_on_head(self) -> None:
        """Вернуть центр просмотра на считывающую головку."""
        self._view_offset = 0
        self.update()

    def paintEvent(self, event) -> None:  # noqa: N802
        super().paintEvent(event)
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)

        rect = self.rect()
        painter.fillRect(rect, QColor("#ffffff"))

        if self._tape is None:
            return

        cell_w = 50.0
        cell_h = 52.0
        gap = 6.0
        step = cell_w + gap
        available_w = max(120.0, rect.width() - 32.0)
        visible_count = max(7, int(available_w // step))
        if visible_count % 2 == 0:
            visible_count -= 1

        center_pos = self._visual_head + float(self._view_offset)
        base_idx = int(math.floor(center_pos))
        half = visible_count // 2 + 1
        start_idx = base_idx - half
        end_idx = base_idx + half

        center_x = rect.width() / 2.0
        cell_y = 50.0

        if self._status is MachineStatus.HALTED:
            head_border = QColor("#3e8e68")
            head_fill = QColor("#eaf6f0")
            badge_bg = QColor("#3e8e68")
        elif self._status is MachineStatus.ERROR:
            head_border = QColor("#c25555")
            head_fill = QColor("#fdf0f0")
            badge_bg = QColor("#c25555")
        else:
            head_border = QColor("#4a6fa5")
            head_fill = QColor("#ecf2f9")
            badge_bg = QColor("#4a6fa5")

        index_font = QFont("Inter", 9)
        sym_font = QFont("Noto Sans Mono", 15, QFont.Weight.DemiBold)
        badge_font = QFont("Inter", 10, QFont.Weight.DemiBold)

        painter.save()
        painter.setClipRect(QRectF(10.0, 0.0, max(20.0, rect.width() - 20.0), float(rect.height())))

        for cell_idx in range(start_idx, end_idx + 1):
            x = center_x - cell_w / 2.0 + (cell_idx - center_pos) * step
            if x + cell_w < 8.0 or x > rect.width() - 8.0:
                continue

            cell_rect = QRectF(x, cell_y, cell_w, cell_h)
            symbol = self._tape.read(cell_idx)
            is_head = cell_idx == self._tape.head_pos
            is_blank = symbol == self._tape.blank

            if is_head:
                painter.setPen(QPen(head_border, 2.2))
                painter.setBrush(QBrush(head_fill))
            else:
                painter.setPen(QPen(QColor("#d2dae6"), 1.2))
                painter.setBrush(QBrush(QColor("#f8fafc" if is_blank else "#ffffff")))

            painter.drawRoundedRect(cell_rect, 9, 9)

            painter.setFont(sym_font)
            painter.setPen(QColor("#94a3b8") if (is_blank and not is_head) else QColor("#1f2937"))
            painter.drawText(cell_rect, Qt.AlignmentFlag.AlignCenter, symbol)

            painter.setFont(index_font)
            painter.setPen(QColor("#4a6fa5" if is_head else "#94a3b8"))
            idx_rect = QRectF(x, cell_y + cell_h + 6, cell_w, 18)
            painter.drawText(idx_rect, Qt.AlignmentFlag.AlignCenter, str(cell_idx))

        # Анимированный указатель головки и бейдж текущего состояния
        head_cx = center_x + (self._visual_head - center_pos) * step
        badge_w = max(56.0, float(len(self._state) * 9 + 24))
        badge_rect = QRectF(head_cx - badge_w / 2.0, 8.0, badge_w, 24.0)
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(QBrush(badge_bg))
        painter.drawRoundedRect(badge_rect, 7, 7)

        painter.setFont(badge_font)
        painter.setPen(QColor("#ffffff"))
        painter.drawText(badge_rect, Qt.AlignmentFlag.AlignCenter, self._state)

        triangle = QPolygonF(
            [
                QPointF(head_cx - 6.5, 36.0),
                QPointF(head_cx + 6.5, 36.0),
                QPointF(head_cx, 45.0),
            ]
        )
        painter.setBrush(QBrush(badge_bg))
        painter.drawPolygon(triangle)
        painter.restore()
