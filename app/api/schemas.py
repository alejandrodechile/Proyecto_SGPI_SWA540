"""Contratos HTTP (validación de entrada y forma de salida)."""
from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field, field_validator

from app.domain.entities import Impact, Priority, Status


class IncidentCreate(BaseModel):
    model_config = ConfigDict(extra="forbid", json_schema_extra={"example": {
        "institution": "Centro de Salud Norte", "service_type": "clinical_system",
        "description": "Plataforma clínica no disponible para usuarios",
        "impact": "high", "affected_people": 120}})

    institution: str = Field(min_length=2, max_length=160)
    service_type: str = Field(min_length=2, max_length=80, pattern=r"^[a-zA-Z_]+$")
    description: str = Field(min_length=10, max_length=2000)
    impact: Impact
    affected_people: int = Field(ge=0, le=10_000_000)

    @field_validator("institution", "description")
    @classmethod
    def not_blank(cls, value: str) -> str:
        if not value.strip():
            raise ValueError("no puede estar vacío")
        return value


class StatusUpdate(BaseModel):
    model_config = ConfigDict(extra="forbid", json_schema_extra={"example": {"status": "in_progress"}})
    status: Status


class IncidentOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    institution: str
    service_type: str
    description: str
    impact: Impact
    affected_people: int
    status: Status
    priority: Priority
    created_at: datetime


class ErrorOut(BaseModel):
    error: str
    detail: str
