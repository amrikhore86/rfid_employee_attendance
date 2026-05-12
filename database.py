"""
database.py — Data Access Layer
================================
Provides a clean, documented interface to the SQLite database.
All SQL is centralised here; no raw queries appear elsewhere.

Schema
------
employees (uid TEXT PK, name TEXT, department TEXT, status TEXT)
logs      (id INT PK AUTOINCREMENT, uid TEXT, timestamp DATETIME,
           event_type TEXT)   -- 'access' | 'blocked' | 'unknown'

Security notes
--------------
- All queries use parameterised statements; no string interpolation in SQL.
- UID values are validated against an allowlist regex before use.
- Name / department strings are length-limited and HTML-escaped before
  persistence to neutralise stored-XSS if values are ever rendered raw.
- WAL journal mode enables safe concurrent reads (Streamlit + service.py).
"""

from __future__ import annotations

import html
import re
import sqlite3
from contextlib import contextmanager
from dataclasses import dataclass
from datetime import datetime
from typing import Generator

import pandas as pd

# ── Constants ─────────────────────────────────────────────────────────────────
DB_PATH       = "system.db"
TIMESTAMP_FMT = "%Y-%m-%d %H:%M:%S"

# UID allowlist: 2–10 hex bytes separated by single spaces, e.g. "B9 50 F0 16"
_UID_RE       = re.compile(r"^[0-9A-Fa-f]{2}( [0-9A-Fa-f]{2}){1,9}$")
_MAX_NAME_LEN = 120
_MAX_DEPT_LEN = 80

EVENT_ACCESS  = "access"
EVENT_BLOCKED = "blocked"
EVENT_UNKNOWN = "unknown"
_VALID_EVENTS = {EVENT_ACCESS, EVENT_BLOCKED, EVENT_UNKNOWN}


# ── Input validation helpers ──────────────────────────────────────────────────

def validate_uid(uid: str) -> str:
    """
    Normalise and validate a raw UID string.

    Returns the upper-cased, stripped UID on success.
    Raises ValueError if the format does not match hex-byte pairs.
    """
    uid = uid.strip().upper()
    if not _UID_RE.match(uid):
        raise ValueError(
            f"Invalid UID format '{uid}'. "
            "Expected hex bytes separated by spaces, e.g. 'B9 50 F0 16'."
        )
    return uid


def sanitise_text(value: str, max_len: int, field: str) -> str:
    """
    Strip whitespace, HTML-escape, and enforce a maximum length.

    Raises ValueError for empty input or values exceeding max_len.
    """
    value = value.strip()
    if not value:
        raise ValueError(f"{field} must not be empty.")
    if len(value) > max_len:
        raise ValueError(f"{field} must be {max_len} characters or fewer.")
    return html.escape(value)


# ── Domain models ─────────────────────────────────────────────────────────────

@dataclass
class Employee:
    uid:        str
    name:       str
    department: str
    status:     str = "Active"


# ── Database class ────────────────────────────────────────────────────────────

class AccessDB:
    """
    Secure, thin wrapper around the SQLite database.

    All public methods validate inputs before touching the DB.
    No caller needs to write SQL or manage connections directly.

    Example
    -------
    >>> db = AccessDB()
    >>> db.initialise()
    >>> db.upsert_employee(Employee("B9 50 F0 16", "Priya Sharma", "Engineering"))
    >>> df = db.get_logs()
    """

    def __init__(self, path: str = DB_PATH) -> None:
        self._path = path

    # ── Connection helper ─────────────────────────────────────────────────────

    @contextmanager
    def _connect(self) -> Generator[sqlite3.Connection, None, None]:
        """
        Yield a connection with WAL mode enabled and foreign-key enforcement.
        Guarantees commit on success, rollback on exception, and always closes.
        """
        conn = sqlite3.connect(self._path)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA journal_mode = WAL")
        conn.execute("PRAGMA foreign_keys = ON")
        try:
            yield conn
            conn.commit()
        except Exception:
            conn.rollback()
            raise
        finally:
            conn.close()

    # ── Schema ────────────────────────────────────────────────────────────────

    def initialise(self) -> None:
        """
        Create tables and indexes if they do not already exist,
        then run any pending migrations against older schemas.
        """
        with self._connect() as conn:
            conn.executescript("""
                CREATE TABLE IF NOT EXISTS employees (
                    uid        TEXT PRIMARY KEY,
                    name       TEXT NOT NULL,
                    department TEXT NOT NULL,
                    status     TEXT NOT NULL DEFAULT 'Active'
                        CHECK(status IN ('Active','Blocked'))
                );

                CREATE TABLE IF NOT EXISTS logs (
                    id         INTEGER  PRIMARY KEY AUTOINCREMENT,
                    uid        TEXT     NOT NULL,
                    timestamp  DATETIME NOT NULL,
                    event_type TEXT     NOT NULL DEFAULT 'access'
                        CHECK(event_type IN ('access','blocked','unknown'))
                );

                CREATE INDEX IF NOT EXISTS idx_logs_uid ON logs(uid);
                CREATE INDEX IF NOT EXISTS idx_logs_ts  ON logs(timestamp DESC);
            """)

            # ── Migration: add event_type to logs if created by old schema ──
            existing_cols = {
                row[1]
                for row in conn.execute("PRAGMA table_info(logs)").fetchall()
            }
            if "event_type" not in existing_cols:
                conn.execute(
                    "ALTER TABLE logs ADD COLUMN "
                    "event_type TEXT NOT NULL DEFAULT 'access'"
                )

    # ── Employee operations ───────────────────────────────────────────────────

    def upsert_employee(self, employee: Employee) -> None:
        """Insert or replace an employee; validates all fields first."""
        uid  = validate_uid(employee.uid)
        name = sanitise_text(employee.name,       _MAX_NAME_LEN, "Name")
        dept = sanitise_text(employee.department, _MAX_DEPT_LEN, "Department")
        if employee.status not in ("Active", "Blocked"):
            raise ValueError(f"Invalid status: '{employee.status}'.")
        with self._connect() as conn:
            conn.execute(
                "INSERT OR REPLACE INTO employees (uid, name, department, status) "
                "VALUES (?, ?, ?, ?)",
                (uid, name, dept, employee.status),
            )

    def set_employee_status(self, uid: str, status: str) -> None:
        """Set an employee's status to 'Active' or 'Blocked'."""
        uid = validate_uid(uid)
        if status not in ("Active", "Blocked"):
            raise ValueError(f"Invalid status: '{status}'.")
        with self._connect() as conn:
            conn.execute(
                "UPDATE employees SET status = ? WHERE uid = ?",
                (status, uid),
            )

    def delete_employee(self, uid: str) -> None:
        """Remove an employee and cascade-delete their log entries."""
        uid = validate_uid(uid)
        with self._connect() as conn:
            conn.execute("DELETE FROM logs      WHERE uid = ?", (uid,))
            conn.execute("DELETE FROM employees WHERE uid = ?", (uid,))

    def get_employees(self) -> pd.DataFrame:
        """Return all employees sorted alphabetically by name."""
        with self._connect() as conn:
            return pd.read_sql(
                "SELECT uid, name, department, status FROM employees ORDER BY name",
                conn,
            )

    def get_employee(self, uid: str) -> Employee | None:
        """Fetch one employee by UID, or None if not found."""
        uid = validate_uid(uid)
        with self._connect() as conn:
            row = conn.execute(
                "SELECT uid, name, department, status FROM employees WHERE uid = ?",
                (uid,),
            ).fetchone()
        return Employee(**dict(row)) if row else None

    # ── Log operations ────────────────────────────────────────────────────────

    def insert_log(self, uid: str, event_type: str = EVENT_ACCESS) -> None:
        """
        Record a card scan event.

        For EVENT_UNKNOWN the UID is stored as-is (length-capped) because
        it may not conform to the standard hex-byte format.
        """
        if event_type not in _VALID_EVENTS:
            raise ValueError(f"Invalid event_type: '{event_type}'.")
        if event_type == EVENT_UNKNOWN:
            uid = uid.strip()[:64]          # light sanitisation only
        else:
            uid = validate_uid(uid)
        ts = datetime.now().strftime(TIMESTAMP_FMT)
        with self._connect() as conn:
            conn.execute(
                "INSERT INTO logs (uid, timestamp, event_type) VALUES (?, ?, ?)",
                (uid, ts, event_type),
            )

    def get_logs(
        self,
        uid:             str | None = None,
        limit:           int | None = None,
        include_unknown: bool       = True,
    ) -> pd.DataFrame:
        """
        Return access logs joined with employee details (LEFT JOIN so unknown
        UID rows still appear with null name/department).

        Columns returned
        ----------------
        Time, Name, Department, UID, Status, Event
        """
        params: list = []
        conditions: list[str] = []

        query = """
            SELECT
                l.timestamp                                  AS "Time",
                COALESCE(e.name, '— Unknown Card —')         AS "Name",
                COALESCE(e.department, '')                   AS "Department",
                l.uid                                        AS "UID",
                COALESCE(e.status, 'Unknown')                AS "Status",
                l.event_type                                 AS "Event"
            FROM logs l
            LEFT JOIN employees e ON l.uid = e.uid
        """

        if uid:
            uid = validate_uid(uid)
            conditions.append("l.uid = ?")
            params.append(uid)

        if not include_unknown:
            conditions.append("l.event_type != 'unknown'")

        if conditions:
            query += " WHERE " + " AND ".join(conditions)

        query += " ORDER BY l.timestamp DESC"

        if limit:
            query += " LIMIT ?"
            params.append(int(limit))

        with self._connect() as conn:
            return pd.read_sql(query, conn, params=params)

    def get_latest_log_id(self) -> int:
        """Return the MAX id in logs (0 if table is empty). Used for polling."""
        with self._connect() as conn:
            row = conn.execute("SELECT MAX(id) FROM logs").fetchone()
        return row[0] or 0

    def get_stats(self) -> dict:
        """Return headline KPI counts for the dashboard stat cards."""
        today = datetime.now().strftime("%Y-%m-%d")
        with self._connect() as conn:
            total_emp     = conn.execute("SELECT COUNT(*) FROM employees").fetchone()[0]
            active_emp    = conn.execute(
                "SELECT COUNT(*) FROM employees WHERE status='Active'"
            ).fetchone()[0]
            today_access  = conn.execute(
                "SELECT COUNT(*) FROM logs WHERE event_type='access' AND timestamp LIKE ?",
                (f"{today}%",),
            ).fetchone()[0]
            unknown_today = conn.execute(
                "SELECT COUNT(*) FROM logs WHERE event_type='unknown' AND timestamp LIKE ?",
                (f"{today}%",),
            ).fetchone()[0]

        return {
            "total_employees":   total_emp,
            "active_employees":  active_emp,
            "blocked_employees": total_emp - active_emp,
            "today_scans":       today_access,
            "unknown_today":     unknown_today,
        }
