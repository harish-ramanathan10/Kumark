"""SQLite storage for the Kumark station (one file: data/kumark.db)."""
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
  display_name TEXT NOT NULL,
  grade TEXT DEFAULT '',
  subject TEXT DEFAULT 'Math',
  level TEXT NOT NULL,
  next_sheet INTEGER NOT NULL DEFAULT 1,
  active INTEGER NOT NULL DEFAULT 1,
  created_at REAL NOT NULL
);
CREATE TABLE IF NOT EXISTS batch (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  student_id INTEGER NOT NULL REFERENCES student(id),
  level TEXT NOT NULL,
  first_sheet INTEGER NOT NULL,
  count INTEGER NOT NULL,
  sides INTEGER NOT NULL DEFAULT 2,
  status TEXT NOT NULL DEFAULT 'setup',
  message TEXT DEFAULT '',
  progress REAL DEFAULT 0,
  error TEXT DEFAULT '',
  started_at REAL NOT NULL,
  finished_at REAL
);
CREATE TABLE IF NOT EXISTS page (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  batch_id INTEGER NOT NULL REFERENCES batch(id),
  sheet_id TEXT,
  side TEXT NOT NULL,
  scan_path TEXT NOT NULL,
  scan_index INTEGER NOT NULL,
  match_score REAL,
  align_score REAL,
  homography TEXT,
  status TEXT NOT NULL DEFAULT 'scanned',
  score INTEGER
);
CREATE TABLE IF NOT EXISTS answer (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  page_id INTEGER NOT NULL REFERENCES page(id),
  question_no INTEGER NOT NULL,
  crop_path TEXT,
  ink_ratio REAL,
  read_text TEXT,
  confidence REAL,
  key_text TEXT,
  verdict TEXT,
  ai_verdict TEXT,
  needs_review INTEGER NOT NULL DEFAULT 0,
  review_reason TEXT DEFAULT '',
  source TEXT DEFAULT 'ai',
  reviewed_at REAL
);
CREATE TABLE IF NOT EXISTS print_job (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  batch_id INTEGER NOT NULL REFERENCES batch(id),
  pdf_path TEXT NOT NULL,
  duplex INTEGER NOT NULL,
  status TEXT NOT NULL,
  sent_at REAL NOT NULL
);
CREATE TABLE IF NOT EXISTS event (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  batch_id INTEGER,
  type TEXT NOT NULL,
  at REAL NOT NULL,
  meta TEXT DEFAULT '{}'
);
CREATE TABLE IF NOT EXISTS ai_cache (
  crop_hash TEXT PRIMARY KEY,
  model TEXT,
  read_text TEXT,
  confidence REAL,
  legible INTEGER,
  created_at REAL NOT NULL
);
CREATE TABLE IF NOT EXISTS calibration (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  side TEXT NOT NULL,
  matrix TEXT NOT NULL,
  rms_mm REAL,
  created_at REAL NOT NULL
);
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
    _local.conn, _local.path = conn, path
    return conn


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
    if not changes:
        return
    sets = ", ".join(f"{k}=?" for k in changes)
    run(f"UPDATE {table} SET {sets} WHERE id=?", [*changes.values(), row_id])


def log_event(batch_id: int | None, type_: str, **meta: Any) -> None:
    insert("event", {"batch_id": batch_id, "type": type_, "at": time.time(), "meta": json.dumps(meta)})


def close() -> None:
    conn = getattr(_local, "conn", None)
    if conn is not None:
        conn.close()
        _local.conn = None
