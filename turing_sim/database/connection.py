"""Подключение к базе данных (PostgreSQL в Docker или локальный SQLite)."""

from __future__ import annotations

import os
import sqlite3
from collections.abc import Iterator, Sequence
from contextlib import contextmanager
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from dotenv import load_dotenv

from turing_sim.core.exceptions import DatabaseError

load_dotenv()

PROJECT_ROOT = Path(__file__).resolve().parents[2]
DEFAULT_SQLITE_PATH = PROJECT_ROOT / "turing_sim.db"


@dataclass(frozen=True)
class DatabaseConfig:
    """Конфигурация подключения к базе данных."""

    backend: str
    dsn: str

    @classmethod
    def from_env(cls) -> DatabaseConfig:
        url = (
            os.getenv("TURING_DATABASE_URL")
            or os.getenv("DATABASE_URL")
            or ""
        ).strip()
        if url.startswith(("postgresql://", "postgres://")):
            return cls(backend="postgres", dsn=url)

        pg_password = os.getenv("TURING_DB_PASSWORD", "").strip()
        if pg_password:
            host = os.getenv("TURING_DB_HOST", "127.0.0.1").strip()
            port = os.getenv("TURING_DB_PORT", "5434").strip()
            name = os.getenv("TURING_DB_NAME", "turing_sim").strip()
            user = os.getenv("TURING_DB_USER", "turing_user").strip()
            dsn = f"postgresql://{user}:{pg_password}@{host}:{port}/{name}"
            return cls(backend="postgres", dsn=dsn)

        sqlite_path = os.getenv("TURING_SQLITE_PATH", "").strip()
        if sqlite_path:
            return cls(backend="sqlite", dsn=sqlite_path)
        return cls(backend="sqlite", dsn=str(DEFAULT_SQLITE_PATH))


class CursorAdapter:
    """Единый интерфейс курсора поверх psycopg и sqlite3."""

    def __init__(self, raw_cursor: Any, backend: str) -> None:
        self._cursor = raw_cursor
        self._backend = backend

    def execute(self, sql: str, params: Sequence[Any] = ()) -> CursorAdapter:
        adapted_sql = sql.replace("%s", "?") if self._backend == "sqlite" else sql
        try:
            self._cursor.execute(adapted_sql, tuple(params))
        except Exception as exc:
            raise DatabaseError(f"Ошибка выполнения SQL-запроса: {exc}") from exc
        return self

    def fetchone(self) -> tuple[Any, ...] | None:
        row = self._cursor.fetchone()
        return tuple(row) if row is not None else None

    def fetchall(self) -> list[tuple[Any, ...]]:
        return [tuple(row) for row in self._cursor.fetchall()]


class DatabaseManager:
    """Менеджер подключений и транзакций к PostgreSQL или SQLite."""

    def __init__(self, config: DatabaseConfig | None = None) -> None:
        self.config = config or DatabaseConfig.from_env()
        self._memory_conn: sqlite3.Connection | None = None
        if self.config.backend == "sqlite" and self.config.dsn == ":memory:":
            self._memory_conn = self._open_sqlite(":memory:")

    @staticmethod
    def _open_sqlite(dsn: str) -> sqlite3.Connection:
        conn = sqlite3.connect(dsn, check_same_thread=False)
        conn.execute("PRAGMA foreign_keys = ON;")
        conn.create_function(
            "LOWER", 1, lambda val: val.lower() if isinstance(val, str) else val
        )
        return conn

    @property
    def backend(self) -> str:
        return self.config.backend

    @contextmanager
    def transaction(self) -> Iterator[CursorAdapter]:
        if self.config.backend == "postgres":
            try:
                import psycopg
            except ImportError as exc:
                raise DatabaseError(
                    "Библиотека psycopg не установлена."
                ) from exc
            try:
                conn = psycopg.connect(self.config.dsn, connect_timeout=4)
            except Exception as exc:
                raise DatabaseError(
                    f"Не удалось подключиться к PostgreSQL ({exc}). "
                    "Убедитесь, что контейнер Docker запущен (docker compose up -d)."
                ) from exc
            try:
                with conn.cursor() as cur:
                    yield CursorAdapter(cur, "postgres")
                conn.commit()
            except Exception:
                conn.rollback()
                raise
            finally:
                conn.close()
        else:
            if self._memory_conn is not None:
                conn = self._memory_conn
                close_after = False
            else:
                db_path = Path(self.config.dsn)
                if db_path.parent and str(db_path.parent) != ".":
                    db_path.parent.mkdir(parents=True, exist_ok=True)
                conn = self._open_sqlite(self.config.dsn)
                close_after = True
            try:
                cur = conn.cursor()
                yield CursorAdapter(cur, "sqlite")
                conn.commit()
            except Exception:
                conn.rollback()
                raise
            finally:
                if close_after:
                    conn.close()

    def close(self) -> None:
        if self._memory_conn is not None:
            self._memory_conn.close()
            self._memory_conn = None
