"""Pruebas unitarias del dominio (RF2: prioridad por reglas explícitas)."""
import pytest

from app.domain.entities import Impact, Priority
from app.domain.rules import assign_priority, deduplication_key


def test_critical_when_essential_high_impact_and_many_people():
    assert assign_priority("clinical_system", Impact.HIGH, 120) == Priority.CRITICAL


@pytest.mark.parametrize("people, expected", [(99, Priority.HIGH), (100, Priority.CRITICAL)])
def test_boundary_of_critical_threshold(people, expected):
    # Condición límite: 99 no alcanza el umbral; 100 sí.
    assert assign_priority("clinical_system", Impact.HIGH, people) == expected


def test_low_priority_for_minor_incident():
    assert assign_priority("email", Impact.LOW, 2) == Priority.LOW


def test_negative_population_is_rejected():
    with pytest.raises(ValueError):
        assign_priority("email", Impact.LOW, -1)


def test_dedup_key_ignores_case_and_extra_spaces():
    a = deduplication_key("Centro de Salud Norte", "clinical_system", "Plataforma  caída")
    b = deduplication_key("centro de salud  norte", "CLINICAL_SYSTEM", "plataforma caída ")
    assert a == b
