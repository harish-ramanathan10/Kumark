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
  subject TEXT DEFAULT 'math',
  level TEXT NOT NULL DEFAULT 'A',
  next_sheet INTEGER NOT NULL DEFAULT 1,
  notes TEXT DEFAULT '',
  active INTEGER NOT NULL DEFAULT 1,
  short_name TEXT DEFAULT '',
  workload TEXT DEFAULT '',
  workload_pos INTEGER NOT NULL DEFAULT 0,
  created_at REAL NOT NULL
);
CREATE TABLE IF NOT EXISTS stack (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  created_at REAL NOT NULL,
  created_by INTEGER,
  scanner_mode TEXT NOT NULL DEFAULT 'one_side',
  status TEXT NOT NULL DEFAULT 'uploading',
  files TEXT DEFAULT '[]',
  page_count INTEGER DEFAULT 0,
  sheet_count INTEGER DEFAULT 0,
  progress REAL DEFAULT 0,
  message TEXT DEFAULT '',
  error TEXT DEFAULT '',
  problem TEXT DEFAULT '',
  decisions TEXT DEFAULT '{}',
  started_at REAL,
  sorted_at REAL,
  printed_at REAL
);
CREATE TABLE IF NOT EXISTS stack_run (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  stack_id INTEGER NOT NULL REFERENCES stack(id) ON DELETE CASCADE,
  start_idx INTEGER NOT NULL,
  end_idx INTEGER NOT NULL,
  student_id INTEGER REFERENCES student(id) ON DELETE SET NULL,
  state TEXT NOT NULL DEFAULT 'unknown',
  written_name TEXT DEFAULT '',
  reason TEXT DEFAULT '',
  suggestions TEXT DEFAULT '[]',
  tags TEXT DEFAULT '[]'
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
  kind TEXT NOT NULL DEFAULT 'upload',
  stack_id INTEGER REFERENCES stack(id) ON DELETE CASCADE,
  stack_pos INTEGER,
  tags TEXT DEFAULT '[]',
  workload_index INTEGER,
  created_at REAL NOT NULL,
  graded_at REAL,
  approved_at REAL
);
CREATE TABLE IF NOT EXISTS page (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  submission_id INTEGER REFERENCES submission(id) ON DELETE SET NULL,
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
  raw TEXT DEFAULT '',
  stack_id INTEGER REFERENCES stack(id) ON DELETE CASCADE,
  part INTEGER,
  pass_no INTEGER,
  pass_pos INTEGER,
  sheet_idx INTEGER,
  face TEXT DEFAULT '',
  written_name TEXT DEFAULT '',
  own_name TEXT DEFAULT '',
  blank INTEGER DEFAULT 0,
  upside_down INTEGER DEFAULT 0,
  rot INTEGER DEFAULT 0,
  sheet_confidence REAL DEFAULT 1,
  fingerprint TEXT DEFAULT '',
  corrected TEXT DEFAULT '',
  truth TEXT DEFAULT ''
);
CREATE TABLE IF NOT EXISTS question (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  page_id INTEGER NOT NULL REFERENCES page(id) ON DELETE CASCADE,
  submission_id INTEGER REFERENCES submission(id) ON DELETE SET NULL,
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
INDEXES = """
CREATE INDEX IF NOT EXISTS ix_page_stack ON page(stack_id);
CREATE INDEX IF NOT EXISTS ix_run_stack ON stack_run(stack_id);
CREATE INDEX IF NOT EXISTS ix_sub_stack ON submission(stack_id);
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
    conn.executescript(INDEXES)
    _local.conn, _local.path = conn, path
    return conn


MIGRATIONS = {
    "student": {"short_name": "TEXT DEFAULT ''", "workload": "TEXT DEFAULT ''", "workload_pos": "INTEGER NOT NULL DEFAULT 0",
                "sheet_known": "INTEGER NOT NULL DEFAULT 1", "summary": "TEXT DEFAULT ''", "summary_key": "TEXT DEFAULT ''"},
    "submission": {"minutes": "REAL", "minutes_source": "TEXT DEFAULT ''", "approved_by": "INTEGER", "grades": "TEXT DEFAULT ''",
                   "kind": "TEXT NOT NULL DEFAULT 'upload'", "stack_id": "INTEGER REFERENCES stack(id) ON DELETE CASCADE",
                   "stack_pos": "INTEGER", "tags": "TEXT DEFAULT '[]'", "workload_index": "INTEGER", "reviewed_at": "REAL"},
    "page": {"subject": "TEXT DEFAULT ''", "level": "TEXT DEFAULT ''", "sheet_number": "INTEGER", "side": "TEXT DEFAULT ''",
             "time_start": "TEXT DEFAULT ''", "time_end": "TEXT DEFAULT ''", "minutes": "REAL",
             "width_pt": "REAL", "height_pt": "REAL", "grade_table": "TEXT DEFAULT ''",
             "stack_id": "INTEGER REFERENCES stack(id) ON DELETE CASCADE", "part": "INTEGER", "pass_no": "INTEGER",
             "pass_pos": "INTEGER", "sheet_idx": "INTEGER", "face": "TEXT DEFAULT ''", "written_name": "TEXT DEFAULT ''",
             "own_name": "TEXT DEFAULT ''", "blank": "INTEGER DEFAULT 0", "upside_down": "INTEGER DEFAULT 0",
             "rot": "INTEGER DEFAULT 0", "sheet_confidence": "REAL DEFAULT 1", "fingerprint": "TEXT DEFAULT ''",
             "corrected": "TEXT DEFAULT ''", "truth": "TEXT DEFAULT ''"},
    "question": {"number_box": "TEXT DEFAULT ''"},
}


def _relax(conn: sqlite3.Connection, table: str) -> None:
    """Databases from 2.2 and earlier require every page and question to belong
    to a worksheet. Pages of a stack exist before they are sorted, so rebuild
    those tables with submission_id optional (the data is kept as it is)."""
    info = conn.execute(f"PRAGMA table_info({table})").fetchall()
    col = next((r for r in info if r[1] == "submission_id"), None)
    if col is None or not col[3]:  # already optional
        return
    sql = conn.execute("SELECT sql FROM sqlite_master WHERE type='table' AND name=?", (table,)).fetchone()[0]
    new_sql = sql.replace("submission_id INTEGER NOT NULL REFERENCES submission(id) ON DELETE CASCADE",
                          "submission_id INTEGER REFERENCES submission(id) ON DELETE SET NULL")
    if new_sql == sql:
        return
    cols = ", ".join(r[1] for r in info)
    conn.execute("PRAGMA foreign_keys=OFF")
    try:
        conn.execute("BEGIN")
        conn.execute(new_sql.replace(f"CREATE TABLE {table}", f"CREATE TABLE {table}_new", 1).replace(f'CREATE TABLE "{table}"', f"CREATE TABLE {table}_new", 1))
        conn.execute(f"INSERT INTO {table}_new ({cols}) SELECT {cols} FROM {table}")
        conn.execute(f"DROP TABLE {table}")
        conn.execute(f"ALTER TABLE {table}_new RENAME TO {table}")
        conn.execute("COMMIT")
    except Exception:
        conn.execute("ROLLBACK")
        raise
    finally:
        conn.execute("PRAGMA foreign_keys=ON")


def _migrate(conn: sqlite3.Connection) -> None:
    """Add columns that newer versions need to a database made by an older one."""
    with _write_lock:
        for table, cols in MIGRATIONS.items():
            have = {r[1] for r in conn.execute(f"PRAGMA table_info({table})")}
            for col, decl in cols.items():
                if col not in have:
                    conn.execute(f"ALTER TABLE {table} ADD COLUMN {col} {decl}")
        conn.execute("UPDATE student SET subject='math' WHERE subject IS NULL OR lower(subject) NOT IN ('math','reading') OR subject='Math'")
        conn.execute("UPDATE student SET subject='reading' WHERE subject='Reading'")
        conn.commit()
        for table in ("page", "question"):
            _relax(conn, table)
        conn.executescript("CREATE INDEX IF NOT EXISTS ix_q_sub ON question(submission_id);"
                           "CREATE INDEX IF NOT EXISTS ix_page_sub ON page(submission_id);")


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
