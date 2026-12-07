"""Точка входа графического симулятора Машины Тьюринга (PySide6)."""

from __future__ import annotations

import os
import sys

from PySide6.QtGui import QColor, QPalette
from PySide6.QtWidgets import QApplication

from turing_sim.gui.main_window import MainWindow


def _apply_light_palette(app: QApplication) -> None:
    """Фиксируем стиль Fusion и светлую палитру независимо от темы ОС (qtengine)."""
    app.setStyle("Fusion")
    pal = QPalette()
    pal.setColor(QPalette.ColorRole.Window, QColor("#f6f7f9"))
    pal.setColor(QPalette.ColorRole.WindowText, QColor("#1f2937"))
    pal.setColor(QPalette.ColorRole.Base, QColor("#ffffff"))
    pal.setColor(QPalette.ColorRole.AlternateBase, QColor("#f8fafc"))
    pal.setColor(QPalette.ColorRole.Text, QColor("#1f2937"))
    pal.setColor(QPalette.ColorRole.Button, QColor("#ffffff"))
    pal.setColor(QPalette.ColorRole.ButtonText, QColor("#1f2937"))
    pal.setColor(QPalette.ColorRole.Highlight, QColor("#ecf2f9"))
    pal.setColor(QPalette.ColorRole.HighlightedText, QColor("#1f2937"))
    pal.setColor(QPalette.ColorRole.ToolTipBase, QColor("#ffffff"))
    pal.setColor(QPalette.ColorRole.ToolTipText, QColor("#1f2937"))
    app.setPalette(pal)


def _configure_qt_platform(env: dict[str, str] | os._Environ[str] = os.environ) -> None:
    """Избежать смещения выпадающих списков QtWayland при дробном QT_SCALE_FACTOR."""
    scale = env.get("QT_SCALE_FACTOR", "").strip()
    has_custom_scale = bool(scale) and scale not in {"1", "1.0"}
    platform = env.get("QT_QPA_PLATFORM", "").strip().lower()
    if (
        has_custom_scale
        and env.get("WAYLAND_DISPLAY")
        and env.get("DISPLAY")
        and platform in {"", "wayland;xcb", "xcb;wayland"}
    ):
        env["QT_QPA_PLATFORM"] = "xcb"


def main() -> int:
    _configure_qt_platform()
    app = QApplication(sys.argv)
    app.setApplicationName("TuringMachineSimulator")
    _apply_light_palette(app)
    window = MainWindow()
    window.show()
    return app.exec()


if __name__ == "__main__":
    raise SystemExit(main())
