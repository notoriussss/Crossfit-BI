# Modelo Conceptual de la Base de Datos de origen

El modelo conceptual representa las entidades, los atributos y las relaciones de la base transaccional `crossfit_oltp`, fuente del Data Warehouse. Las ventas de cafetería, tienda y servicios no están aquí: llegan en los archivos Excel mensuales.

En cada figura, el círculo relleno marca la clave primaria. Una entidad con borde punteado ya se detalló en una figura anterior.

## Sedes, afiliados e inscripciones

La Figura 6 muestra el núcleo de la afiliación. Un País agrupa varias Sedes. Una Inscripción une a un Afiliado con un Plan en la Sede que la capta; cada Pase Diario vendido cuenta como una inscripción. La sede de un afiliado se obtiene de su inscripción.

![Figura 6 · sedes, afiliados e inscripciones](img/fig06-members-enrollments.png)

**Figura 6.** Modelo entidad-relación: sedes, afiliados e inscripciones. Fuente: propia

## Pagos y cancelaciones

La Figura 7 muestra lo que ocurre con una Inscripción. Genera los Pagos de membresía (matrícula, cuota o pase) y puede terminar en una Cancelación, como máximo una.

![Figura 7 · pagos y cancelaciones](img/fig07-payments-cancellations.png)

**Figura 7.** Modelo entidad-relación: pagos y cancelaciones. Fuente: propia

## Accesos y encuestas

La Figura 8 muestra la actividad del afiliado. Cada Acceso y cada Encuesta pertenecen a un Afiliado y a una Sede. Una Encuesta puede calificar un Servicio; si no lo indica, califica la sede en general.

![Figura 8 · accesos y encuestas](img/fig08-checkins-surveys.png)

**Figura 8.** Modelo entidad-relación: accesos y encuestas. Fuente: propia

## Apéndice B. Diccionario de Datos de la base de origen

El diccionario describe las 10 tablas de `crossfit_oltp`. PK es la clave primaria, FK la clave foránea con la tabla a la que apunta y UQ una restricción de unicidad. Los nombres de tablas y columnas van en inglés. Las fechas se guardan como texto `dd/mm/aaaa`, como exige el enunciado; Pentaho las convierte a fecha.

### Catálogos

Tabla B1 *Estructura de la tabla country (País)*

| Columna | Tipo de dato | Nulo | Por defecto | Clave | Descripción |
| --- | --- | --- | --- | --- | --- |
| country\_id | serial | No | autoincremental | PK | Identificador |
| name | varchar(60) | No | — | UQ | Nombre del país |
| continent | varchar(10) | No | — | — | América o Europa |

*Nota.* 5 países. Entidad del modelo entidad-relación: País. Fuente: propia.

Tabla B2 *Estructura de la tabla branch (Sede)*

| Columna | Tipo de dato | Nulo | Por defecto | Clave | Descripción |
| --- | --- | --- | --- | --- | --- |
| branch\_id | serial | No | autoincremental | PK | Identificador |
| country\_id | integer | No | — | FK → country.country\_id | País |
| name | varchar(80) | No | — | UQ | Nombre de la sede |
| city | varchar(60) | No | — | — | Ciudad |

*Nota.* 12 sedes. Entidad del modelo entidad-relación: Sede. Fuente: propia.

Tabla B3 *Estructura de la tabla plan (Plan)*

| Columna | Tipo de dato | Nulo | Por defecto | Clave | Descripción |
| --- | --- | --- | --- | --- | --- |
| plan\_id | serial | No | autoincremental | PK | Identificador |
| name | varchar(30) | No | — | UQ | Nombre del plan |
| price\_usd | numeric(8,2) | No | — | — | Precio base |
| includes\_pool | boolean | No | false | — | Acceso a piscina |
| restricted\_hours | boolean | No | false | — | Limitado por horario |

*Nota.* 5 planes. Entidad del modelo entidad-relación: Plan. Fuente: propia.

Tabla B4 *Estructura de la tabla service (Servicio)*

| Columna | Tipo de dato | Nulo | Por defecto | Clave | Descripción |
| --- | --- | --- | --- | --- | --- |
| service\_id | serial | No | autoincremental | PK | Identificador |
| name | varchar(40) | No | — | UQ | Nombre del servicio |

*Nota.* 7 servicios. Entidad del modelo entidad-relación: Servicio. Fuente: propia.

### Operación

Tabla B5 *Estructura de la tabla member (Afiliado)*

| Columna | Tipo de dato | Nulo | Por defecto | Clave | Descripción |
| --- | --- | --- | --- | --- | --- |
| member\_id | serial | No | autoincremental | PK | Identificador |
| name | varchar(100) | No | — | — | Nombre completo |
| sex | varchar(10) | Sí | — | — | Sexo |
| birth\_date | varchar(10) | No | — | — | dd/mm/aaaa |

*Nota.* Cerca de 3.000 filas. La sede del afiliado no se guarda aquí: es la de su inscripción más reciente (tabla enrollment). Entidad del modelo entidad-relación: Afiliado. Fuente: propia.

Tabla B6 *Estructura de la tabla enrollment (Inscripción)*

| Columna | Tipo de dato | Nulo | Por defecto | Clave | Descripción |
| --- | --- | --- | --- | --- | --- |
| enrollment\_id | serial | No | autoincremental | PK | Identificador |
| member\_id | integer | No | — | FK → member.member\_id | Quien se inscribe |
| plan\_id | integer | No | — | FK → plan.plan\_id | Plan contratado |
| branch\_id | integer | No | — | FK → branch.branch\_id | Sede que capta |
| enrollment\_date | varchar(10) | No | — | — | dd/mm/aaaa |

*Nota.* Cerca de 4.000 filas. Entidad del modelo entidad-relación: Inscripción. Fuente: propia.

Tabla B7 *Estructura de la tabla membership\_payment (Pago de membresía)*

| Columna | Tipo de dato | Nulo | Por defecto | Clave | Descripción |
| --- | --- | --- | --- | --- | --- |
| payment\_id | serial | No | autoincremental | PK | Identificador |
| enrollment\_id | integer | No | — | FK → enrollment.enrollment\_id | Inscripción pagada |
| payment\_date | varchar(10) | No | — | — | dd/mm/aaaa |
| concept | varchar(12) | No | — | — | Matrícula, cuota o pase |
| amount\_usd | numeric(10,2) | No | — | — | Importe |

*Nota.* Cerca de 50.000 filas. Entidad del modelo entidad-relación: Pago de membresía. Fuente: propia.

Tabla B8 *Estructura de la tabla cancellation (Cancelación)*

| Columna | Tipo de dato | Nulo | Por defecto | Clave | Descripción |
| --- | --- | --- | --- | --- | --- |
| cancellation\_id | serial | No | autoincremental | PK | Identificador |
| enrollment\_id | integer | No | — | FK → enrollment.enrollment\_id, UQ | Inscripción cancelada |
| cancellation\_date | varchar(10) | No | — | — | dd/mm/aaaa |
| reason | varchar(60) | Sí | — | — | Motivo declarado |

*Nota.* Cerca de 600 filas. Entidad del modelo entidad-relación: Cancelación. Fuente: propia.

Tabla B9 *Estructura de la tabla check\_in (Acceso)*

| Columna | Tipo de dato | Nulo | Por defecto | Clave | Descripción |
| --- | --- | --- | --- | --- | --- |
| check\_in\_id | bigserial | No | autoincremental | PK | Identificador |
| member\_id | integer | No | — | FK → member.member\_id | Quien entra |
| branch\_id | integer | No | — | FK → branch.branch\_id | Sede visitada |
| check\_in\_date | varchar(10) | No | — | — | dd/mm/aaaa |
| check\_in\_time | time | No | — | — | Hora de entrada |

*Nota.* Cerca de 150.000 filas. El plan vigente se obtiene de la inscripción del afiliado en esa fecha. Entidad del modelo entidad-relación: Acceso. Fuente: propia.

Tabla B10 *Estructura de la tabla survey (Encuesta)*

| Columna | Tipo de dato | Nulo | Por defecto | Clave | Descripción |
| --- | --- | --- | --- | --- | --- |
| survey\_id | serial | No | autoincremental | PK | Identificador |
| member\_id | integer | No | — | FK → member.member\_id | Quien responde |
| branch\_id | integer | No | — | FK → branch.branch\_id | Sede evaluada |
| service\_id | integer | Sí | — | FK → service.service\_id | Vacío = sede en general |
| survey\_date | varchar(10) | No | — | — | dd/mm/aaaa |
| score | smallint | No | — | — | De 1 a 5 |

*Nota.* Cerca de 6.000 filas. Entidad del modelo entidad-relación: Encuesta. Fuente: propia.
