#!/usr/bin/env python3
"""Generate woerterbuch.html (the class dictionary) from vocab.json."""
import json, sys
from pathlib import Path

from progress_ui import BOOKMARK_SVG, CORE_JS, SAVE_CSS

GEN = Path(__file__).parent
OUT = Path(sys.argv[1]) if len(sys.argv) > 1 else GEN
vocab = json.loads((GEN / "vocab.json").read_text(encoding="utf-8"))

LANGS = [
    ("en", "English",    "English",    0),
    ("tr", "Türkçe",     "Turkish",    0),
    ("sq", "Shqip",      "Albanian",   0),
    ("uk", "Українська", "Ukrainian",  0),
    ("ar", "العربية",     "Arabic",     1),
    ("fa", "فارسی",       "Persian",    1),
    ("es", "Español",    "Spanish",    0),
    ("fr", "Français",   "French",     0),
    ("it", "Italiano",   "Italian",    0),
]
rtl = [c for c, _, _, r in LANGS if r]

rows = []
for e in vocab:
    tr = {c: e.get(c, "") for c, _, _, _ in LANGS}
    rows.append({"de": e["de"], "erk": e["erk"], "bsp": e["bsp"],
                 "n": len(e["dates"]), "t": tr, "d": max(e["dates"]) if e["dates"] else ""})

payload = json.dumps(rows, ensure_ascii=False, separators=(",", ":"))
opts = "\n".join(
    f'      <option value="{c}"{" selected" if c=="en" else ""}>{native} — {eng}</option>'
    for c, native, eng, _ in LANGS)

html = f"""<!DOCTYPE html>
<html lang="de">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Wörterbuch — Deutsch täglich</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=Source+Serif+4:opsz,wght@8..60,400;8..60,600;8..60,700&display=swap" rel="stylesheet">
<style>
  :root{{color-scheme:light;
    --page-bg:#fff;--card-bg:#fff;--accent-bg:#f6f5f1;--accent-strong:#ebe9e3;
    --ink:#121212;--accent:#c4420f;--heading:#121212;--body:#2b2b2b;--body-text:#2b2b2b;
    --muted:#6e6e6a;--label-grey:#6e6e6a;--border:#dcdbd6;--border-soft:#ebeae5;--rule:#121212;
    --serif:"Source Serif 4",Georgia,"Times New Roman",serif;
    --sans:"Inter",-apple-system,"Segoe UI",Helvetica,Arial,sans-serif;}}
  *{{box-sizing:border-box;}}
  html{{font-size:15px;}}
  body{{font-family:var(--sans);background:var(--page-bg);-webkit-font-smoothing:antialiased;
    color:var(--body);margin:0;padding:22px 24px 80px;}}
  .wrap{{max-width:980px;margin:0 auto;}}
  .back{{font-size:.82rem;margin:0 0 18px;display:flex;flex-wrap:wrap;gap:8px;align-items:center;
    font-weight:600;letter-spacing:.01em;}}
  .back a{{display:inline-flex;align-items:center;gap:6px;color:var(--ink);text-decoration:none;
    background:#fff;border:1px solid var(--border);border-radius:999px;padding:7px 14px;
    box-shadow:0 1px 2px rgba(0,0,0,.06);transition:border-color .15s,background .15s;}}
  .back a:hover{{border-color:var(--ink);background:var(--accent-bg);}}
  .back a:active{{background:var(--accent-strong);}}
  .back a:first-child{{background:var(--ink);border-color:var(--ink);color:#fff;}}
  .back a:first-child:hover{{background:#333;}}
  .back span{{display:none;}}
  .meta-row{{display:flex;flex-wrap:wrap;gap:8px 18px;margin-bottom:10px;}}
  .badge{{display:inline-block;padding:0;border-radius:0;background:none;
    font-size:.7rem;font-weight:700;text-transform:uppercase;letter-spacing:.12em;}}
  .badge-date{{color:var(--accent);}}
  .badge-level{{color:var(--muted);}}
  h1{{font-family:var(--serif);font-weight:700;font-size:2.35rem;line-height:1.12;letter-spacing:-.01em;
    color:var(--heading);margin:0 0 12px;padding-top:18px;border-top:3px solid var(--rule);}}
  .meta-row + h1{{margin-top:0;}}
  .intro{{font-family:var(--serif);font-size:1.12rem;line-height:1.6;color:#3d3d3a;margin:0 0 24px;max-width:760px;}}

  .controls{{display:flex;flex-wrap:wrap;gap:10px;align-items:center;margin-bottom:8px;}}
  .controls input,.controls select{{font-family:inherit;font-size:.92rem;color:var(--ink);
    background:#fff;border:1px solid var(--border);border-radius:4px;padding:10px 14px;outline:none;}}
  .controls input{{flex:1 1 240px;min-width:0;}}
  .controls input:hover,.controls select:hover{{border-color:#a9a8a2;}}
  .controls input:focus,.controls select:focus{{border-color:var(--ink);}}
  .controls input:focus-visible,.controls select:focus-visible{{outline:2px solid var(--accent);outline-offset:2px;}}
  .controls select{{cursor:pointer;font-weight:600;}}
  .count{{font-size:.8rem;color:var(--muted);margin:0 0 14px;}}

  .card{{background:var(--card-bg);border-radius:0;padding:0;border-top:1px solid var(--rule);}}
  table{{width:100%;border-collapse:collapse;font-size:.93rem;}}
  th,td{{text-align:left;padding:11px 10px 11px 0;border-bottom:1px solid var(--border-soft);vertical-align:top;}}
  th{{color:var(--muted);font-size:.7rem;text-transform:uppercase;letter-spacing:.12em;font-weight:700;
    white-space:nowrap;border-bottom:1px solid var(--border);padding-top:12px;}}
  tbody tr:last-child td{{border-bottom:none;}}
  td.de{{font-weight:600;color:var(--heading);width:22%;}}
  td.tr{{width:24%;color:var(--ink);}}
  td.erk{{color:#4a4a47;}}
  td.bsp{{color:var(--muted);font-family:var(--serif);font-style:italic;font-size:.98rem;}}
  td[dir="rtl"]{{text-align:right;font-size:1rem;line-height:1.7;}}
  .reps{{display:inline-block;margin-left:6px;font-size:.7rem;color:var(--accent);font-weight:700;
    font-style:normal;letter-spacing:.04em;}}
  .empty{{padding:28px 8px;color:var(--muted);text-align:center;font-style:italic;}}
  .note{{margin-top:28px;padding-top:14px;border-top:1px solid var(--border);font-size:.78rem;
    color:var(--muted);line-height:1.7;}}

  @media (max-width:760px){{
    body{{padding:16px 16px 70px;}}
    h1{{font-size:1.85rem;}}
    .card{{padding:0;}}
    thead{{display:none;}}
    tbody tr{{display:block;padding:14px 0;border-bottom:1px solid var(--border-soft);}}
    tbody tr:last-child{{border-bottom:none;}}
    td{{display:block;border:none;padding:2px 0;width:auto !important;}}
    td.de{{font-size:1.08rem;}}
    td.tr{{color:var(--ink);font-weight:600;}}
    td.erk,td.bsp{{font-size:.9rem;}}
  }}
__DG_CSS__
</style>
</head>
<body>
<div class="wrap">
  <p class="back"><a href="index.html">&larr; Alle Lektionen</a><span>&middot;</span><a href="verben-mit-praepositionen.html">Verben + Präpositionen</a><span>&middot;</span><a href="sprechen-b2.html">Sprechen B2</a><span>&middot;</span><a href="lesen.html">Lesen A1–C1</a><span>&middot;</span><a href="wiederholen.html">Wiederholen</a></p>

  <div class="meta-row">
    <span class="badge badge-date">{len(rows)} Wörter</span>
    <span class="badge badge-level">B1/B2 Niveau</span>
  </div>

  <h1>Wörterbuch</h1>
  <p class="intro">Alle Vokabeln aus den bisherigen Lektionen, alphabetisch
  geordnet. Wähle oben deine Sprache — die Übersetzungsspalte passt sich an
  und bleibt gespeichert. Erklärung und Beispielsatz bleiben auf Deutsch:
  Genau da passiert das Lernen.</p>

  <div class="controls">
    <input id="q" type="search" placeholder="Suchen … (Deutsch oder Übersetzung)"
           autocomplete="off">
    <select id="lang" aria-label="Sprache wählen">
{opts}
    </select>
  </div>
  <p class="count" id="count"></p>

  <div class="card">
    <table>
      <thead><tr>
        <th>Deutsch</th>
        <th id="thLang">English</th>
        <th>Einfache Erklärung</th>
        <th>Beispielsatz</th>
      </tr></thead>
      <tbody id="body"></tbody>
    </table>
  </div>

  <p class="note">Hinweis für den Unterricht: Die Übersetzungen wurden
  maschinell erstellt und sind noch nicht von Muttersprachlern geprüft.
  Spanisch, Französisch und Italienisch sind ab der Lektion vom
  17. September 2026 verfügbar; bei älteren Vokabeln erscheint ein Strich.
  Erklärung und Beispielsatz auf Deutsch sind die verlässliche Grundlage —
  die Übersetzung ist nur eine erste Orientierung. Korrekturen sind
  willkommen.</p>
</div>

<script>
__DG_JS__
const SAVE_ICON = __DG_ICON__;
const DATA = {payload};
const RTL = {json.dumps(rtl)};
const LABEL = {json.dumps({c: native for c, native, _, _ in LANGS})};
const KEY = "dg-lang";

const body = document.getElementById("body");
const q = document.getElementById("q");
const sel = document.getElementById("lang");
const thLang = document.getElementById("thLang");
const count = document.getElementById("count");

function esc(s){{return s.replace(/[&<>"]/g, c =>
  ({{"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}})[c]);}}

function render(){{
  const lang = sel.value;
  const isRtl = RTL.includes(lang);
  const term = q.value.trim().toLowerCase();
  thLang.textContent = LABEL[lang];

  const hits = DATA.filter(e =>
    !term ||
    e.de.toLowerCase().includes(term) ||
    (e.t[lang] || "").toLowerCase().includes(term) ||
    e.erk.toLowerCase().includes(term));

  body.innerHTML = hits.length ? hits.map(e => {{
    const reps = e.n > 1
      ? ` <span class="reps">${{e.n}}&times;</span>` : "";
    const tr = esc(e.t[lang] || "—");
    return `<tr>
      <td class="de">${{esc(e.de)}}${{reps}} <button type="button" class="dg-save" data-de="${{esc(e.de)}}" data-date="${{e.d}}" aria-pressed="false" aria-label="Wort speichern">${{SAVE_ICON}}</button></td>
      <td class="tr"${{isRtl ? ' dir="rtl" lang="' + lang + '"' : ""}}>${{tr}}</td>
      <td class="erk">${{esc(e.erk)}}</td>
      <td class="bsp">${{esc(e.bsp)}}</td>
    </tr>`;
  }}).join("") : `<tr><td colspan="4" class="empty">Keine Treffer.</td></tr>`;
  dgProgress.syncButtons(body);

  count.textContent = term
    ? `${{hits.length}} von ${{DATA.length}} Wörtern`
    : `${{DATA.length}} Wörter insgesamt`;
}}

try {{
  const saved = localStorage.getItem(KEY);
  if (saved && LABEL[saved]) sel.value = saved;
}} catch (e) {{}}

sel.addEventListener("change", () => {{
  try {{ localStorage.setItem(KEY, sel.value); }} catch (e) {{}}
  render();
}});
q.addEventListener("input", render);
render();
</script>
</body>
</html>
"""
html = (html.replace("__DG_CSS__", SAVE_CSS).replace("__DG_JS__", CORE_JS)
        .replace("__DG_ICON__", json.dumps(BOOKMARK_SVG)))
(OUT / "woerterbuch.html").write_text(html, encoding="utf-8")
print(f"woerterbuch.html -> {OUT}  ({len(rows)} entries)")
