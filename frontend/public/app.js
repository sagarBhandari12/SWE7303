// Minimal vanilla-JS client. All calls use relative /api/* URLs, which the ALB
// (AWS) or the gateway container (local) routes to the owning microservice.
const $ = (id) => document.getElementById(id);
let token = sessionStorage.getItem("token");

async function api(path, options = {}) {
  const headers = { "Content-Type": "application/json" };
  if (token) headers.Authorization = `Bearer ${token}`;
  const res = await fetch(path, { ...options, headers });
  if (!res.ok) throw new Error((await res.json().catch(() => ({}))).detail || res.statusText);
  return res.status === 204 ? null : res.json();
}
// JWT payloads are base64url-encoded; convert to standard base64 before atob().
const claims = () => JSON.parse(atob(token.split(".")[1].replace(/-/g, "+").replace(/_/g, "/")));
const say = (msg) => { $("status").textContent = msg; };
const li = (text, label, onClick) => {
  const item = document.createElement("li");
  item.textContent = text;
  if (label) { const b = document.createElement("button"); b.textContent = label; b.onclick = onClick; item.append(b); }
  return item;
};

async function refresh() {
  const signedIn = Boolean(token);
  $("auth").hidden = signedIn; $("logout").hidden = !signedIn;
  ["slots", "bookings", "notes"].forEach((s) => ($(s).hidden = !signedIn));
  if (!signedIn) return;
  const { role, sub } = claims();
  $("who").textContent = `User ${sub} (${role})`;
  $("staff").hidden = role !== "staff";
  const [slots, bookings, notes] = await Promise.all([
    api("/api/slots"), api("/api/bookings"), api("/api/notifications")]);
  $("slot-list").replaceChildren(...slots.map((s) => li(
    `${new Date(s.start_time).toLocaleString()} – ${s.location}`,
    role === "student" ? "Book" : null,
    () => api("/api/bookings", { method: "POST", body: JSON.stringify({ slot_id: s.id }) })
      .then(refresh).catch((e) => say(e.message)))));
  $("booking-list").replaceChildren(...bookings.map((b) => li(
    `Booking ${b.id} · slot ${b.slot_id} · ${b.status}`,
    b.status === "confirmed" && role === "student" ? "Cancel" : null,
    () => api(`/api/bookings/${b.id}`, { method: "DELETE" }).then(refresh).catch((e) => say(e.message)))));
  $("note-list").replaceChildren(...notes.map((n) => li(n.message)));
}

$("login-form").addEventListener("submit", async (event) => {
  event.preventDefault();
  const data = Object.fromEntries(new FormData(event.target));
  try {
    if (event.submitter.dataset.action === "register") {
      await api("/api/users", { method: "POST", body: JSON.stringify(data) });
    }
    token = (await api("/api/auth/login", { method: "POST",
      body: JSON.stringify({ email: data.email, password: data.password }) })).access_token;
    sessionStorage.setItem("token", token); say(""); refresh();
  } catch (e) { say(e.message); }
});
$("slot-form").addEventListener("submit", async (event) => {
  event.preventDefault();
  const d = Object.fromEntries(new FormData(event.target));
  const iso = (v) => new Date(v).toISOString();
  try {
    await api("/api/slots", { method: "POST", body: JSON.stringify(
      { start_time: iso(d.start_time), end_time: iso(d.end_time), location: d.location }) });
    event.target.reset(); refresh();
  } catch (e) { say(e.message); }
});
$("logout").onclick = () => { token = null; sessionStorage.removeItem("token"); refresh(); };
refresh().catch((e) => say(e.message));
