"""Схема таблиц базы данных и наполнение стартовыми метками Машины Тьюринга."""

from __future__ import annotations

import json

from turing_sim.core.machine import TuringMachine
from turing_sim.core.presets import get_presets
from turing_sim.database.connection import DatabaseManager

POSTGRES_SCHEMA_SQL: tuple[str, ...] = (
    """
    CREATE TABLE IF NOT EXISTS saved_bookmarks (
        id SERIAL PRIMARY KEY,
        label VARCHAR(120) NOT NULL UNIQUE,
        algorithm_name VARCHAR(120) NOT NULL,
        preset_key VARCHAR(64) NOT NULL DEFAULT 'custom',
        program_json TEXT NOT NULL,
        input_word TEXT NOT NULL,
        output_word TEXT NOT NULL,
        steps INTEGER NOT NULL CHECK (steps >= 0),
        head_span INTEGER NOT NULL CHECK (head_span >= 1),
        final_state VARCHAR(64) NOT NULL,
        notes TEXT NOT NULL DEFAULT '',
        created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
    );
    """,
    """
    CREATE TABLE IF NOT EXISTS activity_logs (
        id SERIAL PRIMARY KEY,
        bookmark_id INTEGER NULL,
        action VARCHAR(40) NOT NULL,
        details TEXT NOT NULL,
        created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
    );
    """,
)

SQLITE_SCHEMA_SQL: tuple[str, ...] = (
    """
    CREATE TABLE IF NOT EXISTS saved_bookmarks (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        label TEXT NOT NULL UNIQUE,
        algorithm_name TEXT NOT NULL,
        preset_key TEXT NOT NULL DEFAULT 'custom',
        program_json TEXT NOT NULL,
        input_word TEXT NOT NULL,
        output_word TEXT NOT NULL,
        steps INTEGER NOT NULL CHECK (steps >= 0),
        head_span INTEGER NOT NULL CHECK (head_span >= 1),
        final_state TEXT NOT NULL,
        notes TEXT NOT NULL DEFAULT '',
        created_at TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%S', 'now', 'localtime'))
    );
    """,
    """
    CREATE TABLE IF NOT EXISTS activity_logs (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        bookmark_id INTEGER NULL,
        action TEXT NOT NULL,
        details TEXT NOT NULL,
        created_at TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%S', 'now', 'localtime'))
    );
    """,
)


def init_schema(db: DatabaseManager) -> None:
    """Создать таблицы базы данных при первом запуске."""
    statements = (
        POSTGRES_SCHEMA_SQL if db.backend == "postgres" else SQLITE_SCHEMA_SQL
    )
    with db.transaction() as cur:
        for sql in statements:
            cur.execute(sql)


def seed_demo_bookmarks_if_empty(db: DatabaseManager) -> int:
    """Добавить эталонные метки алгоритмов, если таблица пуста."""
    from turing_sim.database.repositories import BookmarkRepository

    repo = BookmarkRepository(db)
    if repo.get_all():
        return 0

    presets = get_presets()
    demo_specs = (
        ("Эталон: инкремент 3 → 4", "unary_increment", "111", "Унарный инкремент"),
        ("Эталон: сложение 3 + 2", "unary_addition", "111+11", "Линейное сложение"),
        ("Эталон: инверсия 1011001", "bitwise_inversion", "1011001", "Побитовая инверсия"),
        ("Эталон: палиндром 10101", "binary_palindrome", "10101", "Ожидаемый итог Y"),
        ("Эталон: умножение 3 × 2", "unary_multiplication", "111*11", "Итог 111*11=111111"),
    )

    added = 0
    for label, key, inp, notes in demo_specs:
        preset = presets[key]
        res = TuringMachine(preset.program, inp).run()
        repo.add(
            label=label,
            algorithm_name=preset.title,
            preset_key=key,
            program_json=json.dumps(preset.program.to_dict(), ensure_ascii=False),
            input_word=inp,
            output_word=res.final_output,
            steps=res.steps,
            head_span=res.max_head_span,
            final_state=res.final_state,
            notes=notes,
        )
        added += 1
    return added
