-- P2: ¿Qué día de la semana presenta la mayor afluencia de clientes en toda la cadena?

SELECT
    dt.numero_dia_semana,
    dt.nombre_dia_semana,
    SUM(f.cantidad) AS total_accesos
FROM dw.fact_asistencia f
JOIN dw.dim_tiempo dt ON dt.sk_tiempo = f.sk_tiempo
GROUP BY dt.numero_dia_semana, dt.nombre_dia_semana
ORDER BY total_accesos DESC;

SELECT
    dt.anio,
    dt.numero_dia_semana,
    dt.nombre_dia_semana,
    SUM(f.cantidad) AS total_accesos
FROM dw.fact_asistencia f
JOIN dw.dim_tiempo dt ON dt.sk_tiempo = f.sk_tiempo
GROUP BY dt.anio, dt.numero_dia_semana, dt.nombre_dia_semana
ORDER BY dt.anio, total_accesos DESC;
