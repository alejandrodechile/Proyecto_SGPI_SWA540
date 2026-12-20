"""Punto de entrada: crea la aplicación, configura logs y traduce errores a HTTP."""
import logging
import os
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException

from app.api.routes import router
from app.api.validation_es import http_message, translate_errors
from app.config import get_settings
from app.domain.errors import DuplicateIncidentError, IncidentNotFoundError
from app.infrastructure.database import Base, engine

settings = get_settings()
logging.basicConfig(level=settings.log_level.upper(),
                    format="%(asctime)s %(levelname)s %(name)s %(message)s")
logger = logging.getLogger("sgpi")

# Para el alcance académico se crea el esquema al iniciar; en producción se usarían migraciones.
Base.metadata.create_all(bind=engine)

@asynccontextmanager
async def lifespan(_: FastAPI):
    base = f"http://{os.getenv('APP_HOST', '127.0.0.1')}:{os.getenv('APP_PORT', '8000')}"
    logger.info("API: %s", base)
    logger.info("Documentación interactiva: %s/docs", base)
    logger.info("Salud: %s/health", base)
    yield


app = FastAPI(title="SGPI - Gestión y Priorización de Incidentes", version="1.1.0", lifespan=lifespan)
app.include_router(router)


@app.exception_handler(RequestValidationError)
async def validation_handler(_: Request, exc: RequestValidationError):
    return JSONResponse(status_code=422, content={"error": "validation_error",
                                                  "detail": translate_errors(exc.errors())})


@app.exception_handler(StarletteHTTPException)
async def http_exception_handler(_: Request, exc: StarletteHTTPException):
    return JSONResponse(status_code=exc.status_code,
                        content={"error": "http_error", "detail": http_message(exc.status_code, str(exc.detail))})


@app.exception_handler(IncidentNotFoundError)
async def not_found_handler(_: Request, exc: IncidentNotFoundError):
    return JSONResponse(status_code=404, content={"error": "not_found", "detail": str(exc)})


@app.exception_handler(DuplicateIncidentError)
async def duplicate_handler(_: Request, exc: DuplicateIncidentError):
    logger.info("incident_duplicate_rejected")
    return JSONResponse(status_code=409, content={"error": "duplicate", "detail": str(exc)})


@app.exception_handler(Exception)
async def unexpected_handler(_: Request, exc: Exception):
    logger.error("unexpected_error type=%s", type(exc).__name__)
    return JSONResponse(status_code=500, content={"error": "internal_error",
                                                  "detail": "Error interno; revise los registros"})


@app.get("/health", tags=["ops"])
def health():
    return {"status": "ok", "env": settings.app_env}
