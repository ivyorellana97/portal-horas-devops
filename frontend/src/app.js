// Frontend del portal de horas medicas.
// Consume la API mediante el proxy /api/ de Nginx (misma URL de origen).

const state = {
  appointments: [],
  specialties: [],
  selected: "Todas",
};

const els = {
  status: document.getElementById("status"),
  statusText: document.querySelector("#status .status__text"),
  portalName: document.getElementById("portal-name"),
  specialties: document.getElementById("specialties"),
  onlyAvailable: document.getElementById("only-available"),
  summary: document.getElementById("summary"),
  tbody: document.getElementById("appointments"),
  apiVersion: document.getElementById("api-version"),
};

// ---- Estado del servicio ----
async function checkHealth() {
  try {
    const res = await fetch("/api/health", { cache: "no-store" });
    if (!res.ok) throw new Error(`HTTP ${res.status}`);
    const data = await res.json();
    els.status.className = "status status--ok";
    els.statusText.textContent = "Servicio operativo";
    els.apiVersion.textContent = `API v${data.version}`;
  } catch (err) {
    els.status.className = "status status--error";
    els.statusText.textContent = "Servicio no disponible";
    console.error("Fallo en /api/health:", err);
  }
}

// ---- Horarios ----
async function loadAppointments() {
  try {
    const res = await fetch("/api/appointments", { cache: "no-store" });
    if (!res.ok) throw new Error(`HTTP ${res.status}`);
    const data = await res.json();
    state.appointments = data.appointments;
    state.specialties = data.specialties;
    els.portalName.textContent = data.portal;
    renderSpecialties();
    renderTable();
  } catch (err) {
    showTableMessage("No fue posible cargar los horarios. Intente nuevamente más tarde.");
    console.error("Fallo en /api/appointments:", err);
  }
}

function renderSpecialties() {
  els.specialties.replaceChildren();
  ["Todas", ...state.specialties].forEach((name) => {
    const btn = document.createElement("button");
    btn.type = "button";
    btn.className = "chip" + (name === state.selected ? " chip--active" : "");
    btn.textContent = name;
    btn.addEventListener("click", () => {
      state.selected = name;
      renderSpecialties();
      renderTable();
    });
    els.specialties.appendChild(btn);
  });
}

function renderTable() {
  const rows = state.appointments.filter((a) => {
    const bySpecialty = state.selected === "Todas" || a.specialty === state.selected;
    const byStatus = !els.onlyAvailable.checked || a.status === "disponible";
    return bySpecialty && byStatus;
  });

  els.summary.textContent = `${rows.length} horario(s) · Especialidad: ${state.selected}`;

  if (rows.length === 0) {
    showTableMessage("No hay horarios para el filtro seleccionado.");
    return;
  }

  els.tbody.replaceChildren(
    ...rows.map((a) => {
      const tr = document.createElement("tr");
      [a.specialty, a.center, formatDate(a.date), a.time].forEach((value) => {
        const td = document.createElement("td");
        td.textContent = value;
        tr.appendChild(td);
      });
      const tdStatus = document.createElement("td");
      const badge = document.createElement("span");
      badge.className = `badge badge--${a.status}`;
      badge.textContent = a.status;
      tdStatus.appendChild(badge);
      tr.appendChild(tdStatus);
      return tr;
    })
  );
}

function showTableMessage(message) {
  const tr = document.createElement("tr");
  const td = document.createElement("td");
  td.colSpan = 5;
  td.className = "table__empty";
  td.textContent = message;
  tr.appendChild(td);
  els.tbody.replaceChildren(tr);
}

function formatDate(iso) {
  const [y, m, d] = iso.split("-");
  return `${d}-${m}-${y}`;
}

els.onlyAvailable.addEventListener("change", renderTable);

checkHealth();
loadAppointments();
setInterval(checkHealth, 30000);
