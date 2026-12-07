"""Главное окно симулятора Машины Тьюринга на базе Qt Designer (.ui)."""

from __future__ import annotations

from PySide6.QtGui import QCloseEvent
from PySide6.QtWidgets import QMainWindow, QMessageBox

from turing_sim import __version__
from turing_sim.database import DatabaseConfig, SavedBookmark
from turing_sim.gui.combo_overlay import (
    enable_inwindow_menubar,
    enable_inwindow_tooltips,
)
from turing_sim.gui.database_controller import DatabaseController
from turing_sim.gui.simulator_controller import SimulatorController
from turing_sim.gui.styles import LIGHT_STYLESHEET
from turing_sim.gui.trace_controller import TraceController
from turing_sim.gui.ui_mainwindow import Ui_MainWindow


class MainWindow(QMainWindow):
    """Главное окно, объединяющее скомпилированную форму Qt Designer и контроллеры."""

    def __init__(self, db_config: DatabaseConfig | None = None) -> None:
        super().__init__()
        self.ui = Ui_MainWindow()
        self.ui.setupUi(self)
        self.setStyleSheet(LIGHT_STYLESHEET)
        enable_inwindow_menubar(self, self.menuBar())
        enable_inwindow_tooltips(self)

        self.trace_ctrl = TraceController(self.ui)
        self.db_ctrl = DatabaseController(
            self.ui,
            get_machine_state=lambda: (
                self.sim_ctrl.machine,
                self.sim_ctrl.current_preset_key,
            ),
            on_load_bookmark=self._load_bookmark_into_simulator,
            on_status=self._set_status,
            db_config=db_config,
        )
        self.sim_ctrl = SimulatorController(
            self,
            self.ui,
            on_trace_updated=self._sync_trace,
            on_status=self._set_status,
            on_quick_save_bookmark=self._quick_save_bookmark,
            on_log_event=self.db_ctrl.record_event,
        )
        self._sync_trace()
        self._connect_menu_actions()

        count = len(self.db_ctrl.bookmarks.get_all())
        self._set_status(
            f"Готово к работе • БД: {self.db_ctrl.db.backend.upper()} (загружено меток: {count})"
        )

    def _connect_menu_actions(self) -> None:
        ui = self.ui
        ui.actionImportJson.triggered.connect(self.sim_ctrl.import_json)
        ui.actionExportJson.triggered.connect(self.sim_ctrl.export_json)
        ui.actionExit.triggered.connect(self.close)

        ui.actionStep.triggered.connect(self.sim_ctrl.step_forward)
        ui.actionPlayPause.triggered.connect(self.sim_ctrl.toggle_autoplay)
        ui.actionRunAll.triggered.connect(self.sim_ctrl.run_to_end)
        ui.actionReset.triggered.connect(self.sim_ctrl.reset_machine)

        ui.actionSaveBookmark.triggered.connect(self._quick_save_bookmark)
        ui.actionDeleteLastBookmark.triggered.connect(self.db_ctrl.delete_last_bookmark)
        ui.actionRefreshDb.triggered.connect(self.db_ctrl.refresh_tables)

        ui.actionHelp.triggered.connect(self._show_help)
        ui.actionAbout.triggered.connect(self._show_about)

    def _sync_trace(self) -> None:
        if hasattr(self, "sim_ctrl"):
            self.trace_ctrl.update_trace(self.sim_ctrl.machine.trace)

    def _set_status(self, message: str) -> None:
        self.statusBar().showMessage(message, 6000)

    def _quick_save_bookmark(self) -> None:
        saved = self.db_ctrl.save_current_bookmark()
        if saved is not None:
            self.sim_ctrl._set_feedback(
                f"Метка #{saved.bookmark_id} «{saved.label}» сохранена в БД.", "success"
            )

    def _load_bookmark_into_simulator(self, bookmark: SavedBookmark) -> None:
        self.sim_ctrl.load_from_bookmark(bookmark)
        self.ui.tabs.setCurrentWidget(self.ui.tabSimulator)

    def closeEvent(self, event: QCloseEvent) -> None:  # noqa: N802
        self.sim_ctrl.stop_autoplay()
        self.db_ctrl.close()
        super().closeEvent(event)

    def _show_help(self) -> None:
        QMessageBox.information(
            self,
            "Краткая справка",
            (
                "<b>Симулятор Машины Тьюринга</b><br><br>"
                "• Выберите один из готовых алгоритмов или отредактируйте таблицу переходов δ(q, s).<br>"
                "• Укажите входное слово на ленте и нажмите <b>Загрузить на ленту</b>.<br>"
                "• Используйте <b>Вперёд →</b> (F7), <b>← Назад</b>, <b>Автопуск</b> (F8) "
                "или <b>Выполнить до конца</b> (F9).<br>"
                "• На вкладке <b>Метки и журнал (БД)</b> можно сохранять метки состояния в БД "
                "(PostgreSQL / SQLite), загружать их на ленту, выполнять последнее удаление и "
                "просматривать журнал действий.<br>"
                "• На вкладке <b>Трассировка и сложность</b> доступны журнал конфигураций и график T(n)."
            ),
        )

    def _show_about(self) -> None:
        QMessageBox.about(
            self,
            "О программе",
            (
                f"<b>Симулятор Машины Тьюринга (v{__version__})</b><br>"
                "Курсовая работа по дисциплине «Теория алгоритмов»<br>"
                "Тема: Реализация алгоритма на Машине Тьюринга<br><br>"
                "Выполнил: Суворов Иван Андреевич (Б.ПИН.РИС-24.06)<br>"
                f"Стек: Python 3.12, PySide6 (Qt Designer), QPropertyAnimation, Matplotlib, "
                f"{self.db_ctrl.db.backend.upper()}, Docker, pytest"
            ),
        )
