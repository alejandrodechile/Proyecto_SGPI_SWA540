"""Adaptador anticorrupción hacia el sistema heredado (simulado).

El heredado usa otro contrato: claves en mayúsculas, severidad numérica
(1 = crítica ... 4 = baja) y fecha en formato DD/MM/AAAA HH:MM. La traducción
queda encapsulada aquí para que el dominio no conozca ese formato.
"""
from app.domain.entities import Incident, Priority

SEVERITY_CODES = {Priority.CRITICAL: 1, Priority.HIGH: 2, Priority.MEDIUM: 3, Priority.LOW: 4}


def to_legacy_record(incident: Incident) -> dict:
    return {
        "NRO_TICKET": f"SGPI-{incident.id:06d}" if incident.id else None,
        "ORGANIZACION": incident.institution.upper(),
        "CATEGORIA": incident.service_type.upper(),
        "DETALLE": incident.description[:255],   # el heredado admite 255 caracteres
        "SEVERIDAD": SEVERITY_CODES[incident.priority],
        "AFECTADOS": incident.affected_people,
        "FECHA_ALTA": incident.created_at.strftime("%d/%m/%Y %H:%M"),
    }


class LegacySystemMockAdapter:
    """Simula el envío al heredado guardando los registros en memoria."""

    def __init__(self):
        self.sent: list[dict] = []

    def publish_incident(self, incident: Incident) -> dict:
        record = to_legacy_record(incident)
        self.sent.append(record)
        return {"accepted": True, "legacy_id": record["NRO_TICKET"]}
