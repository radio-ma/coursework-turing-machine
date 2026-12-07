"""Точка входа графического симулятора Машины Тьюринга (PySide6)."""

from __future__ import annotations

import os
import sys

from PySide6.QtWidgets import QApplication

from turing_sim.gui.main_window import MainWindow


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
    window = MainWindow()
    window.show()
    return app.exec()


if __name__ == "__main__":
    raise SystemExit(main())
