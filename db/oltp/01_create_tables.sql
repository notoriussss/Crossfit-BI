-- Source database schema for crossfit_transaccional (PostgreSQL 17, schema public)
-- Rerunnable: drops tables in dependency order and recreates them in a single transaction.

BEGIN;

DROP TABLE IF EXISTS encuesta;
DROP TABLE IF EXISTS acceso;
DROP TABLE IF EXISTS cancelacion;
DROP TABLE IF EXISTS pago_membresia;
DROP TABLE IF EXISTS inscripcion;
DROP TABLE IF EXISTS afiliado;
DROP TABLE IF EXISTS servicio;
DROP TABLE IF EXISTS plan;
DROP TABLE IF EXISTS sede;
DROP TABLE IF EXISTS pais;

-- ============================================================================
-- Catalogs
-- ============================================================================

CREATE TABLE pais (
    id_pais    serial       PRIMARY KEY,
    nombre     varchar(60)  NOT NULL UNIQUE,
    continente varchar(10)  NOT NULL
);

CREATE TABLE sede (
    id_sede  serial       PRIMARY KEY,
    id_pais  integer      NOT NULL REFERENCES pais(id_pais),
    nombre   varchar(80)  NOT NULL UNIQUE,
    ciudad   varchar(60)  NOT NULL
);

CREATE TABLE plan (
    id_plan             serial       PRIMARY KEY,
    nombre              varchar(30)  NOT NULL UNIQUE,
    precio_usd          numeric(8,2) NOT NULL,
    incluye_piscina     boolean      NOT NULL DEFAULT false,
    horario_restringido boolean      NOT NULL DEFAULT false
);

CREATE TABLE servicio (
    id_servicio serial       PRIMARY KEY,
    nombre      varchar(40)  NOT NULL UNIQUE
);

-- ============================================================================
-- Operations
-- ============================================================================

CREATE TABLE afiliado (
    id_afiliado      serial       PRIMARY KEY,
    nombre           varchar(100) NOT NULL,
    sexo             varchar(10),
    fecha_nacimiento varchar(10)  NOT NULL -- dd/mm/yyyy
);

CREATE TABLE inscripcion (
    id_inscripcion    serial      PRIMARY KEY,
    id_afiliado       integer     NOT NULL REFERENCES afiliado(id_afiliado),
    id_plan           integer     NOT NULL REFERENCES plan(id_plan),
    id_sede           integer     NOT NULL REFERENCES sede(id_sede),
    fecha_inscripcion varchar(10) NOT NULL -- dd/mm/yyyy
);

CREATE INDEX idx_inscripcion_id_afiliado ON inscripcion (id_afiliado);
CREATE INDEX idx_inscripcion_id_plan     ON inscripcion (id_plan);
CREATE INDEX idx_inscripcion_id_sede     ON inscripcion (id_sede);

CREATE TABLE pago_membresia (
    id_pago        serial        PRIMARY KEY,
    id_inscripcion integer       NOT NULL REFERENCES inscripcion(id_inscripcion),
    fecha_pago     varchar(10)   NOT NULL, -- dd/mm/yyyy
    concepto       varchar(12)   NOT NULL,
    monto_usd      numeric(10,2) NOT NULL
);

CREATE INDEX idx_pago_membresia_id_inscripcion ON pago_membresia (id_inscripcion);

CREATE TABLE cancelacion (
    id_cancelacion    serial      PRIMARY KEY,
    id_inscripcion    integer     NOT NULL UNIQUE REFERENCES inscripcion(id_inscripcion),
    fecha_cancelacion varchar(10) NOT NULL, -- dd/mm/yyyy
    motivo            varchar(60)
);

CREATE TABLE acceso (
    id_acceso    bigserial   PRIMARY KEY,
    id_afiliado  integer     NOT NULL REFERENCES afiliado(id_afiliado),
    id_sede      integer     NOT NULL REFERENCES sede(id_sede),
    fecha_acceso varchar(10) NOT NULL, -- dd/mm/yyyy
    hora_acceso  time        NOT NULL
);

CREATE INDEX idx_acceso_id_afiliado ON acceso (id_afiliado);
CREATE INDEX idx_acceso_id_sede     ON acceso (id_sede);

CREATE TABLE encuesta (
    id_encuesta    serial      PRIMARY KEY,
    id_afiliado    integer     NOT NULL REFERENCES afiliado(id_afiliado),
    id_sede        integer     NOT NULL REFERENCES sede(id_sede),
    id_servicio    integer     REFERENCES servicio(id_servicio),
    fecha_encuesta varchar(10) NOT NULL, -- dd/mm/yyyy
    puntaje        smallint    NOT NULL CHECK (puntaje BETWEEN 1 AND 5)
);

CREATE INDEX idx_encuesta_id_afiliado ON encuesta (id_afiliado);
CREATE INDEX idx_encuesta_id_sede     ON encuesta (id_sede);
CREATE INDEX idx_encuesta_id_servicio ON encuesta (id_servicio);

COMMIT;
