-- Control queries for crossfit_transaccional
-- Verifies table row counts and the seeded business results (2024 and 2025).

-- 1. Row counts for all 10 source tables
SELECT 'pais' AS table_name, COUNT(*) AS row_count FROM pais
UNION ALL SELECT 'sede', COUNT(*) FROM sede
UNION ALL SELECT 'plan', COUNT(*) FROM plan
UNION ALL SELECT 'servicio', COUNT(*) FROM servicio
UNION ALL SELECT 'afiliado', COUNT(*) FROM afiliado
UNION ALL SELECT 'inscripcion', COUNT(*) FROM inscripcion
UNION ALL SELECT 'pago_membresia', COUNT(*) FROM pago_membresia
UNION ALL SELECT 'cancelacion', COUNT(*) FROM cancelacion
UNION ALL SELECT 'acceso', COUNT(*) FROM acceso
UNION ALL SELECT 'encuesta', COUNT(*) FROM encuesta
ORDER BY table_name;

-- 2. P1: Check-ins by branch in América (2024 and 2025 separately; CROSS FIT Miami #1)
SELECT
    EXTRACT(YEAR FROM TO_DATE(a.fecha_acceso, 'DD/MM/YYYY'))::int AS year,
    s.nombre AS branch,
    COUNT(*) AS check_ins
FROM acceso a
JOIN sede s ON s.id_sede = a.id_sede
JOIN pais p ON p.id_pais = s.id_pais
WHERE p.continente = 'América'
GROUP BY 1, 2
ORDER BY 1, 3 DESC;

-- 3. P2: Check-ins by weekday chain-wide (2024 and 2025 separately; Monday = 1 is #1)
SELECT
    EXTRACT(YEAR FROM TO_DATE(fecha_acceso, 'DD/MM/YYYY'))::int AS year,
    EXTRACT(ISODOW FROM TO_DATE(fecha_acceso, 'DD/MM/YYYY'))::int AS iso_weekday,
    TO_CHAR(TO_DATE(fecha_acceso, 'DD/MM/YYYY'), 'TMDay') AS weekday_name,
    COUNT(*) AS check_ins
FROM acceso
GROUP BY 1, 2, 3
ORDER BY 1, 4 DESC;

-- 4. P3: Average age at 31/12/2025 of active members by continent
-- Active = latest non-Pase-Diario enrollment has no cancellation.
-- Continent = branch of the member's most recent enrollment (any plan).
WITH ranked_all AS (
    SELECT
        i.id_afiliado,
        i.id_sede,
        ROW_NUMBER() OVER (
            PARTITION BY i.id_afiliado
            ORDER BY TO_DATE(i.fecha_inscripcion, 'DD/MM/YYYY') DESC, i.id_inscripcion DESC
        ) AS rn_all
    FROM inscripcion i
),
ranked_monthly AS (
    SELECT
        i.id_afiliado,
        i.id_inscripcion,
        ROW_NUMBER() OVER (
            PARTITION BY i.id_afiliado
            ORDER BY TO_DATE(i.fecha_inscripcion, 'DD/MM/YYYY') DESC, i.id_inscripcion DESC
        ) AS rn_monthly
    FROM inscripcion i
    JOIN plan p ON p.id_plan = i.id_plan
    WHERE p.nombre <> 'Pase Diario'
),
active_members AS (
    SELECT
        ra.id_afiliado,
        pa.continente,
        EXTRACT(YEAR FROM AGE(DATE '2025-12-31', TO_DATE(af.fecha_nacimiento, 'DD/MM/YYYY')))::int AS age_at_cutoff
    FROM ranked_all ra
    JOIN sede s ON s.id_sede = ra.id_sede
    JOIN pais pa ON pa.id_pais = s.id_pais
    JOIN ranked_monthly rm ON rm.id_afiliado = ra.id_afiliado AND rm.rn_monthly = 1
    JOIN afiliado af ON af.id_afiliado = ra.id_afiliado
    LEFT JOIN cancelacion ca ON ca.id_inscripcion = rm.id_inscripcion
    WHERE ra.rn_all = 1
      AND ca.id_cancelacion IS NULL
)
SELECT
    continente,
    COUNT(*) AS active_members,
    ROUND(AVG(age_at_cutoff), 2) AS avg_age_2025_12_31
FROM active_members
GROUP BY continente
ORDER BY continente;

-- 5. P5: Enrollments by plan per year (2024 and 2025; Black #1, Corporativo last)
SELECT
    EXTRACT(YEAR FROM TO_DATE(i.fecha_inscripcion, 'DD/MM/YYYY'))::int AS year,
    p.nombre AS plan,
    COUNT(*) AS enrollments
FROM inscripcion i
JOIN plan p ON p.id_plan = i.id_plan
WHERE EXTRACT(YEAR FROM TO_DATE(i.fecha_inscripcion, 'DD/MM/YYYY')) IN (2024, 2025)
GROUP BY 1, 2
ORDER BY 1, 3 DESC;

-- 6. P9 (OLTP membership payments): Monthly membership revenue (Jan highest, Dec lowest)
SELECT
    EXTRACT(YEAR FROM TO_DATE(fecha_pago, 'DD/MM/YYYY'))::int AS year,
    EXTRACT(MONTH FROM TO_DATE(fecha_pago, 'DD/MM/YYYY'))::int AS month,
    COUNT(*) AS payments,
    ROUND(SUM(monto_usd), 2) AS membership_revenue_usd
FROM pago_membresia
GROUP BY 1, 2
ORDER BY 1, 4 DESC;

-- 7. Quality & CSAT summary (normalizing dirty text before grouping)
SELECT
    EXTRACT(YEAR FROM TO_DATE(fecha_encuesta, 'DD/MM/YYYY'))::int AS year,
    COUNT(*) AS total_surveys,
    ROUND(100.0 * COUNT(*) FILTER (WHERE id_servicio IS NULL) / COUNT(*), 2) AS pct_general,
    ROUND(100.0 * COUNT(*) FILTER (WHERE puntaje >= 4) / COUNT(*), 2) AS csat_pct
FROM encuesta
GROUP BY 1
ORDER BY 1;

SELECT
    COALESCE(NULLIF(INITCAP(TRIM(motivo)), ''), '(Sin motivo)') AS normalized_reason,
    COUNT(*) AS cancellations
FROM cancelacion
GROUP BY 1
ORDER BY 2 DESC;
