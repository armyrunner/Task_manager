"""Domain models for the productivity manager.

Simple dataclasses so they serialize easily to JSON.
"""

from __future__ import annotations

import uuid
from dataclasses import dataclass, field, asdict
from datetime import datetime, date
from typing import Literal, Optional


Priority = Literal["low", "medium", "high"]
Status = Literal["todo", "in_progress", "done"]
GoalTerm = Literal["short", "mid", "long"]


def _now_iso() -> str:
    return datetime.now().isoformat(timespec="seconds")


@dataclass
class Task:
    title: str
    description: str = ""
    due_date: Optional[str] = None          # ISO date YYYY-MM-DD
    priority: Priority = "medium"
    status: Status = "todo"
    id: str = field(default_factory=lambda: str(uuid.uuid4())[:8])
    created_at: str = field(default_factory=_now_iso)
    updated_at: str = field(default_factory=_now_iso)

    def touch(self) -> None:
        self.updated_at = _now_iso()

    def to_dict(self) -> dict:
        return asdict(self)

    @classmethod
    def from_dict(cls, data: dict) -> "Task":
        known = {k: v for k, v in data.items() if k in cls.__dataclass_fields__}
        return cls(**known)


@dataclass
class Goal:
    title: str
    description: str = ""
    term: GoalTerm = "short"                # short | mid | long
    target_date: Optional[str] = None       # ISO date
    progress: int = 0                       # 0-100
    id: str = field(default_factory=lambda: str(uuid.uuid4())[:8])
    created_at: str = field(default_factory=_now_iso)
    updated_at: str = field(default_factory=_now_iso)

    def touch(self) -> None:
        self.updated_at = _now_iso()

    def to_dict(self) -> dict:
        return asdict(self)

    @classmethod
    def from_dict(cls, data: dict) -> "Goal":
        known = {k: v for k, v in data.items() if k in cls.__dataclass_fields__}
        return cls(**known)



'''

import sqlite3
import uuid
from datetime import datetime
from typing import Optional


DATABASE = "productivity.db"


def get_connection():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn


def initialize_database():
    with get_connection() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS tasks (
                id TEXT PRIMARY KEY,
                title TEXT NOT NULL,
                description TEXT DEFAULT '',
                due_date TEXT,
                priority TEXT DEFAULT 'medium'
                    CHECK(priority IN ('low', 'medium', 'high')),
                status TEXT DEFAULT 'todo'
                    CHECK(status IN ('todo', 'in_progress', 'done')),
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL
            )
        """)

        conn.execute("""
            CREATE TABLE IF NOT EXISTS goals (
                id TEXT PRIMARY KEY,
                title TEXT NOT NULL,
                description TEXT DEFAULT '',
                term TEXT DEFAULT 'short'
                    CHECK(term IN ('short', 'mid', 'long')),
                target_date TEXT,
                progress INTEGER DEFAULT 0
                    CHECK(progress BETWEEN 0 AND 100),
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL
            )
        """)


def _now_iso():
    return datetime.now().isoformat(timespec="seconds")


# -------------------------
# TASK OPERATIONS
# -------------------------

def create_task(
    title: str,
    description: str = "",
    due_date: Optional[str] = None,
    priority: str = "medium",
    status: str = "todo"
):
    now = _now_iso()
    task_id = str(uuid.uuid4())

    with get_connection() as conn:
        conn.execute("""
            INSERT INTO tasks (
                id, title, description, due_date,
                priority, status, created_at, updated_at
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            task_id, title, description, due_date,
            priority, status, now, now
        ))

    return task_id


def get_tasks():
    with get_connection() as conn:
        rows = conn.execute(
            "SELECT * FROM tasks ORDER BY created_at DESC"
        ).fetchall()

    return [dict(row) for row in rows]


def get_task(task_id: str):
    with get_connection() as conn:
        row = conn.execute(
            "SELECT * FROM tasks WHERE id = ?",
            (task_id,)
        ).fetchone()

    return dict(row) if row else None


def update_task(task_id: str, **fields):
    allowed = {
        "title", "description", "due_date",
        "priority", "status"
    }

    updates = {
        key: value
        for key, value in fields.items()
        if key in allowed
    }

    if not updates:
        return

    updates["updated_at"] = _now_iso()

    assignments = ", ".join(
        f"{key} = ?" for key in updates
    )

    values = list(updates.values()) + [task_id]

    with get_connection() as conn:
        conn.execute(
            f"UPDATE tasks SET {assignments} WHERE id = ?",
            values
        )


def delete_task(task_id: str):
    with get_connection() as conn:
        conn.execute(
            "DELETE FROM tasks WHERE id = ?",
            (task_id,)
        )


# -------------------------
# GOAL OPERATIONS
# -------------------------

def create_goal(
    title: str,
    description: str = "",
    term: str = "short",
    target_date: Optional[str] = None,
    progress: int = 0
):
    now = _now_iso()
    goal_id = str(uuid.uuid4())

    with get_connection() as conn:
        conn.execute("""
            INSERT INTO goals (
                id, title, description, term,
                target_date, progress, created_at, updated_at
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            goal_id, title, description, term,
            target_date, progress, now, now
        ))

    return goal_id


def get_goals():
    with get_connection() as conn:
        rows = conn.execute(
            "SELECT * FROM goals ORDER BY created_at DESC"
        ).fetchall()

    return [dict(row) for row in rows]


def get_goal(goal_id: str):
    with get_connection() as conn:
        row = conn.execute(
            "SELECT * FROM goals WHERE id = ?",
            (goal_id,)
        ).fetchone()

    return dict(row) if row else None


def update_goal(goal_id: str, **fields):
    allowed = {
        "title", "description", "term",
        "target_date", "progress"
    }

    updates = {
        key: value
        for key, value in fields.items()
        if key in allowed
    }

    if not updates:
        return

    updates["updated_at"] = _now_iso()

    assignments = ", ".join(
        f"{key} = ?" for key in updates
    )

    values = list(updates.values()) + [goal_id]

    with get_connection() as conn:
        conn.execute(
            f"UPDATE goals SET {assignments} WHERE id = ?",
            values
        )


def delete_goal(goal_id: str):
    with get_connection() as conn:
        conn.execute(
            "DELETE FROM goals WHERE id = ?",
            (goal_id,)
        )


# Initialize database
if __name__ == "__main__":
    initialize_database()
    print("Productivity database initialized!")


'''