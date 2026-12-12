-- P7: ¿Cuáles son los ingresos totales (membresías + servicios complementarios) por año?

SELECT
    dt.anio,
    ROUND(SUM(f.monto_usd), 2) AS ingresos_totales_usd,
    COUNT(*) AS transacciones
FROM dw.fact_ingresos f
JOIN dw.dim_tiempo dt ON dt.sk_tiempo = f.sk_tiempo
GROUP BY dt.anio
ORDER BY dt.anio;

SELECT
    dt.anio,
    f.sistema_origen,
    f.tipo_ingreso,
    COUNT(*) AS transacciones,
    ROUND(SUM(f.monto_usd), 2) AS ingresos_usd
FROM dw.fact_ingresos f
JOIN dw.dim_tiempo dt ON dt.sk_tiempo = f.sk_tiempo
GROUP BY dt.anio, f.sistema_origen, f.tipo_ingreso
ORDER BY dt.anio, ingresos_usd DESC;
