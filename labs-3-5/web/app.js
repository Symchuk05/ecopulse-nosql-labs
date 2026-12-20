const api = async (path, options = {}) => {
  const response = await fetch(path, {
    headers: { "Content-Type": "application/json" },
    ...options,
  });
  if (!response.ok) throw new Error(await response.text());
  return response.status === 204 ? null : response.json();
};

const map = L.map("map").setView([50.0087, 36.2323], 14);
L.tileLayer("https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png", {
  maxZoom: 19,
  attribution: "OpenStreetMap",
}).addTo(map);
let markers = [];

map.on("click", (event) => {
  document.getElementById("b-lat").value = event.latlng.lat.toFixed(4);
  document.getElementById("b-lon").value = event.latlng.lng.toFixed(4);
});

async function loadBuildings() {
  const buildings = await api("/api/buildings");
  const list = document.getElementById("building-list");
  list.innerHTML = "";
  markers.forEach((marker) => marker.remove());
  markers = [];

  buildings.forEach((building) => {
    const item = document.createElement("li");
    item.innerHTML = `
      <div><strong>${building.code}</strong> · ${building.name}
        <div class="meta">${building.address}, ${building.city}</div></div>
      <button class="danger" data-code="${building.code}">Видалити</button>`;
    list.appendChild(item);

    const [lon, lat] = building.location.coordinates;
    const marker = L.marker([lat, lon]).addTo(map).bindPopup(`<strong>${building.name}</strong><br>${building.address}`);
    markers.push(marker);
  });

  list.querySelectorAll("button[data-code]").forEach((button) => {
    button.addEventListener("click", async () => {
      await api(`/api/buildings/${button.dataset.code}`, { method: "DELETE" });
      await refresh();
    });
  });
}

async function loadDevices() {
  const devices = await api("/api/devices");
  const list = document.getElementById("device-list");
  list.innerHTML = "";
  devices.forEach((device) => {
    const item = document.createElement("li");
    item.innerHTML = `<div><strong>${device.serial_number}</strong>
      <div class="meta">${device.building_code} · ${device.device_type} · ${device.status}</div></div>
      <button class="danger" data-serial="${device.serial_number}">Видалити</button>`;
    list.appendChild(item);
  });
  list.querySelectorAll("button[data-serial]").forEach((button) => {
    button.addEventListener("click", async () => {
      await api(`/api/devices/${button.dataset.serial}`, { method: "DELETE" });
      await refresh();
    });
  });
}

async function loadReports() {
  const report = await api("/api/report/consumption");
  const tbody = document.querySelector("#report-table tbody");
  tbody.innerHTML = "";
  report.forEach((row) => {
    const tr = document.createElement("tr");
    tr.innerHTML = `<td>${row.building_name}</td><td>${row.total_kwh}</td><td>${row.samples}</td>`;
    tbody.appendChild(tr);
  });

  const top = await api("/api/report/top?limit=5");
  const list = document.getElementById("top-list");
  list.innerHTML = "";
  top.forEach((row) => {
    const li = document.createElement("li");
    li.innerHTML = `${row.device_serial} - <strong>${row.total_kwh}</strong> кВт·год`;
    list.appendChild(li);
  });
}

async function refresh() {
  await Promise.all([loadBuildings(), loadDevices(), loadReports()]);
}

document.getElementById("building-form").addEventListener("submit", async (event) => {
  event.preventDefault();
  await api("/api/buildings", {
    method: "POST",
    body: JSON.stringify({
      code: document.getElementById("b-code").value,
      name: document.getElementById("b-name").value,
      address: document.getElementById("b-address").value,
      city: "Харків",
      area_m2: 0,
      longitude: Number(document.getElementById("b-lon").value),
      latitude: Number(document.getElementById("b-lat").value),
    }),
  });
  event.target.reset();
  await refresh();
});

document.getElementById("device-form").addEventListener("submit", async (event) => {
  event.preventDefault();
  await api("/api/devices", {
    method: "POST",
    body: JSON.stringify({
      serial_number: document.getElementById("d-serial").value,
      building_code: document.getElementById("d-building").value,
      device_type: "meter",
      unit: "kWh",
      status: "active",
    }),
  });
  event.target.reset();
  await refresh();
});

document.getElementById("measurement-form").addEventListener("submit", async (event) => {
  event.preventDefault();
  await api("/api/measurements", {
    method: "POST",
    body: JSON.stringify({
      device_serial: document.getElementById("m-device").value,
      building_code: document.getElementById("m-building").value,
      value: Number(document.getElementById("m-value").value),
      quality_flag: "ok",
    }),
  });
  event.target.reset();
  await refresh();
});

document.getElementById("seed-btn").addEventListener("click", async () => {
  await api("/api/seed", { method: "POST" });
  await refresh();
});

refresh().catch((error) => console.error(error));
