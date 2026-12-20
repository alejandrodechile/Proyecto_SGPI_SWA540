"""Endpoints REST. Solo traducen HTTP <-> casos de uso."""
from fastapi import APIRouter, Depends, Query, status

from app.api.dependencies import get_incident_service
from app.api.schemas import ErrorOut, IncidentCreate, IncidentOut, StatusUpdate
from app.application.services import IncidentService

router = APIRouter(prefix="/incidents", tags=["incidents"])


@router.post("", response_model=IncidentOut, status_code=status.HTTP_201_CREATED,
             responses={409: {"model": ErrorOut}, 422: {"description": "Entrada inválida"}})
def create_incident(payload: IncidentCreate, service: IncidentService = Depends(get_incident_service)):
    return service.register(**payload.model_dump())


@router.get("", response_model=list[IncidentOut])
def list_incidents(skip: int = Query(0, ge=0), limit: int = Query(100, ge=1, le=200),
                   service: IncidentService = Depends(get_incident_service)):
    return service.list(skip, limit)


@router.get("/{incident_id}", response_model=IncidentOut, responses={404: {"model": ErrorOut}})
def get_incident(incident_id: int, service: IncidentService = Depends(get_incident_service)):
    return service.get(incident_id)


@router.patch("/{incident_id}/status", response_model=IncidentOut, responses={404: {"model": ErrorOut}})
def update_status(incident_id: int, payload: StatusUpdate,
                  service: IncidentService = Depends(get_incident_service)):
    return service.change_status(incident_id, payload.status)
