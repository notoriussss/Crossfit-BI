# Análisis Final – Proyecto BI CROSS FIT (Pentaho + PostgreSQL + Power BI)

Consolida los dos análisis y agrega **lo que faltaba** (sección 2). Las decisiones de la sección 3 hay que fijarlas antes de generar datos.

## 1. Resumen del enunciado
- **Peso:** 30 %. Se presenta y defiende el día de la entrega.
- **Herramientas:** PostgreSQL (fuente y DW), Pentaho PDI (ETL), Power BI (dashboards).
- **Fuentes:**
  - PostgreSQL: accesos por torniquete e inscripciones.
  - Excel (consolidado mensual): cafetería, tienda y agendas de servicios.
- **Entregables:**
  1. Solución BI funcionando.
  2. Informe PDF en M7 con: Introducción, Planteamiento del Problema, etapas del ciclo de vida BI, Conclusiones, Recomendaciones, Referencias y Modelo Dimensional.
- **Data Quality:**
  - 12 sedes en 5 países (América y Europa).
  - Al menos 10 transacciones por sede y por mes, tanto de asistencia como de facturación.
  - Estacionalidad real: picos en enero y septiembre, bajas en diciembre y en verano.
  - Fechas `dd/mm/aaaa` en Excel y Postgres.
- **Numeración:** el enunciado salta de la pregunta 5 a la 7. Son 9 preguntas más el KPI. Hay que confirmarlo con la profesora.

## 2. Brechas: lo que el segundo análisis no cubría o dejaba ambiguo

| # | Brecha | Por qué importa | Corrección propuesta |
|---|---|---|---|
| 1 | **Ingresos de membresía recurrentes.** Solo se modela `inscripciones`, que ocurren una vez. | La pregunta 7 pide "recaudación por membresías". Una inscripción única subestima el ingreso y no da estacionalidad mensual. | Agregar a Postgres la tabla `pagos_membresia` (cuota mensual) además de `inscripciones`. `fact_ingresos` toma de ahí. |
| 2 | **Demanda de planes (P5).** No se define "demandado". | Inscripciones, afiliados activos y accesos dan rankings distintos. | Definir "demanda = número de inscripciones/afiliaciones del año". El Pase Diario se registra como una venta por visita. |
| 3 | **Sede base del afiliado.** `dim_afiliado` no tiene sede. | La P3 (edad por continente) necesita relacionar afiliado con continente. Con la sede en `fact_asistencias`, un afiliado que visita varias sedes se cuenta varias veces. | Añadir `sk_sede_base` a `dim_afiliado`. La edad se calcula sobre afiliados distintos. |
| 4 | **Moneda.** Hay 5 países, pero solo existe `monto_usd`. | Ingresos por continente (P8) suma EE. UU. con España. | Decidir una moneda única (USD) y documentarlo. Opcional: `tipo_cambio` o `dim_moneda`. |
| 5 | **`fact_satisfaccion` mezcla encuesta y cancelación.** | Son eventos con granularidad distinta. El denominador de la tasa de cancelación (afiliados activos) no sale de ahí. | Separar `fact_encuestas` y `fact_cancelaciones`, o mantener una sola con la granularidad bien justificada. Calcular el denominador desde `dim_afiliado` o una foto mensual. |
| 6 | **Encuesta por servicio.** El enunciado habla de "encuesta de servicio". | Permite CSAT por servicio y no solo por sede. | Añadir `sk_servicio` (nullable o "General") a la encuesta. |
| 7 | **Historia de cambios (SCD).** Un afiliado puede cambiar de plan o estado. | La edad y el estado "activo" dependen del momento. | SCD tipo 2 en `dim_afiliado` y `dim_plan`, o justificar tipo 1. No guardar `edad` fija: calcularla con la fecha de nacimiento. |
| 8 | **Staging y trazabilidad ETL.** No se menciona. | Es parte del ciclo de vida y suma en la defensa. | Esquema `stg_*`, tabla de log de cargas y rechazos, y validaciones de conteo. |
| 9 | **Formato `dd/mm/aaaa` en Postgres.** | Un `DATE` se almacena en ISO, y el formato es solo de presentación. | Guardar la fecha como `VARCHAR(10)` en el origen y convertirla en el ETL, o documentar que se visualiza con `to_char`. Elegir una opción y justificarla. |
| 10 | **Datos "sucios" a propósito.** | Demuestra que el ETL limpia: duplicados, espacios, mayúsculas, nulos. | Inyectar un pequeño porcentaje y registrar su tratamiento. |
| 11 | **Resultados controlados.** | Si hay empates, las preguntas pierden sentido (sede líder, plan menos demandado, mes máximo y mínimo). | Parametrizar el generador. Debe haber un líder claro en la P1, el día pico distinto de domingo y un mes de menor ingreso claro (diciembre). |
| 12 | **Hemisferio y verano.** Colombia y Brasil no tienen el mismo verano que Europa. | La estacionalidad "mundial" puede contradecirse por sede. | Aplicar la estacionalidad de forma coherente por país o simplificarla y documentarlo. |
| 13 | **Años.** "Año en particular" necesita al menos 2 años. | Todos los filtros dependen de ello. | Generar 2025 y 2026 completos. Aclarar que 2026 va hasta el corte de datos. |
| 14 | **Hora del acceso (opcional).** | Apoya la planificación de entrenadores (P2). | `dim_hora` opcional. No es obligatoria. |
| 15 | **Alcance de empleados (15.000).** | Es contexto, no requerimiento. | No modelar empleados. Mencionarlo en el informe como mejora futura. |
| 16 | **Mínimos por tipo de transacción.** | "Asistencia y facturación" se miden por sede y mes. | Verificar con consultas que cada sede-mes supere 10 en asistencias y en facturación, tanto de Postgres como de Excel. |
| 17 | **Calidad y pruebas.** | Se necesita evidencia para el informe y la defensa. | Consultas de control (conteos por sede-mes, nulos, huérfanos) y cuadre de totales: OLTP y Excel contra DW contra Power BI. |
| 18 | **Contenido del informe.** | El enunciado pide describir *cada* etapa del ciclo de vida. | Mapear: planificación, requerimientos, modelado, diseño de ETL, desarrollo, despliegue, mantenimiento y crecimiento. Incluir diagrama, capturas y glosario. |

## 3. Decisiones que hay que tomar ya
1. Confirmar con la profesora la numeración (falta la pregunta 6) y que el CSAT se calcula con encuestas que nosotros generamos.
2. Moneda única (USD) o conversión.
3. Distribución de sedes y países (propuesta: 3 EE. UU., 2 Colombia, 2 Brasil, 3 España, 2 Alemania).
4. Fecha como `VARCHAR(10)` o `DATE` en origen.
5. Granularidad y tablas de satisfacción y cancelación.
6. Años a generar (2025 y 2026).
7. Una sola moneda, planes y precios, y los 7 servicios (Spa, Nutrición, Cafetería, Tienda, Guardería, Piscina, Fisioterapia).

## 4. Matriz de requerimientos

| Req. | Pregunta | Medida | Dimensiones | Visual |
|---|---|---|---|---|
| 1 | Sede con más accesos en América (año) | Conteo de accesos | Sede (continente = América), Tiempo | Líneas o barras por mes |
| 2 | Día de la semana con más afluencia | Conteo de accesos | Tiempo (día de semana ordenado) | Columnas lunes a domingo |
| 3 | Edad promedio de afiliados activos por continente | Promedio de edad (afiliados distintos y activos) | Afiliado, Sede base | Barras por continente |
| 4 | Servicio más solicitado y facturado en Europa | Cantidad y monto | Servicio, Sede (continente = Europa) | Barras dobles o combinado |
| 5 | Plan más y menos demandado | Inscripciones | Plan, Tiempo | Barras ordenadas y tarjetas Top/Bottom |
| 7 | Ingresos totales por año | Suma de monto (membresías y servicios) | Tiempo, origen del ingreso | Tarjeta y anillo |
| 8 | Recaudación por continente | Suma de monto | Sede | Barras o treemap |
| 9 | Mes de mayor y menor ingreso | Suma de monto | Tiempo (mes) | Columnas con máximo y mínimo resaltados |
| 10 | CSAT | % encuestas con 4 o 5, y tasa de cancelación | Sede, Tiempo, Servicio | Medidor y tendencia |

## 5. Modelo dimensional (constelación) – versión ajustada
**Dimensiones conformadas**
- `dim_tiempo`: fecha, día, mes (número y nombre), trimestre, año, día de semana (número y nombre) y fin de semana.
- `dim_sede`: sede, ciudad, país, continente.
- `dim_afiliado`: sexo, fecha de nacimiento, rango etario, estado, **sede base**, vigencia (SCD2).
- `dim_plan`: nombre, precio base, acceso a piscina, horario restringido.
- `dim_servicio`: 7 servicios, más "N/A – Membresía" y "General" (para encuestas).

**Hechos**
- `fact_asistencias`: 1 fila por acceso. Claves: tiempo, sede, afiliado, plan. Medida: accesos = 1.
- `fact_ingresos`: 1 fila por línea de facturación. Claves: tiempo, sede, afiliado, plan, servicio. Atributos y medidas: origen (Membresía, Inscripción o Servicio), cantidad, monto.
- `fact_encuestas`: 1 fila por encuesta. Claves: tiempo, sede, afiliado, servicio. Medidas: puntaje 1–5, satisfecho 0/1.
- `fact_cancelaciones`: 1 fila por baja. Claves: tiempo, sede, afiliado, plan. Atributo: motivo.

## 6. Ficha del KPI CSAT
| Elemento | Definición |
|---|---|
| Nombre | Nivel de Satisfacción del Cliente (CSAT) |
| Objetivo | Medir la satisfacción de los afiliados y relacionarla con la fuga de clientes frente a competidores low cost |
| Fórmula | CSAT % = (encuestas con puntaje 4 o 5 ÷ total de encuestas respondidas) × 100. Complemento: tasa de cancelación = cancelaciones del periodo ÷ afiliados activos × 100 |
| Meta | ≥ 85 % (alerta < 75 %) |
| Frecuencia | Mensual, con acumulado anual |
| Fuente | Tablas de encuestas y cancelaciones en PostgreSQL, cargadas al DW |

## 7. Pipeline ETL (Pentaho)
1. **Staging:** carga cruda de Postgres y Excel.
2. **Dimensiones:** tiempo, sede, plan, servicio y afiliado.
3. **Hechos:** asistencias, ingresos (rama Postgres y rama Excel, unidas), encuestas y cancelaciones.
4. **Job maestro** con orden de carga, manejo de errores, log y validaciones.
5. **Riesgo:** parseo de fechas `dd/MM/yyyy` entre Excel y Postgres. Generar las fechas de Excel como texto.

## 8. Power BI
- Importar desde `dw_crossfit`, con relaciones 1 a muchos y mes y día ordenados por número.
- Medidas DAX: accesos, edad promedio de activos (sobre afiliados distintos), ingresos (totales, de membresía y de servicios), demanda de planes, CSAT %, tasa de cancelación.
- 4 páginas:
  - Financiero (P7, 8, 9).
  - Clientes (P1, 2, 3).
  - Comercial (P4, 5).
  - CSAT (P10).
- Filtros de año y continente.

## 9. Plan de trabajo

| Fase | Actividad | Entregable | Estimado |
|---|---|---|---|
| 0 | Cerrar decisiones de la sección 3 | Acta de decisiones | 0,5 día |
| 1 | OLTP en Postgres y generador de datos (Postgres y Excel) con estacionalidad y casos sucios | Base y archivos poblados | 2 días |
| 2 | Modelo dimensional y DDL del DW, y staging | Diagrama y scripts | 1 día |
| 3 | ETL en Pentaho, logs y validaciones | `.ktr` y `.kjb` | 2–3 días |
| 4 | Validación y cuadres | Evidencias | 0,5 día |
| 5 | Power BI | `.pbix` | 2 días |
| 6 | Informe PDF y defensa | PDF, presentación y guion | 1–2 días |

## 10. Lista de verificación final
- [ ] 12 sedes y 5 países, con continente derivado.
- [ ] Al menos 10 asistencias y 10 facturaciones por sede y mes, en cada año.
- [ ] Picos en enero y septiembre, y caída en diciembre y verano, visibles en los gráficos.
- [ ] Todas las fechas de origen en `dd/mm/aaaa`.
- [ ] Pregunta 1 a 10 respondidas con su gráfico, con un resultado sin empates.
- [ ] CSAT con los 6 elementos del enunciado.
- [ ] Informe con todas las secciones y el modelo dimensional.
- [ ] Demostración: ejecución del job, consultas de control y navegación en Power BI.
