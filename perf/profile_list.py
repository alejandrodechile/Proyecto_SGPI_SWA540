"""Perfilado con cProfile de la operación GET /incidents del lado del servidor.

Reproduce el trabajo que hace el endpoint en cada solicitud (sesión de base de
datos, consulta SQLAlchemy, mapeo al dominio y serialización JSON con Pydantic)
en el hilo principal, para que cProfile lo registre completo. Se perfila así
porque FastAPI ejecuta los endpoints síncronos en un pool de hilos que cProfile
no observa.

Uso (con datos cargados): python perf/profile_list.py --calls 500 --limit 100
"""
import argparse
import cProfile
import io
import pstats
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from pydantic import TypeAdapter  # noqa: E402

from app.api.schemas import IncidentOut  # noqa: E402
from app.application.services import IncidentService  # noqa: E402
from app.infrastructure.database import SessionLocal  # noqa: E402
from app.infrastructure.repository import SqlAlchemyIncidentRepository  # noqa: E402

RESPONSE = TypeAdapter(list[IncidentOut])


def list_operation(limit: int) -> bytes:
    with SessionLocal() as db:
        incidents = IncidentService(SqlAlchemyIncidentRepository(db), legacy=None).list(0, limit)
        return RESPONSE.dump_json(RESPONSE.validate_python(incidents, from_attributes=True))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--calls", type=int, default=500)
    parser.add_argument("--limit", type=int, default=100)
    parser.add_argument("--top", type=int, default=20)
    args = parser.parse_args()
    list_operation(args.limit)  # calentamiento
    profiler = cProfile.Profile()
    profiler.enable()
    for _ in range(args.calls):
        list_operation(args.limit)
    profiler.disable()
    profiler.dump_stats("perf/list_incidents.prof")
    out = io.StringIO()
    pstats.Stats(profiler, stream=out).strip_dirs().sort_stats("tottime").print_stats(args.top)
    print(out.getvalue())


if __name__ == "__main__":
    main()
