"""Тесты слоя хранения (SQLite / PostgreSQL-совместимый SQL), меток и логов."""

import json

import pytest

from turing_sim.core import BookmarkNotFoundError, DuplicateBookmarkError, TuringMachine, get_presets
from turing_sim.database import (
    ActivityLogRepository,
    BookmarkRepository,
    DatabaseConfig,
    DatabaseManager,
    init_schema,
    seed_demo_bookmarks_if_empty,
)


def _memory_db() -> DatabaseManager:
    db = DatabaseManager(DatabaseConfig(backend="sqlite", dsn=":memory:"))
    init_schema(db)
    return db


def test_seed_bookmarks_and_filter():
    db = _memory_db()
    try:
        inserted = seed_demo_bookmarks_if_empty(db)
        assert inserted == 5
        # Повторное заполнение не дублирует записи
        assert seed_demo_bookmarks_if_empty(db) == 0

        repo = BookmarkRepository(db)
        all_items = repo.get_all()
        assert len(all_items) == 5

        filtered = repo.get_all(query="палиндром")
        assert len(filtered) == 1
        assert "10101" in filtered[0].input_word
    finally:
        db.close()


def test_add_delete_and_delete_last_with_activity_logs():
    db = _memory_db()
    try:
        repo = BookmarkRepository(db)
        logs = ActivityLogRepository(db)
        preset = get_presets()["unary_multiplication"]
        res = TuringMachine(preset.program, "11*11").run()
        prog_json = json.dumps(preset.program.to_dict(), ensure_ascii=False)

        b1 = repo.add(
            label="Умножение 2x2",
            algorithm_name=preset.program.name,
            preset_key=preset.key,
            program_json=prog_json,
            input_word="11*11",
            output_word=res.final_output,
            steps=res.steps,
            head_span=res.max_head_span,
            final_state=res.final_state,
            notes="тест 1",
        )
        b2 = repo.add(
            label="Умножение 3x2",
            algorithm_name=preset.program.name,
            preset_key=preset.key,
            program_json=prog_json,
            input_word="111*11",
            output_word="111*11=111111",
            steps=106,
            head_span=14,
            final_state="qf",
        )

        # Повторное имя метки запрещено
        with pytest.raises(DuplicateBookmarkError):
            repo.add(
                label="Умножение 2x2",
                algorithm_name=preset.program.name,
                preset_key=preset.key,
                program_json=prog_json,
                input_word="11*11",
                output_word=res.final_output,
                steps=res.steps,
                head_span=res.max_head_span,
                final_state=res.final_state,
            )

        # Последнее удаление удаляет b2
        removed_last = repo.delete_last()
        assert removed_last.bookmark_id == b2.bookmark_id
        assert [bm.bookmark_id for bm in repo.get_all()] == [b1.bookmark_id]

        # Удаление оставшейся b1 и попытка удалить из пустой таблицы
        repo.delete(b1.bookmark_id)
        with pytest.raises(BookmarkNotFoundError):
            repo.delete_last()

        entries = logs.get_all()
        actions = [e.action for e in entries]
        assert "saved_bookmark" in actions
        assert "deleted_last" in actions
        assert "deleted_bookmark" in actions
    finally:
        db.close()
