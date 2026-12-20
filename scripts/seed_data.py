"""Genera datos de prueba sintéticos (sin datos personales) en la base configurada.

Uso: python scripts/seed_data.py --count 200
"""
import argparse
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.application.services import IncidentService
from app.domain.entities import Impact
from app.domain.errors import DuplicateIncidentError
from app.infrastructure.database import Base, SessionLocal, engine
from app.infrastructure.repository import SqlAlchemyIncidentRepository

INSTITUTIONS = ["Centro de Salud Norte", "Hospital Regional Sur", "Liceo Andino",
                "Escuela Rural Los Robles", "CESFAM Oriente", "Instituto Técnico Costa"]
SERVICES = ["clinical_system", "emergency", "school_platform", "email", "network", "printing"]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--count", type=int, default=200)
    parser.add_argument("--seed", type=int, default=42)
    args = parser.parse_args()
    random.seed(args.seed)
    Base.metadata.create_all(bind=engine)
    created = 0
    with SessionLocal() as db:
        service = IncidentService(SqlAlchemyIncidentRepository(db), legacy=None)
        for i in range(args.count):
            try:
                service.register(random.choice(INSTITUTIONS), random.choice(SERVICES),
                                 f"Incidente sintético número {i} para pruebas de carga",
                                 random.choice(list(Impact)), random.randint(0, 500))
                created += 1
            except DuplicateIncidentError:
                pass
    print(f"Incidentes creados: {created}")


if __name__ == "__main__":
    main()
