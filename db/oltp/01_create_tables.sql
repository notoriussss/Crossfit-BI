-- Source database schema for crossfit_oltp (PostgreSQL 17, schema public)
-- Rerunnable: drops tables in dependency order and recreates them in a single transaction.

BEGIN;

DROP TABLE IF EXISTS survey;
DROP TABLE IF EXISTS check_in;
DROP TABLE IF EXISTS cancellation;
DROP TABLE IF EXISTS membership_payment;
DROP TABLE IF EXISTS enrollment;
DROP TABLE IF EXISTS member;
DROP TABLE IF EXISTS service;
DROP TABLE IF EXISTS plan;
DROP TABLE IF EXISTS branch;
DROP TABLE IF EXISTS country;

-- ============================================================================
-- Catalogs
-- ============================================================================

CREATE TABLE country (
    country_id serial       PRIMARY KEY,
    name       varchar(60)  NOT NULL UNIQUE,
    continent  varchar(10)  NOT NULL
);

CREATE TABLE branch (
    branch_id  serial       PRIMARY KEY,
    country_id integer      NOT NULL REFERENCES country(country_id),
    name       varchar(80)  NOT NULL UNIQUE,
    city       varchar(60)  NOT NULL
);

CREATE TABLE plan (
    plan_id          serial       PRIMARY KEY,
    name             varchar(30)  NOT NULL UNIQUE,
    price_usd        numeric(8,2) NOT NULL,
    includes_pool    boolean      NOT NULL DEFAULT false,
    restricted_hours boolean      NOT NULL DEFAULT false
);

CREATE TABLE service (
    service_id serial       PRIMARY KEY,
    name       varchar(40)  NOT NULL UNIQUE
);

-- ============================================================================
-- Operations
-- ============================================================================

CREATE TABLE member (
    member_id  serial       PRIMARY KEY,
    name       varchar(100) NOT NULL,
    sex        varchar(10),
    birth_date varchar(10)  NOT NULL -- dd/mm/yyyy
);

CREATE TABLE enrollment (
    enrollment_id   serial      PRIMARY KEY,
    member_id       integer     NOT NULL REFERENCES member(member_id),
    plan_id         integer     NOT NULL REFERENCES plan(plan_id),
    branch_id       integer     NOT NULL REFERENCES branch(branch_id),
    enrollment_date varchar(10) NOT NULL -- dd/mm/yyyy
);

CREATE INDEX idx_enrollment_member_id ON enrollment (member_id);
CREATE INDEX idx_enrollment_plan_id   ON enrollment (plan_id);
CREATE INDEX idx_enrollment_branch_id ON enrollment (branch_id);

CREATE TABLE membership_payment (
    payment_id    serial        PRIMARY KEY,
    enrollment_id integer       NOT NULL REFERENCES enrollment(enrollment_id),
    payment_date  varchar(10)   NOT NULL, -- dd/mm/yyyy
    concept       varchar(12)   NOT NULL,
    amount_usd    numeric(10,2) NOT NULL
);

CREATE INDEX idx_membership_payment_enrollment_id ON membership_payment (enrollment_id);

CREATE TABLE cancellation (
    cancellation_id   serial      PRIMARY KEY,
    enrollment_id     integer     NOT NULL UNIQUE REFERENCES enrollment(enrollment_id),
    cancellation_date varchar(10) NOT NULL, -- dd/mm/yyyy
    reason            varchar(60)
);

CREATE TABLE check_in (
    check_in_id   bigserial   PRIMARY KEY,
    member_id     integer     NOT NULL REFERENCES member(member_id),
    branch_id     integer     NOT NULL REFERENCES branch(branch_id),
    check_in_date varchar(10) NOT NULL, -- dd/mm/yyyy
    check_in_time time        NOT NULL
);

CREATE INDEX idx_check_in_member_id ON check_in (member_id);
CREATE INDEX idx_check_in_branch_id ON check_in (branch_id);

CREATE TABLE survey (
    survey_id   serial      PRIMARY KEY,
    member_id   integer     NOT NULL REFERENCES member(member_id),
    branch_id   integer     NOT NULL REFERENCES branch(branch_id),
    service_id  integer     REFERENCES service(service_id),
    survey_date varchar(10) NOT NULL, -- dd/mm/yyyy
    score       smallint    NOT NULL CHECK (score BETWEEN 1 AND 5)
);

CREATE INDEX idx_survey_member_id  ON survey (member_id);
CREATE INDEX idx_survey_branch_id  ON survey (branch_id);
CREATE INDEX idx_survey_service_id ON survey (service_id);

COMMIT;
