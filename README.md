# SGPI – Sistema de Gestión y Priorización de Incidentes (SWA 540)

Componente en Python que registra, clasifica, consulta y actualiza incidentes de
instituciones educativas y centros de salud mediante una API REST (FastAPI),
con persistencia en SQLAlchemy, prioridad calculada por reglas del dominio,
prevención de duplicados y un adaptador hacia un sistema heredado simulado.

## Estructura

```
app/
  config.py              Configuración externa por entorno (pydantic-settings)
  domain/                Entidades, reglas de prioridad y errores (sin dependencias externas)
  application/           Casos de uso (IncidentService) y puertos (repositorio, heredado, resumidor IA)
  infrastructure/        SQLAlchemy (modelo, repositorio) y adaptador del sistema heredado
  api/                   Esquemas Pydantic, rutas FastAPI y composición de dependencias
  main.py                Creación de la app, logs y traducción de errores a HTTP
tests/                   Unitarias, integración, funcionales y con dependencias simuladas
perf/                    Prueba de carga y perfilado con cProfile
scripts/seed_data.py     Generación de datos sintéticos
```

## Requisitos
Python 3.11 o superior. Docker es opcional.

## Instalación y ejecución local
```bash
python -m venv .venv
source .venv/bin/activate            # Windows PowerShell: .venv\Scripts\Activate.ps1
pip install -e ".[test,perf]"
cp .env.example .env                 # Windows: copy .env.example .env
python scripts/seed_data.py --count 200   # opcional: datos de prueba
uvicorn app.main:app --reload
```
API: http://127.0.0.1:8000 · Documentación interactiva: http://127.0.0.1:8000/docs

## Endpoints
| Método | Ruta | Descripción | Respuestas |
|---|---|---|---|
| POST | /incidents | Registra un incidente y calcula su prioridad | 201, 409 duplicado, 422 inválido |
| GET | /incidents?skip=0&limit=100 | Lista paginada | 200 |
| GET | /incidents/{id} | Consulta por identificador | 200, 404 |
| PATCH | /incidents/{id}/status | Actualiza el estado | 200, 404, 422 |
| GET | /health | Verificación de salud | 200 |

Ejemplo:
```bash
curl -X POST http://127.0.0.1:8000/incidents -H "Content-Type: application/json" \
  -d '{"institution":"Centro de Salud Norte","service_type":"clinical_system","description":"Plataforma clínica no disponible para usuarios","impact":"high","affected_people":120}'
```

## Regla de prioridad (app/domain/rules.py)
1. **Crítica**: servicio esencial (`clinical_system`, `emergency`, `school_platform`) + impacto `high`/`critical` + 100 o más personas (umbral configurable con `CRITICAL_PEOPLE_THRESHOLD`).
2. **Alta**: impacto `critical`, o impacto `high` con 50 o más personas.
3. **Media**: impacto `medium`, o 10 o más personas.
4. **Baja**: cualquier otro caso.

## Pruebas
```bash
pytest -v
pytest --cov=app --cov-report=term-missing
```
Usan una base SQLite temporal por prueba y el archivo `.env.test`; no modifican los datos locales.

## Rendimiento
Con la API levantada y datos cargados:
```bash
python perf/benchmark_load.py --requests 1000 --concurrency 10 50
python perf/profile_list.py --calls 500 --limit 100
# Alternativa con Locust:
locust -f perf/locustfile.py --host http://127.0.0.1:8000 --users 50 --spawn-rate 5 --run-time 2m --headless
```
Resultados documentados en `perf/RESULTADOS.md`.

## Docker
```bash
cp .env.example .env
docker compose up --build
```

## Configuración y entornos
| Variable | Desarrollo | Pruebas | Producción (propuesta) |
|---|---|---|---|
| APP_ENV | development | test | production |
| DATABASE_URL | sqlite:///./data/sgpi.db | SQLite temporal | PostgreSQL vía secreto |
| LOG_LEVEL | INFO | WARNING | INFO |
| LEGACY_ENABLED | true | true (con mocks) | true |

No se versionan `.env`, tokens ni credenciales (ver `.gitignore`). Los logs registran solo
identificadores, prioridad y estado; nunca la descripción del incidente.

## Integración continua
`.github/workflows/ci.yml` propone: análisis estático (ruff), auditoría de dependencias
(pip-audit), pruebas con cobertura mínima de 80 % y construcción de la imagen Docker.

## Limitaciones conocidas
Adaptador heredado simulado; SQLite por defecto; esquema creado al iniciar (sin Alembic);
sin autenticación ni autorización; sin máquina de estados formal para las transiciones.
Deben resolverse antes de un uso productivo.

## Autor
Alejandro González
