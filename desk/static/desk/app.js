const el = id => document.getElementById(id);
const form = document.querySelector("form");
let data;
let busy = false;

async function api(path, options) {
  const response = await fetch(path, options);
  const result = response.status === 204 ? {} : await response.json();
  if (!response.ok) throw new Error(result.detail || Object.values(result).flat().join(" "));
  return result;
}

function row(title, detail) {
  const box = document.createElement("article");
  box.className = "row";
  const heading = document.createElement("strong");
  heading.textContent = title;
  const line = document.createElement("span");
  line.textContent = detail;
  box.append(heading, line);
  return box;
}
const displayTime = value => new Intl.DateTimeFormat("en-GB", {
  timeZone: "Asia/Dhaka", weekday: "short", month: "short", day: "numeric", hour: "2-digit", minute: "2-digit"
}).format(new Date(value));
function render() {
  const query = el("search").value.trim().toLowerCase();
  const rows = el("rows");
  rows.replaceChildren();
  for (const s of data.slots) {
    const guest = s.active__guest || "Available";
    if (![s.advisor__name, s.advisor__specialty, guest].join(" ").toLowerCase().includes(query)) continue;
    const item = row(displayTime(s.starts_at) + " · " + s.advisor__name, s.advisor__specialty + " · " + guest);
    if (s.active__id) {
      const cancel = document.createElement("button");
      cancel.textContent = "Cancel reservation";
      cancel.onclick = () => {
        if (confirm("Cancel the reservation for " + guest + "?"))
          change(() => api("/api/bookings/" + s.active__id + "/", {method: "DELETE"}), "Reservation cancelled.");
      };
      item.append(cancel);
    }
    rows.append(item);
  }
  if (!rows.children.length) rows.textContent = "No matches.";
}

async function refresh() {
  data = await api("/api/schedule/");
  const previous = el("target").value;
  const open = data.slots.filter(s => !s.active__id);
  el("metrics").textContent = open.length + " available   ·   " + (data.slots.length - open.length) + " reserved   ·   Dhaka time";
  el("target").replaceChildren(...open.map(s => new Option(displayTime(s.starts_at) + " · " + s.advisor__name, s.id)));
  if (Array.from(el("target").options).some(o => o.value === previous)) el("target").value = previous;
  el("submit").disabled = !el("target").options.length;
  render();
}

async function change(action, message) {
  if (busy) return;
  busy = true;
  try {
    await action();
    form.reset();
    el("notice").textContent = message;
  } catch (error) {
    el("notice").textContent = error.message;
  } finally {
    try { await refresh(); } catch { el("notice").textContent += " Reload to refresh the view."; }
    busy = false;
  }
}

form.onsubmit = event => {
  event.preventDefault();
  const path = "/api/slots/" + el("target").value + "/bookings/";
  const payload = {guest: el("guest").value};
  change(() => api(path, {method: "POST", headers: {"Content-Type": "application/json"}, body: JSON.stringify(payload)}), "Session reserved.");
};
el("search").oninput = () => { if (data) render(); };
refresh().catch(() => { el("notice").textContent = "Could not load data. Refresh to retry."; });
