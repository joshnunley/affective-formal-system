"""A page for running the simulation with different choices and seeing what happens.

    python3 viewer.py            then open http://localhost:8765

Standard library only. The page sends the choices to this program, which runs simulation.run_config and
sends back each step. Nothing is stored.
"""
from __future__ import annotations

import json
import sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

import simulation as S
from conditionals import PROPERTY, THINGS

PAGE = r"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Simulation of needs, perception and acts</title>
<style>
:root { color-scheme: light dark;
  --surface:#fcfcfb; --panel:#f3f2ef; --line:#dcdad4; --text:#0b0b0b; --text2:#52514e; --muted:#8a8984;
  --s1:#2a78d6; --s2:#eb6834; --s3:#1baf7a; --s4:#eda100; --s5:#e87ba4; --need:#3d3c39; }
@media (prefers-color-scheme: dark) { :root {
  --surface:#1a1a19; --panel:#242423; --line:#3a3936; --text:#f0efec; --text2:#c3c2b7; --muted:#8a8984;
  --s1:#3987e5; --s2:#d95926; --s3:#199e70; --s4:#c98500; --s5:#d55181; --need:#d6d4cc; } }
* { box-sizing: border-box; }
body { margin:0; background:var(--surface); color:var(--text); font:14px/1.45 system-ui, -apple-system, "Segoe UI", sans-serif; }
main { max-width:1180px; margin:0 auto; padding:20px 20px 60px; }
h1 { font-size:20px; margin:0 0 4px; } h2 { font-size:15px; margin:26px 0 8px; } h3 { font-size:14px; margin:0 0 6px; }
p.lead { margin:0 0 14px; color:var(--text2); max-width:80ch; }
.row { display:flex; flex-wrap:wrap; gap:10px 14px; align-items:end; }
label { display:flex; flex-direction:column; gap:3px; font-size:12px; color:var(--text2); }
select, input, button { font:inherit; color:var(--text); background:var(--surface); border:1px solid var(--line); border-radius:6px; padding:5px 8px; }
input[type=number] { width:84px; } input[type=checkbox] { width:auto; }
button { cursor:pointer; } button.primary { background:var(--text); color:var(--surface); border-color:var(--text); padding:6px 16px; }
button.small { padding:2px 8px; font-size:12px; }
.people { display:grid; grid-template-columns:repeat(auto-fit, minmax(330px, 1fr)); gap:14px; margin-top:14px; }
.card { background:var(--panel); border:1px solid var(--line); border-radius:10px; padding:12px 14px; }
.piece { display:flex; flex-wrap:wrap; gap:6px; align-items:center; margin:6px 0; }
.piece .note { flex-basis:100%; font-size:12px; color:var(--text2); }
.checks { display:flex; flex-wrap:wrap; gap:4px 12px; } .checks label { flex-direction:row; align-items:center; gap:4px; color:var(--text); font-size:13px; }
.stock { display:flex; flex-wrap:wrap; gap:6px 10px; } .stock label input { width:74px; }
.sub { font-size:12px; color:var(--text2); margin:10px 0 4px; }
.legend { display:flex; flex-wrap:wrap; gap:6px 16px; font-size:12.5px; color:var(--text2); margin:6px 0 8px; }
.legend span.k { display:inline-flex; align-items:center; gap:6px; }
.mark { display:inline-flex; width:16px; height:16px; border-radius:4px; align-items:center; justify-content:center; font-size:10.5px; font-weight:600; color:#fff; }
.scroll { overflow-x:auto; border:1px solid var(--line); border-radius:10px; background:var(--surface); }
svg text { fill:var(--text2); font-size:11.5px; }
#tip { position:fixed; pointer-events:none; background:var(--text); color:var(--surface); padding:6px 9px; border-radius:6px; font-size:12px; max-width:340px; display:none; z-index:5; white-space:pre-line; }
#detail { margin-top:10px; } #detail .who { font-weight:600; margin-top:8px; } #detail ul { margin:2px 0 6px 18px; padding:0; } #detail li { margin:2px 0; }
#detail .lab { color:var(--text2); font-size:12px; margin-top:4px; }
table { border-collapse:collapse; width:100%; font-size:13px; } th, td { text-align:left; padding:5px 10px 5px 0; border-bottom:1px solid var(--line); vertical-align:top; }
th { color:var(--text2); font-weight:500; }
details { margin:6px 0; } details summary { cursor:pointer; color:var(--text2); } details li { margin:3px 0; }
.note2 { color:var(--text2); font-size:12.5px; max-width:90ch; }
</style></head><body><main>
<h1>Simulation of needs, perception and acts</h1>
<p class="lead">Two people. Each has a body whose needs come and go, and a network of implications. The senses deliver the other's acts, the network gives acts, and the acts change a small world. This is a first draft of a candidate framework. What happens follows from how each network is written.</p>

<div class="row">
  <label>Start from<select id="preset"></select></label>
  <label>Steps<input id="steps" type="number" min="1" max="400" value="40"></label>
  <label>Chance a met need returns, per step<input id="rate" type="number" min="0" max="1" step="0.05" value="0.4"></label>
  <label>Seed<input id="seed" type="number" value="0"></label>
  <label>Wording<select id="wording"><option value="plain">plain</option><option value="formal">formal</option></select></label>
  <button class="primary" id="run">Run</button>
</div>

<div class="people" id="people"></div>
<div class="card" style="margin-top:14px"><h3>The world holds</h3>
  <div class="stock" id="worldstock"></div>
  <div class="note2">A blank count means the world has as much as anyone takes. For a person, blank means none.</div></div>

<h2>What happened</h2>
<div class="legend" id="legend"></div>
<div class="scroll"><svg id="chart" height="10" width="10" role="img" aria-label="Needs and acts at each step"></svg></div>
<div class="note2">Point at a step to see it in brief. Select a step to read its sentences below. Each run is one seed; change the seed to see another.</div>
<div class="card" id="detail">Select a step.</div>

<h2>After the run</h2>
<div id="summary"></div>
<h2>The networks</h2>
<div id="rules"></div>
<div id="tip"></div>
</main>
<script>
const $ = s => document.querySelector(s);
const el = (t, a={}, ...kids) => { const e = document.createElement(t); for (const k in a) (k in e && k !== 'list') ? e[k] = a[k] : e.setAttribute(k, a[k]); kids.forEach(c => e.append(c)); return e; };
let META, CFG, RES, SEL = null;
const plain = () => $("#wording").value === "plain";
const WARRANTS = [["sensed","S","--s1","an act of the other, or what narrative states"],["inferred","I","--s2","the network concluded it from something sensed"],
  ["assumed","A","--s3","rests on nothing sensed"],["none","N","--s4","a warrant was needed and none was perceived"],
  ["against","R","--s5","against a refusal or a claim"],["none needed","·","--muted","the act needed no warrant"]];
const wkey = w => w.startsWith("against") ? "against" : w;
const wname = w => w === "none" ? "no warrant" : "warrant " + w;

async function init() {
  META = await (await fetch("/meta")).json();
  META.presets.forEach((p, i) => $("#preset").append(el("option", {value:i, textContent:(i+1)+". "+p.title})));
  $("#preset").onchange = () => { load(+$("#preset").value); };
  $("#run").onclick = run;
  $("#wording").onchange = () => { if (RES) { rules(); if (SEL !== null) detail(SEL); } };
  const lg = $("#legend");
  lg.append(el("span", {className:"k"}, svgSwatch("unmet"), "the body has the need at the start of the step"), el("span", {className:"k"}, svgSwatch("quiet"), "has the need, quieted by a substitute"));
  WARRANTS.forEach(([k, l, v, d]) => lg.append(el("span", {className:"k", title:d}, el("span", {className:"mark", style:`background:var(${v})`, textContent:l}), "act: " + (k === "against" ? "against a refusal or claim" : k === "none" ? "no warrant" : "warrant " + k))));
  load(0);
}
function svgSwatch(kind) {
  const s = document.createElementNS("http://www.w3.org/2000/svg", "svg"); s.setAttribute("width", 16); s.setAttribute("height", 16);
  s.innerHTML = kind === "unmet" ? `<rect x="1" y="1" width="14" height="14" rx="3" fill="var(--need)"/>`
    : `<rect x="1" y="1" width="14" height="14" rx="3" fill="none" stroke="var(--need)"/><path d="M2 14L14 2M2 8L8 2M8 14L14 8" stroke="var(--need)" stroke-width="1.5"/>`;
  return s;
}
function load(i) { CFG = JSON.parse(JSON.stringify(META.presets[i])); renderControls(); run(); }

function renderControls() {
  const box = $("#people"); box.innerHTML = "";
  for (const n of Object.keys(CFG.people)) {
    const card = el("div", {className:"card"}, el("h3", {textContent:n}));
    card.append(el("div", {className:"sub", textContent:"Needs that come and go in this body"}));
    const checks = el("div", {className:"checks"});
    META.things.forEach(t => { const c = el("input", {type:"checkbox", checked:(CFG.arise[n]||[]).includes(t)});
      c.onchange = () => { const a = new Set(CFG.arise[n]||[]); c.checked ? a.add(t) : a.delete(t); CFG.arise[n] = [...a]; };
      checks.append(el("label", {}, c, t)); });
    card.append(checks, el("div", {className:"sub", textContent:"Holds"}), stockInputs(n));
    card.append(el("div", {className:"sub", textContent:"Network, built from these pieces"}));
    const list = el("div"); card.append(list);
    const draw = () => { list.innerHTML = ""; CFG.people[n].forEach((ch, i) => list.append(pieceRow(n, i, draw))); };
    draw();
    const add = el("button", {className:"small", textContent:"Add a piece"});
    add.onclick = () => { CFG.people[n].push({piece:"uses own", thing:"water", other:null, source:null}); draw(); };
    card.append(add); box.append(card);
  }
  const ws = $("#worldstock"); ws.innerHTML = ""; ws.append(...stockInputs("the world").children);
}
function stockInputs(h) {
  const wrap = el("div", {className:"stock"}); CFG.stock[h] = CFG.stock[h] || {};
  const extra = Object.keys(CFG.stock[h]).filter(t => !META.used_up.includes(t));
  [...META.used_up, ...extra, null].forEach(t => {
    if (t === null) {
      const name = el("input", {placeholder:"another thing", style:"width:120px"}), num = el("input", {type:"number", min:0, placeholder:"count"});
      const set = () => { if (name.value.trim()) { num.value === "" ? delete CFG.stock[h][name.value.trim()] : CFG.stock[h][name.value.trim()] = +num.value; } };
      name.onchange = set; num.onchange = set; wrap.append(el("label", {}, "thing", name), el("label", {}, "count", num)); return; }
    const inp = el("input", {type:"number", min:0, value: t in CFG.stock[h] ? CFG.stock[h][t] : ""});
    inp.onchange = () => { inp.value === "" ? delete CFG.stock[h][t] : CFG.stock[h][t] = +inp.value; };
    wrap.append(el("label", {}, t, inp)); });
  return wrap;
}
function pieceRow(n, i, redraw) {
  const ch = CFG.people[n][i], row = el("div", {className:"piece"});
  const kind = el("select"); META.pieces.forEach(p => kind.append(el("option", {value:p.name, textContent:p.name, selected:p.name === ch.piece})));
  const thing = el("select"); META.things.forEach(t => thing.append(el("option", {value:t, textContent:t, selected:t === ch.thing})));
  kind.onchange = () => { ch.piece = kind.value; redraw(); }; thing.onchange = () => { ch.thing = thing.value; };
  row.append(kind, "for", thing);
  if (ch.piece === "substitutes") {
    const other = el("input", {value: ch.other || "new clothes", style:"width:120px"}); other.onchange = () => ch.other = other.value.trim(); ch.other = other.value;
    const src = el("select"); [["the world","the world"],["me","own stock"],["you","the other"]].forEach(([v, l]) => src.append(el("option", {value:v, textContent:l, selected:(ch.source||"the world") === v})));
    src.onchange = () => ch.source = src.value; ch.source = src.value;
    row.append("takes instead", other, "from", src);
  }
  const rm = el("button", {className:"small", textContent:"Remove"}); rm.onclick = () => { CFG.people[n].splice(i, 1); redraw(); };
  row.append(rm, el("div", {className:"note", textContent:(META.pieces.find(p => p.name === ch.piece)||{}).note || ""}));
  return row;
}

async function run() {
  const cfg = Object.assign({}, CFG, {steps:+$("#steps").value, rate:+$("#rate").value, seed:+$("#seed").value});
  const r = await fetch("/run", {method:"POST", headers:{"Content-Type":"application/json"}, body:JSON.stringify(cfg)});
  RES = await r.json();
  if (RES.error) { $("#detail").textContent = RES.error; return; }
  SEL = null; chart(); summary(); rules(); $("#detail").textContent = "Select a step.";
}

function chart() {
  const svg = $("#chart"), H = RES.history, cell = 18, left = 150, top = 22, rowH = 18, actH = 3 * 17 + 4;
  let rows = [], y = top;
  for (const n of RES.names) {
    for (const t of RES.arise[n]) { rows.push({kind:"need", n, t, y}); y += rowH + 2; }
    rows.push({kind:"acts", n, y}); y += actH + 10;
  }
  const W = left + H.length * cell + 12; svg.setAttribute("width", W); svg.setAttribute("height", y + 6);
  let s = `<defs><pattern id="hatch" width="6" height="6" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><line x1="0" y1="0" x2="0" y2="6" stroke="var(--need)" stroke-width="2"/></pattern></defs>`;
  for (let i = 0; i < H.length; i++) if (i === 0 || (i + 1) % 5 === 0) s += `<text x="${left + i * cell + cell / 2}" y="14" text-anchor="middle">${i + 1}</text>`;
  for (const r of rows) {
    if (r.kind === "need") {
      s += `<text x="${left - 8}" y="${r.y + 13}" text-anchor="end">${r.n}: needs ${r.t}</text>`;
      H.forEach((h, i) => { const p = h.people[r.n], x = left + i * cell + 1, un = p.needs.includes(r.t) , q = p.quieted.includes(r.t);
        s += `<rect x="${x}" y="${r.y}" width="${cell - 2}" height="${rowH - 2}" rx="3" fill="${un ? (q ? "url(#hatch)" : "var(--need)") : "none"}" stroke="var(--line)"/>`; });
    } else {
      s += `<text x="${left - 8}" y="${r.y + 13}" text-anchor="end">${r.n}: acts</text>`;
      H.forEach((h, i) => [...h.people[r.n].acts, ...(h.people[r.n].spoke || []).map(x => ({warrant:"none needed"}))].slice(0, 3).forEach((a, j) => { const w = WARRANTS.find(x => x[0] === wkey(a.warrant)) || WARRANTS[5];
        const x = left + i * cell + 1, yy = r.y + j * 17;
        s += `<rect x="${x}" y="${yy}" width="${cell - 2}" height="15" rx="4" fill="var(${w[2]})"/><text x="${x + (cell - 2) / 2}" y="${yy + 11.5}" text-anchor="middle" style="fill:#fff;font-size:10.5px;font-weight:600">${w[1]}</text>`; }));
    }
  }
  H.forEach((h, i) => { s += `<rect class="col" data-i="${i}" x="${left + i * cell}" y="${top - 4}" width="${cell}" height="${y - top + 4}" fill="transparent" style="cursor:pointer"/>`; });
  s += `<rect id="sel" x="-100" y="${top - 4}" width="${cell}" height="${y - top + 4}" fill="none" stroke="var(--text)" stroke-width="1.5" rx="4" pointer-events="none"/>`;
  svg.innerHTML = s;
  svg.querySelectorAll(".col").forEach(c => { const i = +c.dataset.i;
    c.onmousemove = e => { const t = $("#tip"); t.style.display = "block"; t.style.left = Math.min(e.clientX + 14, innerWidth - 350) + "px"; t.style.top = (e.clientY + 14) + "px"; t.textContent = brief(i); };
    c.onmouseleave = () => $("#tip").style.display = "none";
    c.onclick = () => { SEL = i; $("#sel").setAttribute("x", left + i * cell); detail(i); }; });
}
function brief(i) { const h = RES.history[i]; return `Step ${h.t}\n` + RES.names.map(n => { const p = h.people[n];
  return `${n}: ${p.needs.length ? "needs " + p.needs.join(", ") : "needs nothing"}. ` + ([...p.acts.map(a => `${a.text} (${wname(a.warrant)})`), ...(p.spoke || []).map(x => x.plain), ...(p.not_done || [])].join(" ") || (p.no_act ? "No act: " + p.no_act + "." : "No act.")); }).join("\n"); }
function detail(i) {
  const h = RES.history[i], d = $("#detail"); d.innerHTML = ""; d.append(el("h3", {textContent:"Step " + h.t}));
  for (const n of RES.names) { const p = h.people[n]; d.append(el("div", {className:"who", textContent:n}));
    const sec = (lab, items) => { if (!items.length) return; d.append(el("div", {className:"lab", textContent:lab})); const ul = el("ul"); items.forEach(x => ul.append(el("li", {textContent:x}))); d.append(ul); };
    sec("The body", p.needs.length ? p.needs.map(t => `My body needs ${t}.` + (p.quieted.includes(t) ? " (quieted by a substitute, so nothing fires on it)" : "")) : ["My body needs nothing."]);
    sec("What the senses deliver", plain() ? p.sensed_plain : p.sensed); sec("Implications that fire", plain() ? p.fired_plain : p.fired);
    sec("Acts", p.acts.map(a => `${a.text}  ${wname(a.warrant)[0].toUpperCase() + wname(a.warrant).slice(1)}. Serves the body: ${a.serves ? "yes" : "no"}. Grounded: ${a.grounded ? "yes" : "no"}.`));
    sec("Telling and showing", (p.spoke || []).map(x => (plain() ? x.plain : x.text) + (x.so ? "  This is so." : "  This is not so.")));
    sec("Acts not done", p.not_done || []);
    if (!p.acts.length && !(p.spoke || []).length && !(p.not_done || []).length) sec("Acts", [p.no_act ? "No act: " + p.no_act + "." : "No act."]);
    sec("Still unmet after this step", p.unmet_after); }
  const st = Object.entries(h.stock).map(([k, v]) => { const e = Object.entries(v); return e.length ? `${k}: ` + e.map(([t, c]) => `${t} ${c}`).join(", ") : null; }).filter(Boolean);
  if (st.length) { d.append(el("div", {className:"who", textContent:"Stocks after this step"})); d.append(el("div", {textContent:st.join(". ") + "."})); }
}
function summary() {
  const t = el("table"); t.append(el("tr", {}, ...["Person", "Need", "Steps unmet", "Acts by warrant", "Other events"].map(x => el("th", {textContent:x}))));
  for (const n of RES.names) { const s = RES.summary[n], needs = Object.entries(s.unmet);
    const w = Object.entries(s.warrants).map(([k, v]) => `${wname(k)}: ${v}`).join("; ") || "no acts", ev = Object.entries(s.events).map(([k, v]) => `${k}: ${v}`).join("; ") || "none";
    (needs.length ? needs : [["none arise", ""]]).forEach(([need, c], i) => t.append(el("tr", {}, el("td", {textContent:i ? "" : n}), el("td", {textContent:need}),
      el("td", {textContent:c === "" ? "" : `${c} of ${RES.steps}`}), el("td", {textContent:i ? "" : w}), el("td", {textContent:i ? "" : ev})))); }
  $("#summary").innerHTML = ""; $("#summary").append(t);
}
function rules() { const box = $("#rules"); box.innerHTML = "";
  for (const n of RES.names) { const d = el("details", {open:true}, el("summary", {textContent:`${n}: ${RES.rules[n].length} implications`})); const ul = el("ul");
    (plain() ? RES.rules_plain : RES.rules)[n].forEach(r => ul.append(el("li", {textContent:r}))); if (!RES.rules[n].length) ul.append(el("li", {textContent:"No implications."})); d.append(ul); box.append(d); } }
init();
</script></body></html>
"""


def meta() -> dict:
    return {"pieces": [{"name": k, "note": v[1]} for k, v in S.PIECES.items()],
            "things": list(THINGS),
            "used_up": [t for t in THINGS if PROPERTY.get(t) == "used up"],
            "presets": S.PRESETS}


class Handler(BaseHTTPRequestHandler):
    def _send(self, body: bytes, kind: str, code: int = 200) -> None:
        self.send_response(code)
        self.send_header("Content-Type", kind)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self) -> None:
        if self.path in ("/", "/index.html"):
            self._send(PAGE.encode(), "text/html; charset=utf-8")
        elif self.path == "/meta":
            self._send(json.dumps(meta()).encode(), "application/json")
        else:
            self._send(b"not found", "text/plain", 404)

    def do_POST(self) -> None:
        if self.path != "/run":
            self._send(b"not found", "text/plain", 404)
            return
        try:
            cfg = json.loads(self.rfile.read(int(self.headers.get("Content-Length", 0))) or b"{}")
            out = S.run_config(cfg)
        except Exception as e:                       # report a bad configuration to the page
            out = {"error": f"{type(e).__name__}: {e}"}
        self._send(json.dumps(out).encode(), "application/json")

    def log_message(self, *args) -> None:
        pass


def main() -> None:
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 8765
    print(f"Open http://localhost:{port}   (Ctrl-C to stop)")
    ThreadingHTTPServer(("127.0.0.1", port), Handler).serve_forever()


if __name__ == "__main__":
    main()
