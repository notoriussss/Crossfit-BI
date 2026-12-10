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

El diccionario describe las 10 tablas del esquema `dw` en PostgreSQL: 5 dimensiones (Tablas A1 a A5) y 5 hechos (Tablas A6 a A10). PK es la clave primaria, FK la clave foránea con la tabla a la que apunta y UQ una restricción de unicidad. Los nombres de tablas y columnas van en español, sin tildes ni eñes.

### Dimensiones

Tabla A1 *Estructura de la tabla dim\_tiempo (Tiempo)*

| Columna | Tipo de dato | Nulo | Por defecto | Clave | Descripción |
| --- | --- | --- | --- | --- | --- |
| sk\_tiempo | integer | No | — | PK | Fecha como aaaammdd |
| fecha | date | No | — | UQ | Fecha del calendario |
| dia | smallint | No | — | — | Día del mes |
| mes | smallint | No | — | — | Número del mes |
| nombre\_mes | varchar(12) | No | — | — | Nombre del mes |
| trimestre | smallint | No | — | — | Trimestre |
| anio | smallint | No | — | — | Año |
| numero\_dia\_semana | smallint | No | — | — | 1 = lunes, 7 = domingo |
| nombre\_dia\_semana | varchar(10) | No | — | — | Nombre del día |
| es\_fin\_semana | boolean | No | false | — | Sábado o domingo |

*Nota.* Un registro por día de 2024 y 2025. Fuente: propia.

Tabla A2 *Estructura de la tabla dim\_sede (Sede)*

| Columna | Tipo de dato | Nulo | Por defecto | Clave | Descripción |
| --- | --- | --- | --- | --- | --- |
| sk\_sede | serial | No | autoincremental | PK | Clave sustituta |
| id\_sede | integer | No | — | UQ | Identificador en la fuente |
| nombre\_sede | varchar(80) | No | — | — | Nombre de la sede |
| ciudad | varchar(60) | No | — | — | Ciudad |
| pais | varchar(60) | No | — | — | País |
| continente | varchar(10) | No | — | — | América o Europa |

*Nota.* Las 12 sedes en 5 países. Fuente: propia.

Tabla A3 *Estructura de la tabla dim\_afiliado (Afiliado)*

| Columna | Tipo de dato | Nulo | Por defecto | Clave | Descripción |
| --- | --- | --- | --- | --- | --- |
| sk\_afiliado | serial | No | autoincremental | PK | Clave sustituta |
| id\_afiliado | integer | Sí | — | UQ | Identificador en la fuente |
| sexo | varchar(10) | Sí | — | — | Sexo |
| fecha\_nacimiento | date | Sí | — | — | Fecha de nacimiento |
| edad\_al\_corte | smallint | Sí | — | — | Edad al 31/12/2025 |
| rango\_edad | varchar(10) | Sí | — | — | Grupo de edad |
| esta\_activo | boolean | No | false | — | Sin baja al corte; excluye Pase Diario |
| sede\_base | varchar(80) | Sí | — | — | Sede de su inscripción más reciente |
| continente\_base | varchar(10) | Sí | — | — | Continente de la sede base |

*Nota.* La fila 0 es Sin afiliado, para ventas anónimas; por eso admite nulos. SCD tipo 1. Fuente: propia.

Tabla A4 *Estructura de la tabla dim\_plan (Plan)*

| Columna | Tipo de dato | Nulo | Por defecto | Clave | Descripción |
| --- | --- | --- | --- | --- | --- |
| sk\_plan | serial | No | autoincremental | PK | Clave sustituta |
| nombre\_plan | varchar(30) | No | — | UQ | Black, Platinum, Student, Corporativo o Pase Diario |
| precio\_usd | numeric(8,2) | No | 0 | — | Precio base |
| incluye\_piscina | boolean | No | false | — | Acceso a piscina |
| horario\_restringido | boolean | No | false | — | Limitado por horario |

*Nota.* La fila 0 es No aplica. Fuente: propia.

Tabla A5 *Estructura de la tabla dim\_servicio (Servicio)*

| Columna | Tipo de dato | Nulo | Por defecto | Clave | Descripción |
| --- | --- | --- | --- | --- | --- |
| sk\_servicio | serial | No | autoincremental | PK | Clave sustituta |
| nombre\_servicio | varchar(40) | No | — | UQ | Nombre del servicio |
| sistema\_origen | varchar(12) | No | — | — | Excel, PostgreSQL o Interna |

*Nota.* Los 7 servicios, más General (encuestas) y No aplica (membresías). Fuente: propia.

### Hechos

Tabla A6 *Estructura de la tabla fact\_asistencia (Hecho Asistencia)*

| Columna | Tipo de dato | Nulo | Por defecto | Clave | Descripción |
| --- | --- | --- | --- | --- | --- |
| sk\_asistencia | bigserial | No | autoincremental | PK | Clave sustituta |
| sk\_tiempo | integer | No | — | FK → dim\_tiempo | Fecha del acceso |
| sk\_sede | integer | No | — | FK → dim\_sede | Sede visitada |
| sk\_afiliado | integer | No | — | FK → dim\_afiliado | Afiliado |
| sk\_plan | integer | No | — | FK → dim\_plan | Plan vigente |
| id\_acceso | bigint | No | — | UQ | Identificador del torniquete |
| hora\_acceso | time | No | — | — | Hora de entrada |
| cantidad | smallint | No | 1 | — | Accesos |

*Nota.* Una fila por acceso. Fuente: propia.

Tabla A7 *Estructura de la tabla fact\_ingresos (Hecho Ingreso)*

| Columna | Tipo de dato | Nulo | Por defecto | Clave | Descripción |
| --- | --- | --- | --- | --- | --- |
| sk\_ingreso | bigserial | No | autoincremental | PK | Clave sustituta |
| sk\_tiempo | integer | No | — | FK → dim\_tiempo | Fecha del cobro |
| sk\_sede | integer | No | — | FK → dim\_sede | Sede que factura |
| sk\_afiliado | integer | No | 0 | FK → dim\_afiliado | Quien paga |
| sk\_plan | integer | No | 0 | FK → dim\_plan | Plan, si es membresía |
| sk\_servicio | integer | No | — | FK → dim\_servicio | Servicio vendido |
| tipo\_ingreso | varchar(12) | No | — | — | Matrícula, cuota, pase o servicio |
| sistema\_origen | varchar(12) | No | — | — | PostgreSQL o Excel |
| cantidad | integer | No | 1 | — | Unidades |
| monto\_usd | numeric(10,2) | No | — | — | Importe cobrado |

*Nota.* Una fila por línea de cobro. Fuente: propia.

Tabla A8 *Estructura de la tabla fact\_inscripciones (Hecho Inscripción)*

| Columna | Tipo de dato | Nulo | Por defecto | Clave | Descripción |
| --- | --- | --- | --- | --- | --- |
| sk\_inscripcion | serial | No | autoincremental | PK | Clave sustituta |
| sk\_tiempo | integer | No | — | FK → dim\_tiempo | Fecha del alta |
| sk\_sede | integer | No | — | FK → dim\_sede | Sede de inscripción |
| sk\_afiliado | integer | No | — | FK → dim\_afiliado | Afiliado |
| sk\_plan | integer | No | — | FK → dim\_plan | Plan contratado |
| id\_inscripcion | integer | No | — | UQ | Identificador en la fuente |
| cantidad | smallint | No | 1 | — | Altas |

*Nota.* Una fila por alta. Fuente: propia.

Tabla A9 *Estructura de la tabla fact\_cancelaciones (Hecho Cancelación)*

| Columna | Tipo de dato | Nulo | Por defecto | Clave | Descripción |
| --- | --- | --- | --- | --- | --- |
| sk\_cancelacion | serial | No | autoincremental | PK | Clave sustituta |
| sk\_tiempo | integer | No | — | FK → dim\_tiempo | Fecha de la baja |
| sk\_sede | integer | No | — | FK → dim\_sede | Sede de la inscripción cancelada |
| sk\_afiliado | integer | No | — | FK → dim\_afiliado | Afiliado |
| sk\_plan | integer | No | — | FK → dim\_plan | Plan cancelado |
| motivo | varchar(60) | No | 'No indicado' | — | Motivo de la baja |
| cantidad | smallint | No | 1 | — | Bajas |

*Nota.* Una fila por baja. Fuente: propia.

Tabla A10 *Estructura de la tabla fact\_encuestas (Hecho Encuesta)*

| Columna | Tipo de dato | Nulo | Por defecto | Clave | Descripción |
| --- | --- | --- | --- | --- | --- |
| sk\_encuesta | serial | No | autoincremental | PK | Clave sustituta |
| sk\_tiempo | integer | No | — | FK → dim\_tiempo | Fecha de la respuesta |
| sk\_sede | integer | No | — | FK → dim\_sede | Sede evaluada |
| sk\_afiliado | integer | No | — | FK → dim\_afiliado | Quien responde |
| sk\_servicio | integer | No | — | FK → dim\_servicio | Servicio o General |
| puntaje | smallint | No | — | — | De 1 a 5 |
| esta\_satisfecho | smallint | No | — | — | 1 si el puntaje es 4 o 5 |

*Nota.* Una fila por encuesta respondida. Fuente: propia.
