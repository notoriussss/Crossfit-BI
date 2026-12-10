# Arquitectura BI CROSS FIT

## Flujo de datos

```mermaid
flowchart LR
    GEN["Generador Python"] --> OLTP["PostgreSQL: crossfit_transaccional"]
    GEN --> XLS["24 Excel mensuales (data/)"]
    OLTP --> PDI_STG["Pentaho (Staging)"]
    XLS --> PDI_STG
    PDI_STG --> STG["PostgreSQL: dw_crossfit.stg"]
    STG --> PDI_DW["Pentaho (Dimensiones y Hechos)"]
    PDI_DW --> DW["PostgreSQL: dw_crossfit.dw"]
    DW --> PBI["Power BI"]
```

## Capas

| Capa | Herramienta | Carpeta | Entrada | Salida |
| --- | --- | --- | --- | --- |
| Generación | Python 3 | `generator/` | Parámetros y semilla fija | Datos sintéticos en `crossfit_transaccional` y `data/` |
| Fuentes | PostgreSQL / Excel | `db/oltp/`, `data/` | Datos operativos generados | Tablas OLTP y 24 archivos Excel mensuales |
| Staging | Pentaho Data Integration | `etl/transformations/staging/` | `crossfit_transaccional` y Excel en `data/` | Tablas en `dw_crossfit.stg` |
| Data Warehouse | Pentaho Data Integration / PostgreSQL | `db/dw/`, `etl/transformations/dimensions/`, `etl/transformations/facts/` | Tablas en `dw_crossfit.stg` | Modelo dimensional en `dw_crossfit.dw` |
| Visualización | Power BI Desktop | `powerbi/` | Esquema `dw_crossfit.dw` | Dashboards e indicadores gerenciales |

## Orden de ejecución del job maestro

El job maestro (`etl/jobs/jb_master.kjb`) ejecuta una carga completa (vaciar y recargar) y se detiene ante el primer error siguiendo este orden:

1. **Staging:** extracción cruda hacia `dw_crossfit.stg`.
2. **Limpieza:** depuración y estandarización en staging.
3. **Dimensiones:** carga de tablas dimensionales en `dw_crossfit.dw`.
4. **Hechos:** carga de tablas de hechos en `dw_crossfit.dw`.
5. **Control:** verificación de conteos e integridad de la carga.

## Convenciones

- **Pentaho:** transformaciones nombradas como `tr_stg_<table>.ktr`, `tr_dim_<name>.ktr` y `tr_fact_<name>.ktr`; job maestro en `etl/jobs/jb_master.kjb`.
- **SQL:** archivos nombrados como `NN_<description>.sql`, numerados en orden de ejecución.
- **Nomenclatura:** nombres de tablas y columnas en minúsculas con guion bajo (`snake_case`).
- **Conexiones:** configuradas en Pentaho mediante variables en `kettle.properties`, sin credenciales dentro de los archivos `.ktr`.
- **Datos generados:** `data/` no se versiona en Git; se regenera ejecutando el generador con semilla fija.
- **Idioma:** nombres de base de datos, tablas y columnas en español; carpetas, archivos y código en inglés; documentación en español.
