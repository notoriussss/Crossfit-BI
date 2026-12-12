-- P3: ¿Cuál es la edad promedio de los afiliados activos en los distintos continentes?
-- Cada afiliado activo se cuenta una sola vez en dw.dim_afiliado (corte 31/12/2025, sin Pase Diario).

SELECT
    continente_base AS continente,
    COUNT(*) AS afiliados_activos,
    ROUND(AVG(edad_al_corte), 2) AS edad_promedio
FROM dw.dim_afiliado
WHERE sk_afiliado > 0
  AND esta_activo = true
GROUP BY continente_base
ORDER BY continente_base;
