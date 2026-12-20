"""Entidades y valores del dominio. No dependen de FastAPI ni de SQLAlchemy."""
from dataclasses import dataclass, field
from datetime import UTC, datetime
from enum import Enum


class Impact(str, Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


class Status(str, Enum):
    OPEN = "open"
    IN_PROGRESS = "in_progress"
    RESOLVED = "resolved"
    CLOSED = "closed"


class Priority(str, Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


@dataclass(frozen=True)
class Incident:
    institution: str
    service_type: str
    description: str
    impact: Impact
    affected_people: int
    priority: Priority
    status: Status = Status.OPEN
    created_at: datetime = field(default_factory=lambda: datetime.now(UTC))
    id: int | None = None
