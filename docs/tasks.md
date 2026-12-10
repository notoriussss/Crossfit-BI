# Tareas del proyecto BI CROSS FIT

Redactadas con el formato de issue que usa el equipo en Linear. Están creadas en Linear, equipo [Crossfit-BI](https://linear.app/crossfit-bi), con los mismos identificadores `CRO-N`.

## Resumen

| ID | Tarea | Fase | Puntos | Prioridad | Bloqueada por |
| --- | --- | --- | --- | --- | --- |
| CRO-2 | Confirmar dudas del enunciado y fecha de entrega | 0 | 1 | Urgente | — |
| CRO-3 | Levantar PostgreSQL en Docker | 0 | 1 | Alta | — |
| CRO-4 | Instalar Pentaho y Power BI y probar conexiones | 0 | 1 | Alta | CRO-2, CRO-3 |
| CRO-5 | Crear las tablas de la base de origen | 1 | 2 | Alta | CRO-3 |
| CRO-6 | Generar y cargar los datos de PostgreSQL | 1 | 5 | Alta | CRO-5 |
| CRO-7 | Generar los 24 Excel mensuales | 1 | 3 | Alta | CRO-6 |
| CRO-8 | Crear las tablas de staging y del DW | 2 | 2 | Alta | CRO-3 |
| CRO-9 | ETL: carga de staging | 3 | 3 | Alta | CRO-4, CRO-7, CRO-8 |
| CRO-10 | ETL: limpieza y dimensiones | 3 | 5 | Alta | CRO-9 |
| CRO-11 | ETL: hechos y job maestro | 3 | 5 | Alta | CRO-10 |
| CRO-12 | Validar y cuadrar fuente contra DW | 4 | 2 | Alta | CRO-11 |
| CRO-13 | Power BI: modelo y medidas | 5 | 2 | Media | CRO-12 |
| CRO-14 | Power BI: cuatro páginas | 5 | 3 | Media | CRO-13 |
| CRO-15 | Informe final en PDF | 6 | 3 | Media | CRO-14 |
| CRO-16 | Preparar y ensayar la defensa | 6 | 2 | Media | CRO-15 |

CRO-8 puede hacerse en paralelo con CRO-6 y CRO-7.

## Definition of Done (común a todas)

- [ ] Criterios de aceptación cumplidos
- [ ] Probado en local
- [ ] Evidencia (captura) en `docs/evidence/`, si la tarea produce algo visible
- [ ] Nombres de base de datos, tablas y columnas en español; carpetas, archivos y código en inglés; documentación en español
- [ ] Sin claves ni archivos `.env` en git
- [ ] PR abierto con el issue enlazado y revisado por al menos 1 persona

---

## CRO-2 · [Plan] Confirmar dudas del enunciado y fecha de entrega

**Contexto.** Hay decisiones del plan que dependen de la profesora o del equipo y que, si cambian tarde, obligan a rehacer trabajo.

**Objetivo.** Cerrar las preguntas abiertas antes de construir el ETL.

**Incluye**
- Fecha de entrega, integrantes del equipo y reparto de tareas.
- Si la pregunta 6, que no aparece en el enunciado, se omitió a propósito.
- Si el CSAT puede calcularse con encuestas y mostrar las cancelaciones como indicador complementario.
- Versión de Pentaho que usa la cátedra.

**No incluye** cambios en el modelo; si una respuesta lo afecta, se abre otra tarea.

**Criterios de aceptación**
- [ ] Las cuatro respuestas quedan escritas en `docs/markdown/01-project-plan.md`, sección «Preguntas abiertas».
- [ ] Cada tarea de esta lista tiene responsable y fecha.

**Rama:** `docs/CRO-2-open-questions`

---

## CRO-3 · [Infra] Levantar PostgreSQL en Docker

**Contexto.** El repositorio ya tiene `docker-compose.yml` y `db/init/01_create_databases.sql`, pero el contenedor nunca se ha iniciado.

**Objetivo.** Tener `crossfit_transaccional` y `dw_crossfit` (esquemas `stg` y `dw`) funcionando en cada equipo.

**Incluye**
- Crear `.env` a partir de `.env.example` con una clave propia.
- Iniciar el contenedor `postgres:17` y comprobar bases y esquemas.
- Anotar en `README.md` cómo iniciar, detener y reiniciar desde cero.

**No incluye** tablas ni datos (CRO-5, CRO-6, CRO-8).

**Notas.** Los scripts de `db/init/` solo se ejecutan con el volumen vacío. El puerto queda disponible solo en `127.0.0.1`.

**Criterios de aceptación**
- [ ] Dado un clon limpio con `.env`, cuando se ejecuta `docker compose up -d`, entonces el contenedor queda `healthy`.
- [ ] Dado el contenedor iniciado, cuando se listan las bases y los esquemas, entonces existen `crossfit_transaccional`, `dw_crossfit`, `stg` y `dw`.

**Cómo probar**
1. `docker compose up -d`
2. `docker compose ps`
3. `docker compose exec postgres psql -U crossfit -d dw_crossfit -c "\dn"`

**Rama:** `infra/CRO-3-postgres-docker`

---

## CRO-4 · [Infra] Instalar Pentaho y Power BI y probar conexiones

**Contexto.** En el equipo revisado no se encontraron Pentaho ni Power BI. Tiene Java 21, y Pentaho 9.x pide Java 8 u 11.

**Objetivo.** Dejar ambas herramientas conectadas a PostgreSQL.

**Incluye**
- Instalar Pentaho Data Integration en la versión de la cátedra, con su Java.
- Instalar Power BI Desktop.
- Configurar la conexión de PDI a las dos bases, sin guardar la clave en archivos versionados.

**No incluye** transformaciones ni reportes.

**Criterios de aceptación**
- [ ] PDI conecta («Test») a `crossfit_transaccional` y a `dw_crossfit`.
- [ ] Power BI Desktop conecta a `dw_crossfit`.
- [ ] Las versiones instaladas quedan escritas en `README.md`.

**Rama:** `infra/CRO-4-tools-setup`

---

## CRO-5 · [OLTP] Crear las tablas de la base de origen

**Contexto.** El diccionario de la base de origen (`docs/markdown/03-source-model.md`, Apéndice B) define 10 tablas.

**Objetivo.** Script SQL que crea la base de origen tal como dice el diccionario.

**Incluye**
- `db/oltp/01_create_tables.sql`: `pais`, `sede`, `plan`, `servicio`, `afiliado`, `inscripcion`, `pago_membresia`, `cancelacion`, `acceso`, `encuesta`.
- Claves primarias, foráneas y únicas, y `puntaje` entre 1 y 5.
- Índices en las claves foráneas de las tablas grandes.

**No incluye** datos (CRO-6).

**Notas.** Las fechas son texto `dd/mm/aaaa`, como exige el enunciado. `afiliado` no tiene sede: se obtiene de `inscripcion`.

**Criterios de aceptación**
- [ ] El script corre sin errores sobre una base vacía.
- [ ] Columnas, tipos y nulos coinciden con las Tablas B1 a B10.
- [ ] Una segunda cancelación para la misma inscripción es rechazada.

**Cómo probar.** Ejecutar el script con `psql` y revisar cada tabla con `\d`.

**Rama:** `db/CRO-5-oltp-schema`

---

## CRO-6 · [Data] Generar y cargar los datos de PostgreSQL

**Contexto.** No hay datos reales. Se generan con resultados controlados para que cada pregunta tenga una respuesta clara.

**Objetivo.** Script de Python con semilla fija que genera y carga los datos de 2024 y 2025.

**Incluye**
- Catálogos: 5 países, 12 sedes, 5 planes (Black 90, Platinum 65, Corporativo 55, Student 35, Pase Diario 15 USD) y 7 servicios.
- Volúmenes aproximados: 3.000 afiliados, 4.000 inscripciones, 50.000 pagos, 150.000 accesos, 600 cancelaciones y 6.000 encuestas.
- Matrícula de 40 USD.
- Resultados sembrados: P1 Miami lidera en América; P2 lunes; P3 edad promedio cerca de 31 en América y 36 en Europa; P5 Black el más demandado y Corporativo el menos.
- Estacionalidad: enero 1,6; febrero 1,2; marzo a mayo 1,0; junio a agosto 0,7–0,8; septiembre 1,35; octubre y noviembre 1,0; diciembre 0,55.
- Base de afiliados anterior a 2024.
- Cerca de 2 % de datos sucios: espacios, mayúsculas y vacíos.

**No incluye** los Excel (CRO-7).

**Notas.** Los datos van a `data/`, fuera de git. Los duplicados se siembran solo en Excel: las claves primarias de la fuente no los permiten.

**Criterios de aceptación**
- [ ] Dos ejecuciones con la misma semilla producen los mismos datos.
- [ ] Todo acceso tiene una inscripción vigente del afiliado en esa fecha.
- [ ] Hay al menos 10 accesos por sede y mes.
- [ ] Consultas de control en `db/oltp/` confirman volúmenes y resultados sembrados.

**Rama:** `data/CRO-6-oltp-generator`

---

## CRO-7 · [Data] Generar los 24 Excel mensuales

**Contexto.** Las ventas de cafetería, tienda y servicios son la segunda fuente obligatoria.

**Objetivo.** Un archivo `.xlsx` por mes de 2024 y 2025.

**Incluye**
- Hojas `Cafeteria`, `Tienda` y `Agendas`.
- Columnas `id_transaccion`, `fecha`, `sede`, `id_afiliado` (puede ir vacío), `servicio`, `detalle`, `cantidad`, `precio_unitario`, `total_usd`.
- Resultado sembrado P4: Cafetería es el servicio más solicitado y más facturado en Europa.
- Cerca de 2 % de datos sucios, incluidos duplicados por `id_transaccion`.

**No incluye** la carga al DW.

**Criterios de aceptación**
- [ ] Hay 24 archivos con las tres hojas y las mismas columnas.
- [ ] Hay al menos 10 facturaciones por sede y mes.
- [ ] Con los datos de PostgreSQL y Excel, enero es el mes de mayor ingreso y diciembre el de menor (P9).
- [ ] Todo `id_afiliado` informado existe en `afiliado`.

**Rama:** `data/CRO-7-excel-generator`

---

## CRO-8 · [DW] Crear las tablas de staging y del DW

**Contexto.** El modelo está en `docs/markdown/02-dimensional-model.md`, Apéndice A.

**Objetivo.** Scripts SQL de los esquemas `stg` y `dw`.

**Incluye**
- `db/dw/01_create_staging.sql`: una tabla por tabla de origen y por hoja de Excel, con columnas de texto.
- `db/dw/02_create_dw.sql`: 5 dimensiones y 5 hechos con sus claves.
- Tablas de log y de rechazos.
- Filas especiales: `sk_afiliado` 0 y `sk_plan` 0.

**No incluye** la carga.

**Criterios de aceptación**
- [ ] Los scripts corren sin errores sobre `dw_crossfit` vacío.
- [ ] Columnas, tipos y nulos coinciden con las Tablas A1 a A10.

**Rama:** `db/CRO-8-dw-schema`

---

## CRO-9 · [ETL] Carga de staging

**Contexto.** Primer paso del ETL: copiar las fuentes sin transformarlas.

**Objetivo.** Transformaciones que llevan PostgreSQL y Excel a `stg`.

**Incluye**
- `etl/transformations/staging/tr_stg_<table>.ktr`.
- Lectura de los 24 Excel por carpeta, no uno por uno.
- Vaciado previo de cada tabla.

**No incluye** limpieza.

**Criterios de aceptación**
- [ ] El conteo de cada tabla `stg` es igual al de su fuente.
- [ ] Dos ejecuciones seguidas no duplican filas.
- [ ] Rutas y conexiones usan variables, sin rutas de un equipo concreto.

**Rama:** `etl/CRO-9-staging`

---

## CRO-10 · [ETL] Limpieza y dimensiones

**Contexto.** Las dimensiones se cargan antes que los hechos.

**Objetivo.** Cargar `dim_tiempo`, `dim_sede`, `dim_plan`, `dim_servicio` y `dim_afiliado`.

**Incluye**
- Limpieza: espacios, mayúsculas, duplicados por id y fechas `dd/MM/yyyy` a fecha.
- `etl/transformations/dimensions/tr_dim_<name>.ktr`.
- `dim_afiliado`: edad al 31/12/2025, rango de edad, activo (sin baja y sin contar Pase Diario) y sede de la inscripción más reciente.

**No incluye** hechos.

**Criterios de aceptación**
- [ ] `dim_tiempo` tiene un registro por día de 2024 y 2025 (731).
- [ ] `dim_sede` tiene 12 filas.
- [ ] Las filas rechazadas quedan en la tabla de rechazos con su motivo.
- [ ] Los totales de `dim_afiliado` coinciden con los afiliados limpios más la fila 0.

**Rama:** `etl/CRO-10-dimensions`

---

## CRO-11 · [ETL] Hechos y job maestro

**Contexto.** Último paso de la carga.

**Objetivo.** Cargar los 5 hechos y orquestar todo en un solo job.

**Incluye**
- `etl/transformations/facts/tr_fact_<name>.ktr`.
- `fact_ingresos` une los pagos de membresía (PostgreSQL) con las ventas (Excel).
- `etl/jobs/jb_master.kjb`: staging, dimensiones, hechos y log; se detiene ante el primer error.

**No incluye** reportes.

**Criterios de aceptación**
- [ ] Ningún hecho tiene claves sin dimensión.
- [ ] El job corre dos veces y deja los mismos conteos y montos.
- [ ] Un error provocado detiene el job y queda en el log.

**Rama:** `etl/CRO-11-facts-master-job`

---

## CRO-12 · [QA] Validar y cuadrar fuente contra DW

**Contexto.** Antes del dashboard hay que demostrar que el DW dice lo mismo que las fuentes.

**Objetivo.** Consultas de cuadre y evidencias.

**Incluye**
- Cuadre de conteos y montos por mes y sede.
- Una consulta SQL por cada pregunta (P1–P5 y P7–P10).

**No incluye** visualizaciones.

**Criterios de aceptación**
- [ ] Fuente menos rechazados es igual a DW en conteos y montos.
- [ ] Las consultas devuelven los resultados sembrados.
- [ ] Los resultados quedan en `docs/evidence/`.

**Rama:** `qa/CRO-12-reconciliation`

---

## CRO-13 · [BI] Modelo y medidas en Power BI

**Contexto.** Power BI lee solo el esquema `dw`, en modo importación.

**Objetivo.** Modelo semántico con relaciones y medidas DAX.

**Incluye**
- `powerbi/crossfit.pbix` con las 10 tablas y sus relaciones.
- `dim_tiempo` marcada como tabla de fechas.
- Medidas: accesos, edad promedio de activos, solicitudes, inscripciones, ingresos totales y por servicios, CSAT % y tasa de cancelación.

**No incluye** las páginas.

**Criterios de aceptación**
- [ ] Las relaciones son de uno a muchos desde las dimensiones.
- [ ] Cada medida coincide con su consulta de CRO-12.

**Rama:** `bi/CRO-13-model-measures`

---

## CRO-14 · [BI] Cuatro páginas del dashboard

**Contexto.** La tabla «Power BI y KPI» del plan define el visual de cada pregunta.

**Objetivo.** Páginas Clientes, Comercial, Financiero y Satisfacción.

**Incluye**
- Un visual por pregunta y filtros de año y continente.
- Medidor CSAT con meta de 85 % y alerta por debajo de 75 %.

**No incluye** publicación en la nube.

**Criterios de aceptación**
- [ ] Las 9 preguntas se responden mirando las páginas, sin cálculos aparte.
- [ ] Los filtros de año y continente afectan a los visuales que corresponde.
- [ ] Hay una captura por página en `docs/evidence/`.

**Rama:** `bi/CRO-14-report-pages`

---

## CRO-15 · [Docs] Informe final en PDF

**Contexto.** El enunciado exige un informe con secciones definidas.

**Objetivo.** PDF final en `docs/report/`.

**Incluye** Introducción, Planteamiento del Problema, Ciclo de vida (Kimball), Modelo Dimensional, Conclusiones, Recomendaciones y Referencias, con diagramas, diccionarios, ficha del CSAT y capturas.

**No incluye** la presentación oral (CRO-16).

**Criterios de aceptación**
- [ ] Están todas las secciones.
- [ ] Figuras y tablas numeradas, con su leyenda en la misma página.
- [ ] Los nombres del informe coinciden con los del código.

**Rama:** `docs/CRO-15-final-report`

---

## CRO-16 · [Docs] Preparar y ensayar la defensa

**Contexto.** La defensa forma parte de la nota.

**Objetivo.** Guion, demostración y reparto de la exposición.

**Incluye**
- Guion con tiempos y responsables.
- Demostración del job maestro y del dashboard.
- Respaldo en capturas por si falla la demostración en vivo.

**No incluye** cambios de funcionalidad.

**Criterios de aceptación**
- [ ] Un ensayo completo dentro del tiempo.
- [ ] El proyecto se levanta desde cero en el equipo de la defensa.

**Rama:** `docs/CRO-16-defense`
