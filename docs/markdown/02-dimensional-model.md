# Modelo dimensional del Data Warehouse

El modelo representa las entidades, los atributos y las relaciones del Data Warehouse `dw_crossfit`. Es una constelación de cinco hechos que comparten cinco dimensiones, y sirve de base para el diseño físico.

En cada figura, el círculo relleno marca la clave primaria. Una dimensión con borde punteado ya se detalló en una figura anterior.

## Asistencias

La Figura 1 muestra el hecho Asistencia, con una fila por cada paso por el torniquete. Cada acceso ocurre en un Tiempo, lo recibe una Sede, lo realiza un Afiliado y lo habilita un Plan. Responde las preguntas 1 y 2; la dimensión Afiliado responde además la 3.

![Figura 1 · asistencias](img/fig01-attendance.png)

**Figura 1.** Modelo dimensional: hecho Asistencia. Fuente: propia

## Ingresos

La Figura 2 muestra el hecho Ingreso, con una fila por cada cobro: matrícula, cuota, pase diario o servicio. Une las membresías de PostgreSQL con las ventas de Excel, y agrega la dimensión Servicio. Responde las preguntas 4, 7, 8 y 9.

![Figura 2 · ingresos](img/fig02-revenue.png)

**Figura 2.** Modelo dimensional: hecho Ingreso. Fuente: propia

## Inscripciones

La Figura 3 muestra el hecho Inscripción, con una fila por cada alta en un plan. Responde la pregunta 5: cuál plan es el más y el menos demandado.

![Figura 3 · inscripciones](img/fig03-enrollments.png)

**Figura 3.** Modelo dimensional: hecho Inscripción. Fuente: propia

## Cancelaciones

La Figura 4 muestra el hecho Cancelación, con una fila por cada baja y su motivo. Aporta la tasa de cancelación que acompaña al CSAT en la pregunta 10.

![Figura 4 · cancelaciones](img/fig04-cancellations.png)

**Figura 4.** Modelo dimensional: hecho Cancelación. Fuente: propia

## Encuestas de satisfacción

La Figura 5 muestra el hecho Encuesta, con una fila por cada respuesta. Un afiliado califica un servicio, o la sede en general. Es la base del CSAT de la pregunta 10.

![Figura 5 · encuestas](img/fig05-surveys.png)

**Figura 5.** Modelo dimensional: hecho Encuesta. Fuente: propia

## Apéndice A. Diccionario de Datos

El diccionario describe las 10 tablas del esquema `dw` en PostgreSQL: 5 dimensiones (Tablas A1 a A5) y 5 hechos (Tablas A6 a A10). PK es la clave primaria, FK la clave foránea con la tabla a la que apunta y UQ una restricción de unicidad. Los nombres de tablas y columnas van en inglés.

### Dimensiones

Tabla A1 *Estructura de la tabla dim\_date (Tiempo)*

| Columna | Tipo de dato | Nulo | Por defecto | Clave | Descripción |
| --- | --- | --- | --- | --- | --- |
| date\_key | integer | No | — | PK | Fecha como aaaammdd |
| full\_date | date | No | — | UQ | Fecha del calendario |
| day | smallint | No | — | — | Día del mes |
| month | smallint | No | — | — | Número del mes |
| month\_name | varchar(12) | No | — | — | Nombre del mes |
| quarter | smallint | No | — | — | Trimestre |
| year | smallint | No | — | — | Año |
| weekday\_number | smallint | No | — | — | 1 = lunes, 7 = domingo |
| weekday\_name | varchar(10) | No | — | — | Nombre del día |
| is\_weekend | boolean | No | false | — | Sábado o domingo |

*Nota.* Un registro por día de 2024 y 2025. Fuente: propia.

Tabla A2 *Estructura de la tabla dim\_branch (Sede)*

| Columna | Tipo de dato | Nulo | Por defecto | Clave | Descripción |
| --- | --- | --- | --- | --- | --- |
| branch\_key | serial | No | autoincremental | PK | Clave sustituta |
| branch\_id | integer | No | — | UQ | Identificador en la fuente |
| branch\_name | varchar(80) | No | — | — | Nombre de la sede |
| city | varchar(60) | No | — | — | Ciudad |
| country | varchar(60) | No | — | — | País |
| continent | varchar(10) | No | — | — | América o Europa |

*Nota.* Las 12 sedes en 5 países. Fuente: propia.

Tabla A3 *Estructura de la tabla dim\_member (Afiliado)*

| Columna | Tipo de dato | Nulo | Por defecto | Clave | Descripción |
| --- | --- | --- | --- | --- | --- |
| member\_key | serial | No | autoincremental | PK | Clave sustituta |
| member\_id | integer | Sí | — | UQ | Identificador en la fuente |
| sex | varchar(10) | Sí | — | — | Sexo |
| birth\_date | date | Sí | — | — | Fecha de nacimiento |
| age\_at\_cutoff | smallint | Sí | — | — | Edad al 31/12/2025 |
| age\_range | varchar(10) | Sí | — | — | Grupo de edad |
| is\_active | boolean | No | false | — | Sin baja al corte; excluye Pase Diario |
| home\_branch | varchar(80) | Sí | — | — | Sede de su inscripción más reciente |
| home\_continent | varchar(10) | Sí | — | — | Continente de la sede base |

*Nota.* La fila 0 es Sin afiliado, para ventas anónimas; por eso admite nulos. SCD tipo 1. Fuente: propia.

Tabla A4 *Estructura de la tabla dim\_plan (Plan)*

| Columna | Tipo de dato | Nulo | Por defecto | Clave | Descripción |
| --- | --- | --- | --- | --- | --- |
| plan\_key | serial | No | autoincremental | PK | Clave sustituta |
| plan\_name | varchar(30) | No | — | UQ | Black, Platinum, Student, Corporativo o Pase Diario |
| price\_usd | numeric(8,2) | No | 0 | — | Precio base |
| includes\_pool | boolean | No | false | — | Acceso a piscina |
| restricted\_hours | boolean | No | false | — | Limitado por horario |

*Nota.* La fila 0 es No aplica. Fuente: propia.

Tabla A5 *Estructura de la tabla dim\_service (Servicio)*

| Columna | Tipo de dato | Nulo | Por defecto | Clave | Descripción |
| --- | --- | --- | --- | --- | --- |
| service\_key | serial | No | autoincremental | PK | Clave sustituta |
| service\_name | varchar(40) | No | — | UQ | Nombre del servicio |
| source\_system | varchar(12) | No | — | — | Excel, PostgreSQL o Interna |

*Nota.* Los 7 servicios, más General (encuestas) y No aplica (membresías). Fuente: propia.

### Hechos

Tabla A6 *Estructura de la tabla fact\_attendance (Hecho Asistencia)*

| Columna | Tipo de dato | Nulo | Por defecto | Clave | Descripción |
| --- | --- | --- | --- | --- | --- |
| attendance\_key | bigserial | No | autoincremental | PK | Clave sustituta |
| date\_key | integer | No | — | FK → dim\_date | Fecha del acceso |
| branch\_key | integer | No | — | FK → dim\_branch | Sede visitada |
| member\_key | integer | No | — | FK → dim\_member | Afiliado |
| plan\_key | integer | No | — | FK → dim\_plan | Plan vigente |
| check\_in\_id | bigint | No | — | UQ | Identificador del torniquete |
| check\_in\_time | time | No | — | — | Hora de entrada |
| quantity | smallint | No | 1 | — | Accesos |

*Nota.* Una fila por acceso. Fuente: propia.

Tabla A7 *Estructura de la tabla fact\_revenue (Hecho Ingreso)*

| Columna | Tipo de dato | Nulo | Por defecto | Clave | Descripción |
| --- | --- | --- | --- | --- | --- |
| revenue\_key | bigserial | No | autoincremental | PK | Clave sustituta |
| date\_key | integer | No | — | FK → dim\_date | Fecha del cobro |
| branch\_key | integer | No | — | FK → dim\_branch | Sede que factura |
| member\_key | integer | No | 0 | FK → dim\_member | Quien paga |
| plan\_key | integer | No | 0 | FK → dim\_plan | Plan, si es membresía |
| service\_key | integer | No | — | FK → dim\_service | Servicio vendido |
| revenue\_type | varchar(12) | No | — | — | Matrícula, cuota, pase o servicio |
| source\_system | varchar(12) | No | — | — | PostgreSQL o Excel |
| quantity | integer | No | 1 | — | Unidades |
| amount\_usd | numeric(10,2) | No | — | — | Importe cobrado |

*Nota.* Una fila por línea de cobro. Fuente: propia.

Tabla A8 *Estructura de la tabla fact\_enrollments (Hecho Inscripción)*

| Columna | Tipo de dato | Nulo | Por defecto | Clave | Descripción |
| --- | --- | --- | --- | --- | --- |
| enrollment\_key | serial | No | autoincremental | PK | Clave sustituta |
| date\_key | integer | No | — | FK → dim\_date | Fecha del alta |
| branch\_key | integer | No | — | FK → dim\_branch | Sede de inscripción |
| member\_key | integer | No | — | FK → dim\_member | Afiliado |
| plan\_key | integer | No | — | FK → dim\_plan | Plan contratado |
| enrollment\_id | integer | No | — | UQ | Identificador en la fuente |
| quantity | smallint | No | 1 | — | Altas |

*Nota.* Una fila por alta. Fuente: propia.

Tabla A9 *Estructura de la tabla fact\_cancellations (Hecho Cancelación)*

| Columna | Tipo de dato | Nulo | Por defecto | Clave | Descripción |
| --- | --- | --- | --- | --- | --- |
| cancellation\_key | serial | No | autoincremental | PK | Clave sustituta |
| date\_key | integer | No | — | FK → dim\_date | Fecha de la baja |
| branch\_key | integer | No | — | FK → dim\_branch | Sede de la inscripción cancelada |
| member\_key | integer | No | — | FK → dim\_member | Afiliado |
| plan\_key | integer | No | — | FK → dim\_plan | Plan cancelado |
| reason | varchar(60) | No | 'No indicado' | — | Motivo de la baja |
| quantity | smallint | No | 1 | — | Bajas |

*Nota.* Una fila por baja. Fuente: propia.

Tabla A10 *Estructura de la tabla fact\_surveys (Hecho Encuesta)*

| Columna | Tipo de dato | Nulo | Por defecto | Clave | Descripción |
| --- | --- | --- | --- | --- | --- |
| survey\_key | serial | No | autoincremental | PK | Clave sustituta |
| date\_key | integer | No | — | FK → dim\_date | Fecha de la respuesta |
| branch\_key | integer | No | — | FK → dim\_branch | Sede evaluada |
| member\_key | integer | No | — | FK → dim\_member | Quien responde |
| service\_key | integer | No | — | FK → dim\_service | Servicio o General |
| score | smallint | No | — | — | De 1 a 5 |
| is\_satisfied | smallint | No | — | — | 1 si el puntaje es 4 o 5 |

*Nota.* Una fila por encuesta respondida. Fuente: propia.
