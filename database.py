"""
database.py — Data Access Layer
================================
Provides a clean, documented interface to the SQLite database.
All SQL is centralised here; no raw queries appear elsewhere.

Schema
------
employees(uid TEXT PK, name TEXT, department TEXT, status TEXT)
logs(id INT PK AUTOINCREMENT, uid TEXT FK, timestamp DATETIME)
"""

from __future__ import annotations

import sqlite3
from contextlib import contextmanager
from dataclasses import dataclass
from datetime import datetime
from typing import Generator

import pandas as pd

# ── Constants ────────────────────────────────────────────────────────────────
DB_PATH = "system.db"
TIMESTAMP_FMT = "%Y-%m-%d %H:%M:%S"


# ── Domain models ────────────────────────────────────────────────────────────

@dataclass
class Employee:
    uid: str
    name: str
    department: str
    status: str = "Active"


@dataclass
class LogEntry:
    uid: str
    timestamp: str
    name: str | None = None
    department: str | None = None


# ── Database class ───────────────────────────────────────────────────────────

class AccessDB:
    """
    Thin wrapper around the SQLite database.

    Usage
    -----
    >>> db = AccessDB()
    >>> db.initialise()           # create tables if they don't exist
    >>> db.upsert_employee(...)   # register / update a card
    >>> df = db.get_logs()        # fetch logs as a DataFrame
    """

    def __init__(self, path: str = DB_PATH) -> None:
        self._path = path

    # ── Context manager ──────────────────────────────────────────────────────

    @contextmanager
    def _connect(self) -> Generator[sqlite3.Connection, None, None]:
        """Yield a connection and guarantee commit + close."""
        conn = sqlite3.connect(self._path)
        conn.row_factory = sqlite3.Row          # column-name access
        conn.execute("PRAGMA foreign_keys = ON")
        try:
            yield conn
            conn.commit()
        except Exception:
            conn.rollback()
            raise
        finally:
            conn.close()

    # ── Schema ───────────────────────────────────────────────────────────────

    def initialise(self) -> None:
        """Create tables and indexes if they do not already exist."""
        with self._connect() as conn:
            conn.executescript("""
                CREATE TABLE IF NOT EXISTS employees (
                    uid        TEXT PRIMARY KEY,
                    name       TEXT NOT NULL,
                    department TEXT NOT NULL,
                    status     TEXT NOT NULL DEFAULT 'Active'
                );

                CREATE TABLE IF NOT EXISTS logs (
                    id        INTEGER PRIMARY KEY AUTOINCREMENT,
                    uid       TEXT    NOT NULL,
                    timestamp DATETIME NOT NULL
                );

                CREATE INDEX IF NOT EXISTS idx_logs_uid
                    ON logs(uid);

                CREATE INDEX IF NOT EXISTS idx_logs_ts
                    ON logs(timestamp DESC);
            """)

    # ── Employee operations ──────────────────────────────────────────────────

    def upsert_employee(self, employee: Employee) -> None:
        """Insert or replace an employee record."""
        with self._connect() as conn:
            conn.execute(
                "INSERT OR REPLACE INTO employees (uid, name, department, status) "
                "VALUES (?, ?, ?, ?)",
                (employee.uid, employee.name, employee.department, employee.status),
            )

    def set_employee_status(self, uid: str, status: str) -> None:
        """Toggle an employee's Active / Blocked status."""
        if status not in ("Active", "Blocked"):
            raise ValueError(f"Invalid status '{status}'; expected 'Active' or 'Blocked'.")
        with self._connect() as conn:
            conn.execute(
                "UPDATE employees SET status = ? WHERE uid = ?",
                (status, uid),
            )

    def delete_employee(self, uid: str) -> None:
        """Remove an employee (and their logs) from the database."""
        with self._connect() as conn:
            conn.execute("DELETE FROM logs     WHERE uid = ?", (uid,))
            conn.execute("DELETE FROM employees WHERE uid = ?", (uid,))

    def get_employees(self) -> pd.DataFrame:
        """Return all employees as a DataFrame."""
        with self._connect() as conn:
            return pd.read_sql("SELECT * FROM employees ORDER BY name", conn)

    def get_employee(self, uid: str) -> Employee | None:
        """Fetch a single employee by UID, or None if not found."""
        with self._connect() as conn:
            row = conn.execute(
                "SELECT uid, name, department, status FROM employees WHERE uid = ?",
                (uid,),
            ).fetchone()
        return Employee(**dict(row)) if row else None

    # ── Log operations ───────────────────────────────────────────────────────

    def insert_log(self, uid: str) -> None:
        """Record a successful card scan."""
        ts = datetime.now().strftime(TIMESTAMP_FMT)
        with self._connect() as conn:
            conn.execute(
                "INSERT INTO logs (uid, timestamp) VALUES (?, ?)",
                (uid, ts),
            )

    def get_logs(
        self,
        uid: str | None = None,
        limit: int | None = None,
    ) -> pd.DataFrame:
        """
        Return access logs joined with employee names/departments.

        Parameters
        ----------
        uid:   Filter to a single employee; None returns all.
        limit: Cap the number of rows returned.
        """
        params: list[str | int] = []

        query = """
            SELECT
                l.timestamp  AS "Time",
                e.name       AS "Name",
                e.department AS "Department",
                l.uid        AS "UID",
                e.status     AS "Status"
            FROM logs      l
            JOIN employees e ON l.uid = e.uid
        """

        if uid:
            query += " WHERE l.uid = ?"
            params.append(uid)

        query += " ORDER BY l.timestamp DESC"

        if limit:
            query += " LIMIT ?"
            params.append(limit)

        with self._connect() as conn:
            return pd.read_sql(query, conn, params=params)

    def get_stats(self) -> dict:
        """Return headline statistics for the dashboard cards."""
        with self._connect() as conn:
            total_employees = conn.execute(
                "SELECT COUNT(*) FROM employees"
            ).fetchone()[0]

            active_employees = conn.execute(
                "SELECT COUNT(*) FROM employees WHERE status = 'Active'"
            ).fetchone()[0]

            today = datetime.now().strftime("%Y-%m-%d")
            today_scans = conn.execute(
                "SELECT COUNT(*) FROM logs WHERE timestamp LIKE ?",
                (f"{today}%",),
            ).fetchone()[0]

            total_logs = conn.execute(
                "SELECT COUNT(*) FROM logs"
            ).fetchone()[0]

        return {
            "total_employees": total_employees,
            "active_employees": active_employees,
            "blocked_employees": total_employees - active_employees,
            "today_scans": today_scans,
            "total_logs": total_logs,
        }
