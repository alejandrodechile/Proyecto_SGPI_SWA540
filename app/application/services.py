"""Casos de uso: coordinan dominio, persistencia e integraciones."""
import logging

from app.application.ports import IncidentRepositoryPort, LegacySystemPort
from app.domain.entities import Impact, Incident, Status
from app.domain.errors import IncidentNotFoundError
from app.domain.rules import assign_priority, deduplication_key

logger = logging.getLogger("sgpi.service")


class IncidentService:
    def __init__(self, repository: IncidentRepositoryPort, legacy: LegacySystemPort | None,
                 critical_threshold: int = 100):
        self.repository = repository
        self.legacy = legacy
        self.critical_threshold = critical_threshold

    def register(self, institution: str, service_type: str, description: str,
                 impact: Impact, affected_people: int) -> Incident:
        priority = assign_priority(service_type, impact, affected_people, self.critical_threshold)
        incident = Incident(institution=institution.strip(), service_type=service_type.strip().lower(),
                            description=description.strip(), impact=impact,
                            affected_people=affected_people, priority=priority)
        saved = self.repository.add(incident, deduplication_key(institution, service_type, description))
        # Se registran solo metadatos; nunca la descripción ni datos personales.
        logger.info("incident_created id=%s priority=%s service=%s", saved.id, saved.priority.value,
                    saved.service_type)
        self._sync_legacy(saved)
        return saved

    def _sync_legacy(self, incident: Incident) -> None:
        if self.legacy is None:
            return
        try:
            self.legacy.publish_incident(incident)
            logger.info("legacy_sync ok id=%s", incident.id)
        except Exception as exc:  # una falla del heredado no revierte el registro
            logger.warning("legacy_sync failed id=%s error=%s", incident.id, type(exc).__name__)

    def get(self, incident_id: int) -> Incident:
        incident = self.repository.get(incident_id)
        if incident is None:
            raise IncidentNotFoundError(f"Incidente {incident_id} no encontrado")
        return incident

    def list(self, skip: int = 0, limit: int = 100) -> list[Incident]:
        return self.repository.list(skip, limit)

    def change_status(self, incident_id: int, status: Status) -> Incident:
        updated = self.repository.update_status(incident_id, status)
        if updated is None:
            raise IncidentNotFoundError(f"Incidente {incident_id} no encontrado")
        logger.info("incident_status_changed id=%s status=%s", incident_id, status.value)
        return updated
