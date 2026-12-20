"""Pruebas de integración con la base real SQLite (RF1, RF3, riesgo de inconsistencia)."""
import pytest

from app.domain.entities import Impact, Incident, Priority, Status
from app.domain.errors import DuplicateIncidentError
from app.domain.rules import deduplication_key
from app.infrastructure.repository import SqlAlchemyIncidentRepository


def _incident(desc="Sin conexión a la plataforma escolar"):
    return Incident("Liceo Andino", "school_platform", desc, Impact.MEDIUM, 40, Priority.MEDIUM)


def test_repository_persists_and_recovers_incident(db_session):
    repo = SqlAlchemyIncidentRepository(db_session)
    inc = _incident()
    saved = repo.add(inc, deduplication_key(inc.institution, inc.service_type, inc.description))
    assert saved.id is not None
    recovered = repo.get(saved.id)
    assert recovered.institution == "Liceo Andino"
    assert recovered.priority == Priority.MEDIUM
    assert recovered.created_at is not None


def test_unique_constraint_blocks_duplicate_at_database_level(db_session):
    repo = SqlAlchemyIncidentRepository(db_session)
    inc = _incident()
    key = deduplication_key(inc.institution, inc.service_type, inc.description)
    repo.add(inc, key)
    with pytest.raises(DuplicateIncidentError):
        repo.add(inc, key)
    assert len(repo.list(0, 10)) == 1  # el rollback deja la base consistente


def test_status_update_is_persisted(db_session):
    repo = SqlAlchemyIncidentRepository(db_session)
    inc = _incident()
    saved = repo.add(inc, deduplication_key(inc.institution, inc.service_type, inc.description))
    repo.update_status(saved.id, Status.RESOLVED)
    assert repo.get(saved.id).status == Status.RESOLVED
