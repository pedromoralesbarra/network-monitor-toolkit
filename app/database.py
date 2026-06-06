import os
import sqlite3
from collections.abc import Generator
from pathlib import Path


def get_db_path() -> Path:
    raw_path = os.getenv("NETWORK_MONITOR_DB_PATH", "data/network_monitor.db")
    path = Path(raw_path)

    if path.is_absolute() or ".." in path.parts:
        raise RuntimeError("NETWORK_MONITOR_DB_PATH must be a safe relative path")
    if path.suffix.lower() not in {".db", ".sqlite"}:
        raise RuntimeError("NETWORK_MONITOR_DB_PATH must end with .db or .sqlite")

    return path


def get_connection(db_path: Path | None = None) -> sqlite3.Connection:
    path = db_path or get_db_path()
    path.parent.mkdir(parents=True, exist_ok=True)

    connection = sqlite3.connect(path)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")
    return connection


def init_db(db_path: Path | None = None) -> None:
    with get_connection(db_path) as connection:
        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS monitor_runs (
                id TEXT PRIMARY KEY,
                name TEXT,
                created_at TEXT NOT NULL,
                timeout_seconds REAL NOT NULL,
                total INTEGER NOT NULL,
                ok INTEGER NOT NULL,
                warning INTEGER NOT NULL,
                down INTEGER NOT NULL,
                error INTEGER NOT NULL,
                report_markdown TEXT NOT NULL,
                report_path TEXT
            )
            """
        )
        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS check_results (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                run_id TEXT NOT NULL,
                host TEXT NOT NULL,
                check_type TEXT NOT NULL,
                port INTEGER,
                scheme TEXT NOT NULL,
                path TEXT NOT NULL,
                status TEXT NOT NULL,
                checked_at TEXT NOT NULL,
                latency_ms REAL NOT NULL,
                http_status INTEGER,
                error TEXT,
                metadata_json TEXT NOT NULL,
                FOREIGN KEY(run_id) REFERENCES monitor_runs(id) ON DELETE CASCADE
            )
            """
        )
        connection.commit()


def get_db() -> Generator[sqlite3.Connection]:
    connection = get_connection()

    try:
        yield connection
    finally:
        connection.close()
