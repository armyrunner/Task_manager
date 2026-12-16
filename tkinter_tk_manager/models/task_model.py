"""Domain models for the productivity manager.

Dataclasses kept independent of persistence. 
"""

from __future__ import annotations

import uuid
from dataclasses import dataclass, field
from typing import Optional


@dataclass
class Task:
    id: str = field(default_factory=lambda: str(uuid.uuid4()))
    name: str
    description: str
    category: Optional[str] = None
    due_date: str
    start_date: Optional[str] = None
    finish_date: Optional[str] = None
    priority: Optional[str] = None
    notes: Optional[str] = None


@dataclass
class CompletedTask:
    id: str = field(default_factory=lambda: str(uuid.uuid4()))
    task_id: str
    name: str
    description: str
    category: Optional[str] = None
    due_date: str
    start_date: Optional[str] = None
    finish_date: Optional[str] = None
    priority: Optional[str] = None
    notes: Optional[str] = None