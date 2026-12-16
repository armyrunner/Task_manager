"""SQLite3 persistence for tasks and goals.

DataManager is the single source of truth. Views read via `.tasks` /
`.goals` and call add / update / delete; every mutation is written
immediately to data/productivity.db.

If an older data/productivity.json is found and the database is empty,
it is imported once (then renamed to .bak) so nothing is lost.
"""

from __future__ import annotations

import json
import sqlite3
from pathlib import Path
from typing import List, Optional

from database.connection import Goal, Task

DATA_DIR = Path(__file__).parent / "data"
DB_FILE = DATA_DIR / "productivity.db"
JSON_FILE = DATA_DIR / "productivity.json"

_TASK_COLUMNS = (
    "id, title, description, due_date, priority, status, created_at, updated_at"
)
_GOAL_COLUMNS = (
    "id, title, description, term, target_date, progress, created_at, updated_at"
)


class DataManager:
    def __init__(self, db_path: Path | str | None = None) -> None:
        DATA_DIR.mkdir(exist_ok=True)
        self.db_path = Path(db_path) if db_path else DB_FILE
        self.db_path.parent.mkdir(exist_ok=True)

        self._conn = sqlite3.connect(str(self.db_path), check_same_thread=False)
        self._conn.row_factory = sqlite3.Row
        self._conn.execute("PRAGMA foreign_keys = ON")
        self._conn.execute("PRAGMA journal_mode = WAL")
        self._init_schema()
        self.load()

    # ── schema ───────────────────────────────────────────────────
    def _init_schema(self) -> None:
        self._conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS tasks (
                id          TEXT PRIMARY KEY,
                title       TEXT NOT NULL,
                description TEXT NOT NULL DEFAULT '',
                due_date    TEXT,
                priority    TEXT NOT NULL DEFAULT 'medium'
                            CHECK (priority IN ('low', 'medium', 'high')),
                status      TEXT NOT NULL DEFAULT 'todo'
                            CHECK (status IN ('todo', 'in_progress', 'done')),
                created_at  TEXT NOT NULL,
                updated_at  TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS goals (
                id          TEXT PRIMARY KEY,
                title       TEXT NOT NULL,
                description TEXT NOT NULL DEFAULT '',
                term        TEXT NOT NULL DEFAULT 'short'
                            CHECK (term IN ('short', 'mid', 'long')),
                target_date TEXT,
                progress    INTEGER NOT NULL DEFAULT 0
                            CHECK (progress BETWEEN 0 AND 100),
                created_at  TEXT NOT NULL,
                updated_at  TEXT NOT NULL
            );

            CREATE INDEX IF NOT EXISTS idx_tasks_status   ON tasks(status);
            CREATE INDEX IF NOT EXISTS idx_tasks_updated  ON tasks(updated_at);
            CREATE INDEX IF NOT EXISTS idx_goals_term     ON goals(term);
            """
        )
        self._conn.commit()

    def _is_empty(self) -> bool:
        n_tasks = self._conn.execute("SELECT COUNT(*) FROM tasks").fetchone()[0]
        n_goals = self._conn.execute("SELECT COUNT(*) FROM goals").fetchone()[0]
        return n_tasks == 0 and n_goals == 0

    # ── persistence ──────────────────────────────────────────────
    def load(self) -> None:
        """Populate the DB on first run (JSON import, else demo seed)."""
        if not self._is_empty():
            return
        if JSON_FILE.exists():
            if self._import_json(JSON_FILE):
                bak = JSON_FILE.with_suffix(".json.bak")
                try:
                    JSON_FILE.rename(bak)
                except OSError:
                    pass
                return
        self._seed_demo_data()

    def save(self) -> None:
        """Flush WAL so the .db file on disk is fully up to date.

        Individual add/update/delete calls already commit. This is what
        File → Save now and window-close use.
        """
        if self._conn is None:
            return
        self._conn.commit()
        try:
            self._conn.execute("PRAGMA wal_checkpoint(TRUNCATE)")
        except sqlite3.Error:
            pass

    def close(self) -> None:
        if getattr(self, "_conn", None) is None:
            return
        try:
            self.save()
        finally:
            self._conn.close()
            self._conn = None

    def _import_json(self, path: Path) -> bool:
        try:
            raw = json.loads(path.read_text(encoding="utf-8"))
        except (json.JSONDecodeError, OSError, TypeError):
            return False
        tasks = [Task.from_dict(t) for t in raw.get("tasks", [])]
        goals = [Goal.from_dict(g) for g in raw.get("goals", [])]
        if not tasks and not goals:
            return False
        for t in tasks:
            self._insert_task(t)
        for g in goals:
            self._insert_goal(g)
        self._conn.commit()
        return True

    def _seed_demo_data(self) -> None:
        for t in (
            Task(
                "Write project README",
                "Document architecture and setup",
                due_date="2026-12-05",
                priority="high",
            ),
            Task("Review sprint backlog", status="in_progress", priority="medium"),
            Task("Update timesheet", status="done", priority="low"),
        ):
            self._insert_task(t)
        for g in (
            Goal(
                "Ship v1 of this app",
                "Working task + goal manager",
                term="short",
                progress=40,
                target_date="2026-12-15",
            ),
            Goal("Learn advanced CustomTkinter", term="mid", progress=20),
            Goal("Build a personal knowledge base", term="long", progress=5),
        ):
            self._insert_goal(g)
        self._conn.commit()

    # ── row helpers ──────────────────────────────────────────────
    @staticmethod
    def _task_from_row(row: sqlite3.Row) -> Task:
        return Task.from_dict(dict(row))

    @staticmethod
    def _goal_from_row(row: sqlite3.Row) -> Goal:
        data = dict(row)
        data["progress"] = int(data.get("progress") or 0)
        return Goal.from_dict(data)

    def _insert_task(self, task: Task) -> None:
        self._conn.execute(
            f"INSERT INTO tasks ({_TASK_COLUMNS}) VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
            (
                task.id,
                task.title,
                task.description,
                task.due_date,
                task.priority,
                task.status,
                task.created_at,
                task.updated_at,
            ),
        )

    def _insert_goal(self, goal: Goal) -> None:
        self._conn.execute(
            f"INSERT INTO goals ({_GOAL_COLUMNS}) VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
            (
                goal.id,
                goal.title,
                goal.description,
                goal.term,
                goal.target_date,
                int(goal.progress),
                goal.created_at,
                goal.updated_at,
            ),
        )

    # ── collections (live queries — same names the views already use) ─
    @property
    def tasks(self) -> List[Task]:
        rows = self._conn.execute(
            f"SELECT {_TASK_COLUMNS} FROM tasks ORDER BY datetime(created_at) DESC"
        ).fetchall()
        return [self._task_from_row(r) for r in rows]

    @property
    def goals(self) -> List[Goal]:
        rows = self._conn.execute(
            f"SELECT {_GOAL_COLUMNS} FROM goals ORDER BY datetime(created_at) DESC"
        ).fetchall()
        return [self._goal_from_row(r) for r in rows]

    # ── tasks ────────────────────────────────────────────────────
    def add_task(self, task: Task) -> None:
        self._insert_task(task)
        self._conn.commit()

    def update_task(self, task: Task) -> None:
        task.touch()
        self._conn.execute(
            """
            UPDATE tasks
               SET title = ?, description = ?, due_date = ?,
                   priority = ?, status = ?, updated_at = ?
             WHERE id = ?
            """,
            (
                task.title,
                task.description,
                task.due_date,
                task.priority,
                task.status,
                task.updated_at,
                task.id,
            ),
        )
        self._conn.commit()

    def delete_task(self, task_id: str) -> None:
        self._conn.execute("DELETE FROM tasks WHERE id = ?", (task_id,))
        self._conn.commit()

    def get_task(self, task_id: str) -> Optional[Task]:
        row = self._conn.execute(
            f"SELECT {_TASK_COLUMNS} FROM tasks WHERE id = ?", (task_id,)
        ).fetchone()
        return self._task_from_row(row) if row else None

    # ── goals ────────────────────────────────────────────────────
    def add_goal(self, goal: Goal) -> None:
        self._insert_goal(goal)
        self._conn.commit()

    def update_goal(self, goal: Goal) -> None:
        goal.touch()
        self._conn.execute(
            """
            UPDATE goals
               SET title = ?, description = ?, term = ?,
                   target_date = ?, progress = ?, updated_at = ?
             WHERE id = ?
            """,
            (
                goal.title,
                goal.description,
                goal.term,
                goal.target_date,
                int(goal.progress),
                goal.updated_at,
                goal.id,
            ),
        )
        self._conn.commit()

    def delete_goal(self, goal_id: str) -> None:
        self._conn.execute("DELETE FROM goals WHERE id = ?", (goal_id,))
        self._conn.commit()

    def get_goal(self, goal_id: str) -> Optional[Goal]:
        row = self._conn.execute(
            f"SELECT {_GOAL_COLUMNS} FROM goals WHERE id = ?", (goal_id,)
        ).fetchone()
        return self._goal_from_row(row) if row else None

    def goals_by_term(self, term: str) -> List[Goal]:
        rows = self._conn.execute(
            f"SELECT {_GOAL_COLUMNS} FROM goals WHERE term = ? "
            "ORDER BY datetime(created_at) DESC",
            (term,),
        ).fetchall()
        return [self._goal_from_row(r) for r in rows]
