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
const li = (text) => {
  const item = document.createElement("li");
  const span = document.createElement("span"); span.textContent = text;   // textContent: no HTML injection
  item.append(span);
  return item;
};

const when = (slot) => slot
  ? `${new Date(slot.start_time).toLocaleString([], { dateStyle: "medium", timeStyle: "short" })} – ${slot.location}`
  : "slot removed";
const button = (label, onClick) => {
  const b = document.createElement("button"); b.textContent = label; b.onclick = onClick; return b;
};
const act = (promise) => promise.then(refresh).catch((e) => say(e.message));

async function refresh() {
  const signedIn = Boolean(token);
  $("auth").hidden = signedIn; $("logout").hidden = !signedIn;
  ["slots", "bookings", "notes"].forEach((s) => ($(s).hidden = !signedIn));
  if (!signedIn) return;
  const { role, sub } = claims();
  $("who").textContent = `User ${sub} (${role})`;
  $("staff").hidden = role !== "staff";
  $("bookings-title").textContent = role === "staff" ? "Bookings on my slots" : "My bookings";
  // available=false returns every slot, so bookings can show their time and place.
  const [free, all, bookings, notes] = await Promise.all([
    api("/api/slots"), api("/api/slots?available=false"), api("/api/bookings"), api("/api/notifications")]);
  const slotById = Object.fromEntries(all.map((s) => [s.id, s]));

  $("slot-list").replaceChildren(...free.map((s) => {
    const item = li(when(s));
    if (role === "student") item.append(button("Book", () =>
      act(api("/api/bookings", { method: "POST", body: JSON.stringify({ slot_id: s.id }) }))));
    if (role === "staff" && String(s.staff_id) === sub) item.append(button("Withdraw", () =>
      act(api(`/api/slots/${s.id}`, { method: "DELETE" }))));
    return item;
  }));

  $("booking-list").replaceChildren(...bookings.map((b) => {
    const item = li(`#${b.id} · ${when(slotById[b.slot_id])} · ${b.status}${b.notes ? " · “" + b.notes + "”" : ""}`);
    item.dataset.status = b.status;
    if (b.status === "confirmed" && role === "student") {
      // Reschedule: pick another free slot (PUT), or cancel (DELETE).
      const pick = document.createElement("select");
      pick.append(new Option("Move to…", ""), ...free.map((s) => new Option(when(s), s.id)));
      pick.onchange = () => pick.value && act(api(`/api/bookings/${b.id}`,
        { method: "PUT", body: JSON.stringify({ slot_id: Number(pick.value) }) }));
      item.append(pick, button("Cancel", () => act(api(`/api/bookings/${b.id}`, { method: "DELETE" }))));
    }
    if (b.status === "confirmed" && role === "staff") {
      const setStatus = (status) => act(api(`/api/bookings/${b.id}/status`,
        { method: "PATCH", body: JSON.stringify({ status }) }));
      item.append(button("Completed", () => setStatus("completed")), button("No-show", () => setStatus("no_show")));
    }
    return item;
  }));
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
