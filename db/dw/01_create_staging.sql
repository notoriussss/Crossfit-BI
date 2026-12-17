-- Staging schema for dw_crossfit (PostgreSQL 17, schema stg)
-- Rerunnable: drops all staging tables and recreates them in a single transaction.

BEGIN;

DROP TABLE IF EXISTS stg.rechazo_etl;
DROP TABLE IF EXISTS stg.log_etl;
DROP TABLE IF EXISTS stg.agendas;
DROP TABLE IF EXISTS stg.tienda;
DROP TABLE IF EXISTS stg.cafeteria;
DROP TABLE IF EXISTS stg.encuesta;
DROP TABLE IF EXISTS stg.acceso;
DROP TABLE IF EXISTS stg.cancelacion;
DROP TABLE IF EXISTS stg.pago_membresia;
DROP TABLE IF EXISTS stg.inscripcion;
DROP TABLE IF EXISTS stg.afiliado;
DROP TABLE IF EXISTS stg.servicio;
DROP TABLE IF EXISTS stg.plan;
DROP TABLE IF EXISTS stg.sede;
DROP TABLE IF EXISTS stg.pais;

-- ============================================================================
-- Source OLTP staging tables (all text, no constraints)
-- ============================================================================

CREATE TABLE stg.pais (
    id_pais    text,
    nombre     text,
    continente text
);

CREATE TABLE stg.sede (
    id_sede text,
    id_pais text,
    nombre  text,
    ciudad  text
);

CREATE TABLE stg.plan (
    id_plan             text,
    nombre              text,
    precio_usd          text,
    incluye_piscina     text,
    horario_restringido text
);

CREATE TABLE stg.servicio (
    id_servicio text,
    nombre      text
);

CREATE TABLE stg.afiliado (
    id_afiliado      text,
    nombre           text,
    sexo             text,
    fecha_nacimiento text
);

CREATE TABLE stg.inscripcion (
    id_inscripcion    text,
    id_afiliado       text,
    id_plan           text,
    id_sede           text,
    fecha_inscripcion text
);

CREATE TABLE stg.pago_membresia (
    id_pago        text,
    id_inscripcion text,
    fecha_pago     text,
    concepto       text,
    monto_usd      text
);

CREATE TABLE stg.cancelacion (
    id_cancelacion    text,
    id_inscripcion    text,
    fecha_cancelacion text,
    motivo            text
);

CREATE TABLE stg.acceso (
    id_acceso    text,
    id_afiliado  text,
    id_sede      text,
    fecha_acceso text,
    hora_acceso  text
);

CREATE TABLE stg.encuesta (
    id_encuesta    text,
    id_afiliado    text,
    id_sede        text,
    id_servicio    text,
    fecha_encuesta text,
    puntaje        text
);

-- ============================================================================
-- Excel sales staging tables (all text, no constraints)
-- ============================================================================

CREATE TABLE stg.cafeteria (
    id_transaccion  text,
    fecha           text,
    sede            text,
    id_afiliado     text,
    servicio        text,
    detalle         text,
    cantidad        text,
    precio_unitario text,
    total_usd       text,
    archivo_origen  text
);

CREATE TABLE stg.tienda (
    id_transaccion  text,
    fecha           text,
    sede            text,
    id_afiliado     text,
    servicio        text,
    detalle         text,
    cantidad        text,
    precio_unitario text,
    total_usd       text,
    archivo_origen  text
);

CREATE TABLE stg.agendas (
    id_transaccion  text,
    fecha           text,
    sede            text,
    id_afiliado     text,
    servicio        text,
    detalle         text,
    cantidad        text,
    precio_unitario text,
    total_usd       text,
    archivo_origen  text
);

-- ============================================================================
-- ETL audit and reject tables
-- ============================================================================

CREATE TABLE stg.log_etl (
    id_log         serial      PRIMARY KEY,
    nombre_proceso text,
    inicio         timestamptz DEFAULT now(),
    fin            timestamptz,
    estado         text,
    filas_leidas   integer,
    filas_escritas integer,
    mensaje        text
);

CREATE TABLE stg.rechazo_etl (
    id_rechazo     serial      PRIMARY KEY,
    nombre_proceso text,
    tabla_origen   text,
    clave_origen   text,
    motivo         text,
    fila_original  text,
    fecha_rechazo  timestamptz DEFAULT now()
);

COMMIT;
