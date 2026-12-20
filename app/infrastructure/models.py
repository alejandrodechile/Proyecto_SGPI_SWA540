"""Modelo relacional. La restricción UNIQUE garantiza la deduplicación en la base."""
from datetime import UTC, datetime

from sqlalchemy import DateTime, Integer, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column

from app.infrastructure.database import Base


class IncidentModel(Base):
    __tablename__ = "incidents"
    __table_args__ = (UniqueConstraint("deduplication_key", name="uq_incident_deduplication_key"),)

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    institution: Mapped[str] = mapped_column(String(160), nullable=False)
    service_type: Mapped[str] = mapped_column(String(80), nullable=False)
    description: Mapped[str] = mapped_column(String(2000), nullable=False)
    impact: Mapped[str] = mapped_column(String(20), nullable=False)
    affected_people: Mapped[int] = mapped_column(Integer, nullable=False)
    status: Mapped[str] = mapped_column(String(20), nullable=False, default="open")
    priority: Mapped[str] = mapped_column(String(20), nullable=False)
    deduplication_key: Mapped[str] = mapped_column(String(64), nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, default=lambda: datetime.now(UTC))
