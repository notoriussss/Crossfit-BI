-- Data Warehouse schema for dw_crossfit (PostgreSQL 17, schema dw)
-- Rerunnable: drops facts before dimensions, recreates tables, and inserts special rows.

BEGIN;

DROP TABLE IF EXISTS dw.fact_surveys;
DROP TABLE IF EXISTS dw.fact_cancellations;
DROP TABLE IF EXISTS dw.fact_enrollments;
DROP TABLE IF EXISTS dw.fact_revenue;
DROP TABLE IF EXISTS dw.fact_attendance;

DROP TABLE IF EXISTS dw.dim_service;
DROP TABLE IF EXISTS dw.dim_plan;
DROP TABLE IF EXISTS dw.dim_member;
DROP TABLE IF EXISTS dw.dim_branch;
DROP TABLE IF EXISTS dw.dim_date;

-- ============================================================================
-- Dimensions
-- ============================================================================

CREATE TABLE dw.dim_date (
    date_key       integer     PRIMARY KEY,
    full_date      date        NOT NULL UNIQUE,
    day            smallint    NOT NULL,
    month          smallint    NOT NULL,
    month_name     varchar(12) NOT NULL,
    quarter        smallint    NOT NULL,
    year           smallint    NOT NULL,
    weekday_number smallint    NOT NULL,
    weekday_name   varchar(10) NOT NULL,
    is_weekend     boolean     NOT NULL DEFAULT false
);

CREATE TABLE dw.dim_branch (
    branch_key  serial      PRIMARY KEY,
    branch_id   integer     NOT NULL UNIQUE,
    branch_name varchar(80) NOT NULL,
    city        varchar(60) NOT NULL,
    country     varchar(60) NOT NULL,
    continent   varchar(10) NOT NULL
);

CREATE TABLE dw.dim_member (
    member_key     serial      PRIMARY KEY,
    member_id      integer     UNIQUE,
    sex            varchar(10),
    birth_date     date,
    age_at_cutoff  smallint,
    age_range      varchar(10),
    is_active      boolean     NOT NULL DEFAULT false,
    home_branch    varchar(80),
    home_continent varchar(10)
);

CREATE TABLE dw.dim_plan (
    plan_key         serial       PRIMARY KEY,
    plan_name        varchar(30)  NOT NULL UNIQUE,
    price_usd        numeric(8,2) NOT NULL DEFAULT 0,
    includes_pool    boolean      NOT NULL DEFAULT false,
    restricted_hours boolean      NOT NULL DEFAULT false
);

CREATE TABLE dw.dim_service (
    service_key   serial      PRIMARY KEY,
    service_name  varchar(40) NOT NULL UNIQUE,
    source_system varchar(12) NOT NULL
);

-- ============================================================================
-- Special dimension rows (key 0)
-- ============================================================================

INSERT INTO dw.dim_member (member_key, member_id, is_active)
VALUES (0, NULL, false);

INSERT INTO dw.dim_plan (plan_key, plan_name)
VALUES (0, 'No aplica');

-- ============================================================================
-- Facts
-- ============================================================================

CREATE TABLE dw.fact_attendance (
    attendance_key bigserial PRIMARY KEY,
    date_key       integer   NOT NULL REFERENCES dw.dim_date(date_key),
    branch_key     integer   NOT NULL REFERENCES dw.dim_branch(branch_key),
    member_key     integer   NOT NULL REFERENCES dw.dim_member(member_key),
    plan_key       integer   NOT NULL REFERENCES dw.dim_plan(plan_key),
    check_in_id    bigint    NOT NULL UNIQUE,
    check_in_time  time      NOT NULL,
    quantity       smallint  NOT NULL DEFAULT 1
);

CREATE TABLE dw.fact_revenue (
    revenue_key   bigserial     PRIMARY KEY,
    date_key      integer       NOT NULL REFERENCES dw.dim_date(date_key),
    branch_key    integer       NOT NULL REFERENCES dw.dim_branch(branch_key),
    member_key    integer       NOT NULL DEFAULT 0 REFERENCES dw.dim_member(member_key),
    plan_key      integer       NOT NULL DEFAULT 0 REFERENCES dw.dim_plan(plan_key),
    service_key   integer       NOT NULL REFERENCES dw.dim_service(service_key),
    revenue_type  varchar(12)   NOT NULL,
    source_system varchar(12)   NOT NULL,
    quantity      integer       NOT NULL DEFAULT 1,
    amount_usd    numeric(10,2) NOT NULL
);

CREATE TABLE dw.fact_enrollments (
    enrollment_key serial   PRIMARY KEY,
    date_key       integer  NOT NULL REFERENCES dw.dim_date(date_key),
    branch_key     integer  NOT NULL REFERENCES dw.dim_branch(branch_key),
    member_key     integer  NOT NULL REFERENCES dw.dim_member(member_key),
    plan_key       integer  NOT NULL REFERENCES dw.dim_plan(plan_key),
    enrollment_id  integer  NOT NULL UNIQUE,
    quantity       smallint NOT NULL DEFAULT 1
);

CREATE TABLE dw.fact_cancellations (
    cancellation_key serial      PRIMARY KEY,
    date_key         integer     NOT NULL REFERENCES dw.dim_date(date_key),
    branch_key       integer     NOT NULL REFERENCES dw.dim_branch(branch_key),
    member_key       integer     NOT NULL REFERENCES dw.dim_member(member_key),
    plan_key         integer     NOT NULL REFERENCES dw.dim_plan(plan_key),
    reason           varchar(60) NOT NULL DEFAULT 'No indicado',
    quantity         smallint    NOT NULL DEFAULT 1
);

CREATE TABLE dw.fact_surveys (
    survey_key   serial   PRIMARY KEY,
    date_key     integer  NOT NULL REFERENCES dw.dim_date(date_key),
    branch_key   integer  NOT NULL REFERENCES dw.dim_branch(branch_key),
    member_key   integer  NOT NULL REFERENCES dw.dim_member(member_key),
    service_key  integer  NOT NULL REFERENCES dw.dim_service(service_key),
    score        smallint NOT NULL,
    is_satisfied smallint NOT NULL
);

COMMIT;
