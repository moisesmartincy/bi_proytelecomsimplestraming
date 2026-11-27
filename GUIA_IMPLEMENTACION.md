# Guia - Plantilla Dagster  + MinIO + DuckDB + Superset


## Objetivo

Esta plantilla deja listo el stack tecnico, pero no resuelve el pipeline por
ustedes. La idea es que el equipo aprenda donde va cada cosa y escriba su
propio codigo de Dagster siguiendo esta guia, el documento base y la
documentacion de GitHub o Dagster cuando haga falta.

## Que ya viene resuelto

- `docker-compose.yml` con `MinIO` y `Superset`
- `scripts/superset-start.sh` para bootstrap de Superset
- `superset/pythonpath_dev/superset_config.py` base
- `analytics/duckdb/` como carpeta compartida
- scripts de arranque para Windows
- package `app_dagster_base` para organizar el codigo

## Que no viene resuelto a proposito

- no hay assets reales
- no hay jobs reales
- no hay schedules reales
- no hay logica de MinIO, DuckDB o Superset ya implementada en Dagster
- los archivos clave vienen vacios o con bootstrap minimo

Eso se hace a proposito para que cada integrante complete su parte en los
archivos correctos.

## Arquitectura objetivo

- `Dagster` corre localmente en Python 3.11
- `MinIO` corre en Docker
- `Superset` corre en Docker
- `DuckDB` vive como archivo local en `analytics/duckdb`

Flujo esperado:

`raw -> processed -> curated -> DuckDB -> datasets en Superset`

## Python 3.11 es obligatorio

La plantilla exige `Python 3.11`.

Se fuerza de varias maneras:

- `.python-version`
- `pyproject.toml`
- `01_crear_entorno_local.ps1`
- `03_iniciar_dagster_local.ps1`

Si `Python 3.11` no esta instalado, `01_crear_entorno_local.ps1` se detiene y
deben instalarlo primero.

## Estructura de trabajo

```text
plantilla_stack_equipo/
|-- analytics/
|   `-- duckdb/
|-- app_dagster_base/
|   |-- assets.py
|   |-- definitions.py
|   |-- jobs.py
|   |-- schedules.py
|   `-- superset_sync.py
|-- app_dagster_base_tests/
|-- minio/
|   `-- data/
|-- scripts/
|   `-- superset-start.sh
|-- superset/
|   |-- home/
|   `-- pythonpath_dev/
|       `-- superset_config.py
|-- .env.example
|-- docker-compose.yml
|-- pyproject.toml
`-- README.md
```

## Orden de ejecucion

### 1. Descomprimir el zip

Ejemplo:

```text
C:\proyectos\plantilla_stack

```

### 2. Crear el entorno local

```powershell
.\01_crear_entorno_local.ps1
```

# EN CASO DE ERROR
Set-ExecutionPolicy -Scope CurrentUser RemoteSigned


### 3. Levantar Docker

```powershell
.\02_iniciar_docker.ps1
```

### 4. Ejecutar Dagster local

```powershell
.\03_iniciar_dagster_local.ps1
```

## Que debe escribir el equipo

### 1. Assets y transformaciones

Archivo:

- [app_dagster_base/assets.py](./app_dagster_base/assets.py)

Aqui deben crear:

- lectura desde `raw/`
- assets de staging
- dimensiones
- hechos
- assets finales para publicar o sincronizar

### 2. Registro de assets, jobs y schedules

Archivos:

- [app_dagster_base/definitions.py](./app_dagster_base/definitions.py)
- [app_dagster_base/jobs.py](./app_dagster_base/jobs.py)
- [app_dagster_base/schedules.py](./app_dagster_base/schedules.py)

Aqui deben:

- registrar los assets
- definir jobs si los necesitan
- definir schedules si los necesitan

### 3. Integracion con DuckDB y Superset

Archivo:

- [app_dagster_base/superset_sync.py](./app_dagster_base/superset_sync.py)

Aqui deben definir:

- `OBJECTS`
- `SUPERSET_DATASET_TABLES`
- helpers para refrescar DuckDB
- helpers para registrar datasets en Superset

### 4. Configuracion de Superset

Archivo:

- [superset/pythonpath_dev/superset_config.py](./superset/pythonpath_dev/superset_config.py)

Aqui pueden personalizar:

- branding
- tema
- feature flags
- configuracion adicional

## Forma recomendada de aprender y construir

1. Arrancar la arquitectura primero.
2. Confirmar que MinIO, Superset y Dagster abren.
3. Leer el documento base `dagsterGUIA_Actualizado.pdf`.
4. Revisar la documentacion oficial o ejemplos en GitHub.
5. Escribir primero un asset de staging simple.
6. Luego agregar dimensiones.
7. Luego agregar el hecho principal.
8. Finalmente conectar DuckDB y Superset.

## Verificacion esperada

### MinIO

Debe abrir:

- `http://localhost:9001`

### Superset

Debe abrir:

- `http://localhost:9005`

### Dagster

Debe abrir:

- `http://localhost:3000`

La code location sera:

```text
app_dagster_base.definitions
```

Puede aparecer vacia al principio. Eso es normal y esperado.

## Aclaraciones importantes

- `Dagster` no esta dockerizado en esta plantilla.
- `Dagster` corre localmente con `Python 3.11`.
- el zip no trae imagenes Docker exportadas; Docker las descarga la primera vez
  que se levanta el stack
- el package de Dagster viene vacio a proposito para que el equipo escriba su
  propio pipeline

## Siguiente paso recomendado

Cada integrante debe elegir una pequena meta inicial, por ejemplo:

- leer un archivo desde `raw/`
- construir una dimension
- construir un hecho sencillo
- exponer una tabla en DuckDB
- registrar un dataset en Superset

Asi la plantilla sirve tanto para correr rapido como para aprender la
estructura correcta del proyecto.
