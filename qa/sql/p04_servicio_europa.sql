-- P4: ¿Cuál de los servicios complementarios fue el más solicitado y facturado en Europa?
-- Solicitudes = cantidad de líneas de venta; unidades = SUM(cantidad); monto = SUM(monto_usd).

SELECT
    dsv.nombre_servicio,
    COUNT(*) AS solicitudes,
    SUM(f.cantidad) AS unidades,
    ROUND(SUM(f.monto_usd), 2) AS monto_usd
FROM dw.fact_ingresos f
JOIN dw.dim_sede ds ON ds.sk_sede = f.sk_sede
JOIN dw.dim_servicio dsv ON dsv.sk_servicio = f.sk_servicio
WHERE ds.continente = 'Europa'
  AND f.tipo_ingreso = 'Servicio'
GROUP BY dsv.nombre_servicio
ORDER BY solicitudes DESC, monto_usd DESC;
