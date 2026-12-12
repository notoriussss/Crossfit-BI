-- P5: ¿Cuál es el tipo de plan/membresía más demandado y cuál el menos demandado durante un año?

SELECT
    dt.anio,
    dp.nombre_plan,
    SUM(f.cantidad) AS inscripciones
FROM dw.fact_inscripciones f
JOIN dw.dim_tiempo dt ON dt.sk_tiempo = f.sk_tiempo
JOIN dw.dim_plan dp ON dp.sk_plan = f.sk_plan
GROUP BY dt.anio, dp.nombre_plan
ORDER BY dt.anio, inscripciones DESC;
