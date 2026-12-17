-- DW totals by fact, year-month (YYYY-MM), and branch for reconciliation against sources.
-- Executed against dw_crossfit.

SELECT
    'fact_asistencia' AS fact_name,
    TO_CHAR(dt.fecha, 'YYYY-MM') AS year_month,
    ds.nombre_sede AS branch,
    COUNT(*)::bigint AS row_count,
    0.00::numeric(14,2) AS amount_usd
FROM dw.fact_asistencia f
JOIN dw.dim_tiempo dt ON dt.sk_tiempo = f.sk_tiempo
JOIN dw.dim_sede ds ON ds.sk_sede = f.sk_sede
GROUP BY 2, 3

UNION ALL

SELECT
    'fact_inscripciones' AS fact_name,
    TO_CHAR(dt.fecha, 'YYYY-MM') AS year_month,
    ds.nombre_sede AS branch,
    COUNT(*)::bigint AS row_count,
    0.00::numeric(14,2) AS amount_usd
FROM dw.fact_inscripciones f
JOIN dw.dim_tiempo dt ON dt.sk_tiempo = f.sk_tiempo
JOIN dw.dim_sede ds ON ds.sk_sede = f.sk_sede
GROUP BY 2, 3

UNION ALL

SELECT
    'fact_cancelaciones' AS fact_name,
    TO_CHAR(dt.fecha, 'YYYY-MM') AS year_month,
    ds.nombre_sede AS branch,
    COUNT(*)::bigint AS row_count,
    0.00::numeric(14,2) AS amount_usd
FROM dw.fact_cancelaciones f
JOIN dw.dim_tiempo dt ON dt.sk_tiempo = f.sk_tiempo
JOIN dw.dim_sede ds ON ds.sk_sede = f.sk_sede
GROUP BY 2, 3

UNION ALL

SELECT
    'fact_encuestas' AS fact_name,
    TO_CHAR(dt.fecha, 'YYYY-MM') AS year_month,
    ds.nombre_sede AS branch,
    COUNT(*)::bigint AS row_count,
    0.00::numeric(14,2) AS amount_usd
FROM dw.fact_encuestas f
JOIN dw.dim_tiempo dt ON dt.sk_tiempo = f.sk_tiempo
JOIN dw.dim_sede ds ON ds.sk_sede = f.sk_sede
GROUP BY 2, 3

UNION ALL

SELECT
    CASE
        WHEN f.sistema_origen = 'PostgreSQL' THEN 'fact_ingresos_pg'
        ELSE 'fact_ingresos_excel'
    END AS fact_name,
    TO_CHAR(dt.fecha, 'YYYY-MM') AS year_month,
    ds.nombre_sede AS branch,
    COUNT(*)::bigint AS row_count,
    ROUND(SUM(f.monto_usd), 2)::numeric(14,2) AS amount_usd
FROM dw.fact_ingresos f
JOIN dw.dim_tiempo dt ON dt.sk_tiempo = f.sk_tiempo
JOIN dw.dim_sede ds ON ds.sk_sede = f.sk_sede
GROUP BY 1, 2, 3

ORDER BY 1, 2, 3;
