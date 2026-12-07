"""Чистый выпадающий список QComboBox внутри окна (защита от прозрачности/dim Hyprland)."""

from __future__ import annotations

from PySide6.QtCore import QEvent, QObject, QPoint, Qt
from PySide6.QtGui import QColor
from PySide6.QtWidgets import (
    QApplication,
    QComboBox,
    QGraphicsDropShadowEffect,
    QListView,
    QWidget,
)


class _ComboOverlayManager(QObject):
    """Отображает выпадающий список поверх главного окна вместо системного Popup."""

    def __init__(self, combo: QComboBox) -> None:
        super().__init__(combo)
        self._combo = combo
        self._popup: QListView | None = None
        self._app_filter_installed = False

        combo.installEventFilter(self)

    def _ensure_popup(self, host: QWidget) -> QListView:
        if self._popup is not None and self._popup.parentWidget() is host:
            return self._popup

        if self._popup is not None:
            self._popup.deleteLater()

        view = QListView(host)
        view.setObjectName("comboOverlayList")
        view.setUniformItemSizes(True)
        view.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        view.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        view.setMouseTracking(True)
        view.setAutoFillBackground(True)
        view.clicked.connect(self._on_item_clicked)

        shadow = QGraphicsDropShadowEffect(view)
        shadow.setBlurRadius(18)
        shadow.setOffset(0, 4)
        shadow.setColor(QColor(15, 23, 42, 34))
        view.setGraphicsEffect(shadow)
        view.hide()

        self._popup = view
        return view

    def show_overlay(self) -> None:
        combo = self._combo
        if not combo.isEnabled() or combo.count() == 0:
            return
        host = combo.window()
        if host is None:
            return

        if self._popup is not None and self._popup.isVisible():
            self.hide_overlay()
            return

        popup = self._ensure_popup(host)
        popup.setModel(combo.model())
        popup.setModelColumn(combo.modelColumn())
        cur_idx = combo.model().index(combo.currentIndex(), combo.modelColumn())
        if cur_idx.isValid():
            popup.setCurrentIndex(cur_idx)

        row_h = max(28, popup.sizeHintForRow(0))
        visible_rows = min(combo.count(), 10)
        popup_h = visible_rows * row_h + 10
        content_w = popup.sizeHintForColumn(combo.modelColumn()) + 28
        popup_w = max(combo.width(), min(content_w, host.width() - 24))

        below_pos = combo.mapTo(host, QPoint(0, combo.height() + 4))
        x = max(8, min(below_pos.x(), host.width() - popup_w - 8))
        y = below_pos.y()
        if y + popup_h > host.height() - 8:
            above_y = combo.mapTo(host, QPoint(0, -popup_h - 4)).y()
            if above_y >= 8:
                y = above_y

        popup.setGeometry(x, y, popup_w, popup_h)
        popup.show()
        popup.raise_()
        if cur_idx.isValid():
            popup.scrollTo(cur_idx)

        app = QApplication.instance()
        if app is not None and not self._app_filter_installed:
            app.installEventFilter(self)
            self._app_filter_installed = True

    def hide_overlay(self) -> None:
        if self._popup is not None and self._popup.isVisible():
            self._popup.hide()
        app = QApplication.instance()
        if app is not None and self._app_filter_installed:
            app.removeEventFilter(self)
            self._app_filter_installed = False

    def _on_item_clicked(self, index) -> None:
        row = index.row()
        self.hide_overlay()
        if row >= 0:
            self._combo.setCurrentIndex(row)
            self._combo.activated.emit(row)

    def eventFilter(self, watched: QObject, event: QEvent) -> bool:  # noqa: N802
        etype = event.type()
        if watched is self._combo:
            if etype == QEvent.Type.MouseButtonPress and getattr(event, "button", lambda: None)() == Qt.MouseButton.LeftButton:
                self._combo.setFocus()
                self.show_overlay()
                return True
            if etype == QEvent.Type.KeyPress:
                key = getattr(event, "key", lambda: None)()
                if key in (Qt.Key.Key_Space, Qt.Key.Key_F4):
                    self.show_overlay()
                    return True
                if key == Qt.Key.Key_Escape and self._popup is not None and self._popup.isVisible():
                    self.hide_overlay()
                    return True
            if etype == QEvent.Type.Hide:
                self.hide_overlay()
            return False

        if self._popup is not None and self._popup.isVisible():
            if etype == QEvent.Type.MouseButtonPress:
                if isinstance(watched, QWidget):
                    if (
                        watched is self._popup
                        or self._popup.isAncestorOf(watched)
                        or watched is self._combo
                        or self._combo.isAncestorOf(watched)
                    ):
                        return False
                self.hide_overlay()
            elif etype in (QEvent.Type.WindowDeactivate, QEvent.Type.Resize):
                if watched is self._combo.window():
                    self.hide_overlay()
        return False


def enable_inwindow_combo(combo: QComboBox) -> _ComboOverlayManager:
    """Подключить внутриоконный белый выпадающий список к переданному QComboBox."""
    existing = getattr(combo, "_overlay_manager", None)
    if isinstance(existing, _ComboOverlayManager):
        return existing
    manager = _ComboOverlayManager(combo)
    setattr(combo, "_overlay_manager", manager)
    return manager
