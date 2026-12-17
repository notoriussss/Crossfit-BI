-- Data Warehouse schema for dw_crossfit (PostgreSQL 17, schema dw)
-- Rerunnable: drops facts before dimensions, recreates tables, and inserts special rows.

BEGIN;

DROP TABLE IF EXISTS dw.fact_encuestas;
DROP TABLE IF EXISTS dw.fact_cancelaciones;
DROP TABLE IF EXISTS dw.fact_inscripciones;
DROP TABLE IF EXISTS dw.fact_ingresos;
DROP TABLE IF EXISTS dw.fact_asistencia;

DROP TABLE IF EXISTS dw.dim_servicio;
DROP TABLE IF EXISTS dw.dim_plan;
DROP TABLE IF EXISTS dw.dim_afiliado;
DROP TABLE IF EXISTS dw.dim_sede;
DROP TABLE IF EXISTS dw.dim_tiempo;

-- ============================================================================
-- Dimensions
-- ============================================================================

CREATE TABLE dw.dim_tiempo (
    sk_tiempo         integer     PRIMARY KEY,
    fecha             date        NOT NULL UNIQUE,
    dia               smallint    NOT NULL,
    mes               smallint    NOT NULL,
    nombre_mes        varchar(12) NOT NULL,
    trimestre         smallint    NOT NULL,
    anio              smallint    NOT NULL,
    numero_dia_semana smallint    NOT NULL,
    nombre_dia_semana varchar(10) NOT NULL,
    es_fin_semana     boolean     NOT NULL DEFAULT false
);

CREATE TABLE dw.dim_sede (
    sk_sede     serial      PRIMARY KEY,
    id_sede     integer     NOT NULL UNIQUE,
    nombre_sede varchar(80) NOT NULL,
    ciudad      varchar(60) NOT NULL,
    pais        varchar(60) NOT NULL,
    continente  varchar(10) NOT NULL
);

CREATE TABLE dw.dim_afiliado (
    sk_afiliado      serial      PRIMARY KEY,
    id_afiliado      integer     UNIQUE,
    sexo             varchar(10),
    fecha_nacimiento date,
    edad_al_corte    smallint,
    rango_edad       varchar(10),
    esta_activo      boolean     NOT NULL DEFAULT false,
    sede_base        varchar(80),
    continente_base  varchar(10)
);

CREATE TABLE dw.dim_plan (
    sk_plan             serial       PRIMARY KEY,
    nombre_plan         varchar(30)  NOT NULL UNIQUE,
    precio_usd          numeric(8,2) NOT NULL DEFAULT 0,
    incluye_piscina     boolean      NOT NULL DEFAULT false,
    horario_restringido boolean      NOT NULL DEFAULT false
);

CREATE TABLE dw.dim_servicio (
    sk_servicio     serial      PRIMARY KEY,
    nombre_servicio varchar(40) NOT NULL UNIQUE,
    sistema_origen  varchar(12) NOT NULL
);

-- ============================================================================
-- Special dimension rows (key 0)
-- ============================================================================

INSERT INTO dw.dim_afiliado (sk_afiliado, id_afiliado, esta_activo)
VALUES (0, NULL, false);

INSERT INTO dw.dim_plan (sk_plan, nombre_plan)
VALUES (0, 'No aplica');

-- ============================================================================
-- Facts
-- ============================================================================

CREATE TABLE dw.fact_asistencia (
    sk_asistencia bigserial PRIMARY KEY,
    sk_tiempo     integer   NOT NULL REFERENCES dw.dim_tiempo(sk_tiempo),
    sk_sede       integer   NOT NULL REFERENCES dw.dim_sede(sk_sede),
    sk_afiliado   integer   NOT NULL REFERENCES dw.dim_afiliado(sk_afiliado),
    sk_plan       integer   NOT NULL REFERENCES dw.dim_plan(sk_plan),
    id_acceso     bigint    NOT NULL UNIQUE,
    hora_acceso   time      NOT NULL,
    cantidad      smallint  NOT NULL DEFAULT 1
);

CREATE TABLE dw.fact_ingresos (
    sk_ingreso     bigserial     PRIMARY KEY,
    sk_tiempo      integer       NOT NULL REFERENCES dw.dim_tiempo(sk_tiempo),
    sk_sede        integer       NOT NULL REFERENCES dw.dim_sede(sk_sede),
    sk_afiliado    integer       NOT NULL DEFAULT 0 REFERENCES dw.dim_afiliado(sk_afiliado),
    sk_plan        integer       NOT NULL DEFAULT 0 REFERENCES dw.dim_plan(sk_plan),
    sk_servicio    integer       NOT NULL REFERENCES dw.dim_servicio(sk_servicio),
    tipo_ingreso   varchar(12)   NOT NULL,
    sistema_origen varchar(12)   NOT NULL,
    cantidad       integer       NOT NULL DEFAULT 1,
    monto_usd      numeric(10,2) NOT NULL
);

CREATE TABLE dw.fact_inscripciones (
    sk_inscripcion serial   PRIMARY KEY,
    sk_tiempo      integer  NOT NULL REFERENCES dw.dim_tiempo(sk_tiempo),
    sk_sede        integer  NOT NULL REFERENCES dw.dim_sede(sk_sede),
    sk_afiliado    integer  NOT NULL REFERENCES dw.dim_afiliado(sk_afiliado),
    sk_plan        integer  NOT NULL REFERENCES dw.dim_plan(sk_plan),
    id_inscripcion integer  NOT NULL UNIQUE,
    cantidad       smallint NOT NULL DEFAULT 1
);

CREATE TABLE dw.fact_cancelaciones (
    sk_cancelacion serial      PRIMARY KEY,
    sk_tiempo      integer     NOT NULL REFERENCES dw.dim_tiempo(sk_tiempo),
    sk_sede        integer     NOT NULL REFERENCES dw.dim_sede(sk_sede),
    sk_afiliado    integer     NOT NULL REFERENCES dw.dim_afiliado(sk_afiliado),
    sk_plan        integer     NOT NULL REFERENCES dw.dim_plan(sk_plan),
    motivo         varchar(60) NOT NULL DEFAULT 'No indicado',
    cantidad       smallint    NOT NULL DEFAULT 1
);

CREATE TABLE dw.fact_encuestas (
    sk_encuesta     serial   PRIMARY KEY,
    sk_tiempo       integer  NOT NULL REFERENCES dw.dim_tiempo(sk_tiempo),
    sk_sede         integer  NOT NULL REFERENCES dw.dim_sede(sk_sede),
    sk_afiliado     integer  NOT NULL REFERENCES dw.dim_afiliado(sk_afiliado),
    sk_servicio     integer  NOT NULL REFERENCES dw.dim_servicio(sk_servicio),
    puntaje         smallint NOT NULL,
    esta_satisfecho smallint NOT NULL
);

COMMIT;
