-- Source OLTP totals by fact, year-month (YYYY-MM), and branch.
-- Executed against crossfit_transaccional.

SELECT
    'fact_asistencia' AS fact_name,
    TO_CHAR(TO_DATE(a.fecha_acceso, 'DD/MM/YYYY'), 'YYYY-MM') AS year_month,
    s.nombre AS branch,
    COUNT(*)::bigint AS row_count,
    0.00::numeric(14,2) AS amount_usd
FROM acceso a
JOIN sede s ON s.id_sede = a.id_sede
GROUP BY 2, 3

UNION ALL

SELECT
    CASE
        WHEN EXTRACT(YEAR FROM TO_DATE(i.fecha_inscripcion, 'DD/MM/YYYY')) >= 2024 THEN 'fact_inscripciones'
        ELSE 'fact_inscripciones_pre2024'
    END AS fact_name,
    TO_CHAR(TO_DATE(i.fecha_inscripcion, 'DD/MM/YYYY'), 'YYYY-MM') AS year_month,
    s.nombre AS branch,
    COUNT(*)::bigint AS row_count,
    0.00::numeric(14,2) AS amount_usd
FROM inscripcion i
JOIN sede s ON s.id_sede = i.id_sede
GROUP BY 1, 2, 3

UNION ALL

SELECT
    'fact_cancelaciones' AS fact_name,
    TO_CHAR(TO_DATE(c.fecha_cancelacion, 'DD/MM/YYYY'), 'YYYY-MM') AS year_month,
    s.nombre AS branch,
    COUNT(*)::bigint AS row_count,
    0.00::numeric(14,2) AS amount_usd
FROM cancelacion c
JOIN inscripcion i ON i.id_inscripcion = c.id_inscripcion
JOIN sede s ON s.id_sede = i.id_sede
GROUP BY 2, 3

UNION ALL

SELECT
    'fact_encuestas' AS fact_name,
    TO_CHAR(TO_DATE(e.fecha_encuesta, 'DD/MM/YYYY'), 'YYYY-MM') AS year_month,
    s.nombre AS branch,
    COUNT(*)::bigint AS row_count,
    0.00::numeric(14,2) AS amount_usd
FROM encuesta e
JOIN sede s ON s.id_sede = e.id_sede
GROUP BY 2, 3

UNION ALL

SELECT
    'fact_ingresos_pg' AS fact_name,
    TO_CHAR(TO_DATE(pm.fecha_pago, 'DD/MM/YYYY'), 'YYYY-MM') AS year_month,
    s.nombre AS branch,
    COUNT(*)::bigint AS row_count,
    ROUND(SUM(pm.monto_usd), 2)::numeric(14,2) AS amount_usd
FROM pago_membresia pm
JOIN inscripcion i ON i.id_inscripcion = pm.id_inscripcion
JOIN sede s ON s.id_sede = i.id_sede
GROUP BY 2, 3

ORDER BY 1, 2, 3;
