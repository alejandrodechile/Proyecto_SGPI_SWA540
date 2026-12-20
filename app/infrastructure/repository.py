"""Adaptador de persistencia SQLAlchemy que implementa IncidentRepositoryPort."""
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.domain.entities import Impact, Incident, Priority, Status
from app.domain.errors import DuplicateIncidentError
from app.infrastructure.models import IncidentModel


def _to_domain(row: IncidentModel) -> Incident:
    return Incident(id=row.id, institution=row.institution, service_type=row.service_type,
                    description=row.description, impact=Impact(row.impact),
                    affected_people=row.affected_people, priority=Priority(row.priority),
                    status=Status(row.status), created_at=row.created_at)


class SqlAlchemyIncidentRepository:
    def __init__(self, db: Session):
        self.db = db

    def add(self, incident: Incident, dedup_key: str) -> Incident:
        row = IncidentModel(institution=incident.institution, service_type=incident.service_type,
                            description=incident.description, impact=incident.impact.value,
                            affected_people=incident.affected_people, status=incident.status.value,
                            priority=incident.priority.value, deduplication_key=dedup_key,
                            created_at=incident.created_at)
        self.db.add(row)
        try:
            self.db.commit()
        except IntegrityError as exc:
            self.db.rollback()
            raise DuplicateIncidentError("Ya existe un incidente equivalente registrado") from exc
        self.db.refresh(row)
        return _to_domain(row)

    def get(self, incident_id: int) -> Incident | None:
        row = self.db.get(IncidentModel, incident_id)
        return _to_domain(row) if row else None

    def list(self, skip: int = 0, limit: int = 100) -> list[Incident]:
        stmt = select(IncidentModel).order_by(IncidentModel.id).offset(skip).limit(limit)
        return [_to_domain(r) for r in self.db.scalars(stmt)]

    def update_status(self, incident_id: int, status: Status) -> Incident | None:
        row = self.db.get(IncidentModel, incident_id)
        if row is None:
            return None
        row.status = status.value
        self.db.commit()
        self.db.refresh(row)
        return _to_domain(row)
