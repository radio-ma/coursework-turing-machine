"""Точка входа графического симулятора Машины Тьюринга (PySide6)."""

from __future__ import annotations

import sys

from PySide6.QtWidgets import QApplication

from turing_sim.gui.main_window import MainWindow


def main() -> int:
    app = QApplication(sys.argv)
    app.setApplicationName("TuringMachineSimulator")
    window = MainWindow()
    window.show()
    return app.exec()


if __name__ == "__main__":
    raise SystemExit(main())
