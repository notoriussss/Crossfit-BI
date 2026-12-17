-- P10: Indicador CSAT y tasa / motivos de cancelación (meta CSAT >= 85%, alerta < 75%).

WITH activos AS (
    SELECT COUNT(*)::numeric AS total_activos
    FROM dw.dim_afiliado
    WHERE sk_afiliado > 0 AND esta_activo = true
)
SELECT
    dt.anio,
    COUNT(*) AS total_encuestas,
    SUM(f.esta_satisfecho) AS encuestas_satisfechas,
    ROUND(100.0 * SUM(f.esta_satisfecho) / COUNT(*), 2) AS csat_pct,
    (SELECT COUNT(*) FROM dw.fact_cancelaciones fc
     JOIN dw.dim_tiempo dtc ON dtc.sk_tiempo = fc.sk_tiempo
     WHERE dtc.anio = dt.anio) AS cancelaciones_anio,
    ROUND(100.0 * (
        SELECT COUNT(*) FROM dw.fact_cancelaciones fc
        JOIN dw.dim_tiempo dtc ON dtc.sk_tiempo = fc.sk_tiempo
        WHERE dtc.anio = dt.anio
    ) / a.total_activos, 2) AS tasa_cancelacion_vs_activos_pct
FROM dw.fact_encuestas f
JOIN dw.dim_tiempo dt ON dt.sk_tiempo = f.sk_tiempo
CROSS JOIN activos a
GROUP BY dt.anio, a.total_activos
ORDER BY dt.anio;

SELECT
    motivo,
    SUM(cantidad) AS cancelaciones,
    ROUND(100.0 * SUM(cantidad) / SUM(SUM(cantidad)) OVER (), 2) AS pct_del_total
FROM dw.fact_cancelaciones
GROUP BY motivo
ORDER BY cancelaciones DESC;
