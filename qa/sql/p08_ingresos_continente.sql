-- P8: Total de dinero recaudado por continente.

SELECT
    ds.continente,
    COUNT(*) AS transacciones,
    ROUND(SUM(f.monto_usd), 2) AS ingresos_totales_usd
FROM dw.fact_ingresos f
JOIN dw.dim_sede ds ON ds.sk_sede = f.sk_sede
GROUP BY ds.continente
ORDER BY ingresos_totales_usd DESC;

SELECT
    dt.anio,
    ds.continente,
    ROUND(SUM(f.monto_usd), 2) AS ingresos_usd
FROM dw.fact_ingresos f
JOIN dw.dim_tiempo dt ON dt.sk_tiempo = f.sk_tiempo
JOIN dw.dim_sede ds ON ds.sk_sede = f.sk_sede
GROUP BY dt.anio, ds.continente
ORDER BY dt.anio, ingresos_usd DESC;
