"""Репозитории работы с сохранёнными метками и журналом действий в БД."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from typing import Any

from turing_sim.core.exceptions import (
    BookmarkNotFoundError,
    DuplicateBookmarkError,
    ValidationError,
)
from turing_sim.database.connection import DatabaseManager


@dataclass(frozen=True)
class SavedBookmark:
    """Сохранённая в БД метка (конфигурация и результат запуска МТ)."""

    bookmark_id: int
    label: str
    algorithm_name: str
    preset_key: str
    program_json: str
    input_word: str
    output_word: str
    steps: int
    head_span: int
    final_state: str
    notes: str
    created_at: str


@dataclass(frozen=True)
class ActivityLogEntry:
    """Запись журнала активности пользователя."""

    log_id: int
    bookmark_id: int | None
    action: str
    details: str
    created_at: str


def _fmt_ts(value: Any) -> str:
    if isinstance(value, datetime):
        return value.isoformat()
    return str(value)


class BookmarkRepository:
    """CRUD-операции для таблицы saved_bookmarks с логированием действий."""

    def __init__(self, db: DatabaseManager) -> None:
        self._db = db

    @staticmethod
    def _row_to_bookmark(row: tuple[Any, ...]) -> SavedBookmark:
        return SavedBookmark(
            bookmark_id=int(row[0]),
            label=str(row[1]),
            algorithm_name=str(row[2]),
            preset_key=str(row[3]),
            program_json=str(row[4]),
            input_word=str(row[5]),
            output_word=str(row[6]),
            steps=int(row[7]),
            head_span=int(row[8]),
            final_state=str(row[9]),
            notes=str(row[10] or ""),
            created_at=_fmt_ts(row[11]),
        )

    def add(
        self,
        *,
        label: str,
        algorithm_name: str,
        preset_key: str,
        program_json: str,
        input_word: str,
        output_word: str,
        steps: int,
        head_span: int,
        final_state: str,
        notes: str = "",
    ) -> SavedBookmark:
        """Сохранить новую метку в БД и записать событие в журнал активности."""
        cleaned_label = (label or "").strip()
        if not cleaned_label:
            raise ValidationError("Название метки не может быть пустым.")
        if len(cleaned_label) > 120:
            raise ValidationError("Название метки не должно превышать 120 символов.")

        with self._db.transaction() as cur:
            cur.execute(
                "SELECT id FROM saved_bookmarks WHERE LOWER(label) = LOWER(%s)",
                (cleaned_label,),
            )
            if cur.fetchone() is not None:
                raise DuplicateBookmarkError(
                    f"Метка с названием «{cleaned_label}» уже существует в базе данных."
                )

            cur.execute(
                """
                INSERT INTO saved_bookmarks (
                    label, algorithm_name, preset_key, program_json,
                    input_word, output_word, steps, head_span, final_state, notes
                )
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                RETURNING id, label, algorithm_name, preset_key, program_json,
                          input_word, output_word, steps, head_span, final_state, notes, created_at
                """,
                (
                    cleaned_label,
                    algorithm_name.strip(),
                    preset_key.strip() or "custom",
                    program_json,
                    input_word,
                    output_word,
                    int(steps),
                    int(head_span),
                    final_state.strip(),
                    (notes or "").strip(),
                ),
            )
            row = cur.fetchone()
            assert row is not None
            saved = self._row_to_bookmark(row)
            details = (
                f"Сохранена метка «{saved.label}» ({saved.algorithm_name}, "
                f"вход «{saved.input_word or '_'}» → «{saved.output_word or '_'}», {saved.steps} шагов)"
            )
            cur.execute(
                """
                INSERT INTO activity_logs (bookmark_id, action, details)
                VALUES (%s, %s, %s)
                """,
                (saved.bookmark_id, "saved_bookmark", details),
            )
        return saved

    def get_all(
        self,
        algorithm_filter: str | None = None,
        query: str | None = None,
    ) -> list[SavedBookmark]:
        """Получить все сохранённые метки (новые сверху) с опциональным отбором через filter()."""
        with self._db.transaction() as cur:
            cur.execute(
                """
                SELECT id, label, algorithm_name, preset_key, program_json,
                       input_word, output_word, steps, head_span, final_state, notes, created_at
                FROM saved_bookmarks
                ORDER BY id DESC
                """
            )
            rows = cur.fetchall()
        items = [self._row_to_bookmark(row) for row in rows]

        q_clean = (query or "").strip().lower()
        alg_clean = (algorithm_filter or "").strip()

        def _matches(item: SavedBookmark) -> bool:
            if alg_clean and alg_clean != "Все алгоритмы" and item.algorithm_name != alg_clean:
                return False
            if q_clean:
                haystack = f"{item.label} {item.algorithm_name} {item.input_word} {item.notes}".lower()
                return q_clean in haystack
            return True

        return list(filter(_matches, items))

    def get_by_id(self, bookmark_id: int) -> SavedBookmark:
        """Найти метку по идентификатору."""
        with self._db.transaction() as cur:
            cur.execute(
                """
                SELECT id, label, algorithm_name, preset_key, program_json,
                       input_word, output_word, steps, head_span, final_state, notes, created_at
                FROM saved_bookmarks
                WHERE id = %s
                """,
                (bookmark_id,),
            )
            row = cur.fetchone()
        if row is None:
            raise BookmarkNotFoundError(
                f"Метка #{bookmark_id} не найдена в базе данных."
            )
        return self._row_to_bookmark(row)

    def delete(self, bookmark_id: int) -> SavedBookmark:
        """Удалить метку по идентификатору и зафиксировать событие в журнале."""
        existing = self.get_by_id(bookmark_id)
        with self._db.transaction() as cur:
            cur.execute(
                "DELETE FROM saved_bookmarks WHERE id = %s",
                (bookmark_id,),
            )
            cur.execute(
                """
                INSERT INTO activity_logs (bookmark_id, action, details)
                VALUES (%s, %s, %s)
                """,
                (
                    bookmark_id,
                    "deleted_bookmark",
                    f"Удалена метка #{bookmark_id} «{existing.label}» ({existing.algorithm_name})",
                ),
            )
        return existing

    def delete_last(self) -> SavedBookmark:
        """Удалить последнюю добавленную метку из БД."""
        with self._db.transaction() as cur:
            cur.execute(
                """
                SELECT id, label, algorithm_name, preset_key, program_json,
                       input_word, output_word, steps, head_span, final_state, notes, created_at
                FROM saved_bookmarks
                ORDER BY id DESC
                LIMIT 1
                """
            )
            row = cur.fetchone()
            if row is None:
                raise BookmarkNotFoundError("В базе данных нет сохранённых меток для удаления.")
            last_item = self._row_to_bookmark(row)
            cur.execute(
                "DELETE FROM saved_bookmarks WHERE id = %s",
                (last_item.bookmark_id,),
            )
            cur.execute(
                """
                INSERT INTO activity_logs (bookmark_id, action, details)
                VALUES (%s, %s, %s)
                """,
                (
                    last_item.bookmark_id,
                    "deleted_last",
                    f"Удалена последняя метка #{last_item.bookmark_id} «{last_item.label}»",
                ),
            )
        return last_item


class ActivityLogRepository:
    """Чтение и запись событий журнала активности пользователя."""

    def __init__(self, db: DatabaseManager) -> None:
        self._db = db

    def get_all(self, limit: int = 120) -> list[ActivityLogEntry]:
        with self._db.transaction() as cur:
            cur.execute(
                """
                SELECT id, bookmark_id, action, details, created_at
                FROM activity_logs
                ORDER BY id DESC
                LIMIT %s
                """,
                (limit,),
            )
            rows = cur.fetchall()
        return [
            ActivityLogEntry(
                log_id=int(row[0]),
                bookmark_id=int(row[1]) if row[1] is not None else None,
                action=str(row[2]),
                details=str(row[3]),
                created_at=_fmt_ts(row[4]),
            )
            for row in rows
        ]

    def record(
        self,
        action: str,
        details: str,
        bookmark_id: int | None = None,
    ) -> ActivityLogEntry:
        with self._db.transaction() as cur:
            cur.execute(
                """
                INSERT INTO activity_logs (bookmark_id, action, details)
                VALUES (%s, %s, %s)
                RETURNING id, bookmark_id, action, details, created_at
                """,
                (bookmark_id, action, details),
            )
            row = cur.fetchone()
        assert row is not None
        return ActivityLogEntry(
            log_id=int(row[0]),
            bookmark_id=int(row[1]) if row[1] is not None else None,
            action=str(row[2]),
            details=str(row[3]),
            created_at=_fmt_ts(row[4]),
        )
