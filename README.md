# Plantilla - Dagster  + MinIO + DuckDB + Superset Docker




Esta carpeta es una base reutilizable para que cada integrante del equipo
construya su pipeline sin tocar el proyecto original.

Incluye:

- `Dagster` ejecutado localmente
- `MinIO` en Docker
- `Superset` en Docker
- `DuckDB` como archivo local compartido entre Dagster y Superset
- estructura de carpetas y archivos para que el equipo agregue su codigo

Importante:

- la plantilla exige `Python 3.11`
- los archivos de Dagster vienen intencionalmente vacios o con bootstrap minimo
- no incluye assets, jobs ni schedules ya resueltos


La guia completa esta en [GUIA_IMPLEMENTACION.md](./GUIA_IMPLEMENTACION.md).

Arranque rapido en Windows:

1. [01_crear_entorno_local.ps1](./01_crear_entorno_local.ps1)
2. [02_iniciar_docker.ps1](./02_iniciar_docker.ps1)
3. [03_iniciar_dagster_local.ps1](./03_iniciar_dagster_local.ps1)


### Credenciales locales

Copia `.env.example` a `.env` y completa `MINIO_ROOT_PASSWORD`, `SUPERSET_ADMIN_PASSWORD` y `SUPERSET_SECRET_KEY` antes de iniciar Docker o Dagster.
