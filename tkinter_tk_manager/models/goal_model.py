"""Domain models for the productivity manager.

Dataclasses kept independent of persistence. 
"""

from __future__ import annotations

import uuid
from dataclasses import dataclass, field
from typing import Optional


@dataclass
class Goals:
    id: str = field(default_factory=lambda: str(uuid.uuid4()))
    name: str
    description: str
    type: str
    target_date: str
    start_date: Optional[str] = None
    finish_date: Optional[str] = None
    status: Optional[str] = None
    notes: Optional[str] = None


@dataclass
class CompletedGoals:
    id: str = field(default_factory=lambda: str(uuid.uuid4()))
    goal_id: str
    name: str
    description: str
    type: Optional[str] = None
    target_date: str
    start_date: Optional[str] = None
    finish_date: Optional[str] = None
    status: Optional[str] = None
    notes: Optional[str] = None