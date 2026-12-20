"""Composición de dependencias: aquí se conectan puertos y adaptadores."""
from functools import lru_cache

from fastapi import Depends
from sqlalchemy.orm import Session

from app.application.ports import LegacySystemPort
from app.application.services import IncidentService
from app.config import get_settings
from app.infrastructure.database import get_db
from app.infrastructure.legacy_adapter import LegacySystemMockAdapter
from app.infrastructure.repository import SqlAlchemyIncidentRepository


@lru_cache
def _legacy_singleton() -> LegacySystemMockAdapter:
    return LegacySystemMockAdapter()


def get_legacy_adapter() -> LegacySystemPort | None:
    return _legacy_singleton() if get_settings().legacy_enabled else None


def get_incident_service(db: Session = Depends(get_db),
                        legacy: LegacySystemPort | None = Depends(get_legacy_adapter)) -> IncidentService:
    return IncidentService(SqlAlchemyIncidentRepository(db), legacy,
                        get_settings().critical_people_threshold)
