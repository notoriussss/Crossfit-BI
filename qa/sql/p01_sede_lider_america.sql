-- P1: ¿Cuál sede registró el mayor número de accesos en América para un año en particular?
-- Ranking anual y detalle mensual por sede (esquema dw).

SELECT
    dt.anio,
    ds.nombre_sede,
    SUM(f.cantidad) AS total_accesos
FROM dw.fact_asistencia f
JOIN dw.dim_tiempo dt ON dt.sk_tiempo = f.sk_tiempo
JOIN dw.dim_sede ds ON ds.sk_sede = f.sk_sede
WHERE ds.continente = 'América'
GROUP BY dt.anio, ds.nombre_sede
ORDER BY dt.anio, total_accesos DESC;

SELECT
    dt.anio,
    dt.mes,
    dt.nombre_mes,
    ds.nombre_sede,
    SUM(f.cantidad) AS accesos_mes
FROM dw.fact_asistencia f
JOIN dw.dim_tiempo dt ON dt.sk_tiempo = f.sk_tiempo
JOIN dw.dim_sede ds ON ds.sk_sede = f.sk_sede
WHERE ds.continente = 'América'
GROUP BY dt.anio, dt.mes, dt.nombre_mes, ds.nombre_sede
ORDER BY dt.anio, dt.mes, accesos_mes DESC;
