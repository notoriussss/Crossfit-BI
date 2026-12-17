-- P9: ¿Cuál es el mes del año con mayores ingresos y cuál el mes con menores ingresos?

SELECT
    dt.anio,
    dt.mes,
    dt.nombre_mes,
    ROUND(SUM(f.monto_usd), 2) AS ingresos_usd
FROM dw.fact_ingresos f
JOIN dw.dim_tiempo dt ON dt.sk_tiempo = f.sk_tiempo
GROUP BY dt.anio, dt.mes, dt.nombre_mes
ORDER BY dt.anio, ingresos_usd DESC;
