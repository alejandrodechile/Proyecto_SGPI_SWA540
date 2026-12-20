"""Puertos (contratos) que la capa de aplicación necesita del exterior.

La aplicación depende de estas abstracciones; la infraestructura las implementa.
"""
from typing import Protocol

from app.domain.entities import Incident, Status


class IncidentRepositoryPort(Protocol):
    def add(self, incident: Incident, dedup_key: str) -> Incident: ...
    def get(self, incident_id: int) -> Incident | None: ...
    def list(self, skip: int, limit: int) -> list[Incident]: ...
    def update_status(self, incident_id: int, status: Status) -> Incident | None: ...


class LegacySystemPort(Protocol):
    """Intercambio con el sistema heredado (contrato de datos distinto)."""
    def publish_incident(self, incident: Incident) -> dict: ...


class SummarizerPort(Protocol):
    """Punto de extensión para un futuro servicio generativo de resúmenes.

    No se consume ningún servicio externo; la implementación por defecto
    no altera la descripción. Un proveedor real se conectaría aquí sin
    tocar las reglas de prioridad.
    """
    def summarize(self, text: str) -> str | None: ...


class NoOpSummarizer:
    def summarize(self, text: str) -> str | None:
        return None
