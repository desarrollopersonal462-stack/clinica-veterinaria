# Documento de Requerimientos

## Introducción

El sistema de gestión para clínica veterinaria centralizará las operaciones esenciales del negocio: registro de pacientes y propietarios, programación de citas médicas, prescripción y seguimiento de tratamientos, y facturación de servicios. El objetivo es mejorar la atención a los pacientes y optimizar el trabajo del personal médico y administrativo.

## Glosario

- **Sistema**: El sistema de gestión de clínica veterinaria descrito en este documento.
- **Propietario**: Persona responsable de una o varias mascotas registradas en el sistema.
- **Paciente**: Mascota registrada en el sistema con información clínica asociada.
- **Veterinario**: Profesional médico encargado de atender a los pacientes.
- **Recepcionista**: Personal administrativo que registra información y gestiona citas.
- **Cita**: Registro de atención programada de un paciente con un veterinario en una fecha y hora específicas.
- **Tratamiento**: Medicación o procedimiento médico asignado a un paciente con duración definida.
- **Factura**: Documento que registra el cobro por servicios o tratamientos realizados.
- **Registro**: Acción de crear una nueva entrada de datos en el sistema.

---

## Requerimientos

### Requerimiento 1: Registro de Propietarios

**Historia de usuario:** Como recepcionista, quiero registrar y actualizar la información de los propietarios, para mantener datos de contacto actualizados y poder comunicarme con ellos.

#### Criterios de Aceptación

1. THE Sistema SHALL registrar un Propietario con nombre completo, número de teléfono, dirección de correo electrónico y dirección física.
2. WHEN el Sistema recibe una solicitud de registro de Propietario con campos obligatorios incompletos, THE Sistema SHALL rechazar el registro y retornar un mensaje de error indicando los campos faltantes.
3. WHEN el Sistema recibe una solicitud de actualización de datos de un Propietario existente, THE Sistema SHALL persistir los nuevos datos y retornar la información actualizada.
4. WHEN el Sistema recibe una solicitud de registro de Propietario con un correo electrónico ya registrado, THE Sistema SHALL rechazar el registro y retornar un mensaje de error indicando duplicidad.

#### Propiedades de Corrección

- **Propiedad de error — campos incompletos (criterio 2):** Para cualquier subconjunto propio de los campos obligatorios {nombre, teléfono, correo, dirección}, el Sistema SHALL rechazar el registro. Esta propiedad debe verificarse con todas las combinaciones posibles de campos faltantes.

- **Propiedad de round-trip — actualización (criterio 3):** Para cualquier conjunto válido de datos de actualización `D`, si el Sistema actualiza un Propietario con `D` y luego consulta ese Propietario, el resultado SHALL ser equivalente a `D`. Formalmente: `consultar(actualizar(id, D)) == D`.

- **Invariante de unicidad de correo (criterio 4):** Para cualquier par de Propietarios registrados en el Sistema, sus direcciones de correo electrónico SHALL ser distintas. Esta propiedad debe mantenerse tras cualquier secuencia de operaciones de registro.

---

### Requerimiento 2: Registro de Pacientes

**Historia de usuario:** Como recepcionista, quiero registrar y actualizar la información de los pacientes, para mantener un historial clínico completo de cada mascota.

#### Criterios de Aceptación

1. THE Sistema SHALL registrar un Paciente con nombre, especie, raza, fecha de nacimiento y el identificador del Propietario asociado.
2. WHEN el Sistema recibe una solicitud de registro de Paciente con campos obligatorios incompletos, THE Sistema SHALL rechazar el registro y retornar un mensaje de error indicando los campos faltantes.
3. WHEN el Sistema recibe una solicitud de registro de Paciente con un identificador de Propietario inexistente, THE Sistema SHALL rechazar el registro y retornar un mensaje de error indicando que el Propietario no existe.
4. WHEN el Sistema recibe una solicitud de actualización de datos de un Paciente existente, THE Sistema SHALL persistir los nuevos datos y retornar la información actualizada.
5. THE Sistema SHALL permitir asociar múltiples Pacientes a un mismo Propietario.

#### Propiedades de Corrección

- **Propiedad de error — campos incompletos (criterio 2):** Para cualquier subconjunto propio de los campos obligatorios {nombre, especie, raza, fecha de nacimiento, id_propietario}, el Sistema SHALL rechazar el registro.

- **Propiedad de error — propietario inexistente (criterio 3):** Para cualquier identificador de Propietario que no exista en el Sistema, el registro de Paciente SHALL ser rechazado. Esta propiedad debe verificarse con identificadores arbitrarios no registrados.

- **Propiedad de round-trip — actualización (criterio 4):** Para cualquier conjunto válido de datos de actualización `D`, `consultar(actualizar(id_paciente, D)) == D`.

- **Invariante de cardinalidad — múltiples pacientes (criterio 5):** Si se registran N Pacientes válidos asociados al mismo Propietario, la consulta de pacientes de ese Propietario SHALL retornar exactamente N resultados. La cardinalidad debe ser monótonamente creciente con cada registro exitoso.

---

### Requerimiento 3: Programación de Citas

**Historia de usuario:** Como recepcionista, quiero programar, modificar y cancelar citas médicas, para organizar la agenda de los veterinarios y garantizar la atención oportuna de los pacientes.

#### Criterios de Aceptación

1. THE Sistema SHALL registrar una Cita con identificador de Paciente, identificador de Veterinario, fecha, hora de inicio y motivo de consulta.
2. WHEN el Sistema recibe una solicitud de registro de Cita para un Veterinario en una fecha y hora en que ya existe una Cita confirmada, THE Sistema SHALL rechazar el registro y retornar un mensaje de error indicando el conflicto de horario.
3. WHEN el Sistema recibe una solicitud de modificación de una Cita existente, THE Sistema SHALL validar la disponibilidad del Veterinario en el nuevo horario antes de persistir el cambio.
4. IF el nuevo horario de una Cita modificada genera un conflicto con otra Cita del mismo Veterinario, THEN THE Sistema SHALL rechazar la modificación y retornar un mensaje de error indicando el conflicto.
5. WHEN el Sistema recibe una solicitud de cancelación de una Cita, THE Sistema SHALL actualizar el estado de la Cita a "cancelada" y registrar la fecha y hora de la cancelación.
6. WHEN el Sistema recibe una solicitud de consulta de agenda, THE Sistema SHALL retornar la lista de Citas filtradas por Veterinario y fecha especificados.
7. WHEN faltan 24 horas para la fecha y hora de una Cita confirmada, THE Sistema SHALL enviar un recordatorio al correo electrónico del Propietario del Paciente asociado.

#### Propiedades de Corrección

- **Invariante de no-solapamiento (criterios 2 y 4):** Para cualquier Veterinario, en cualquier momento, el conjunto de Citas confirmadas en el Sistema SHALL ser libre de solapamientos temporales. Esta propiedad debe mantenerse tras cualquier secuencia de operaciones de registro y modificación. Formalmente: para todo par de Citas confirmadas `(C1, C2)` del mismo Veterinario, `C1.hora_inicio != C2.hora_inicio`.

- **Propiedad de idempotencia — cancelación (criterio 5):** Cancelar una Cita que ya se encuentra en estado "cancelada" SHALL producir el mismo estado final que cancelarla una sola vez. El estado de la Cita no SHALL cambiar en la segunda operación.

- **Propiedad de filtrado — consulta de agenda (criterio 6):** Para cualquier consulta de agenda con parámetros `(veterinario_id, fecha)`, todos los elementos del resultado SHALL pertenecer al Veterinario especificado y a la fecha especificada. No SHALL aparecer Citas de otros veterinarios ni de otras fechas en el resultado.

---

### Requerimiento 4: Gestión de Tratamientos

**Historia de usuario:** Como veterinario, quiero registrar y hacer seguimiento de los tratamientos asignados a cada paciente, para garantizar la continuidad y efectividad del cuidado médico.

#### Criterios de Aceptación

1. THE Sistema SHALL registrar un Tratamiento con identificador de Paciente, nombre del medicamento o procedimiento, dosis, fecha de inicio y duración en días.
2. WHEN el Sistema recibe una solicitud de registro de Tratamiento con campos obligatorios incompletos, THE Sistema SHALL rechazar el registro y retornar un mensaje de error indicando los campos faltantes.
3. WHEN el Sistema recibe una solicitud de consulta de tratamientos activos de un Paciente, THE Sistema SHALL retornar únicamente los Tratamientos cuya fecha de finalización calculada sea posterior a la fecha actual.
4. WHEN la fecha actual alcanza la fecha de finalización de un Tratamiento activo, THE Sistema SHALL actualizar el estado del Tratamiento a "finalizado".
5. WHEN el Sistema recibe una solicitud de registro de observación de seguimiento sobre un Tratamiento existente, THE Sistema SHALL persistir la observación con la fecha y hora del registro.

#### Propiedades de Corrección

- **Propiedad de error — campos incompletos (criterio 2):** Para cualquier subconjunto propio de los campos obligatorios {id_paciente, nombre, dosis, fecha_inicio, duración}, el Sistema SHALL rechazar el registro.

- **Propiedad de filtrado — tratamientos activos (criterio 3):** Para cualquier Paciente, todos los Tratamientos retornados por la consulta de activos SHALL satisfacer `fecha_inicio + duración_días > fecha_actual`. Ningún Tratamiento con `fecha_inicio + duración_días <= fecha_actual` SHALL aparecer en el resultado.

- **Invariante de transición de estado (criterio 4):** Para cualquier Tratamiento con `fecha_inicio = F` y `duración = D`, en cualquier fecha `T >= F + D`, el estado del Tratamiento SHALL ser "finalizado". Esta propiedad debe verificarse para valores arbitrarios de F y D.

- **Propiedad de round-trip — observaciones (criterio 5):** Para cualquier texto de observación `O` registrado sobre un Tratamiento, la consulta del Tratamiento SHALL retornar `O` con un timestamp `T` tal que `T` corresponde al momento del registro. Formalmente: `consultar_observaciones(id_tratamiento)` contiene `O` tras `registrar_observacion(id_tratamiento, O)`.

---

### Requerimiento 5: Facturación

**Historia de usuario:** Como recepcionista, quiero generar y registrar facturas por los servicios y tratamientos realizados, para mantener un control financiero preciso de la clínica.

#### Criterios de Aceptación

1. THE Sistema SHALL generar una Factura con un número único, identificador de Paciente, fecha de emisión, método de pago, lista de servicios o tratamientos facturados y monto total.
2. WHEN el Sistema genera una Factura, THE Sistema SHALL calcular el monto total sumando los precios unitarios de todos los servicios y tratamientos incluidos en la Factura.
3. WHEN el Sistema recibe una solicitud de generación de Factura con lista de servicios vacía, THE Sistema SHALL rechazar la operación y retornar un mensaje de error indicando que se requiere al menos un servicio o tratamiento.
4. WHEN el Sistema recibe una solicitud de generación de Factura con un identificador de Paciente inexistente, THE Sistema SHALL rechazar la operación y retornar un mensaje de error indicando que el Paciente no existe.
5. THE Sistema SHALL garantizar que cada Factura generada tenga un número único no reutilizable.

#### Propiedades de Corrección

- **Propiedad de modelo — cálculo de monto total (criterio 2):** Para cualquier lista de servicios `[S1, S2, ..., Sn]` con precios `[p1, p2, ..., pn]`, el monto total de la Factura SHALL ser igual a `p1 + p2 + ... + pn`. Esta propiedad debe verificarse contra una implementación de referencia (suma simple) para listas de longitud y valores arbitrarios, incluyendo listas con un solo elemento.

- **Propiedad de error — lista vacía (criterio 3):** Para cualquier solicitud de generación de Factura con lista de servicios de longitud cero, el Sistema SHALL rechazar la operación. Esta propiedad es absoluta y no admite excepciones.

- **Propiedad de error — paciente inexistente (criterio 4):** Para cualquier identificador de Paciente que no exista en el Sistema, la generación de Factura SHALL ser rechazada.

- **Invariante de unicidad de número de Factura (criterio 5):** Para cualquier secuencia de N generaciones de Facturas exitosas, el conjunto de números de Factura resultante SHALL tener cardinalidad N (todos distintos). Esta propiedad debe mantenerse bajo generación concurrente y tras reinicios del Sistema.
