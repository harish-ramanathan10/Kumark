"""SQLite storage (data/kumark.db)."""
from __future__ import annotations

import json
import sqlite3
import threading
import time
from typing import Any

from . import config

SCHEMA = """
CREATE TABLE IF NOT EXISTS student (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  name TEXT NOT NULL,
  grade TEXT DEFAULT '',
  subject TEXT DEFAULT 'Math',
  level TEXT NOT NULL DEFAULT 'A',
  next_sheet INTEGER NOT NULL DEFAULT 1,
  notes TEXT DEFAULT '',
  active INTEGER NOT NULL DEFAULT 1,
  created_at REAL NOT NULL
);
CREATE TABLE IF NOT EXISTS submission (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  student_id INTEGER NOT NULL REFERENCES student(id) ON DELETE CASCADE,
  level TEXT DEFAULT '',
  first_sheet INTEGER,
  sheet_count INTEGER,
  filename TEXT DEFAULT '',
  pdf_path TEXT NOT NULL,
  page_count INTEGER DEFAULT 0,
  status TEXT NOT NULL DEFAULT 'uploaded',
  progress REAL DEFAULT 0,
  message TEXT DEFAULT '',
  error TEXT DEFAULT '',
  score REAL,
  max_score REAL,
  summary TEXT DEFAULT '{}',
  model TEXT DEFAULT '',
  sample_truth TEXT DEFAULT '',
  grading_seconds REAL,
  tutor_seconds REAL,
  minutes REAL,
  minutes_source TEXT DEFAULT '',
  approved_by INTEGER,
  grades TEXT DEFAULT '',
  created_at REAL NOT NULL,
  graded_at REAL,
  approved_at REAL
);
CREATE TABLE IF NOT EXISTS page (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  submission_id INTEGER NOT NULL REFERENCES submission(id) ON DELETE CASCADE,
  page_no INTEGER NOT NULL,
  image_path TEXT NOT NULL,
  width INTEGER,
  height INTEGER,
  width_pt REAL,
  height_pt REAL,
  sheet_label TEXT DEFAULT '',
  level TEXT DEFAULT '',
  sheet_number INTEGER,
  side TEXT DEFAULT '',
  time_start TEXT DEFAULT '',
  time_end TEXT DEFAULT '',
  minutes REAL,
  topic TEXT DEFAULT '',
  grade_table TEXT DEFAULT '',
  status TEXT DEFAULT 'pending',
  score REAL,
  max_score REAL,
  raw TEXT DEFAULT ''
);
CREATE TABLE IF NOT EXISTS question (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  page_id INTEGER NOT NULL REFERENCES page(id) ON DELETE CASCADE,
  submission_id INTEGER NOT NULL REFERENCES submission(id) ON DELETE CASCADE,
  position INTEGER NOT NULL,
  number TEXT NOT NULL,
  question_text TEXT DEFAULT '',
  student_answer TEXT DEFAULT '',
  correct_answer TEXT DEFAULT '',
  working TEXT DEFAULT '',
  mark REAL NOT NULL,
  ai_mark REAL NOT NULL,
  feedback TEXT DEFAULT '',
  skill TEXT DEFAULT '',
  confidence REAL DEFAULT 1,
  box TEXT DEFAULT '',
  number_box TEXT DEFAULT '',
  needs_review INTEGER NOT NULL DEFAULT 0,
  reviewed_at REAL
);
CREATE TABLE IF NOT EXISTS event (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  submission_id INTEGER,
  type TEXT NOT NULL,
  at REAL NOT NULL,
  meta TEXT DEFAULT '{}'
);
CREATE TABLE IF NOT EXISTS account (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  email TEXT NOT NULL UNIQUE COLLATE NOCASE,
  name TEXT NOT NULL,
  pw_hash TEXT NOT NULL,
  created_at REAL NOT NULL,
  last_login REAL
);
CREATE TABLE IF NOT EXISTS session (
  token_hash TEXT PRIMARY KEY,
  account_id INTEGER NOT NULL REFERENCES account(id) ON DELETE CASCADE,
  created_at REAL NOT NULL,
  expires_at REAL NOT NULL
);
CREATE INDEX IF NOT EXISTS ix_sub_student ON submission(student_id);
CREATE INDEX IF NOT EXISTS ix_q_sub ON question(submission_id);
CREATE INDEX IF NOT EXISTS ix_page_sub ON page(submission_id);
"""

_local = threading.local()
_write_lock = threading.RLock()


def connect() -> sqlite3.Connection:
    path = config.DATA / "kumark.db"
    conn = getattr(_local, "conn", None)
    if conn is not None and getattr(_local, "path", None) == path:
        return conn
    config.ensure_dirs()
    conn = sqlite3.connect(path, timeout=30, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL")
    conn.execute("PRAGMA foreign_keys=ON")
    conn.executescript(SCHEMA)
    _migrate(conn)
    _local.conn, _local.path = conn, path
    return conn


MIGRATIONS = {
    "submission": {"minutes": "REAL", "minutes_source": "TEXT DEFAULT ''", "approved_by": "INTEGER", "grades": "TEXT DEFAULT ''"},
    "page": {"level": "TEXT DEFAULT ''", "sheet_number": "INTEGER", "side": "TEXT DEFAULT ''",
             "time_start": "TEXT DEFAULT ''", "time_end": "TEXT DEFAULT ''", "minutes": "REAL",
             "width_pt": "REAL", "height_pt": "REAL", "grade_table": "TEXT DEFAULT ''"},
    "question": {"number_box": "TEXT DEFAULT ''"},
}


def _migrate(conn: sqlite3.Connection) -> None:
    """Add columns that newer versions need to a database made by an older one."""
    with _write_lock:
        for table, cols in MIGRATIONS.items():
            have = {r[1] for r in conn.execute(f"PRAGMA table_info({table})")}
            for col, decl in cols.items():
                if col not in have:
                    conn.execute(f"ALTER TABLE {table} ADD COLUMN {col} {decl}")
        conn.commit()


def q(sql: str, args: tuple | list = ()) -> list[dict[str, Any]]:
    return [dict(r) for r in connect().execute(sql, args).fetchall()]


def one(sql: str, args: tuple | list = ()) -> dict[str, Any] | None:
    r = connect().execute(sql, args).fetchone()
    return dict(r) if r else None


def run(sql: str, args: tuple | list = ()) -> int:
    with _write_lock:
        conn = connect()
        cur = conn.execute(sql, args)
        conn.commit()
        return cur.lastrowid


def insert(table: str, row: dict[str, Any]) -> int:
    cols = ", ".join(row)
    marks = ", ".join("?" for _ in row)
    return run(f"INSERT INTO {table} ({cols}) VALUES ({marks})", list(row.values()))


def update(table: str, row_id: int, changes: dict[str, Any]) -> None:
    if changes:
        sets = ", ".join(f"{k}=?" for k in changes)
        run(f"UPDATE {table} SET {sets} WHERE id=?", [*changes.values(), row_id])


def log_event(submission_id: int | None, type_: str, **meta: Any) -> None:
    insert("event", {"submission_id": submission_id, "type": type_, "at": time.time(), "meta": json.dumps(meta)})


def close() -> None:
    conn = getattr(_local, "conn", None)
    if conn is not None:
        conn.close()
        _local.conn = None
