"""Контроллер вкладки «Метки и журнал (БД)»."""

from __future__ import annotations

import json
from typing import Callable

from PySide6.QtCore import Qt
from PySide6.QtWidgets import QHeaderView, QTableWidgetItem

from turing_sim.core import TuringError, TuringMachine
from turing_sim.database import (
    ActivityLogRepository,
    BookmarkRepository,
    DatabaseConfig,
    DatabaseManager,
    SavedBookmark,
    init_schema,
    seed_demo_bookmarks_if_empty,
)
from turing_sim.gui.ui_mainwindow import Ui_MainWindow


class DatabaseController:
    """Управление сохранёнными метками в PostgreSQL/SQLite и журналом действий."""

    def __init__(
        self,
        ui: Ui_MainWindow,
        get_machine_state: Callable[[], tuple[TuringMachine, str]],
        on_load_bookmark: Callable[[SavedBookmark], None],
        on_status: Callable[[str], None],
        db_config: DatabaseConfig | None = None,
    ) -> None:
        self._ui = ui
        self._get_machine_state = get_machine_state
        self._on_load_bookmark = on_load_bookmark
        self._on_status = on_status

        self.db = DatabaseManager(db_config)
        init_schema(self.db)
        seeded = seed_demo_bookmarks_if_empty(self.db)
        self.bookmarks = BookmarkRepository(self.db)
        self.logs = ActivityLogRepository(self.db)

        self._configure_tables()
        self._connect_signals()
        self._update_db_badge()

        existing = self.bookmarks.get_all()
        if seeded > 0:
            self.logs.record(
                "loaded_from_db",
                f"Инициализация БД ({self.db.backend.upper()}): добавлено и загружено {seeded} стартовых меток",
            )
        else:
            self.logs.record(
                "loaded_from_db",
                f"Старт приложения ({self.db.backend.upper()}): загружено меток — {len(existing)}",
            )
        self.refresh_tables()

    def _configure_tables(self) -> None:
        bh = self._ui.bookmarksTable.horizontalHeader()
        bh.setSectionResizeMode(0, QHeaderView.ResizeMode.ResizeToContents)
        bh.setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)
        bh.setSectionResizeMode(2, QHeaderView.ResizeMode.ResizeToContents)
        bh.setSectionResizeMode(3, QHeaderView.ResizeMode.ResizeToContents)
        bh.setSectionResizeMode(4, QHeaderView.ResizeMode.ResizeToContents)
        bh.setSectionResizeMode(5, QHeaderView.ResizeMode.Stretch)
        bh.setSectionResizeMode(6, QHeaderView.ResizeMode.ResizeToContents)

        ah = self._ui.activityTable.horizontalHeader()
        ah.setSectionResizeMode(0, QHeaderView.ResizeMode.ResizeToContents)
        ah.setSectionResizeMode(1, QHeaderView.ResizeMode.ResizeToContents)
        ah.setSectionResizeMode(2, QHeaderView.ResizeMode.ResizeToContents)
        ah.setSectionResizeMode(3, QHeaderView.ResizeMode.Stretch)

    def _connect_signals(self) -> None:
        ui = self._ui
        ui.saveBookmarkBtn.clicked.connect(self.save_current_bookmark)
        ui.bookmarkSearchEdit.textChanged.connect(self.refresh_bookmarks_only)
        ui.loadBookmarkBtn.clicked.connect(self.load_selected_bookmark)
        ui.bookmarksTable.itemDoubleClicked.connect(lambda _item: self.load_selected_bookmark())
        ui.deleteBookmarkBtn.clicked.connect(self.delete_selected_bookmark)
        ui.deleteLastBookmarkBtn.clicked.connect(self.delete_last_bookmark)
        ui.refreshDbBtn.clicked.connect(self.refresh_tables)

    def _update_db_badge(self) -> None:
        lbl = self._ui.dbStatusLabel
        if self.db.backend == "postgres":
            lbl.setText("БД: PostgreSQL (Docker)")
            lbl.setProperty("dbMode", "postgres")
        else:
            lbl.setText("БД: SQLite (локально)")
            lbl.setProperty("dbMode", "sqlite")
        lbl.style().unpolish(lbl)
        lbl.style().polish(lbl)

    def _set_feedback(self, message: str, kind: str = "normal") -> None:
        lbl = self._ui.dbFeedbackLabel
        lbl.setText(message)
        lbl.setProperty("feedback", kind if kind in ("error", "success") else "normal")
        lbl.style().unpolish(lbl)
        lbl.style().polish(lbl)

    def record_event(self, action: str, details: str, bookmark_id: int | None = None) -> None:
        """Записать событие в журнал БД и обновить таблицу логов."""
        try:
            self.logs.record(action, details, bookmark_id=bookmark_id)
            self._populate_activity_table()
        except TuringError:
            pass

    def save_current_bookmark(self) -> SavedBookmark | None:
        """Сохранить текущую конфигурацию симулятора в таблицу saved_bookmarks."""
        machine, preset_key = self._get_machine_state()
        label = self._ui.bookmarkLabelEdit.text().strip()
        notes = self._ui.bookmarkNotesEdit.text().strip()
        if not label:
            input_preview = machine.initial_input or "λ"
            label = f"{machine.program.name} ({input_preview})"

        output_word = machine.tape.content()
        program_json = json.dumps(machine.program.to_dict(), ensure_ascii=False)
        try:
            saved = self.bookmarks.add(
                label=label,
                algorithm_name=machine.program.name,
                preset_key=preset_key,
                program_json=program_json,
                input_word=machine.initial_input,
                output_word=output_word,
                steps=machine.step_count,
                head_span=machine.head_span,
                final_state=machine.state,
                notes=notes,
            )
            self._ui.bookmarkLabelEdit.clear()
            self._ui.bookmarkNotesEdit.clear()
            self.refresh_tables()
            self._set_feedback(
                f"Метка «{saved.label}» сохранена в БД (#{saved.bookmark_id}).",
                "success",
            )
            self._on_status(f"Метка «{saved.label}» сохранена в БД")
            return saved
        except TuringError as exc:
            self._set_feedback(str(exc), "error")
            self._on_status(f"Ошибка БД: {exc}")
            return None

    def load_selected_bookmark(self) -> None:
        """Загрузить выбранную в таблице метку на ленту симулятора."""
        bookmark_id = self._selected_bookmark_id()
        if bookmark_id is None:
            self._set_feedback("Выберите строку в таблице меток.", "error")
            return
        try:
            bm = self.bookmarks.get_by_id(bookmark_id)
            self._on_load_bookmark(bm)
            self.logs.record(
                "loaded_bookmark",
                f"Загружена на ленту метка #{bm.bookmark_id} «{bm.label}» (вход «{bm.input_word}»)",
                bookmark_id=bm.bookmark_id,
            )
            self.refresh_tables()
            self._set_feedback(f"Загружена метка #{bm.bookmark_id} «{bm.label}».", "success")
        except TuringError as exc:
            self._set_feedback(str(exc), "error")

    def delete_selected_bookmark(self) -> None:
        """Удалить выделенную метку из БД."""
        bookmark_id = self._selected_bookmark_id()
        if bookmark_id is None:
            self._set_feedback("Выберите метку для удаления.", "error")
            return
        try:
            removed = self.bookmarks.delete(bookmark_id)
            self.refresh_tables()
            self._set_feedback(
                f"Метка #{removed.bookmark_id} «{removed.label}» удалена.",
                "success",
            )
            self._on_status(f"Удалена метка «{removed.label}»")
        except TuringError as exc:
            self._set_feedback(str(exc), "error")

    def delete_last_bookmark(self) -> None:
        """Удалить самую последнюю сохранённую метку (LIFO)."""
        try:
            removed = self.bookmarks.delete_last()
            self.refresh_tables()
            self._set_feedback(
                f"Удалена последняя метка #{removed.bookmark_id} «{removed.label}».",
                "success",
            )
            self._on_status(f"Последнее удаление: «{removed.label}»")
        except TuringError as exc:
            self._set_feedback(str(exc), "error")
            self._on_status(str(exc))

    def _selected_bookmark_id(self) -> int | None:
        row = self._ui.bookmarksTable.currentRow()
        if row < 0:
            return None
        item = self._ui.bookmarksTable.item(row, 0)
        if item is None:
            return None
        try:
            return int(item.text())
        except ValueError:
            return None

    def refresh_bookmarks_only(self) -> None:
        query = self._ui.bookmarkSearchEdit.text().strip() or None
        items = self.bookmarks.get_all(query=query)
        table = self._ui.bookmarksTable
        table.setRowCount(len(items))
        for row, item in enumerate(items):
            cells = [
                str(item.bookmark_id),
                item.label,
                item.algorithm_name,
                f"{item.input_word or 'λ'} → {item.output_word or 'λ'}",
                str(item.steps),
                item.notes or "—",
                item.created_at.replace("T", " ")[:19],
            ]
            for col, val in enumerate(cells):
                cell = QTableWidgetItem(val)
                if col in (0, 4, 6):
                    cell.setTextAlignment(
                        Qt.AlignmentFlag.AlignCenter | Qt.AlignmentFlag.AlignVCenter
                    )
                table.setItem(row, col, cell)
            table.setRowHeight(row, 28)

    def _populate_activity_table(self) -> None:
        entries = self.logs.get_all(limit=120)
        table = self._ui.activityTable
        table.setRowCount(len(entries))
        for row, entry in enumerate(entries):
            cells = [str(entry.log_id), entry.action, entry.created_at, entry.details]
            for col, val in enumerate(cells):
                cell = QTableWidgetItem(val)
                if col in (0, 1, 2):
                    cell.setTextAlignment(
                        Qt.AlignmentFlag.AlignCenter | Qt.AlignmentFlag.AlignVCenter
                    )
                table.setItem(row, col, cell)
            table.setRowHeight(row, 27)

    def refresh_tables(self) -> None:
        """Обновить таблицы меток и журнала активности из БД."""
        self.refresh_bookmarks_only()
        self._populate_activity_table()

    def close(self) -> None:
        self.db.close()
