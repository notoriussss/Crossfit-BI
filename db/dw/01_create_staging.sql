-- Staging schema for dw_crossfit (PostgreSQL 17, schema stg)
-- Rerunnable: drops all staging tables and recreates them in a single transaction.

BEGIN;

DROP TABLE IF EXISTS stg.etl_reject;
DROP TABLE IF EXISTS stg.etl_log;
DROP TABLE IF EXISTS stg.services;
DROP TABLE IF EXISTS stg.store;
DROP TABLE IF EXISTS stg.cafeteria;
DROP TABLE IF EXISTS stg.survey;
DROP TABLE IF EXISTS stg.check_in;
DROP TABLE IF EXISTS stg.cancellation;
DROP TABLE IF EXISTS stg.membership_payment;
DROP TABLE IF EXISTS stg.enrollment;
DROP TABLE IF EXISTS stg.member;
DROP TABLE IF EXISTS stg.service;
DROP TABLE IF EXISTS stg.plan;
DROP TABLE IF EXISTS stg.branch;
DROP TABLE IF EXISTS stg.country;

-- ============================================================================
-- Source OLTP staging tables (all text, no constraints)
-- ============================================================================

CREATE TABLE stg.country (
    country_id text,
    name       text,
    continent  text
);

CREATE TABLE stg.branch (
    branch_id  text,
    country_id text,
    name       text,
    city       text
);

CREATE TABLE stg.plan (
    plan_id          text,
    name             text,
    price_usd        text,
    includes_pool    text,
    restricted_hours text
);

CREATE TABLE stg.service (
    service_id text,
    name       text
);

CREATE TABLE stg.member (
    member_id  text,
    name       text,
    sex        text,
    birth_date text
);

CREATE TABLE stg.enrollment (
    enrollment_id   text,
    member_id       text,
    plan_id         text,
    branch_id       text,
    enrollment_date text
);

CREATE TABLE stg.membership_payment (
    payment_id    text,
    enrollment_id text,
    payment_date  text,
    concept       text,
    amount_usd    text
);

CREATE TABLE stg.cancellation (
    cancellation_id   text,
    enrollment_id     text,
    cancellation_date text,
    reason            text
);

CREATE TABLE stg.check_in (
    check_in_id   text,
    member_id     text,
    branch_id     text,
    check_in_date text,
    check_in_time text
);

CREATE TABLE stg.survey (
    survey_id   text,
    member_id   text,
    branch_id   text,
    service_id  text,
    survey_date text,
    score       text
);

-- ============================================================================
-- Excel sales staging tables (all text, no constraints)
-- ============================================================================

CREATE TABLE stg.cafeteria (
    transaction_id text,
    date           text,
    branch         text,
    member_id      text,
    service        text,
    detail         text,
    quantity       text,
    unit_price     text,
    total_usd      text,
    source_file    text
);

CREATE TABLE stg.store (
    transaction_id text,
    date           text,
    branch         text,
    member_id      text,
    service        text,
    detail         text,
    quantity       text,
    unit_price     text,
    total_usd      text,
    source_file    text
);

CREATE TABLE stg.services (
    transaction_id text,
    date           text,
    branch         text,
    member_id      text,
    service        text,
    detail         text,
    quantity       text,
    unit_price     text,
    total_usd      text,
    source_file    text
);

-- ============================================================================
-- ETL audit and reject tables
-- ============================================================================

CREATE TABLE stg.etl_log (
    log_id       serial      PRIMARY KEY,
    process_name text,
    started_at   timestamptz DEFAULT now(),
    finished_at  timestamptz,
    status       text,
    rows_read    integer,
    rows_written integer,
    message      text
);

CREATE TABLE stg.etl_reject (
    reject_id    serial      PRIMARY KEY,
    process_name text,
    source_table text,
    source_key   text,
    reason       text,
    raw_row      text,
    rejected_at  timestamptz DEFAULT now()
);

COMMIT;
