"""Simple JSON persistence for tasks and goals.

The DataManager is the single source of truth. Views ask it for data
and call save() after mutations.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import List

from models import Goal, Task

DATA_DIR = Path(__file__).parent / "data"
DATA_FILE = DATA_DIR / "productivity.json"


class DataManager:
    def __init__(self) -> None:
        DATA_DIR.mkdir(exist_ok=True)
        self.tasks: List[Task] = []
        self.goals: List[Goal] = []
        self.load()

    # ── persistence ──────────────────────────────────────────────
    def load(self) -> None:
        if not DATA_FILE.exists():
            self._seed_demo_data()
            self.save()
            return
        try:
            raw = json.loads(DATA_FILE.read_text(encoding="utf-8"))
            self.tasks = [Task.from_dict(t) for t in raw.get("tasks", [])]
            self.goals = [Goal.from_dict(g) for g in raw.get("goals", [])]
        except (json.JSONDecodeError, OSError, TypeError):
            self._seed_demo_data()

    def save(self) -> None:
        payload = {
            "tasks": [t.to_dict() for t in self.tasks],
            "goals": [g.to_dict() for g in self.goals],
        }
        DATA_FILE.write_text(json.dumps(payload, indent=2), encoding="utf-8")

    def _seed_demo_data(self) -> None:
        self.tasks = [
            Task("Write project README", "Document architecture and setup", due_date="2026-12-05", priority="high"),
            Task("Review sprint backlog", status="in_progress", priority="medium"),
            Task("Update timesheet", status="done", priority="low"),
        ]
        self.goals = [
            Goal("Ship v1 of this app", "Working task + goal manager", term="short", progress=40, target_date="2026-12-15"),
            Goal("Learn advanced CustomTkinter", term="mid", progress=20),
            Goal("Build a personal knowledge base", term="long", progress=5),
        ]

    # ── tasks ────────────────────────────────────────────────────
    def add_task(self, task: Task) -> None:
        self.tasks.append(task)
        self.save()

    def update_task(self, task: Task) -> None:
        task.touch()
        self.save()

    def delete_task(self, task_id: str) -> None:
        self.tasks = [t for t in self.tasks if t.id != task_id]
        self.save()

    def get_task(self, task_id: str) -> Task | None:
        return next((t for t in self.tasks if t.id == task_id), None)

    # ── goals ────────────────────────────────────────────────────
    def add_goal(self, goal: Goal) -> None:
        self.goals.append(goal)
        self.save()

    def update_goal(self, goal: Goal) -> None:
        goal.touch()
        self.save()

    def delete_goal(self, goal_id: str) -> None:
        self.goals = [g for g in self.goals if g.id != goal_id]
        self.save()

    def goals_by_term(self, term: str) -> List[Goal]:
        return [g for g in self.goals if g.term == term]
