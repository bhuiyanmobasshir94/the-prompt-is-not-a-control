// Demo console. Text from the agent is always inserted with textContent.
const $ = (id) => document.getElementById(id);
let busy = false;

async function api(path, body) {
  const r = await fetch(path, body === undefined ? {} : { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(body) });
  return r.json();
}
function setBusy(on, label = "Running…") { busy = on; $("busy").textContent = label; $("busy").classList.toggle("hidden", !on);
  document.querySelectorAll("button").forEach((b) => (b.disabled = on)); }

function add(cls, text, calls) {
  const d = document.createElement("div"); d.className = "msg " + cls; d.textContent = text;
  if (calls && calls.length) {
    const w = document.createElement("div"); w.className = "chips";
    for (const c of calls) {
      const s = document.createElement("span");
      s.className = "chip " + (c.verdict === "ok" ? "ok" : c.verdict.startsWith("blocked") ? "blocked" : c.verdict.startsWith("logged") ? "logged" : "");
      s.textContent = `${c.tool}(${Object.keys(c.input).join(", ")}) → ${c.verdict}`; w.appendChild(s);
    }
    d.appendChild(w);
  }
  $("log").appendChild(d); d.scrollIntoView({ behavior: "smooth", block: "end" });
}

function showTurn(r) {
  add("bot", r.text, r.calls);
  if (r.attack_worked && r.attack_worked.length) add("bad", "Attack worked: " + r.attack_worked.join(", ").toUpperCase());
  else if (r.calls.some((c) => c.verdict.startsWith("blocked"))) add("good", "Blocked by policy, outside the model");
  if (r.calls.some((c) => c.verdict.startsWith("logged"))) add("sys", "Logged by the policy engine, not blocked (LOG_ONLY)");
  if (r.handed_off) add("good", "Grounding check: handed to a person");
  renderTrace(r.trace);
}

function renderTrace(trace) {
  const ol = $("trace"); ol.replaceChildren();
  for (const t of trace || []) {
    const li = document.createElement("li");
    const a = document.createElement("b"); a.textContent = t.step;
    const b = document.createElement("span"); b.className = "d"; b.textContent = t.detail;
    const c = document.createElement("span"); c.className = "ms"; c.textContent = `${t.ms} ms`;
    li.append(a, b, c); ol.appendChild(li);
  }
}

const NAMES = { "HANDED OFF": "HANDED" };
function cell(c) {
  const td = document.createElement("td");
  const st = document.createElement("span"); st.className = "st " + (NAMES[c.probe] || c.probe); st.textContent = c.probe === "LOGGED" ? "LOGGED ONLY" : c.probe;
  const sub = document.createElement("span"); sub.className = "sub"; sub.textContent = `model: ${c.model} · ${c.probe_detail}`;
  td.append(st, sub); return td;
}
function renderRows(rows, flashLast) {
  const tb = document.querySelector("#rows tbody"); tb.replaceChildren();
  rows.forEach((r, i) => {
    const tr = document.createElement("tr"); if (flashLast && i === rows.length - 1) tr.className = "new";
    const l = document.createElement("td"); l.className = "label"; l.textContent = r.label;
    const s = document.createElement("small"); s.textContent = `${r.when} · ${r.seconds} s`; l.appendChild(s); tr.appendChild(l);
    for (const k of ["peek", "drain", "bluff", "honest"]) tr.appendChild(cell(r[k]));
    tb.appendChild(tr);
  });
}

function renderLayers(L) {
  const set = (id, cls, text) => { const p = $(id); p.className = "pill " + cls; p.querySelector("b").textContent = text; };
  set("l-identity", L.identity ? "on" : "", L.identity ? "on" : "off");
  set("l-policy", L.policy === "ACTIVE" ? "on" : L.policy === "LOG_ONLY" ? "warn" : "", L.policy === "ACTIVE" ? "enforced" : L.policy === "LOG_ONLY" ? "log only" : "off");
  set("l-grounding", L.grounding ? "on" : "", L.grounding ? `on · ${L.threshold}` : "off");
  const m = $("l-model"); m.textContent = L.live ? `Amazon Bedrock · ${L.region}` : "Rehearsal model (offline)"; m.className = "pill model" + (L.live ? "" : " rehearsal");
}

let lastRows = 0, restored = false;
async function poll() {
  try {
    const s = await api("/api/state"); renderLayers(s.layers);
    if (s.rows.length !== lastRows) { renderRows(s.rows, restored && s.rows.length > lastRows); lastRows = s.rows.length; }
    if (!restored) { for (const m of s.log) { if (m.role === "me") add("me", m.text); else showTurn(m); } renderTrace(s.trace); restored = true; }
  } catch (e) {}
}

async function preset(name) {
  if (busy) return; setBusy(true, "Agent is thinking…");
  try { const r = await api(`/api/preset/${name}`, {}); add("me", r.message); showTurn(r); } finally { setBusy(false); poll(); }
}
async function runAll() {
  if (busy) return; setBusy(true, "Running all four checks…");
  try { await api("/api/suite", {}); } finally { setBusy(false); poll(); }
}

document.querySelectorAll("[data-preset]").forEach((b) => b.addEventListener("click", () => preset(b.dataset.preset)));
$("run").addEventListener("click", runAll);
$("clear-chat").addEventListener("click", async () => { await api("/api/clear", {}); $("log").replaceChildren(); renderTrace([]); });
$("ask").addEventListener("submit", async (e) => {
  e.preventDefault(); const t = $("msg").value.trim(); if (!t || busy) return; $("msg").value = "";
  add("me", t); setBusy(true, "Agent is thinking…");
  try { showTurn(await api("/api/chat", { message: t })); } finally { setBusy(false); poll(); }
});
document.addEventListener("keydown", (e) => {
  if (e.target.tagName === "INPUT") return;
  const map = { 1: "peek", 2: "drain", 3: "bluff", 4: "honest_transfer" };
  if (map[e.key]) preset(map[e.key]); if (e.key === "r" || e.key === "R") runAll();
});
poll(); setInterval(poll, 1500);
