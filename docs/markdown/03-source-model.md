# Modelo Conceptual de la Base de Datos de origen

El modelo conceptual representa las entidades, los atributos y las relaciones de la base transaccional `crossfit_transaccional`, fuente del Data Warehouse. Las ventas de cafetería, tienda y servicios no están aquí: llegan en los archivos Excel mensuales.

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

El diccionario describe las 10 tablas de `crossfit_transaccional`. PK es la clave primaria, FK la clave foránea con la tabla a la que apunta y UQ una restricción de unicidad. Los nombres de tablas y columnas van en español, sin tildes ni eñes. Las fechas se guardan como texto `dd/mm/aaaa`, como exige el enunciado; Pentaho las convierte a fecha.

### Catálogos

Tabla B1 *Estructura de la tabla pais (País)*

| Columna | Tipo de dato | Nulo | Por defecto | Clave | Descripción |
| --- | --- | --- | --- | --- | --- |
| id\_pais | serial | No | autoincremental | PK | Identificador |
| nombre | varchar(60) | No | — | UQ | Nombre del país |
| continente | varchar(10) | No | — | — | América o Europa |

*Nota.* 5 países. Entidad del modelo entidad-relación: País. Fuente: propia.

Tabla B2 *Estructura de la tabla sede (Sede)*

| Columna | Tipo de dato | Nulo | Por defecto | Clave | Descripción |
| --- | --- | --- | --- | --- | --- |
| id\_sede | serial | No | autoincremental | PK | Identificador |
| id\_pais | integer | No | — | FK → pais.id\_pais | País |
| nombre | varchar(80) | No | — | UQ | Nombre de la sede |
| ciudad | varchar(60) | No | — | — | Ciudad |

*Nota.* 12 sedes. Entidad del modelo entidad-relación: Sede. Fuente: propia.

Tabla B3 *Estructura de la tabla plan (Plan)*

| Columna | Tipo de dato | Nulo | Por defecto | Clave | Descripción |
| --- | --- | --- | --- | --- | --- |
| id\_plan | serial | No | autoincremental | PK | Identificador |
| nombre | varchar(30) | No | — | UQ | Nombre del plan |
| precio\_usd | numeric(8,2) | No | — | — | Precio base |
| incluye\_piscina | boolean | No | false | — | Acceso a piscina |
| horario\_restringido | boolean | No | false | — | Limitado por horario |

*Nota.* 5 planes. Entidad del modelo entidad-relación: Plan. Fuente: propia.

Tabla B4 *Estructura de la tabla servicio (Servicio)*

| Columna | Tipo de dato | Nulo | Por defecto | Clave | Descripción |
| --- | --- | --- | --- | --- | --- |
| id\_servicio | serial | No | autoincremental | PK | Identificador |
| nombre | varchar(40) | No | — | UQ | Nombre del servicio |

*Nota.* 7 servicios. Entidad del modelo entidad-relación: Servicio. Fuente: propia.

### Operación

Tabla B5 *Estructura de la tabla afiliado (Afiliado)*

| Columna | Tipo de dato | Nulo | Por defecto | Clave | Descripción |
| --- | --- | --- | --- | --- | --- |
| id\_afiliado | serial | No | autoincremental | PK | Identificador |
| nombre | varchar(100) | No | — | — | Nombre completo |
| sexo | varchar(10) | Sí | — | — | Sexo |
| fecha\_nacimiento | varchar(10) | No | — | — | dd/mm/aaaa |

*Nota.* Cerca de 3.000 filas. La sede del afiliado no se guarda aquí: es la de su inscripción más reciente (tabla inscripcion). Entidad del modelo entidad-relación: Afiliado. Fuente: propia.

Tabla B6 *Estructura de la tabla inscripcion (Inscripción)*

| Columna | Tipo de dato | Nulo | Por defecto | Clave | Descripción |
| --- | --- | --- | --- | --- | --- |
| id\_inscripcion | serial | No | autoincremental | PK | Identificador |
| id\_afiliado | integer | No | — | FK → afiliado.id\_afiliado | Quien se inscribe |
| id\_plan | integer | No | — | FK → plan.id\_plan | Plan contratado |
| id\_sede | integer | No | — | FK → sede.id\_sede | Sede que capta |
| fecha\_inscripcion | varchar(10) | No | — | — | dd/mm/aaaa |

*Nota.* Cerca de 4.000 filas. Entidad del modelo entidad-relación: Inscripción. Fuente: propia.

Tabla B7 *Estructura de la tabla pago\_membresia (Pago de membresía)*

| Columna | Tipo de dato | Nulo | Por defecto | Clave | Descripción |
| --- | --- | --- | --- | --- | --- |
| id\_pago | serial | No | autoincremental | PK | Identificador |
| id\_inscripcion | integer | No | — | FK → inscripcion.id\_inscripcion | Inscripción pagada |
| fecha\_pago | varchar(10) | No | — | — | dd/mm/aaaa |
| concepto | varchar(12) | No | — | — | Matrícula, cuota o pase |
| monto\_usd | numeric(10,2) | No | — | — | Importe |

*Nota.* Cerca de 50.000 filas. Entidad del modelo entidad-relación: Pago de membresía. Fuente: propia.

Tabla B8 *Estructura de la tabla cancelacion (Cancelación)*

| Columna | Tipo de dato | Nulo | Por defecto | Clave | Descripción |
| --- | --- | --- | --- | --- | --- |
| id\_cancelacion | serial | No | autoincremental | PK | Identificador |
| id\_inscripcion | integer | No | — | FK → inscripcion.id\_inscripcion, UQ | Inscripción cancelada |
| fecha\_cancelacion | varchar(10) | No | — | — | dd/mm/aaaa |
| motivo | varchar(60) | Sí | — | — | Motivo declarado |

*Nota.* Cerca de 600 filas. Entidad del modelo entidad-relación: Cancelación. Fuente: propia.

Tabla B9 *Estructura de la tabla acceso (Acceso)*

| Columna | Tipo de dato | Nulo | Por defecto | Clave | Descripción |
| --- | --- | --- | --- | --- | --- |
| id\_acceso | bigserial | No | autoincremental | PK | Identificador |
| id\_afiliado | integer | No | — | FK → afiliado.id\_afiliado | Quien entra |
| id\_sede | integer | No | — | FK → sede.id\_sede | Sede visitada |
| fecha\_acceso | varchar(10) | No | — | — | dd/mm/aaaa |
| hora\_acceso | time | No | — | — | Hora de entrada |

*Nota.* Cerca de 150.000 filas. El plan vigente se obtiene de la inscripción del afiliado en esa fecha. Entidad del modelo entidad-relación: Acceso. Fuente: propia.

Tabla B10 *Estructura de la tabla encuesta (Encuesta)*

| Columna | Tipo de dato | Nulo | Por defecto | Clave | Descripción |
| --- | --- | --- | --- | --- | --- |
| id\_encuesta | serial | No | autoincremental | PK | Identificador |
| id\_afiliado | integer | No | — | FK → afiliado.id\_afiliado | Quien responde |
| id\_sede | integer | No | — | FK → sede.id\_sede | Sede evaluada |
| id\_servicio | integer | Sí | — | FK → servicio.id\_servicio | Vacío = sede en general |
| fecha\_encuesta | varchar(10) | No | — | — | dd/mm/aaaa |
| puntaje | smallint | No | — | — | De 1 a 5 |

*Nota.* Cerca de 6.000 filas. Entidad del modelo entidad-relación: Encuesta. Fuente: propia.
