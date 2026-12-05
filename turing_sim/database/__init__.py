"""Пакет работы с базой данных (PostgreSQL в Docker и резервный SQLite)."""

from turing_sim.database.connection import DatabaseConfig, DatabaseManager
from turing_sim.database.repositories import (
    ActivityLogEntry,
    ActivityLogRepository,
    BookmarkRepository,
    SavedBookmark,
)
from turing_sim.database.schema import init_schema, seed_demo_bookmarks_if_empty

__all__ = [
    "ActivityLogEntry",
    "ActivityLogRepository",
    "BookmarkRepository",
    "DatabaseConfig",
    "DatabaseManager",
    "SavedBookmark",
    "init_schema",
    "seed_demo_bookmarks_if_empty",
]
