# Proyecto BI CROSS FIT

Proyecto universitario de Inteligencia de Negocios para la cadena de gimnasios CROSS FIT. Integra datos operativos provenientes de una base PostgreSQL transaccional (`crossfit_oltp`) y 24 archivos Excel mensuales generados sintéticamente con Python. Pentaho Data Integration procesa estas fuentes y carga un Data Warehouse en PostgreSQL (`dw_crossfit`, con esquemas `stg` y `dw`), desde donde Power BI consume únicamente el esquema `dw` para los tableros analíticos.

## Requisitos

- Docker Desktop
- Python 3
- Pentaho Data Integration (PDI)
- Power BI Desktop

## Puesta en marcha (PowerShell)

```powershell
Copy-Item .env.example .env
# Editar .env y definir una contraseña segura en POSTGRES_PASSWORD
docker compose up -d
```

> **Nota:** Los scripts SQL en `db/init/` se ejecutan únicamente la primera vez que se crea el volumen de PostgreSQL (`pgdata`).

## Estructura del repositorio

| Carpeta | Contenido |
| --- | --- |
| `docs/` | Documentación técnica, arquitectura, evidencias e informe final |
| `db/init/` | Scripts de inicialización de bases de datos y esquemas en Docker |
| `db/oltp/` | Scripts DDL/DML de la base transaccional `crossfit_oltp` |
| `db/dw/` | Scripts DDL de los esquemas `stg` y `dw` en `dw_crossfit` |
| `generator/` | Scripts de Python para generación de datos sintéticos |
| `data/` | Archivos Excel mensuales generados localmente (excluidos de Git) |
| `etl/jobs/` | Jobs de Pentaho Data Integration |
| `etl/transformations/` | Transformaciones de Pentaho organizadas en `staging/`, `dimensions/` y `facts/` |
| `powerbi/` | Archivos de Power BI Desktop (`.pbix`) |

## Arquitectura

Consulta el detalle del flujo de datos, capas y convenciones en [docs/architecture.md](docs/architecture.md).
