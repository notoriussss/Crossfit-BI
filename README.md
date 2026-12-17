# Proyecto BI CROSS FIT

Proyecto universitario de Inteligencia de Negocios para la cadena de gimnasios CROSS FIT. Integra datos operativos provenientes de una base PostgreSQL transaccional (`crossfit_transaccional`) y 24 archivos Excel mensuales generados sintéticamente con Python. Pentaho Data Integration procesa estas fuentes y carga un Data Warehouse en PostgreSQL (`dw_crossfit`, con esquemas `stg` y `dw`), desde donde Power BI consume únicamente el esquema `dw` para los tableros analíticos.

## Requisitos

| Herramienta | Versión probada |
| --- | --- |
| Docker Desktop | PostgreSQL `postgres:17` (imagen) |
| Python | 3 (ver `requirements.txt`) |
| Pentaho Data Integration (PDI) | 8.3.0.0-371 (Community) |
| Java para PDI | OpenJDK 8 Temurin 1.8.0_512 |
| Driver JDBC PostgreSQL (en `lib/` de PDI) | `postgresql-42.2.5.jar` |
| Power BI Desktop | 2.160.1151.0 (26.11), 64 bits |

## Conexiones de las herramientas BI

El puerto de PostgreSQL es `POSTGRES_PORT` de `.env` (en este equipo, 5433, porque otro PostgreSQL usa el 5432).

**PDI.** Copiar el contenido de `etl/kettle.properties.example` al archivo local `%USERPROFILE%\.kettle\kettle.properties` y poner la clave real en `DB_PASSWORD`. Ese archivo está fuera del repositorio. Las conexiones de PDI se definen con `${DB_HOST}`, `${DB_PORT}`, `${DB_USER}`, `${DB_PASSWORD}` y como base `${DB_OLTP_NAME}` (`crossfit_transaccional`) o `${DB_DW_NAME}` (`dw_crossfit`); nunca se escribe la clave en un `.ktr`. Si PDI no arranca con Java 21, definir `PENTAHO_JAVA_HOME` apuntando a Java 8 u 11.

**Power BI Desktop.** Obtener datos → Base de datos PostgreSQL → servidor `127.0.0.1:<POSTGRES_PORT>`, base `dw_crossfit`, modo Importar, credenciales de base de datos (usuario `crossfit`). Usar solo el esquema `dw`. No guardar la clave en archivos del repositorio.

Evidencias de las pruebas en `docs/evidence/`.

## Puesta en marcha (PowerShell)

```powershell
Copy-Item .env.example .env
# Editar .env y definir una contraseña segura en POSTGRES_PASSWORD
docker compose up -d
```

> **Nota:** Los scripts SQL en `db/init/` se ejecutan únicamente la primera vez que se crea el volumen de PostgreSQL (`pgdata`).

La base queda en `127.0.0.1`, en el puerto `POSTGRES_PORT` de `.env`. Si ya tienes un PostgreSQL usando el 5432, define `POSTGRES_PORT=5433`.

Comprobar que está en marcha y que existen los esquemas:

```powershell
docker compose ps
```

```powershell
docker compose exec postgres psql -U crossfit -d dw_crossfit -c "\dn"
```

Generar los datos (CSV y 24 Excel en `data/`), verificarlos y cargarlos en `crossfit_transaccional`. La carga borra y recrea las tablas de origen:

```powershell
pip install -r requirements.txt
```

```powershell
python generator/generate.py
```

```powershell
python generator/check.py
```

```powershell
python generator/load.py
```

Crear las tablas de staging y del DW (borra las que haya):

```powershell
Get-Content -Raw -Encoding utf8 db/dw/01_create_staging.sql, db/dw/02_create_dw.sql | docker compose exec -T postgres psql -v ON_ERROR_STOP=1 -U crossfit -d dw_crossfit
```

Detener sin perder datos:

```powershell
docker compose down
```

Empezar de cero. **Borra todos los datos** del proyecto:

```powershell
docker compose down -v
```

## Validación y cuadre (QA)

Ejecutar el cuadre automático de conteos y montos por mes y sede (PostgreSQL + 24 Excel vs. `dw_crossfit.dw`):

```powershell
python qa/reconcile.py
```

Ejecutar cualquiera de las consultas de negocio (`p01`–`p05`, `p07`–`p10`) sobre el esquema `dw`:

```powershell
Get-Content -Raw -Encoding utf8 qa/sql/p01_sede_lider_america.sql | docker compose exec -T postgres psql -v ON_ERROR_STOP=1 -U crossfit -d dw_crossfit
```

## Estructura del repositorio

| Carpeta | Contenido |
| --- | --- |
| `docs/` | Documentación técnica, arquitectura, evidencias e informe final |
| `db/init/` | Scripts de inicialización de bases de datos y esquemas en Docker |
| `db/oltp/` | Scripts DDL/DML de la base transaccional `crossfit_transaccional` |
| `db/dw/` | Scripts DDL de los esquemas `stg` y `dw` en `dw_crossfit` |
| `generator/` | Scripts de Python para generación de datos sintéticos |
| `data/` | Archivos Excel mensuales generados localmente (excluidos de Git) |
| `etl/jobs/` | Jobs de Pentaho Data Integration |
| `etl/transformations/` | Transformaciones de Pentaho organizadas en `staging/`, `dimensions/` y `facts/` |
| `qa/` | Script de cuadre fuente vs. DW (`reconcile.py`) y consultas SQL de negocio (`qa/sql/`) |
| `powerbi/` | Archivos de Power BI Desktop (`.pbix`) |

## Arquitectura

Consulta el detalle del flujo de datos, capas y convenciones en [docs/architecture.md](docs/architecture.md).
