-- Control queries for crossfit_oltp
-- Verifies table row counts and the seeded business results (2024 and 2025).

-- 1. Row counts for all 10 source tables
SELECT 'country' AS table_name, COUNT(*) AS row_count FROM country
UNION ALL SELECT 'branch', COUNT(*) FROM branch
UNION ALL SELECT 'plan', COUNT(*) FROM plan
UNION ALL SELECT 'service', COUNT(*) FROM service
UNION ALL SELECT 'member', COUNT(*) FROM member
UNION ALL SELECT 'enrollment', COUNT(*) FROM enrollment
UNION ALL SELECT 'membership_payment', COUNT(*) FROM membership_payment
UNION ALL SELECT 'cancellation', COUNT(*) FROM cancellation
UNION ALL SELECT 'check_in', COUNT(*) FROM check_in
UNION ALL SELECT 'survey', COUNT(*) FROM survey
ORDER BY table_name;

-- 2. P1: Check-ins by branch in América (2024 and 2025 separately; CROSS FIT Miami #1)
SELECT
    EXTRACT(YEAR FROM TO_DATE(ci.check_in_date, 'DD/MM/YYYY'))::int AS year,
    b.name AS branch,
    COUNT(*) AS check_ins
FROM check_in ci
JOIN branch b ON b.branch_id = ci.branch_id
JOIN country c ON c.country_id = b.country_id
WHERE c.continent = 'América'
GROUP BY 1, 2
ORDER BY 1, 3 DESC;

-- 3. P2: Check-ins by weekday chain-wide (2024 and 2025 separately; Monday = 1 is #1)
SELECT
    EXTRACT(YEAR FROM TO_DATE(check_in_date, 'DD/MM/YYYY'))::int AS year,
    EXTRACT(ISODOW FROM TO_DATE(check_in_date, 'DD/MM/YYYY'))::int AS iso_weekday,
    TO_CHAR(TO_DATE(check_in_date, 'DD/MM/YYYY'), 'TMDay') AS weekday_name,
    COUNT(*) AS check_ins
FROM check_in
GROUP BY 1, 2, 3
ORDER BY 1, 4 DESC;

-- 4. P3: Average age at 31/12/2025 of active members by continent
-- Active = latest non-Pase-Diario enrollment has no cancellation.
-- Continent = branch of the member's most recent enrollment (any plan).
WITH ranked_all AS (
    SELECT
        e.member_id,
        e.branch_id,
        ROW_NUMBER() OVER (
            PARTITION BY e.member_id
            ORDER BY TO_DATE(e.enrollment_date, 'DD/MM/YYYY') DESC, e.enrollment_id DESC
        ) AS rn_all
    FROM enrollment e
),
ranked_monthly AS (
    SELECT
        e.member_id,
        e.enrollment_id,
        ROW_NUMBER() OVER (
            PARTITION BY e.member_id
            ORDER BY TO_DATE(e.enrollment_date, 'DD/MM/YYYY') DESC, e.enrollment_id DESC
        ) AS rn_monthly
    FROM enrollment e
    JOIN plan p ON p.plan_id = e.plan_id
    WHERE p.name <> 'Pase Diario'
),
active_members AS (
    SELECT
        ra.member_id,
        co.continent,
        EXTRACT(YEAR FROM AGE(DATE '2025-12-31', TO_DATE(m.birth_date, 'DD/MM/YYYY')))::int AS age_at_cutoff
    FROM ranked_all ra
    JOIN branch b ON b.branch_id = ra.branch_id
    JOIN country co ON co.country_id = b.country_id
    JOIN ranked_monthly rm ON rm.member_id = ra.member_id AND rm.rn_monthly = 1
    JOIN member m ON m.member_id = ra.member_id
    LEFT JOIN cancellation ca ON ca.enrollment_id = rm.enrollment_id
    WHERE ra.rn_all = 1
      AND ca.cancellation_id IS NULL
)
SELECT
    continent,
    COUNT(*) AS active_members,
    ROUND(AVG(age_at_cutoff), 2) AS avg_age_2025_12_31
FROM active_members
GROUP BY continent
ORDER BY continent;

-- 5. P5: Enrollments by plan per year (2024 and 2025; Black #1, Corporativo last)
SELECT
    EXTRACT(YEAR FROM TO_DATE(e.enrollment_date, 'DD/MM/YYYY'))::int AS year,
    p.name AS plan,
    COUNT(*) AS enrollments
FROM enrollment e
JOIN plan p ON p.plan_id = e.plan_id
WHERE EXTRACT(YEAR FROM TO_DATE(e.enrollment_date, 'DD/MM/YYYY')) IN (2024, 2025)
GROUP BY 1, 2
ORDER BY 1, 3 DESC;

-- 6. P9 (OLTP membership payments): Monthly membership revenue (Jan highest, Dec lowest)
SELECT
    EXTRACT(YEAR FROM TO_DATE(payment_date, 'DD/MM/YYYY'))::int AS year,
    EXTRACT(MONTH FROM TO_DATE(payment_date, 'DD/MM/YYYY'))::int AS month,
    COUNT(*) AS payments,
    ROUND(SUM(amount_usd), 2) AS membership_revenue_usd
FROM membership_payment
GROUP BY 1, 2
ORDER BY 1, 4 DESC;

-- 7. Quality & CSAT summary (normalizing dirty text before grouping)
SELECT
    EXTRACT(YEAR FROM TO_DATE(survey_date, 'DD/MM/YYYY'))::int AS year,
    COUNT(*) AS total_surveys,
    ROUND(100.0 * COUNT(*) FILTER (WHERE service_id IS NULL) / COUNT(*), 2) AS pct_general,
    ROUND(100.0 * COUNT(*) FILTER (WHERE score >= 4) / COUNT(*), 2) AS csat_pct
FROM survey
GROUP BY 1
ORDER BY 1;

SELECT
    COALESCE(NULLIF(INITCAP(TRIM(reason)), ''), '(Sin motivo)') AS normalized_reason,
    COUNT(*) AS cancellations
FROM cancellation
GROUP BY 1
ORDER BY 2 DESC;
