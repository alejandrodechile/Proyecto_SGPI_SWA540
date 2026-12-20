"""Reglas de priorización: funciones puras, deterministas y verificables."""
import hashlib

from app.domain.entities import Impact, Priority

ESSENTIAL_SERVICES = frozenset({"clinical_system", "emergency", "school_platform"})
CRITICAL_PEOPLE_THRESHOLD = 100
HIGH_PEOPLE_THRESHOLD = 50
MEDIUM_PEOPLE_THRESHOLD = 10


def assign_priority(service_type: str, impact: Impact, affected_people: int,
                    critical_threshold: int = CRITICAL_PEOPLE_THRESHOLD) -> Priority:
    """R1 crítica: servicio esencial + impacto alto/crítico + afectados >= umbral.
    R2 alta: impacto crítico, o impacto alto con >= 50 afectados.
    R3 media: impacto medio, o >= 10 afectados.
    R4 baja: cualquier otro caso.
    """
    if affected_people < 0:
        raise ValueError("affected_people no puede ser negativo")
    essential = service_type.strip().lower() in ESSENTIAL_SERVICES
    if essential and impact in {Impact.HIGH, Impact.CRITICAL} and affected_people >= critical_threshold:
        return Priority.CRITICAL
    if impact == Impact.CRITICAL or (impact == Impact.HIGH and affected_people >= HIGH_PEOPLE_THRESHOLD):
        return Priority.HIGH
    if impact == Impact.MEDIUM or affected_people >= MEDIUM_PEOPLE_THRESHOLD:
        return Priority.MEDIUM
    return Priority.LOW


def deduplication_key(institution: str, service_type: str, description: str) -> str:
    """Huella normalizada: misma institución, servicio y descripción => mismo incidente."""
    normalized = "|".join([
        " ".join(institution.lower().split()),
        service_type.strip().lower(),
        " ".join(description.lower().split()),
    ])
    return hashlib.sha256(normalized.encode("utf-8")).hexdigest()
