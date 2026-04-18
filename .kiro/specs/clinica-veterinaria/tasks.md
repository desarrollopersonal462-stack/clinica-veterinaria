# Plan de Implementación: Sistema de Gestión de Clínica Veterinaria

## Visión General

Implementación de una API REST en Python (FastAPI + PostgreSQL) con arquitectura en capas (API → Service → Repository). Se cubren cinco dominios: propietarios, pacientes, citas, tratamientos y facturación. Las pruebas de propiedades usan `hypothesis`.

## Tareas

- [x] 1. Configurar estructura del proyecto y base de datos
  - Crear estructura de directorios: `app/api`, `app/services`, `app/repositories`, `app/models`, `tests/`
  - Definir dependencias en `pyproject.toml` o `requirements.txt`: FastAPI, SQLAlchemy, psycopg2, alembic, hypothesis, pytest
  - Crear modelos SQLAlchemy para las cinco entidades (Owner, Patient, Appointment, Treatment, Invoice) con todos los campos y constraints del diseño
  - Crear migraciones Alembic con los DDL exactos del documento de diseño (UNIQUE, CHECK, FOREIGN KEY, BIGSERIAL)
  - Configurar conexión a PostgreSQL y sesión de base de datos
  - _Requerimientos: 1.1, 2.1, 3.1, 4.1, 5.1_

- [x] 2. Implementar módulo de Propietarios
  - [x] 2.1 Implementar `OwnerRepository` con métodos `create`, `update`, `get_by_id`, `get_by_email`
    - Mapear errores de constraint de BD (`UniqueViolation`) a `DuplicateEmailError`
    - _Requerimientos: 1.1, 1.3, 1.4_

  - [x] 2.2 Implementar `OwnerService` con métodos `register_owner`, `update_owner`, `get_owner`
    - Validar campos obligatorios (nombre, teléfono, correo, dirección) antes de persistir
    - Retornar `ValidationError` con lista de campos faltantes
    - Retornar `DuplicateEmailError` en caso de correo duplicado
    - _Requerimientos: 1.1, 1.2, 1.3, 1.4_

  - [x] 2.3 Implementar endpoints REST para propietarios: `POST /owners`, `PUT /owners/{id}`, `GET /owners/{id}`
    - Mapear errores de dominio a códigos HTTP según tabla del diseño (400, 404, 409)
    - _Requerimientos: 1.1, 1.2, 1.3, 1.4_

  - [ ]* 2.4 Escribir prueba de propiedad: round-trip de registro de propietario
    - **Propiedad 1: Round-trip de registro de propietario**
    - **Valida: Requerimiento 1.1**

  - [ ]* 2.5 Escribir prueba de propiedad: rechazo de campos incompletos en propietario
    - **Propiedad 2: Rechazo de campos obligatorios incompletos en propietario**
    - **Valida: Requerimiento 1.2**

  - [ ]* 2.6 Escribir prueba de propiedad: round-trip de actualización de propietario
    - **Propiedad 3: Round-trip de actualización de propietario**
    - **Valida: Requerimiento 1.3**

  - [ ]* 2.7 Escribir prueba de propiedad: unicidad de correo electrónico
    - **Propiedad 4: Invariante de unicidad de correo electrónico de propietario**
    - **Valida: Requerimiento 1.4**

- [x] 3. Checkpoint — Verificar módulo de Propietarios
  - Asegurarse de que todas las pruebas pasen. Consultar al usuario si surgen dudas.

- [x] 4. Implementar módulo de Pacientes
  - [x] 4.1 Implementar `PatientRepository` con métodos `create`, `update`, `get_by_id`, `get_by_owner`
    - Mapear `ForeignKeyViolation` a `OwnerNotFoundError`
    - _Requerimientos: 2.1, 2.3, 2.5_

  - [x] 4.2 Implementar `PatientService` con métodos `register_patient`, `update_patient`, `get_patients_by_owner`
    - Validar campos obligatorios y existencia del propietario antes de persistir
    - _Requerimientos: 2.1, 2.2, 2.3, 2.4, 2.5_

  - [x] 4.3 Implementar endpoints REST para pacientes: `POST /patients`, `PUT /patients/{id}`, `GET /owners/{id}/patients`
    - _Requerimientos: 2.1, 2.2, 2.3, 2.4, 2.5_

  - [ ]* 4.4 Escribir prueba de propiedad: round-trip de registro de paciente
    - **Propiedad 5: Round-trip de registro de paciente**
    - **Valida: Requerimiento 2.1**

  - [ ]* 4.5 Escribir prueba de propiedad: rechazo de campos incompletos en paciente
    - **Propiedad 6: Rechazo de campos obligatorios incompletos en paciente**
    - **Valida: Requerimiento 2.2**

  - [ ]* 4.6 Escribir prueba de propiedad: rechazo de propietario inexistente
    - **Propiedad 7: Rechazo de propietario inexistente en registro de paciente**
    - **Valida: Requerimiento 2.3**

  - [ ]* 4.7 Escribir prueba de propiedad: cardinalidad de pacientes por propietario
    - **Propiedad 8: Invariante de cardinalidad de pacientes por propietario**
    - **Valida: Requerimientos 2.4, 2.5**

- [x] 5. Checkpoint — Verificar módulo de Pacientes
  - Asegurarse de que todas las pruebas pasen. Consultar al usuario si surgen dudas.

- [x] 6. Implementar módulo de Citas
  - [x] 6.1 Implementar `AppointmentRepository` con métodos `create`, `update`, `cancel`, `get_by_vet_and_date`, `get_by_id`
    - Mapear `UniqueViolation` en `(vet_id, start_time)` a `ScheduleConflictError`
    - _Requerimientos: 3.1, 3.2, 3.5, 3.6_

  - [x] 6.2 Implementar `AppointmentService` con métodos `schedule_appointment`, `modify_appointment`, `cancel_appointment`, `get_agenda`
    - Validar no-solapamiento en capa de servicio antes de persistir (primera línea de defensa)
    - Implementar idempotencia en `cancel_appointment`: si ya está cancelada, retornar estado actual sin error
    - Registrar `cancelled_at` al cancelar
    - _Requerimientos: 3.1, 3.2, 3.3, 3.4, 3.5, 3.6_

  - [x] 6.3 Implementar endpoints REST para citas: `POST /appointments`, `PUT /appointments/{id}`, `DELETE /appointments/{id}`, `GET /vets/{id}/agenda`
    - _Requerimientos: 3.1, 3.2, 3.3, 3.4, 3.5, 3.6_

  - [ ]* 6.4 Escribir prueba de propiedad: invariante de no-solapamiento de citas
    - **Propiedad 9: Invariante de no-solapamiento de citas confirmadas**
    - **Valida: Requerimientos 3.2, 3.3, 3.4**

  - [ ]* 6.5 Escribir prueba de propiedad: idempotencia de cancelación
    - **Propiedad 10: Round-trip e idempotencia de cancelación de cita**
    - **Valida: Requerimiento 3.5**

  - [ ]* 6.6 Escribir prueba de propiedad: filtrado correcto de agenda
    - **Propiedad 11: Filtrado correcto de agenda por veterinario y fecha**
    - **Valida: Requerimiento 3.6**

- [x] 7. Implementar `NotificationService` y scheduler de recordatorios
  - Implementar función `send_appointment_reminders()` que consulta citas con `start_time` en `(ahora, ahora + 24h]` y `reminder_sent = false`
  - Enviar correo al propietario del paciente asociado vía SMTP y marcar `reminder_sent = true`
  - Configurar job scheduler (APScheduler o similar) para ejecutar la función cada hora
  - Registrar errores de envío en log sin interrumpir el flujo principal
  - _Requerimientos: 3.7_

  - [ ]* 7.1 Escribir prueba de propiedad: selección correcta de citas para recordatorio
    - **Propiedad 12: Selección correcta de citas para envío de recordatorio**
    - **Valida: Requerimiento 3.7**

- [x] 8. Checkpoint — Verificar módulo de Citas y Notificaciones
  - Asegurarse de que todas las pruebas pasen. Consultar al usuario si surgen dudas.

- [x] 9. Implementar módulo de Tratamientos
  - [x] 9.1 Implementar `TreatmentRepository` con métodos `create`, `get_active_by_patient`, `add_observation`, `expire_treatments`
    - `get_active_by_patient` filtra por `start_date + duration_days > fecha_actual`
    - `expire_treatments` actualiza a `status = 'finished'` los tratamientos vencidos
    - _Requerimientos: 4.1, 4.3, 4.4, 4.5_

  - [x] 9.2 Implementar `TreatmentService` con métodos `register_treatment`, `get_active_treatments`, `add_observation`
    - Validar campos obligatorios incluyendo `duration_days > 0`
    - _Requerimientos: 4.1, 4.2, 4.3, 4.4, 4.5_

  - [x] 9.3 Implementar endpoints REST para tratamientos: `POST /treatments`, `GET /patients/{id}/treatments/active`, `POST /treatments/{id}/observations`
    - _Requerimientos: 4.1, 4.2, 4.3, 4.5_

  - [x] 9.4 Integrar `expire_treatments()` en el scheduler junto con el servicio de notificaciones
    - _Requerimiento: 4.4_

  - [ ]* 9.5 Escribir prueba de propiedad: rechazo de campos incompletos en tratamiento
    - **Propiedad 13: Rechazo de campos obligatorios incompletos en tratamiento**
    - **Valida: Requerimiento 4.2**

  - [ ]* 9.6 Escribir prueba de propiedad: filtrado correcto de tratamientos activos
    - **Propiedad 14: Filtrado correcto de tratamientos activos por fecha**
    - **Valida: Requerimientos 4.3, 4.4**

  - [ ]* 9.7 Escribir prueba de propiedad: round-trip de observaciones de tratamiento
    - **Propiedad 15: Round-trip de observaciones de tratamiento**
    - **Valida: Requerimiento 4.5**

- [x] 10. Checkpoint — Verificar módulo de Tratamientos
  - Asegurarse de que todas las pruebas pasen. Consultar al usuario si surgen dudas.

- [x] 11. Implementar módulo de Facturación
  - [x] 11.1 Implementar `InvoiceRepository` con métodos `create` (incluyendo ítems) y `get_by_id`
    - Usar `BIGSERIAL` de PostgreSQL para `invoice_number`; no generar el número en la aplicación
    - Calcular `total_amount = sum(unit_price * quantity)` para cada ítem antes de persistir
    - _Requerimientos: 5.1, 5.2, 5.5_

  - [x] 11.2 Implementar `InvoiceService` con método `generate_invoice`
    - Rechazar si la lista de servicios está vacía (`EmptyServicesError`)
    - Verificar existencia del paciente antes de persistir (`PatientNotFoundError`)
    - _Requerimientos: 5.1, 5.2, 5.3, 5.4, 5.5_

  - [x] 11.3 Implementar endpoints REST para facturación: `POST /invoices`, `GET /invoices/{id}`
    - _Requerimientos: 5.1, 5.2, 5.3, 5.4, 5.5_

  - [ ]* 11.4 Escribir prueba de propiedad: total correcto en factura
    - **Propiedad 16: Generación de factura con total correcto (model-based)**
    - **Valida: Requerimientos 5.1, 5.2**

  - [ ]* 11.5 Escribir prueba de propiedad: rechazo de paciente inexistente en factura
    - **Propiedad 17: Rechazo de paciente inexistente en generación de factura**
    - **Valida: Requerimiento 5.4**

  - [ ]* 11.6 Escribir prueba de propiedad: unicidad de número de factura
    - **Propiedad 18: Invariante de unicidad de número de factura**
    - **Valida: Requerimiento 5.5**

- [x] 12. Integración final y cableado de componentes
  - [x] 12.1 Registrar todos los routers en la aplicación FastAPI principal (`app/main.py`)
    - Conectar API → Services → Repositories con inyección de dependencias
    - _Requerimientos: 1.1–5.5_

  - [ ]* 12.2 Escribir prueba de integración del flujo completo
    - Flujo: registrar propietario → registrar paciente → programar cita → registrar tratamiento → generar factura
    - Verificar que los constraints de BD rechazan violaciones de integridad referencial
    - _Requerimientos: 1.1, 2.1, 3.1, 4.1, 5.1_

- [x] 13. Checkpoint final — Verificar sistema completo
  - Asegurarse de que todas las pruebas pasen. Consultar al usuario si surgen dudas.

## Notas

- Las tareas marcadas con `*` son opcionales y pueden omitirse para un MVP más rápido
- Cada tarea referencia requerimientos específicos para trazabilidad
- Las pruebas de propiedades usan `hypothesis` con mínimo 100 iteraciones por prueba
- Las pruebas unitarias y de propiedades son complementarias; ambas son necesarias para cobertura completa
- El constraint `UNIQUE (vet_id, start_time)` en PostgreSQL actúa como segunda línea de defensa para el no-solapamiento de citas
- `invoice_number` se genera con `BIGSERIAL` de PostgreSQL para garantizar unicidad bajo concurrencia
