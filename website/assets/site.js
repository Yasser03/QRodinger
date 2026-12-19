/* QRödinger site script: shared header/footer, the price catalogue (one
   source for the pricing table, the quote builder and the order form),
   and the Verify page. No framework, no build step. */
{
// ---- configuration: fill these in before going live -------------------
const CONFIG = {
  draft: false,                // true shows the "draft prices" banner (prices approved 18 Dec 2026)
  formEndpoint: "",            // e.g. a Formspree/Tally/Worker URL; empty = copy-text fallback
  contactEmail: "",            // shown when set
  orderChannel: "the iTransformly Academy Facebook Page",
  studioUrl: "",               // the in-browser studio (photo never leaves the device)
  currency: "GBP",
};

// ---- catalogue ----------------------------------------------------------
// unit: price per item; min: minimum quantity; setup: one-off fee;
// from: true when the price is a starting point that a quote refines.
const CAT = [
  {id:"digital", line:"portraits", name:"Digital commission", unit:49,
   blurb:"Your chosen style made from your photo, name or date: four colourways to preview, keep your favourite in full resolution."},
  {id:"framed", line:"portraits", name:"Framed print", unit:99,
   blurb:"The digital commission plus your chosen piece printed and framed."},
  {id:"journey", line:"portraits", name:"Full Journey", unit:149,
   blurb:"All eight styles made from you, six Revival States stills with phase portraits, and a Vault for the original photo."},
  {id:"heirloom", line:"portraits", name:"Vault Heirloom Edition", unit:139,
   blurb:"Framed print, printed certificate with its fingerprint code, the sealed Vault file and an opening guide."},
  {id:"gift10", line:"portraits", name:"Corporate gifts (10+ portraits)", unit:39, min:10,
   blurb:"Digital commissions for a team or clients, invoiced together."},
  {id:"card", line:"business", name:"Quantum business card", unit:39,
   blurb:"Your contact QR painted by its own wavefunction, in your brand colour. PNG plus print-ready SVG and a fingerprint certificate."},
  {id:"team", line:"business", name:"Team cards", unit:15, min:10, setup:150,
   blurb:"One verified code per person from your staff list, consistent brand colour, manifest of every card's fingerprint."},
  {id:"brand", line:"business", name:"Campaign or packaging QR", unit:350,
   blurb:"One destination, three colourways, vector artwork for print, and a scan-test report across modulation depths."},
  {id:"event", line:"business", name:"Live eigenportrait station (per day)", unit:1500, from:true,
   blurb:"On-site generation at your conference or launch: every guest leaves with their own verified code. Prints quoted separately."},
  {id:"workshop", line:"science", name:"Outreach workshop (half day)", unit:450,
   blurb:"Schrödinger's equation through art for up to 30 students or visitors; every participant makes a registered piece."},
  {id:"exhibit", line:"science", name:"Exhibition licence", unit:1200, from:true,
   blurb:"Print set of a registered collection with wall texts on the physics, for a museum, library or department."},
];
const ADDONS = [
  {id:"video", name:"Video of your piece (loop or reveal)", unit:20, for:["digital","framed","journey"]},
  {id:"vault", name:"Vault for the original photo", unit:25, for:["digital","framed"]},
  {id:"rush", name:"Rush (48 hours)", pct:25, for:["digital","framed","journey","card","team","brand"]},
];
const money = n => new Intl.NumberFormat("en-GB",{style:"currency",currency:CONFIG.currency,maximumFractionDigits:0}).format(n);
const $ = s => document.querySelector(s);
const esc = s => String(s).replace(/[&<>"']/g, c => ({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));
const store = {get(k){try{return JSON.parse(sessionStorage.getItem(k))}catch{return null}},
               set(k,v){try{sessionStorage.setItem(k,JSON.stringify(v))}catch{}}};

// ---- header and footer --------------------------------------------------
const PAGES = [["index.html","Home"],["styles.html","Styles"],["portraits.html","Portraits"],["business.html","Business & events"],
  ["science.html","The science"],["pricing.html","Pricing"],["verify.html","Verify"]];
const here = location.pathname.split("/").pop() || "index.html";
const head = document.createElement("header");
head.className = "top";
head.innerHTML = (CONFIG.draft ? `<div class="draft">Draft site: prices and policies are proposals awaiting approval.</div>` : "") +
  `<div class="in"><a class="brand" href="index.html">QRödinger</a><nav class="nav" aria-label="Main">` +
  PAGES.map(([h,t]) => `<a href="${h}"${h===here?' aria-current="page"':""}>${t}</a>`).join("") +
  `</nav><a class="btn" href="order.html">Start an order</a></div>`;
document.body.prepend(head);
const foot = document.createElement("footer");
foot.className = "band foot";
foot.innerHTML = `<div class="in"><div>QRödinger: art and QR codes computed from solutions of Schrödinger's equation.<br>
Classical computer simulations; no quantum hardware is involved.</div>
<div><a href="privacy.html">Privacy</a> · <a href="verify.html">Verify a piece</a> · <a href="vault-format.html">Vault format</a><br>
© 2026 Yasser Mustafa. All rights reserved.</div></div>`;
document.body.append(foot);

// ---- pricing table --------------------------------------------------------
const LINES = {portraits:"Portraits and keepsakes", business:"Business, brands and events", science:"Science and education"};
for (const el of document.querySelectorAll("[data-prices]")) {
  const line = el.dataset.prices;
  const rows = CAT.filter(c => !line || c.line === line);
  el.innerHTML = `<div class="scroll"><table class="stack"><thead><tr><th>Service</th><th>What you get</th><th>Price</th></tr></thead><tbody>` +
    rows.map(c => `<tr><td><b>${c.name}</b>${line ? "" : `<br><span class="mute small">${LINES[c.line]}</span>`}</td><td>${c.blurb}</td><td class="p">${c.from?"from ":""}${money(c.unit)}${c.min?` each, min ${c.min}`:""}${c.setup?` + ${money(c.setup)} setup`:""}</td></tr>`).join("") +
    `</tbody></table></div>`;
}

// ---- quote builder -------------------------------------------------------
const qf = $("#quote-form");
if (qf) {
  const svc = $("#q-svc"), qty = $("#q-qty"), box = $("#q-addons"), out = $("#q-out");
  svc.innerHTML = Object.entries(LINES).map(([k,t]) => `<optgroup label="${t}">` +
    CAT.filter(c => c.line === k).map(c => `<option value="${c.id}">${c.name}</option>`).join("") + `</optgroup>`).join("");
  const saved = store.get("qr-quote");
  if (saved) { svc.value = saved.svc; qty.value = saved.qty; }
  const calc = () => {
    const c = CAT.find(x => x.id === svc.value);
    const n = Math.max(c.min || 1, parseInt(qty.value, 10) || 1);
    const prevAddons = new Set([...box.querySelectorAll("input:checked")].map(i => i.value).concat(saved?.addons || []));
    const avail = ADDONS.filter(a => a.for.includes(c.id));
    if (box.dataset.for !== c.id) {
      box.innerHTML = avail.map(a => `<label class="check"><input type="checkbox" id="q-a-${a.id}" value="${a.id}"${prevAddons.has(a.id)?" checked":""}> ${a.name} (${a.pct?`+${a.pct}%`:`+${money(a.unit)} each`})</label>`).join("") || `<p class="mute small">No add-ons for this service.</p>`;
      box.dataset.for = c.id;
    }
    const chosen = avail.filter(a => box.querySelector(`#q-a-${a.id}`)?.checked);
    let base = c.unit * n + (c.setup || 0);
    const lines = [[`${c.name} × ${n}`, c.unit * n]];
    if (c.setup) lines.push(["Setup", c.setup]);
    for (const a of chosen.filter(a => a.unit)) { lines.push([`${a.name} × ${n}`, a.unit * n]); base += a.unit * n; }
    for (const a of chosen.filter(a => a.pct)) { const x = Math.round(base * a.pct / 100); lines.push([a.name, x]); base += x; }
    out.innerHTML = `<table>${lines.map(([t,v]) => `<tr><td>${t}</td><td class="p">${money(v)}</td></tr>`).join("")}
      <tr><td><b>Estimate</b></td><td class="p big" style="font-size:32px">${c.from?"from ":""}${money(base)}</td></tr></table>
      <p class="mute small">${c.min && n === c.min && parseInt(qty.value,10) < c.min ? `Minimum ${c.min}. ` : ""}${c.line === "portraits" ? "Pay after preview: you pay only once you have seen your pieces." : "Invoiced on delivery or by the agreed schedule."}${c.from ? " Final price depends on dates, travel and print runs." : ""}</p>`;
    store.set("qr-quote", {svc:c.id, qty:n, addons:chosen.map(a => a.id), total:base, name:c.name, from:!!c.from});
  };
  qf.addEventListener("input", calc);
  qf.addEventListener("change", calc);
  calc();
}

// ---- order form ------------------------------------------------------------
const of = $("#order-form");
if (of) {
  const q = store.get("qr-quote");
  if (q) $("#o-quote").value = `${q.name} × ${q.qty}${q.addons.length ? " + " + q.addons.join(", ") : ""}: estimate ${q.from?"from ":""}${money(q.total)}`;
  if (CONFIG.contactEmail) $("#o-contact").textContent = CONFIG.contactEmail;
  of.addEventListener("submit", async e => {
    e.preventDefault();
    const data = Object.fromEntries(new FormData(of));
    const res = $("#o-result");
    if (CONFIG.formEndpoint) {
      try {
        const r = await fetch(CONFIG.formEndpoint, {method:"POST", headers:{Accept:"application/json"}, body:new FormData(of)});
        if (!r.ok) throw new Error(r.status);
        res.innerHTML = `<p class="ok">Thank you. Your request is in; you will receive a private upload link and confirmation within one working day.</p>`;
        of.reset();
        return;
      } catch { /* fall through to the copy fallback */ }
    }
    const text = Object.entries(data).filter(([,v]) => v).map(([k,v]) => `${k}: ${v}`).join("\n");
    res.innerHTML = `<p>Online sending is not switched on yet. Copy this request and send it to ${esc(CONFIG.contactEmail || CONFIG.orderChannel)}:</p>
      <textarea id="o-copytext" readonly rows="8">${esc(text)}</textarea><p><button class="btn ghost" type="button" id="o-copy">Copy request</button></p>`;
    $("#o-copy").addEventListener("click", async () => {
      try { await navigator.clipboard.writeText(text); $("#o-copy").textContent = "Copied"; }
      catch { $("#o-copytext").select(); }
    });
  });
}

// ---- verify page -----------------------------------------------------------
const vlist = $("#v-list");
if (vlist) {
  let R = [];
  const card = r => `<div class="card"><b>${esc(r.id)}: ${esc(r.title)}</b><br><span class="mute small">${esc(r.collection)} · ${esc(r.detail)}</span><br>
    Family: ${esc(r.family)}${r.bound ? ` · ${esc(r.bound)} bound states` : ""}${r.energies.length ? `<br>E = <code>${r.energies.map(e => Number(e).toFixed(4)).join(", ")}</code> GeV` : ""}<br>Registry fingerprint: <code>${esc(r.fingerprint)}</code></div>`;
  const render = () => { const s = $("#v-search").value.toLowerCase();
    vlist.innerHTML = R.filter(r => JSON.stringify(r).toLowerCase().includes(s)).map(card).join("") || "<p>No match.</p>"; };
  const verify = () => {
    const raw = $("#v-q").value.trim();
    const nums = (raw.match(/\d+\.\d+/g) || []).map(Number);
    const fp = raw.replace(/[^0-9a-f]/gi, "").toUpperCase();
    const hit = R.find(r => (r.energies.length && r.energies.length === nums.length && r.energies.every((e,i) => Math.abs(e - nums[i]) < 5e-5)) || (fp.length === 12 && r.fingerprint === fp));
    $("#v-result").innerHTML = !raw ? "" : hit ? `<p class="ok">Registered QRödinger piece</p>${card(hit)}` : `<p class="bad">No registered piece matches.</p>`;
  };
  // Deep link: verify.html#ES-003 opens that piece's record (printed
  // certificates and registry records link here).
  const showHash = () => {
    const id = decodeURIComponent(location.hash.slice(1));
    const hit = R.find(r => r.id.toLowerCase() === id.toLowerCase());
    if (!hit) return;
    $("#v-search").value = hit.id;
    render();
    $("#v-result").innerHTML = `<p class="ok">Registered QRödinger piece</p>${card(hit)}`;
  };
  fetch("data/registry.json").then(r => r.json()).then(d => { R = d.records; $("#v-count").textContent = R.length; render(); verify(); showHash(); })
    .catch(() => { vlist.innerHTML = `<p class="bad">The registry could not be loaded.</p>`; });
  $("#v-search").addEventListener("input", render);
  addEventListener("hashchange", showHash);
  $("#v-q").addEventListener("input", verify);

  // Drop a QRödinger code: decode it in the browser (ZXing WASM), then derive the
  // physical system from its payload exactly as qrodinger.spectrum does.
  const drop = $("#v-drop"), file = $("#v-file"), dres = $("#v-decoded");
  const derive = async text => {
    const d = new Uint8Array(await crypto.subtle.digest("SHA-256", new TextEncoder().encode(text)));
    const u = i => (d[i] * 256 + d[i + 1]) / 65535;
    return {hex:[...d].map(b => b.toString(16).padStart(2,"0")).join(""), alpha:0.30 + 0.40*u(0), b:0.10 + 0.15*u(2), m:1 + 4*u(4)};
  };
  const handle = async f => {
    if (!f) return;
    // ZXing (WebAssembly): the decoder family many phone scanners use. It
    // reads every registered QRödinger piece; jsQR does not.
    if (!window.ZXingWASM) { dres.innerHTML = `<p class="bad">The decoder did not load; check your connection.</p>`; return; }
    dres.innerHTML = `<p class="mute">Decoding…</p>`;
    let found;
    try { found = (await window.ZXingWASM.readBarcodesFromImageFile(f, {formats:["QRCode"], tryHarder:true}))[0]; }
    catch { found = null; }
    if (!found || !found.text) { dres.innerHTML = `<p class="bad">No QR code found in that image.</p>`; return; }
    const res = {data: found.text};
    const p = await derive(res.data);
    dres.innerHTML = `<div class="card"><b>Decoded payload</b><pre class="scroll small">${esc(res.data)}</pre>
      SHA-256 <code>${p.hex}</code><br>Cornell system: α = <b>${p.alpha.toFixed(4)}</b>, b = <b>${p.b.toFixed(4)}</b>, m₁ = m₂ = <b>${p.m.toFixed(4)}</b>
      <p class="mute small" style="margin-top:10px">Change one character of the payload and every number above changes. Solving this system (PipeSchrod, 200-point FGH grid) gives the energies printed on the piece's certificate.</p></div>`;
  };
  drop.addEventListener("click", () => file.click());
  drop.addEventListener("keydown", e => { if (e.key === "Enter" || e.key === " ") { e.preventDefault(); file.click(); } });
  drop.addEventListener("dragover", e => { e.preventDefault(); drop.classList.add("on"); });
  drop.addEventListener("dragleave", () => drop.classList.remove("on"));
  drop.addEventListener("drop", e => { e.preventDefault(); drop.classList.remove("on"); handle(e.dataTransfer.files[0]); });
  file.addEventListener("change", () => handle(file.files[0]));
  for (const b of document.querySelectorAll("[data-sample]")) b.addEventListener("click", async () => handle(await (await fetch(b.dataset.sample)).blob()));
}

// ---- studio link -----------------------------------------------------------
for (const a of document.querySelectorAll("[data-studio]")) {
  if (CONFIG.studioUrl) a.href = CONFIG.studioUrl; else a.remove();
}
}
