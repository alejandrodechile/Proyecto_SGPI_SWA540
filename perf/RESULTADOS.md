# Evidencia de ejecución (20 de diciembre de 2026)

## Entorno
Contenedor Linux, 2 vCPU Intel Xeon 2,30 GHz, Python 3.13, FastAPI 0.168, SQLAlchemy 2.1,
Pydantic 2.14, Uvicorn 0.58 (1 proceso, sin --reload), SQLite en archivo local, cliente y
servidor en la misma máquina (loopback). Base precargada con 201 incidentes
(`scripts/seed_data.py --count 200` más uno manual).

## Pruebas automatizadas
`pytest -v` → **16 passed**. Cobertura de `app/`: **96 %** (`pytest --cov=app`).

## Prueba de carga
Operación: `GET /incidents?skip=0&limit=100` (100 registros por respuesta).
Herramienta: `perf/benchmark_load.py` (ThreadPoolExecutor + urllib), 1.000 solicitudes por nivel.
Hipótesis: con 50 usuarios concurrentes, P95 < 500 ms y tasa de errores < 1 %.

| Ejecución | Concurrencia | Duración (s) | Throughput (req/s) | Promedio (ms) | P95 (ms) | Errores |
|---|---:|---:|---:|---:|---:|---:|
| 1 | 10 | 4,923 | 203,14 | 48,94 | 85,58 | 0 |
| 1 | 50 | 6,072 | 164,70 | 298,72 | 494,38 | 0 |
| 2 | 10 | 5,388 | 185,59 | 53,64 | 92,28 | 0 |
| 2 | 50 | 5,550 | 180,17 | 272,67 | 488,58 | 0 |
| 3 | 10 | 4,242 | 235,76 | 42,15 | 71,94 | 0 |
| 3 | 50 | 4,415 | 226,48 | 216,31 | 372,36 | 0 |

Mediana: 10 usuarios → 48,94 ms promedio, P95 85,58 ms, 203 req/s.
50 usuarios → 272,67 ms promedio, P95 488,58 ms, 180 req/s. 0 errores en 6.000 solicitudes.

## Perfilado (cProfile)
`python perf/profile_list.py --calls 500 --limit 100` → 1,41 s en 500 llamadas (≈2,8 ms por operación).

| Componente | Tiempo acumulado | % |
|---|---:|---:|
| repository.list (consulta + hidratación ORM + mapeo) | 1,13 s | 80 % |
| └ _to_domain (50.000 mapeos ORM→dominio) | 0,42 s | 30 % |
| └ ejecución SQL + fetchall | ≈0,16 s | ≈11 % |
| Validación y serialización JSON (Pydantic) | 0,21 s | 15 % |
| Apertura y cierre de sesión | 0,04 s | 3 % |
