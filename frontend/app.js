// ── Utilidades UI ─────────────────────────────────────────────────
function toast(msg, ok = true) {
  const el = document.getElementById("toast");
  el.textContent = msg;
  el.style.background = ok ? "#38a169" : "#e53e3e";
  el.style.display = "block";
  clearTimeout(el._t);
  el._t = setTimeout(() => { el.style.display = "none"; }, 2800);
}

function openModal(title, bodyHTML, footerHTML) {
  document.getElementById("modal-title").textContent  = title;
  document.getElementById("modal-body").innerHTML     = bodyHTML;
  document.getElementById("modal-footer").innerHTML   = footerHTML;
  document.getElementById("modal-overlay").classList.add("open");
}
function closeModal() {
  document.getElementById("modal-overlay").classList.remove("open");
}

function emptyRow(cols, msg) {
  return `<tr><td colspan="${cols}" style="text-align:center;color:#718096;padding:36px;font-size:13px">${msg}</td></tr>`;
}

// ── Router ────────────────────────────────────────────────────────
let currentPage = "dashboard";

async function navigate(page) {
  currentPage = page;
  document.querySelectorAll(".nav-item").forEach(el => el.classList.remove("active"));
  document.querySelector(`[data-page="${page}"]`).classList.add("active");
  const titles = { dashboard:"Dashboard", propietarios:"Propietarios", pacientes:"Pacientes",
                   citas:"Citas", tratamientos:"Tratamientos", clientes:"Clientes Registrados" };
  document.getElementById("page-title").textContent = titles[page];
  const renders = { dashboard, propietarios, pacientes, citas, tratamientos, clientes };
  await renders[page]();
}

document.querySelectorAll(".nav-item").forEach(el => {
  el.addEventListener("click", e => { e.preventDefault(); navigate(el.dataset.page); });
});

// ── Dashboard ─────────────────────────────────────────────────────
async function dashboard() {
  const [props, pacs, cts, trts] = await Promise.all([
    getAll("propietarios"), getAll("pacientes"), getAll("citas"),
    getAll("tratamientos")
  ]);
  const hoy      = new Date().toISOString().slice(0, 10);
  const citasHoy = cts.filter(c => c.fecha === hoy && c.estado === "Confirmada").length;
  const activos  = trts.filter(t => t.estado === "Activo").length;
  const proximas = cts.filter(c => c.estado === "Confirmada").slice(0, 5);
  const confirmadas = cts.filter(c => c.estado === "Confirmada").length;
  const canceladas  = cts.filter(c => c.estado === "Cancelada").length;
  const perros = pacs.filter(p => p.especie === "Perro").length;
  const gatos  = pacs.filter(p => p.especie === "Gato").length;
  const otros  = pacs.length - perros - gatos;
  const maxBar = Math.max(confirmadas, canceladas, 1);

  document.getElementById("content").innerHTML = `
  <div class="stats-grid">
    <div class="stat-card"><span class="stat-icon">👤</span><div><div class="stat-label">Propietarios</div><div class="stat-value">${props.length}</div></div></div>
    <div class="stat-card"><span class="stat-icon">🐾</span><div><div class="stat-label">Pacientes</div><div class="stat-value">${pacs.length}</div></div></div>
    <div class="stat-card"><span class="stat-icon">📅</span><div><div class="stat-label">Citas hoy</div><div class="stat-value">${citasHoy}</div></div></div>
    <div class="stat-card"><span class="stat-icon">💊</span><div><div class="stat-label">Tratamientos activos</div><div class="stat-value">${activos}</div></div></div>
  </div>
  <div class="charts-grid">
    <div class="chart-card">
      <h3>Estado de citas</h3>
      <div class="bar-chart">
        <div class="bar" style="height:${Math.max(confirmadas/maxBar*100,4)}%;background:linear-gradient(180deg,#00e5ff,#1a237e)"></div>
        <div class="bar" style="height:${Math.max(canceladas/maxBar*100,4)}%;background:linear-gradient(180deg,#ff1744,#7b1fa2)"></div>
      </div>
      <div class="bar-labels">
        <span class="bar-label" style="color:#80d8ff">✓ Confirmadas (${confirmadas})</span>
        <span class="bar-label" style="color:#ff8a80">✗ Canceladas (${canceladas})</span>
      </div>
    </div>
    <div class="chart-card">
      <h3>Pacientes por especie</h3>
      <div class="pie-placeholder">
        <svg width="100" height="100" viewBox="0 0 36 36" style="filter:drop-shadow(0 0 12px rgba(0,176,255,.4))">
          <circle cx="18" cy="18" r="15.9" fill="none" stroke="#1a237e" stroke-width="3.8"
            stroke-dasharray="${pacs.length ? perros/pacs.length*100 : 0} 100" stroke-dashoffset="25"/>
          <circle cx="18" cy="18" r="15.9" fill="none" stroke="#00b0ff" stroke-width="3.8"
            stroke-dasharray="${pacs.length ? gatos/pacs.length*100 : 0} 100"
            stroke-dashoffset="${pacs.length ? -(perros/pacs.length*100)+25 : 25}"/>
          <circle cx="18" cy="18" r="15.9" fill="none" stroke="#7c4dff" stroke-width="3.8"
            stroke-dasharray="${pacs.length ? otros/pacs.length*100 : 0} 100"
            stroke-dashoffset="${pacs.length ? -((perros+gatos)/pacs.length*100)+25 : 25}"/>
        </svg>
        <div class="pie-legend" style="margin-left:18px">
          <div class="pie-item"><div class="pie-dot" style="background:#1a237e;box-shadow:0 0 8px #1a237e"></div>Perros (${perros})</div>
          <div class="pie-item"><div class="pie-dot" style="background:#00b0ff;box-shadow:0 0 8px #00b0ff"></div>Gatos (${gatos})</div>
          <div class="pie-item"><div class="pie-dot" style="background:#7c4dff;box-shadow:0 0 8px #7c4dff"></div>Otros (${otros})</div>
        </div>
      </div>
    </div>
  </div>
  <div style="margin-top:28px">
    <div class="section-header"><h2>Próximas citas confirmadas</h2></div>
    <div class="timeline">
      ${proximas.length === 0
        ? `<div style="text-align:center;padding:40px;color:rgba(255,255,255,.3);font-size:13px">
             <div style="font-size:32px;margin-bottom:8px">📅</div>No hay citas próximas registradas.
           </div>`
        : proximas.map(c => `
        <div class="timeline-item">
          <div class="timeline-time">${c.hora}</div>
          <div class="timeline-info">
            <div class="timeline-name">${c.paciente} — ${c.propietario}</div>
            <div class="timeline-sub">${c.motivo} · ${c.veterinario} · ${c.fecha}</div>
          </div>
          <span class="badge badge-green">Confirmada</span>
        </div>`).join("")}
    </div>
  </div>`;
}

// ── Propietarios ──────────────────────────────────────────────────
async function propietarios() {
  const lista = await getAll("propietarios");
  document.getElementById("content").innerHTML = `
  <div class="section-header">
    <h2>Lista de Propietarios</h2>
    <button class="btn btn-primary" onclick="abrirFormPropietario()">+ Nuevo Propietario</button>
  </div>
  <div class="table-wrap"><table>
    <thead><tr><th>#</th><th>Nombre</th><th>Teléfono</th><th>Correo</th><th>Usuario</th><th>Dirección</th><th>Acciones</th></tr></thead>
    <tbody>
      ${lista.length === 0
        ? emptyRow(7, "No hay propietarios registrados. Haz clic en \"+ Nuevo Propietario\" para agregar uno.")
        : lista.map(p => `
        <tr>
          <td>${p.id}</td>
          <td><strong>${p.nombre}</strong></td>
          <td>${p.telefono}</td>
          <td>${p.email}</td>
          <td><span class="badge badge-blue">${p.usuario || "—"}</span></td>
          <td>${p.direccion}</td>
          <td><button class="btn btn-danger btn-sm" onclick="eliminar('propietarios',${p.id},'propietarios')">Eliminar</button></td>
        </tr>`).join("")}
    </tbody>
  </table></div>`;
}

function abrirFormPropietario() {
  openModal("Registrar Propietario", `
    <div class="form-grid">
      <div class="form-group full"><label>Nombre completo *</label><input id="f-nombre" type="text" placeholder="Ej. Juan Pérez" /></div>
      <div class="form-group"><label>Teléfono *</label><input id="f-tel" type="tel" placeholder="555-0000" /></div>
      <div class="form-group"><label>Correo electrónico *</label><input id="f-email" type="email" placeholder="correo@email.com" /></div>
      <div class="form-group"><label>Usuario cliente *</label><input id="f-usuario" type="text" placeholder="Ej. cliente1" /></div>
      <div class="form-group full"><label>Dirección física *</label><input id="f-dir" type="text" placeholder="Av. Principal 123" /></div>
    </div>
    <p style="font-size:11px;color:var(--text-muted);margin-top:12px">
      💡 El usuario debe coincidir con el que usa el cliente para iniciar sesión (cliente1, cliente2, cliente3).
    </p>`,
    `<button class="btn btn-outline" onclick="closeModal()">Cancelar</button>
     <button class="btn btn-primary" onclick="guardarPropietario()">Guardar</button>`
  );
}

async function guardarPropietario() {
  const nombre    = document.getElementById("f-nombre").value.trim();
  const telefono  = document.getElementById("f-tel").value.trim();
  const email     = document.getElementById("f-email").value.trim();
  const usuario   = document.getElementById("f-usuario").value.trim().toLowerCase();
  const direccion = document.getElementById("f-dir").value.trim();
  if (!nombre || !telefono || !email || !usuario || !direccion) { toast("Completa todos los campos.", false); return; }
  const lista = await getAll("propietarios");
  if (lista.some(p => p.email.toLowerCase() === email.toLowerCase())) { toast("Ya existe un propietario con ese correo.", false); return; }
  await addRecord("propietarios", { nombre, telefono, email, usuario, direccion });
  closeModal();
  toast(`Propietario "${nombre}" registrado.`);
  await propietarios();
}

// ── Pacientes ─────────────────────────────────────────────────────
async function pacientes() {
  const lista = await getAll("pacientes");
  const props = await getAll("propietarios");
  document.getElementById("content").innerHTML = `
  <div class="section-header">
    <h2>Lista de Pacientes</h2>
    <button class="btn btn-primary" onclick="abrirFormPaciente()">+ Nuevo Paciente</button>
  </div>
  <div class="table-wrap"><table>
    <thead><tr><th>#</th><th>Nombre</th><th>Especie</th><th>Raza</th><th>Nacimiento</th><th>Propietario</th><th>Estado</th><th>Acciones</th></tr></thead>
    <tbody>
      ${lista.length === 0
        ? emptyRow(8, "No hay pacientes registrados. Haz clic en \"+ Nuevo Paciente\" para agregar uno.")
        : lista.map(p => `
        <tr>
          <td>${p.id}</td>
          <td><strong>${p.nombre}</strong></td>
          <td>${p.especie === "Perro" ? "🐶" : p.especie === "Gato" ? "🐱" : "🐾"} ${p.especie}</td>
          <td>${p.raza}</td>
          <td>${p.nacimiento}</td>
          <td>${p.propietario}</td>
          <td><span class="badge badge-green">Activo</span></td>
          <td><button class="btn btn-danger btn-sm" onclick="eliminar('pacientes',${p.id},'pacientes')">Eliminar</button></td>
        </tr>`).join("")}
    </tbody>
  </table></div>`;
  window._props = props;
}

async function abrirFormPaciente() {
  const props = window._props || await getAll("propietarios");
  if (props.length === 0) { toast("Primero registra un propietario.", false); return; }
  openModal("Registrar Paciente", `
    <div class="form-grid">
      <div class="form-group"><label>Nombre *</label><input id="fp-nombre" type="text" placeholder="Ej. Max" /></div>
      <div class="form-group"><label>Especie *</label>
        <select id="fp-especie"><option>Perro</option><option>Gato</option><option>Ave</option><option>Conejo</option><option>Otro</option></select>
      </div>
      <div class="form-group"><label>Raza *</label><input id="fp-raza" type="text" placeholder="Ej. Labrador" /></div>
      <div class="form-group"><label>Fecha de nacimiento *</label><input id="fp-nac" type="date" /></div>
      <div class="form-group full"><label>Propietario *</label>
        <select id="fp-prop">${props.map(p => `<option value="${p.nombre}">${p.nombre}</option>`).join("")}</select>
      </div>
    </div>`,
    `<button class="btn btn-outline" onclick="closeModal()">Cancelar</button>
     <button class="btn btn-primary" onclick="guardarPaciente()">Guardar</button>`
  );
}

async function guardarPaciente() {
  const nombre      = document.getElementById("fp-nombre").value.trim();
  const especie     = document.getElementById("fp-especie").value;
  const raza        = document.getElementById("fp-raza").value.trim();
  const nacimiento  = document.getElementById("fp-nac").value;
  const propietario = document.getElementById("fp-prop").value;
  if (!nombre || !raza || !nacimiento) { toast("Completa todos los campos.", false); return; }
  await addRecord("pacientes", { nombre, especie, raza, nacimiento, propietario, estado: "Activo" });
  closeModal();
  toast(`Paciente "${nombre}" registrado.`);
  await pacientes();
}

// ── Citas ─────────────────────────────────────────────────────────
async function citas() {
  const lista = await getAll("citas");
  const badge = e => e === "Confirmada" ? "badge-green" : "badge-red";
  document.getElementById("content").innerHTML = `
  <div class="section-header">
    <h2>Agenda de Citas</h2>
    <button class="btn btn-primary" onclick="abrirFormCita()">+ Nueva Cita</button>
  </div>
  <div class="table-wrap"><table>
    <thead><tr><th>#</th><th>Paciente</th><th>Propietario</th><th>Veterinario</th><th>Fecha</th><th>Hora</th><th>Motivo</th><th>Estado</th><th>Acciones</th></tr></thead>
    <tbody>
      ${lista.length === 0
        ? emptyRow(9, "No hay citas registradas. Haz clic en \"+ Nueva Cita\" para programar una.")
        : lista.map(c => `
        <tr>
          <td>${c.id}</td>
          <td><strong>${c.paciente}</strong></td>
          <td>${c.propietario}</td>
          <td>${c.veterinario}</td>
          <td>${c.fecha}</td>
          <td>${c.hora}</td>
          <td>${c.motivo}</td>
          <td><span class="badge ${badge(c.estado)}">${c.estado}</span></td>
          <td>
            ${c.estado === "Confirmada"
              ? `<button class="btn btn-danger btn-sm" onclick="cancelarCita(${c.id})">Cancelar</button>`
              : `<button class="btn btn-outline btn-sm" onclick="eliminar('citas',${c.id},'citas')">Eliminar</button>`}
          </td>
        </tr>`).join("")}
    </tbody>
  </table></div>`;
}

async function abrirFormCita() {
  const pacs = await getAll("pacientes");
  if (pacs.length === 0) { toast("Primero registra un paciente.", false); return; }
  openModal("Programar Cita", `
    <div class="form-grid">
      <div class="form-group"><label>Paciente *</label>
        <select id="fc-pac">${pacs.map(p => `<option value="${p.nombre}" data-prop="${p.propietario}">${p.nombre}</option>`).join("")}</select>
      </div>
      <div class="form-group"><label>Veterinario *</label>
        <select id="fc-vet"><option>Dr. Rodríguez</option><option>Dra. Pérez</option><option>Dr. Gómez</option></select>
      </div>
      <div class="form-group"><label>Fecha *</label><input id="fc-fecha" type="date" /></div>
      <div class="form-group"><label>Hora *</label><input id="fc-hora" type="time" /></div>
      <div class="form-group full"><label>Motivo *</label><textarea id="fc-motivo" placeholder="Describe el motivo..."></textarea></div>
    </div>`,
    `<button class="btn btn-outline" onclick="closeModal()">Cancelar</button>
     <button class="btn btn-primary" onclick="guardarCita()">Guardar</button>`
  );
}

async function guardarCita() {
  const sel         = document.getElementById("fc-pac");
  const paciente    = sel.value;
  const propietario = sel.options[sel.selectedIndex].dataset.prop || "—";
  const veterinario = document.getElementById("fc-vet").value;
  const fecha       = document.getElementById("fc-fecha").value;
  const hora        = document.getElementById("fc-hora").value;
  const motivo      = document.getElementById("fc-motivo").value.trim();
  if (!fecha || !hora || !motivo) { toast("Completa todos los campos.", false); return; }
  const lista = await getAll("citas");
  if (lista.some(c => c.veterinario === veterinario && c.fecha === fecha && c.hora === hora && c.estado === "Confirmada")) {
    toast("Ese veterinario ya tiene una cita en ese horario.", false); return;
  }
  await addRecord("citas", { paciente, propietario, veterinario, fecha, hora, motivo, estado: "Confirmada" });
  closeModal();
  toast("Cita programada correctamente.");
  await citas();
}

async function cancelarCita(id) {
  if (!confirm("¿Cancelar esta cita?")) return;
  const lista = await getAll("citas");
  const c = lista.find(x => x.id === id);
  if (c) { c.estado = "Cancelada"; await updateRecord("citas", c); }
  toast("Cita cancelada.");
  await citas();
}

// ── Tratamientos ──────────────────────────────────────────────────
async function tratamientos() {
  const lista = await getAll("tratamientos");
  const badge = e => e === "Activo" ? "badge-blue" : "badge-gray";
  document.getElementById("content").innerHTML = `
  <div class="section-header">
    <h2>Tratamientos</h2>
    <button class="btn btn-primary" onclick="abrirFormTratamiento()">+ Nuevo Tratamiento</button>
  </div>
  <div class="table-wrap"><table>
    <thead><tr><th>#</th><th>Paciente</th><th>Medicamento</th><th>Dosis</th><th>Inicio</th><th>Duración</th><th>Estado</th><th>Acciones</th></tr></thead>
    <tbody>
      ${lista.length === 0
        ? emptyRow(8, "No hay tratamientos registrados. Haz clic en \"+ Nuevo Tratamiento\" para agregar uno.")
        : lista.map(t => `
        <tr>
          <td>${t.id}</td>
          <td><strong>${t.paciente}</strong></td>
          <td>${t.medicamento}</td>
          <td>${t.dosis}</td>
          <td>${t.inicio}</td>
          <td>${t.duracion} días</td>
          <td><span class="badge ${badge(t.estado)}">${t.estado}</span></td>
          <td><button class="btn btn-danger btn-sm" onclick="eliminar('tratamientos',${t.id},'tratamientos')">Eliminar</button></td>
        </tr>`).join("")}
    </tbody>
  </table></div>`;
}

async function abrirFormTratamiento() {
  const pacs = await getAll("pacientes");
  if (pacs.length === 0) { toast("Primero registra un paciente.", false); return; }
  openModal("Registrar Tratamiento", `
    <div class="form-grid">
      <div class="form-group"><label>Paciente *</label>
        <select id="ft-pac">${pacs.map(p => `<option>${p.nombre}</option>`).join("")}</select>
      </div>
      <div class="form-group"><label>Medicamento / Procedimiento *</label><input id="ft-med" type="text" placeholder="Ej. Amoxicilina 250mg" /></div>
      <div class="form-group"><label>Dosis *</label><input id="ft-dosis" type="text" placeholder="Ej. 1 comprimido cada 12h" /></div>
      <div class="form-group"><label>Fecha de inicio *</label><input id="ft-inicio" type="date" /></div>
      <div class="form-group full"><label>Duración (días) *</label><input id="ft-dur" type="number" min="1" placeholder="Ej. 10" /></div>
    </div>`,
    `<button class="btn btn-outline" onclick="closeModal()">Cancelar</button>
     <button class="btn btn-primary" onclick="guardarTratamiento()">Guardar</button>`
  );
}

async function guardarTratamiento() {
  const paciente    = document.getElementById("ft-pac").value;
  const medicamento = document.getElementById("ft-med").value.trim();
  const dosis       = document.getElementById("ft-dosis").value.trim();
  const inicio      = document.getElementById("ft-inicio").value;
  const duracion    = parseInt(document.getElementById("ft-dur").value);
  if (!medicamento || !dosis || !inicio || !duracion || duracion < 1) { toast("Completa todos los campos. Duración debe ser ≥ 1.", false); return; }
  await addRecord("tratamientos", { paciente, medicamento, dosis, inicio, duracion, estado: "Activo" });
  closeModal();
  toast("Tratamiento registrado.");
  await tratamientos();
}

// ── Eliminar genérico ─────────────────────────────────────────────
async function eliminar(store, id, page) {
  if (!confirm("¿Eliminar este registro?")) return;
  await deleteRecord(store, id);
  toast("Registro eliminado.");
  await navigate(page);
}

// ── Clientes registrados ──────────────────────────────────────────
async function clientes() {
  const lista = await getAll("clientes");
  document.getElementById("content").innerHTML = `
  <div class="section-header">
    <h2>Clientes Registrados</h2>
    <span style="font-size:12px;color:var(--text-muted);font-weight:500">
      ${lista.length} cliente${lista.length !== 1 ? "s" : ""} en el sistema
    </span>
  </div>
  <div class="table-wrap"><table>
    <thead>
      <tr>
        <th>#</th>
        <th>Nombre</th>
        <th>Usuario</th>
        <th>Correo</th>
        <th>Teléfono</th>
        <th>Dirección</th>
        <th>Fecha registro</th>
        <th>Acciones</th>
      </tr>
    </thead>
    <tbody>
      ${lista.length === 0
        ? `<tr><td colspan="8" style="text-align:center;color:rgba(255,255,255,.3);padding:48px;font-size:13px">
             <div style="font-size:36px;margin-bottom:12px">👥</div>
             Aún no hay clientes registrados.<br/>
             <span style="font-size:12px">Los clientes se registran desde la portada.</span>
           </td></tr>`
        : lista.map(c => `
        <tr>
          <td>${c.id}</td>
          <td><strong>${c.nombre}</strong></td>
          <td><span class="badge badge-blue">${c.usuario}</span></td>
          <td>${c.email}</td>
          <td>${c.telefono}</td>
          <td>${c.direccion}</td>
          <td>${c.fechaRegistro || "—"}</td>
          <td>
            <button class="btn btn-danger btn-sm" onclick="eliminarCliente(${c.id})">Eliminar</button>
          </td>
        </tr>`).join("")}
    </tbody>
  </table></div>`;
}

async function eliminarCliente(id) {
  if (!confirm("¿Eliminar este cliente? Perderá acceso al sistema.")) return;
  await deleteRecord("clientes", id);
  toast("Cliente eliminado.");
  await clientes();
}

// ── Init ──────────────────────────────────────────────────────────
initDB().then(() => navigate("dashboard"));
