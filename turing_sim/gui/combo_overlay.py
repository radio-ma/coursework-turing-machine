"""Внутриоконные оверлеи для QComboBox, QMenuBar и QToolTip (без серого dim Hyprland)."""

from __future__ import annotations

from PySide6.QtCore import QEvent, QObject, QPoint, Qt
from PySide6.QtGui import QAction, QColor, QCursor
from PySide6.QtWidgets import (
    QApplication,
    QComboBox,
    QFrame,
    QGraphicsDropShadowEffect,
    QHBoxLayout,
    QLabel,
    QListView,
    QMenuBar,
    QPushButton,
    QVBoxLayout,
    QWidget,
)


def _event_global_pos(event: QEvent) -> QPoint:
    gp = getattr(event, "globalPosition", None)
    if gp is not None:
        return gp().toPoint()
    return QCursor.pos()


def _attach_soft_shadow(widget: QWidget) -> None:
    shadow = QGraphicsDropShadowEffect(widget)
    shadow.setBlurRadius(18)
    shadow.setOffset(0, 4)
    shadow.setColor(QColor(15, 23, 42, 34))
    widget.setGraphicsEffect(shadow)


class _ComboOverlayManager(QObject):
    """Отображает выпадающий список QComboBox поверх главного окна вместо системного Popup."""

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
        _attach_soft_shadow(view)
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
            if (
                etype == QEvent.Type.MouseButtonPress
                and getattr(event, "button", lambda: None)() == Qt.MouseButton.LeftButton
            ):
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
            if not isinstance(watched, QWidget):
                return False
            if etype == QEvent.Type.MouseButtonPress:
                gpos = _event_global_pos(event)
                in_popup = self._popup.rect().contains(self._popup.mapFromGlobal(gpos))
                in_combo = self._combo.rect().contains(self._combo.mapFromGlobal(gpos))
                if in_popup or in_combo:
                    return False
                self.hide_overlay()
            elif etype in (QEvent.Type.WindowDeactivate, QEvent.Type.Resize):
                if watched is self._combo.window():
                    self.hide_overlay()
        return False


class _MenuBarOverlayManager(QObject):
    """Отображает пункты верхнего QMenuBar в белом внутриоконном меню."""

    def __init__(self, host: QWidget, menubar: QMenuBar) -> None:
        super().__init__(menubar)
        self._host = host
        self._menubar = menubar
        self._frame: QFrame | None = None
        self._active_action: QAction | None = None
        self._app_filter_installed = False
        menubar.installEventFilter(self)

    def show_menu_for_action(self, top_action: QAction) -> None:
        menu = top_action.menu()
        if menu is None:
            return
        if self._frame is not None and self._frame.isVisible() and self._active_action is top_action:
            self.hide_menu()
            return

        self.hide_menu()
        frame = QFrame(self._host)
        frame.setObjectName("menuOverlayFrame")
        frame.setAutoFillBackground(True)
        lay = QVBoxLayout(frame)
        lay.setContentsMargins(6, 6, 6, 6)
        lay.setSpacing(2)

        buttons: list[QPushButton] = []
        max_row_w = 270
        for act in menu.actions():
            if act.isSeparator():
                sep = QFrame(frame)
                sep.setObjectName("menuOverlaySeparator")
                sep.setFixedHeight(1)
                lay.addWidget(sep)
                continue

            btn = QPushButton(frame)
            btn.setProperty("menuItem", True)
            btn.setEnabled(act.isEnabled())
            btn.setCursor(Qt.CursorShape.PointingHandCursor)

            row_lay = QHBoxLayout(btn)
            row_lay.setContentsMargins(10, 5, 10, 5)
            row_lay.setSpacing(20)

            text_lbl = QLabel(act.text().replace("&", ""), btn)
            text_lbl.setProperty("menuItemLabel", True)
            text_lbl.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents, True)
            row_lay.addWidget(text_lbl)
            row_lay.addStretch(1)

            row_w = text_lbl.sizeHint().width() + 44
            sc = act.shortcut().toString()
            if sc:
                sc_lbl = QLabel(sc, btn)
                sc_lbl.setProperty("menuShortcutLabel", True)
                sc_lbl.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents, True)
                row_lay.addWidget(sc_lbl)
                row_w += sc_lbl.sizeHint().width() + 20

            max_row_w = max(max_row_w, row_w)
            btn.setMinimumHeight(30)
            btn.clicked.connect(lambda _checked=False, a=act: self._trigger_action(a))
            buttons.append(btn)
            lay.addWidget(btn)

        for btn in buttons:
            btn.setMinimumWidth(max_row_w)

        _attach_soft_shadow(frame)
        frame.adjustSize()

        geo = self._menubar.actionGeometry(top_action)
        anchor = self._menubar.mapTo(self._host, QPoint(geo.left(), geo.bottom() + 2))
        x = max(8, min(anchor.x(), self._host.width() - frame.width() - 8))
        y = max(4, anchor.y())
        frame.move(x, y)
        frame.show()
        frame.raise_()

        self._frame = frame
        self._active_action = top_action

        app = QApplication.instance()
        if app is not None and not self._app_filter_installed:
            app.installEventFilter(self)
            self._app_filter_installed = True

    def _trigger_action(self, act: QAction) -> None:
        self.hide_menu()
        act.trigger()

    def hide_menu(self) -> None:
        if self._frame is not None:
            self._frame.hide()
            self._frame.deleteLater()
            self._frame = None
        self._active_action = None
        app = QApplication.instance()
        if app is not None and self._app_filter_installed:
            app.removeEventFilter(self)
            self._app_filter_installed = False

    def eventFilter(self, watched: QObject, event: QEvent) -> bool:  # noqa: N802
        etype = event.type()
        if watched is self._menubar:
            if etype == QEvent.Type.MouseButtonPress:
                pos = getattr(event, "position", lambda: None)()
                pt = pos.toPoint() if pos is not None else getattr(event, "pos", lambda: QPoint())()
                act = self._menubar.actionAt(pt)
                if act is not None and act.menu() is not None:
                    self.show_menu_for_action(act)
                    return True
            elif etype == QEvent.Type.MouseMove and self._frame is not None and self._frame.isVisible():
                pos = getattr(event, "position", lambda: None)()
                pt = pos.toPoint() if pos is not None else getattr(event, "pos", lambda: QPoint())()
                act = self._menubar.actionAt(pt)
                if act is not None and act.menu() is not None and act is not self._active_action:
                    self.show_menu_for_action(act)
                    return True
            return False

        if self._frame is not None and self._frame.isVisible():
            if not isinstance(watched, QWidget):
                return False
            if etype == QEvent.Type.MouseButtonPress:
                gpos = _event_global_pos(event)
                in_frame = self._frame.rect().contains(self._frame.mapFromGlobal(gpos))
                in_bar = self._menubar.rect().contains(self._menubar.mapFromGlobal(gpos))
                if in_frame or in_bar:
                    return False
                self.hide_menu()
            elif etype == QEvent.Type.KeyPress:
                if getattr(event, "key", lambda: None)() == Qt.Key.Key_Escape:
                    self.hide_menu()
                    return True
            elif etype in (QEvent.Type.WindowDeactivate, QEvent.Type.Resize):
                if watched is self._host:
                    self.hide_menu()
        return False


class _TooltipOverlayManager(QObject):
    """Заменяет системный жёлто-серый QToolTip на белую подсказку внутри окна."""

    def __init__(self, host: QWidget) -> None:
        super().__init__(host)
        self._host = host
        self._label = QLabel(host)
        self._label.setObjectName("inWindowToolTip")
        self._label.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents, True)
        self._label.setAutoFillBackground(True)
        _attach_soft_shadow(self._label)
        self._label.hide()
        self._target: QWidget | None = None

        app = QApplication.instance()
        if app is not None:
            app.installEventFilter(self)

    def _hide(self) -> None:
        self._label.hide()
        self._target = None

    def eventFilter(self, watched: QObject, event: QEvent) -> bool:  # noqa: N802
        etype = event.type()
        if etype == QEvent.Type.ToolTip and isinstance(watched, QWidget):
            if watched.window() is self._host and watched is not self._label:
                text = watched.toolTip().strip()
                if text:
                    self._target = watched
                    self._label.setText(text)
                    self._label.adjustSize()

                    cursor_local = self._host.mapFromGlobal(QCursor.pos())
                    x = cursor_local.x() + 12
                    y = cursor_local.y() + 20
                    if x + self._label.width() > self._host.width() - 8:
                        x = max(8, self._host.width() - self._label.width() - 8)
                    if y + self._label.height() > self._host.height() - 8:
                        y = max(8, cursor_local.y() - self._label.height() - 10)

                    self._label.move(x, y)
                    self._label.show()
                    self._label.raise_()
                return True

        if self._label.isVisible() and watched is self._target:
            if etype in (
                QEvent.Type.Leave,
                QEvent.Type.MouseButtonPress,
                QEvent.Type.Hide,
                QEvent.Type.FocusOut,
            ):
                self._hide()
        elif self._label.isVisible() and watched is self._host and etype in (
            QEvent.Type.WindowDeactivate,
            QEvent.Type.Resize,
        ):
            self._hide()
        return False


def enable_inwindow_combo(combo: QComboBox) -> _ComboOverlayManager:
    """Подключить внутриоконный белый выпадающий список к переданному QComboBox."""
    existing = getattr(combo, "_overlay_manager", None)
    if isinstance(existing, _ComboOverlayManager):
        return existing
    manager = _ComboOverlayManager(combo)
    setattr(combo, "_overlay_manager", manager)
    return manager


def enable_inwindow_menubar(host: QWidget, menubar: QMenuBar) -> _MenuBarOverlayManager:
    """Подключить внутриоконные белые выпадающие меню к верхнему QMenuBar."""
    existing = getattr(menubar, "_overlay_manager", None)
    if isinstance(existing, _MenuBarOverlayManager):
        return existing
    manager = _MenuBarOverlayManager(host, menubar)
    setattr(menubar, "_overlay_manager", manager)
    return manager


def enable_inwindow_tooltips(host: QWidget) -> _TooltipOverlayManager:
    """Подключить стильные светлые подсказки внутри главного окна."""
    existing = getattr(host, "_tooltip_overlay", None)
    if isinstance(existing, _TooltipOverlayManager):
        return existing
    manager = _TooltipOverlayManager(host)
    setattr(host, "_tooltip_overlay", manager)
    return manager
