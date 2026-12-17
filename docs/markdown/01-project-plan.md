# Plan del proyecto BI CROSS FIT

Dec 9, 2026 · @María

## Alcance y decisiones

Construiremos un Data Warehouse en PostgreSQL, alimentado con Pentaho desde PostgreSQL y Excel, y 4 páginas en Power BI que responden las 9 preguntas del enunciado (P1–P5 y P7–P10; no existe la P6). El proyecto vale 30 % y exige además un informe PDF y una defensa.

| Tema | Decisión propuesta | Motivo |
| --- | --- | --- |
| Años de datos | 2024 y 2025 completos | 2026 no ha terminado y un diciembre parcial falsea la P9 |
| Moneda | USD para toda la cadena | Permite sumar ingresos entre países |
| Sedes | EE. UU.: Miami, Nueva York, Los Ángeles. Colombia: Bogotá, Medellín. Brasil: São Paulo, Río de Janeiro. España: Madrid, Barcelona, Valencia. Alemania: Berlín, Múnich | 12 sedes, 5 países; 7 en América y 5 en Europa |
| Precios (USD/mes) | Black 90, Platinum 65, Corporativo 55, Student 35; Pase Diario 15 por visita; matrícula 40 | La matrícula refuerza el pico de ingresos de enero |
| Demanda de un plan | Número de inscripciones del año; cada Pase Diario vendido cuenta como una | Una sola regla para los 5 planes |
| Afiliado activo | Sin cancelación a la fecha de corte (31/12/2025); excluye Pase Diario | Define la P3 y el denominador de cancelación |
| Fechas en origen | Texto `dd/mm/aaaa` en PostgreSQL y Excel | Cumple la regla de forma visible; Pentaho las convierte a fecha |
| Historia de cambios | SCD tipo 1 | Ninguna pregunta pide la historia de atributos |

## Stack tecnológico

Usamos las tres herramientas obligatorias y solo agregamos Python para generar los datos.

| Capa | Herramienta | Uso | En el equipo revisado (09/12/2026) |
| --- | --- | --- | --- |
| Base de datos | PostgreSQL 17 en Docker | Bases `crossfit_transaccional` (fuente) y `dw_crossfit` (esquemas `stg` y `dw`) | Docker instalado; contenedor en el puerto 5433, porque otro PostgreSQL usa el 5432 |
| Datos sintéticos | Python 3.14 y `openpyxl`, con semilla fija | CSV para PostgreSQL y archivos Excel mensuales | Ambos instalados |
| ETL | Pentaho Data Integration (PDI) CE | Transformaciones `.ktr` y job maestro `.kjb` | No encontrado |
| Dashboards | Power BI Desktop | Archivo `.pbix` en modo importación | No encontrado |
| Versionado | Git | Scripts, `.ktr`, `.kjb` y `.pbix` | Instalado |

Antes de instalar PDI hay que saber qué versión usa la cátedra y qué Java exige. El equipo tiene Java 21, y las versiones 9.x de PDI piden Java 8 u 11.

## Arquitectura y flujo de datos

![arquitectura de la solución](img/architecture.png)

Power BI lee únicamente el esquema `dw`, nunca las fuentes.

## Estructura del repositorio

Cada capa de la arquitectura tiene su carpeta. PostgreSQL se levanta con Docker, y los datos generados no se suben a git porque se pueden regenerar.

```
.
├── README.md
├── .env.example
├── docker-compose.yml
├── requirements.txt
├── docs/            architecture, evidence, report
├── db/
│   ├── init/        crea las bases y esquemas
│   ├── oltp/        DDL de la fuente
│   └── dw/          DDL de staging y DW
├── generator/       datos sintéticos (Python)
├── data/            CSV y Excel generados (fuera de git)
├── etl/
│   ├── jobs/
│   └── transformations/   staging, dimensions, facts
└── powerbi/         archivo .pbix
```

## Fuentes y generación de datos

Un script de Python crea las dos fuentes con resultados controlados, para que ninguna pregunta termine en empate.

### PostgreSQL (`crossfit_transaccional`)

| Tabla | Contenido | Volumen aproximado |
| --- | --- | --- |
| `pais`, `sede`, `plan`, `servicio` | Catálogos | 5, 12, 5 y 7 filas |
| `afiliado` | Nombre, sexo, fecha de nacimiento | 3.000 |
| `inscripcion` | Alta de un afiliado en un plan | 4.000 |
| `pago_membresia` | Concepto (matrícula, cuota, pase) y monto | 50.000 |
| `acceso` | Paso por torniquete con fecha y hora | 150.000 |
| `cancelacion` | Baja con motivo | 600 |
| `encuesta` | Puntaje de 1 a 5 por sede y servicio | 6.000 |

### Excel

Habrá un archivo por mes (24 en total) con las hojas `Cafeteria`, `Tienda` y `Agendas`. Columnas: `id_transaccion`, `fecha`, `sede`, `id_afiliado` (puede ir vacío), `servicio`, `detalle`, `cantidad`, `precio_unitario` y `total_usd`.

### Resultados que el generador debe producir

| Pregunta | Resultado sembrado |
| --- | --- |
| P1 | Miami lidera los accesos en América |
| P2 | El lunes es el día de mayor afluencia |
| P3 | La edad promedio es menor en América (cerca de 31) que en Europa (cerca de 36) |
| P4 | Cafetería es el servicio más solicitado y más facturado en Europa |
| P5 | Black es el plan más demandado y Corporativo el menos |
| P9 | Enero es el mes de mayor ingreso y diciembre el de menor |

### Reglas de calidad

- Estacionalidad por mes (índice 1,0 = normal): enero 1,6; febrero 1,2; marzo–mayo cerca de 1,0; junio–agosto 0,7–0,8; septiembre 1,35; octubre–noviembre cerca de 1,0; diciembre 0,55.
- Un solo patrón para toda la cadena, sin distinguir hemisferios.
- Base de afiliados previa a 2024, para que enero de 2024 no parezca bajo por arranque.
- Al menos 10 accesos y 10 facturaciones por sede y mes.
- Cerca de 2 % de datos sucios (duplicados, espacios, mayúsculas, vacíos) para demostrar la limpieza del ETL.

## Modelo dimensional

Es una constelación: 5 tablas de hechos que comparten 5 dimensiones conformadas. Cada punto indica una clave foránea.

![modelo dimensional · constelación de 5 hechos y 5 dimensiones](img/bus-matrix.png)

### Dimensiones

| Dimensión | Atributos | Notas |
| --- | --- | --- |
| `dim_tiempo` | sk\_tiempo (aaaammdd), fecha, día, mes, nombre del mes, trimestre, año, número y nombre del día de semana, fin de semana | Un registro por día de 2024 y 2025 |
| `dim_sede` | sk\_sede, id de origen, sede, ciudad, país, continente | 12 filas |
| `dim_afiliado` | sk\_afiliado, id de origen, sexo, fecha de nacimiento, edad al corte, rango etario, activo, sede base, continente base | Fila 0 = Sin afiliado, para ventas anónimas |
| `dim_plan` | sk\_plan, plan, precio, incluye piscina, horario restringido | 5 planes y fila 0 = No aplica |
| `dim_servicio` | sk\_servicio, servicio, fuente | 7 servicios, General (encuestas) y No aplica (membresías) |

### Hechos

| Hecho | Medidas y atributos propios | Preguntas |
| --- | --- | --- |
| `fact_asistencia` | cantidad (1), hora, id de acceso | P1, P2 |
| `fact_ingresos` | cantidad, monto en USD, tipo (matrícula, cuota, pase, servicio), fuente | P4, P7, P8, P9 |
| `fact_inscripciones` | cantidad (1), id de inscripción | P5 |
| `fact_cancelaciones` | cantidad (1), motivo | P10 |
| `fact_encuestas` | puntaje de 1 a 5, satisfecho (0 o 1) | P10 |

La P3 se responde solo con `dim_afiliado`: cada afiliado se cuenta una vez, aunque visite varias sedes.

## ETL en Pentaho

Un job maestro ejecuta todo en orden y se detiene ante el primer error.

1. **Staging:** copia sin cambios de las tablas de PostgreSQL y de los 24 Excel (lectura por carpeta) a `stg`.
2. **Limpieza:** quitar espacios, unificar mayúsculas, eliminar duplicados por id y convertir `dd/MM/yyyy` a fecha.
3. **Dimensiones:** tiempo, sede, plan, servicio y afiliado, con claves sustitutas.
4. **Hechos:** búsqueda de claves; los ingresos unen la rama de membresías (PostgreSQL) con la de servicios (Excel).
5. **Control:** log de ejecución, tabla de rechazos y cuadre de conteos y montos entre fuente y DW.

Cada carga es completa (vaciar y recargar). Es suficiente para este volumen y se puede repetir en la defensa sin duplicar datos.

## Power BI y KPI

Cuatro páginas con filtros de año y continente cubren las 9 preguntas.

| Página | Pregunta | Visual | Medida DAX |
| --- | --- | --- | --- |
| Clientes | P1 | Líneas por mes y sede, filtrado a América | Accesos |
| Clientes | P2 | Columnas de lunes a domingo | Accesos |
| Clientes | P3 | Barras por continente | Edad promedio de afiliados activos |
| Comercial | P4 | Barras de solicitudes y de monto, filtrado a Europa | Solicitudes, Ingresos por servicios |
| Comercial | P5 | Barras ordenadas y tarjetas de mayor y menor | Inscripciones |
| Financiero | P7 | Tarjeta y anillo por tipo de ingreso | Ingresos totales |
| Financiero | P8 | Barras por continente | Ingresos totales |
| Financiero | P9 | Columnas por mes con máximo y mínimo resaltados | Ingresos totales |
| Satisfacción | P10 | Medidor, tendencia mensual y motivos de baja | CSAT %, Tasa de cancelación |

### Ficha del indicador CSAT

| Elemento | Definición |
| --- | --- |
| Nombre | Nivel de Satisfacción del Cliente (CSAT) |
| Objetivo | Medir la satisfacción de los afiliados y vigilar la fuga hacia competidores low cost |
| Fórmula | Encuestas con puntaje 4 o 5 ÷ total de encuestas × 100. Se acompaña de la tasa de cancelación: cancelaciones del periodo ÷ afiliados activos al inicio del periodo × 100 |
| Meta | CSAT de 85 % o más; alerta por debajo de 75 % |
| Frecuencia | Mensual, con acumulado anual |
| Fuente de datos | Tablas `encuesta` y `cancelacion` de PostgreSQL, cargadas al DW |

## Plan de trabajo

Son entre 9 y 11 días de trabajo; las fechas se fijan cuando se confirme la entrega.

| Fase | Actividad | Entregable | Días | Listo cuando |
| --- | --- | --- | --- | --- |
| 0 | Confirmar decisiones e instalar herramientas | Entorno funcionando | 0,5 | Las 3 herramientas abren y conectan |
| 1 | Tablas fuente y generador de datos | SQL, script y 24 Excel | 2 | Las consultas de control confirman volumen y resultados sembrados |
| 2 | DDL de staging y DW | Scripts | 1 | El modelo se crea desde cero sin errores |
| 3 | ETL en Pentaho | `.ktr` y `.kjb` | 2–3 | El job corre dos veces con el mismo resultado |
| 4 | Validación y cuadres | Evidencias | 0,5 | Fuente y DW coinciden en conteos y montos |
| 5 | Power BI | `.pbix` | 2 | Las 9 preguntas se ven en pantalla |
| 6 | Informe y defensa | PDF y guion | 1–2 | Publicado en M7 y ensayado |

## Informe final

El informe lleva Introducción, Planteamiento del Problema, Ciclo de vida, Modelo Dimensional, Conclusiones, Recomendaciones y Referencias. El ciclo de vida se describe con las etapas de Kimball: planificación, requerimientos, modelado dimensional, diseño físico, ETL, aplicaciones de BI, despliegue, y mantenimiento y crecimiento. Las capturas se toman al cerrar cada fase.

## Preguntas abiertas

- [ ] ¿Cuál es la fecha de entrega y cuántas personas hay en el equipo?
- [ ] Profesora: ¿la P6 se omitió a propósito?
- [ ] Profesora: ¿el CSAT puede calcularse con encuestas y mostrar las cancelaciones como indicador complementario?
- [ ] ¿Qué versión de Pentaho usa la cátedra?
