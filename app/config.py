"""Configuración externa por entorno (12-factor).

Los valores se leen desde variables de entorno o desde el archivo indicado
en ENV_FILE (por defecto .env). Nunca se versionan credenciales reales.
"""
import os
from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=os.getenv("ENV_FILE", ".env"), env_file_encoding="utf-8", extra="ignore"
    )

    app_env: str = "development"          # development | test | production
    database_url: str = "sqlite:///./data/sgpi.db"
    log_level: str = "INFO"
    legacy_enabled: bool = True           # permite desactivar la integración heredada
    critical_people_threshold: int = 100  # umbral de personas para prioridad crítica


@lru_cache
def get_settings() -> Settings:
    return Settings()
