# Documento de Diseño Técnico — Sistema de Gestión de Clínica Veterinaria

## Visión General

El sistema es una aplicación web de gestión para clínicas veterinarias que centraliza cinco dominios operativos: propietarios, pacientes, citas, tratamientos y facturación. Está diseñado como una API REST con una base de datos relacional, exponiendo endpoints que el personal médico y administrativo consume desde un cliente web.

El objetivo principal es garantizar la integridad de los datos clínicos y financieros, la ausencia de conflictos en la agenda de veterinarios, y la trazabilidad completa del historial de cada paciente.

---

## Arquitectura

El sistema sigue una arquitectura en capas (layered architecture) con tres niveles:

```
┌─────────────────────────────────────┐
│           API Layer (REST)          │  ← Controladores HTTP, validación de entrada
├─────────────────────────────────────┤
│         Service Layer               │  ← Lógica de negocio, reglas de dominio
├─────────────────────────────────────┤
│       Repository Layer              │  ← Acceso a datos, consultas SQL
├─────────────────────────────────────┤
│       Base de Datos (PostgreSQL)    │  ← Persistencia relacional
└─────────────────────────────────────┘
```

**Decisiones de diseño:**

- **PostgreSQL** como base de datos: soporte nativo de transacciones ACID, constraints de unicidad, y tipos de fecha/hora precisos — necesarios para el invariante de no-solapamiento de citas y la unicidad de facturas.
- **API REST con JSON**: interfaz estándar, fácil de consumir desde cualquier cliente web o móvil.
- **Servicio de notificaciones desacoplado**: el envío de recordatorios de citas se delega a un worker asíncrono (job scheduler) para no bloquear el flujo principal de la API.

### Diagrama de componentes

```mermaid
graph TD
    Client["Cliente Web / Móvil"]
    API["API REST (HTTP)"]
    SvcOwner["OwnerService"]
    SvcPatient["PatientService"]
    SvcAppt["AppointmentService"]
    SvcTreat["TreatmentService"]
    SvcInvoice["InvoiceService"]
    SvcNotif["NotificationService (async)"]
    Repo["Repositories (PostgreSQL)"]
    DB[("PostgreSQL")]
    Email["Servidor de Correo (SMTP)"]

    Client --> API
    API --> SvcOwner
    API --> SvcPatient
    API --> SvcAppt
    API --> SvcTreat
    API --> SvcInvoice
    SvcAppt --> SvcNotif
    SvcOwner --> Repo
    SvcPatient --> Repo
    SvcAppt --> Repo
    SvcTreat --> Repo
    SvcInvoice --> Repo
    SvcNotif --> Email
    Repo --> DB
```

---

## Componentes e Interfaces

### OwnerService

Gestiona el ciclo de vida de los propietarios.

```
registerOwner(data: OwnerInput) → Owner | ValidationError | DuplicateEmailError
updateOwner(id: UUID, data: OwnerUpdateInput) → Owner | NotFoundError
getOwner(id: UUID) → Owner | NotFoundError
```

### PatientService

Gestiona el ciclo de vida de los pacientes y su asociación con propietarios.

```
registerPatient(data: PatientInput) → Patient | ValidationError | OwnerNotFoundError
updatePatient(id: UUID, data: PatientUpdateInput) → Patient | NotFoundError
getPatientsByOwner(ownerId: UUID) → Patient[]
```

### AppointmentService

Gestiona la agenda de citas con validación de conflictos de horario.

```
scheduleAppointment(data: AppointmentInput) → Appointment | ValidationError | ScheduleConflictError
modifyAppointment(id: UUID, data: AppointmentUpdateInput) → Appointment | ScheduleConflictError | NotFoundError
cancelAppointment(id: UUID) → Appointment | NotFoundError
getAgenda(vetId: UUID, date: Date) → Appointment[]
```

### TreatmentService

Gestiona tratamientos y sus observaciones de seguimiento.

```
registerTreatment(data: TreatmentInput) → Treatment | ValidationError
getActiveTreatments(patientId: UUID) → Treatment[]
addObservation(treatmentId: UUID, text: string) → Observation | NotFoundError
expireTreatments() → void  // ejecutado por el scheduler
```

### InvoiceService

Genera facturas con cálculo automático de totales y número único.

```
generateInvoice(data: InvoiceInput) → Invoice | ValidationError | PatientNotFoundError | EmptyServicesError
getInvoice(id: UUID) → Invoice | NotFoundError
```

### NotificationService

Worker asíncrono que consulta citas próximas y envía recordatorios por correo.

```
sendAppointmentReminders() → void  // ejecutado cada hora por el scheduler
```

---

## Modelos de Datos

### Owner (Propietario)

```sql
CREATE TABLE owners (
    id          UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    full_name   VARCHAR(255) NOT NULL,
    phone       VARCHAR(50)  NOT NULL,
    email       VARCHAR(255) NOT NULL UNIQUE,
    address     TEXT         NOT NULL,
    created_at  TIMESTAMPTZ  NOT NULL DEFAULT now(),
    updated_at  TIMESTAMPTZ  NOT NULL DEFAULT now()
);
```

### Patient (Paciente)

```sql
CREATE TABLE patients (
    id           UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    owner_id     UUID         NOT NULL REFERENCES owners(id),
    name         VARCHAR(255) NOT NULL,
    species      VARCHAR(100) NOT NULL,
    breed        VARCHAR(100) NOT NULL,
    birth_date   DATE         NOT NULL,
    created_at   TIMESTAMPTZ  NOT NULL DEFAULT now(),
    updated_at   TIMESTAMPTZ  NOT NULL DEFAULT now()
);
```

### Appointment (Cita)

```sql
CREATE TYPE appointment_status AS ENUM ('confirmed', 'cancelled');

CREATE TABLE appointments (
    id             UUID               PRIMARY KEY DEFAULT gen_random_uuid(),
    patient_id     UUID               NOT NULL REFERENCES patients(id),
    vet_id         UUID               NOT NULL,
    start_time     TIMESTAMPTZ        NOT NULL,
    reason         TEXT               NOT NULL,
    status         appointment_status NOT NULL DEFAULT 'confirmed',
    cancelled_at   TIMESTAMPTZ,
    reminder_sent  BOOLEAN            NOT NULL DEFAULT false,
    created_at     TIMESTAMPTZ        NOT NULL DEFAULT now(),

    -- Garantiza no-solapamiento a nivel de BD para el mismo veterinario
    CONSTRAINT uq_vet_timeslot UNIQUE (vet_id, start_time)
);
```

> Decisión: el constraint `UNIQUE (vet_id, start_time)` en la base de datos actúa como última línea de defensa para el invariante de no-solapamiento, complementando la validación en la capa de servicio.

### Treatment (Tratamiento)

```sql
CREATE TYPE treatment_status AS ENUM ('active', 'finished');

CREATE TABLE treatments (
    id           UUID             PRIMARY KEY DEFAULT gen_random_uuid(),
    patient_id   UUID             NOT NULL REFERENCES patients(id),
    name         VARCHAR(255)     NOT NULL,
    dose         VARCHAR(255)     NOT NULL,
    start_date   DATE             NOT NULL,
    duration_days INT             NOT NULL CHECK (duration_days > 0),
    status       treatment_status NOT NULL DEFAULT 'active',
    created_at   TIMESTAMPTZ      NOT NULL DEFAULT now()
);

CREATE TABLE treatment_observations (
    id             UUID        PRIMARY KEY DEFAULT gen_random_uuid(),
    treatment_id   UUID        NOT NULL REFERENCES treatments(id),
    text           TEXT        NOT NULL,
    recorded_at    TIMESTAMPTZ NOT NULL DEFAULT now()
);
```

### Invoice (Factura)

```sql
CREATE TABLE invoices (
    id             UUID         PRIMARY KEY DEFAULT gen_random_uuid(),
    invoice_number BIGSERIAL    NOT NULL UNIQUE,
    patient_id     UUID         NOT NULL REFERENCES patients(id),
    issued_at      TIMESTAMPTZ  NOT NULL DEFAULT now(),
    payment_method VARCHAR(100) NOT NULL,
    total_amount   NUMERIC(12,2) NOT NULL CHECK (total_amount >= 0)
);

CREATE TABLE invoice_items (
    id           UUID          PRIMARY KEY DEFAULT gen_random_uuid(),
    invoice_id   UUID          NOT NULL REFERENCES invoices(id),
    description  VARCHAR(255)  NOT NULL,
    unit_price   NUMERIC(12,2) NOT NULL CHECK (unit_price >= 0),
    quantity     INT           NOT NULL DEFAULT 1 CHECK (quantity > 0)
);
```

> Decisión: `invoice_number` usa `BIGSERIAL` (secuencia de PostgreSQL) para garantizar unicidad incluso bajo concurrencia, sin necesidad de lógica de aplicación adicional.

---

## Propiedades de Corrección

*Una propiedad es una característica o comportamiento que debe mantenerse verdadero en todas las ejecuciones válidas del sistema — esencialmente, una declaración formal sobre lo que el sistema debe hacer. Las propiedades sirven como puente entre las especificaciones legibles por humanos y las garantías de corrección verificables por máquina.*

---

### Propiedad 1: Round-trip de registro de propietario

*Para cualquier* conjunto válido de datos de propietario (nombre, teléfono, correo, dirección), registrar el propietario y luego consultarlo por su ID debe devolver exactamente los mismos datos registrados.

**Valida: Requerimiento 1.1**

---

### Propiedad 2: Rechazo de campos obligatorios incompletos en propietario

*Para cualquier* subconjunto propio de los campos obligatorios {nombre, teléfono, correo, dirección}, el sistema debe rechazar el registro del propietario y retornar un error de validación.

**Valida: Requerimiento 1.2**

---

### Propiedad 3: Round-trip de actualización de propietario

*Para cualquier* propietario existente y cualquier conjunto válido de datos de actualización `D`, consultar el propietario después de actualizarlo con `D` debe devolver exactamente `D`.

**Valida: Requerimiento 1.3**

---

### Propiedad 4: Unicidad de correo electrónico de propietario

*Para cualquier* par de intentos de registro de propietario con el mismo correo electrónico, el segundo registro debe ser rechazado, y el sistema debe contener exactamente un propietario con ese correo.

**Valida: Requerimiento 1.4**

---

### Propiedad 5: Round-trip de registro de paciente

*Para cualquier* conjunto válido de datos de paciente asociado a un propietario existente, registrar el paciente y luego consultarlo debe devolver exactamente los mismos datos registrados.

**Valida: Requerimiento 2.1**

---

### Propiedad 6: Rechazo de campos obligatorios incompletos en paciente

*Para cualquier* subconjunto propio de los campos obligatorios {nombre, especie, raza, fecha_nacimiento, id_propietario}, el sistema debe rechazar el registro del paciente.

**Valida: Requerimiento 2.2**

---

### Propiedad 7: Rechazo de propietario inexistente en registro de paciente

*Para cualquier* UUID que no corresponda a un propietario registrado en el sistema, el intento de registrar un paciente con ese `owner_id` debe ser rechazado.

**Valida: Requerimiento 2.3**

---

### Propiedad 8: Cardinalidad de pacientes por propietario

*Para cualquier* propietario y cualquier número N de pacientes válidos registrados bajo ese propietario, la consulta de pacientes de ese propietario debe retornar exactamente N resultados.

**Valida: Requerimientos 2.4, 2.5**

---

### Propiedad 9: Invariante de no-solapamiento de citas

*Para cualquier* veterinario, en cualquier momento y tras cualquier secuencia de operaciones de registro o modificación de citas, el conjunto de citas confirmadas de ese veterinario no debe contener dos citas con el mismo `start_time`. Cualquier operación que viole este invariante debe ser rechazada.

**Valida: Requerimientos 3.2, 3.3, 3.4**

---

### Propiedad 10: Round-trip de cancelación de cita

*Para cualquier* cita en estado "confirmada", cancelarla debe resultar en que la cita tenga estado "cancelada" y un `cancelled_at` no nulo. Cancelar una cita ya cancelada debe producir el mismo estado final (idempotencia).

**Valida: Requerimiento 3.5**

---

### Propiedad 11: Filtrado correcto de agenda

*Para cualquier* par `(vet_id, fecha)`, todos los elementos retornados por la consulta de agenda deben pertenecer al veterinario especificado y a la fecha especificada. No deben aparecer citas de otros veterinarios ni de otras fechas.

**Valida: Requerimiento 3.6**

---

### Propiedad 12: Selección correcta de citas para recordatorio

*Para cualquier* momento de ejecución del scheduler, el conjunto de citas seleccionadas para envío de recordatorio debe ser exactamente el conjunto de citas confirmadas cuyo `start_time` esté en el intervalo `(ahora, ahora + 24h]` y que no hayan recibido recordatorio previamente (`reminder_sent = false`).

**Valida: Requerimiento 3.7**

---

### Propiedad 13: Rechazo de campos obligatorios incompletos en tratamiento

*Para cualquier* subconjunto propio de los campos obligatorios {id_paciente, nombre, dosis, fecha_inicio, duración_días}, el sistema debe rechazar el registro del tratamiento.

**Valida: Requerimiento 4.2**

---

### Propiedad 14: Filtrado correcto de tratamientos activos

*Para cualquier* paciente y cualquier fecha actual `T`, todos los tratamientos retornados por la consulta de activos deben satisfacer `start_date + duration_days > T`. Ningún tratamiento con `start_date + duration_days <= T` debe aparecer en el resultado.

**Valida: Requerimientos 4.3, 4.4**

---

### Propiedad 15: Round-trip de observaciones de tratamiento

*Para cualquier* tratamiento existente y cualquier texto de observación `O`, registrar la observación y luego consultar las observaciones del tratamiento debe retornar `O` con un timestamp `recorded_at` no nulo.

**Valida: Requerimiento 4.5**

---

### Propiedad 16: Generación de factura con total correcto

*Para cualquier* lista no vacía de ítems `[{precio_unitario: p1, cantidad: q1}, ..., {precio_unitario: pn, cantidad: qn}]`, la factura generada debe tener `total_amount = sum(pi * qi)`. Este valor debe ser idéntico al calculado por una suma de referencia simple.

**Valida: Requerimientos 5.1, 5.2**

---

### Propiedad 17: Rechazo de paciente inexistente en generación de factura

*Para cualquier* UUID que no corresponda a un paciente registrado, el intento de generar una factura con ese `patient_id` debe ser rechazado.

**Valida: Requerimiento 5.4**

---

### Propiedad 18: Unicidad de número de factura

*Para cualquier* secuencia de N generaciones exitosas de facturas, el conjunto de números de factura resultante debe tener cardinalidad N (todos distintos). Esta propiedad debe mantenerse bajo generación concurrente.

**Valida: Requerimiento 5.5**

---

## Manejo de Errores

### Categorías de error

| Código HTTP | Tipo de error | Descripción |
|---|---|---|
| 400 | `ValidationError` | Campos obligatorios faltantes o con formato inválido |
| 404 | `NotFoundError` | Entidad referenciada no existe (propietario, paciente, cita, tratamiento) |
| 409 | `ConflictError` | Violación de unicidad (correo duplicado, conflicto de horario, número de factura) |
| 422 | `BusinessRuleError` | Regla de negocio violada (lista de servicios vacía, duración <= 0) |
| 500 | `InternalError` | Error inesperado del servidor |

### Formato de respuesta de error

```json
{
  "error": {
    "type": "ValidationError",
    "message": "Campos obligatorios faltantes",
    "fields": ["phone", "address"]
  }
}
```

### Estrategia de manejo

- La capa de API valida el formato y presencia de campos antes de invocar servicios.
- La capa de servicio aplica reglas de negocio (unicidad de correo, no-solapamiento de citas, existencia de entidades referenciadas).
- La base de datos actúa como última línea de defensa con constraints (`UNIQUE`, `NOT NULL`, `CHECK`, `FOREIGN KEY`).
- Los errores de constraint de BD se traducen a errores de dominio antes de llegar al cliente.
- El scheduler de notificaciones registra errores de envío en un log pero no interrumpe el flujo principal.

---

## Estrategia de Pruebas

### Enfoque dual: pruebas unitarias + pruebas basadas en propiedades

Ambos tipos son complementarios y necesarios para cobertura completa:

- **Pruebas unitarias**: verifican ejemplos concretos, casos borde y condiciones de error específicas.
- **Pruebas de propiedades**: verifican propiedades universales sobre rangos amplios de entradas generadas aleatoriamente.

### Pruebas unitarias

Se enfocan en:
- Ejemplos concretos de flujos exitosos (registro, actualización, cancelación, generación de factura).
- Casos borde: lista de servicios con un solo ítem, tratamiento con duración de 1 día, cita en el límite de 24 horas para recordatorio.
- Condiciones de error: cada tipo de error documentado en la sección anterior.
- Integración entre capas: que los errores de BD se traduzcan correctamente a errores de dominio.

### Pruebas basadas en propiedades (PBT)

**Librería seleccionada**: `fast-check` (TypeScript/JavaScript) o `hypothesis` (Python), según el lenguaje de implementación elegido.

**Configuración**: mínimo 100 iteraciones por prueba de propiedad.

**Formato de etiqueta para cada prueba**:
```
Feature: clinica-veterinaria, Property {número}: {texto de la propiedad}
```

Cada propiedad del documento de diseño debe implementarse como una única prueba de propiedad:

| Prueba de propiedad | Propiedad del diseño | Patrón PBT |
|---|---|---|
| Round-trip registro propietario | Propiedad 1 | Round-trip |
| Rechazo campos incompletos propietario | Propiedad 2 | Error conditions |
| Round-trip actualización propietario | Propiedad 3 | Round-trip |
| Unicidad correo propietario | Propiedad 4 | Invariant |
| Round-trip registro paciente | Propiedad 5 | Round-trip |
| Rechazo campos incompletos paciente | Propiedad 6 | Error conditions |
| Rechazo propietario inexistente | Propiedad 7 | Error conditions |
| Cardinalidad pacientes por propietario | Propiedad 8 | Invariant |
| No-solapamiento de citas | Propiedad 9 | Invariant |
| Idempotencia de cancelación | Propiedad 10 | Idempotence |
| Filtrado de agenda | Propiedad 11 | Metamorphic |
| Selección de citas para recordatorio | Propiedad 12 | Metamorphic |
| Rechazo campos incompletos tratamiento | Propiedad 13 | Error conditions |
| Filtrado tratamientos activos | Propiedad 14 | Metamorphic |
| Round-trip observaciones | Propiedad 15 | Round-trip |
| Total correcto en factura | Propiedad 16 | Model-based |
| Rechazo paciente inexistente en factura | Propiedad 17 | Error conditions |
| Unicidad número de factura | Propiedad 18 | Invariant |

### Pruebas de integración

- Flujo completo: registrar propietario → registrar paciente → programar cita → registrar tratamiento → generar factura.
- Verificar que los constraints de BD rechazan correctamente las violaciones de integridad referencial.
- Verificar el comportamiento del scheduler de notificaciones con citas en distintos estados.
