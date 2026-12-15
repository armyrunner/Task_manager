"""Domain models for the productivity manager.

Dataclasses kept independent of persistence. DataManager maps them
to sqlite3 rows (and can still import an older JSON dump).
"""

from __future__ import annotations

import uuid
from dataclasses import dataclass, field, asdict
from datetime import datetime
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
