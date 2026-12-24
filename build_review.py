#!/usr/bin/env python3
"""Generate wiederholen.html: flashcard review of the visitor's saved words.

Saved words live in the visitor's browser (localStorage "dg-saved", see
progress_ui.py); this page embeds the vocab.json data it needs to show the
meaning in the chosen language (shared "dg-lang"). Simple Leitner boxes 1-5
with 1, 2, 4, 8 and 16 days until the next review. Export/import moves
"dg-done", "dg-saved" and the reader's "dg-lesen-done" to another device.
"""
import json
import sys
from pathlib import Path

from progress_ui import CORE_JS, INTERVALS, vocab_lookup

GEN = Path(__file__).parent
OUT = Path(sys.argv[1]) if len(sys.argv) > 1 else GEN
LANGS = [("en", "English"), ("tr", "Türkçe"), ("sq", "Shqip"), ("uk", "Українська"),
         ("ar", "العربية"), ("fa", "فارسی"), ("es", "Español"), ("fr", "Français"), ("it", "Italiano")]

vocab, _, _ = vocab_lookup()
words = {e["de"]: {"bsp": e.get("bsp", ""), "erk": e.get("erk", ""),
                   "t": {c: e.get(c, "") for c, _ in LANGS}} for e in vocab}
lessons = sorted(p.stem.replace("German_Lesson_", "")
                 for p in (GEN / "lektionen").glob("German_Lesson_*.html"))
payload = json.dumps({"words": words, "lessons": lessons, "intervals": INTERVALS},
                     ensure_ascii=False, separators=(",", ":")).replace("<", "\\u003c")
options = "".join(f'<option value="{c}">{n}</option>' for c, n in LANGS)

TEMPLATE = r'''<!DOCTYPE html>
<html lang="de">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Wiederholen — Deutsch täglich</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=Source+Serif+4:opsz,wght@8..60,400;8..60,600;8..60,700&display=swap" rel="stylesheet">
<style>
  :root{color-scheme:light;--accent-bg:#f6f5f1;--accent-strong:#ebe9e3;--ink:#121212;--accent:#c4420f;
    --body:#2b2b2b;--muted:#6e6e6a;--border:#dcdbd6;--border-soft:#ebeae5;--rule:#121212;
    --good:#2f6b3a;--good-bg:#e7f0e6;--bad:#a1321f;--bad-bg:#f8e8e4;
    --serif:"Source Serif 4",Georgia,"Times New Roman",serif;
    --sans:"Inter",-apple-system,"Segoe UI",Helvetica,Arial,sans-serif;}
  *{box-sizing:border-box;}
  html{font-size:15px;}
  body{font-family:var(--sans);background:#fff;-webkit-font-smoothing:antialiased;color:var(--body);margin:0;padding:22px 24px 80px;}
  button,select{font:inherit;}
  .wrap{max-width:760px;margin:0 auto;}
  .top{display:flex;flex-wrap:wrap;gap:8px 16px;align-items:center;justify-content:space-between;margin:0 0 14px;}
  .back{font-size:.82rem;margin:0;display:flex;flex-wrap:wrap;gap:8px;align-items:center;font-weight:600;letter-spacing:.01em;}
  .back a{display:inline-flex;align-items:center;gap:6px;color:var(--ink);text-decoration:none;background:#fff;
    border:1px solid var(--border);border-radius:999px;padding:7px 14px;box-shadow:0 1px 2px rgba(0,0,0,.06);transition:border-color .15s,background .15s;}
  .back a:hover{border-color:var(--ink);background:var(--accent-bg);}
  .back a:first-child{background:var(--ink);border-color:var(--ink);color:#fff;}
  .back a:first-child:hover{background:#333;}
  .back span{display:none;}
  .lang{display:flex;align-items:center;gap:8px;font-size:.8rem;color:var(--muted);font-weight:600;}
  .lang select{background:#fff;border:1px solid var(--border);color:var(--ink);border-radius:4px;padding:7px 12px;font-weight:600;cursor:pointer;}
  h1{font-family:var(--serif);font-weight:700;font-size:2.35rem;line-height:1.12;letter-spacing:-.01em;color:var(--ink);
    margin:0 0 12px;padding-top:18px;border-top:3px solid var(--rule);}
  .intro{font-family:var(--serif);font-size:1.12rem;line-height:1.6;color:#3d3d3a;margin:0 0 22px;}
  .stats{display:flex;flex-wrap:wrap;gap:8px 22px;margin:0 0 18px;font-size:.9rem;color:var(--muted);}
  .stats b{color:var(--ink);font-size:1.05rem;font-variant-numeric:tabular-nums;}
  .label{text-transform:uppercase;letter-spacing:.12em;font-size:.7rem;color:var(--accent);font-weight:700;margin:0 0 6px;display:block;}
  h2{font-family:var(--serif);font-weight:700;font-size:1.4rem;color:var(--ink);margin:0 0 10px;line-height:1.2;}
  section{border-top:1px solid var(--rule);padding:18px 0 26px;}
  .card{border:1px solid var(--border);border-radius:4px;padding:26px 22px;text-align:center;min-height:230px;
    display:flex;flex-direction:column;align-items:center;justify-content:center;gap:12px;background:#fff;}
  .card .word{font-family:var(--serif);font-weight:700;font-size:2rem;line-height:1.2;color:var(--ink);overflow-wrap:anywhere;}
  .card .bsp{font-family:var(--serif);font-size:1.1rem;line-height:1.6;color:#3d3d3a;margin:0;max-width:56ch;}
  .card .meaning{font-size:1.25rem;font-weight:600;color:var(--ink);margin:6px 0 0;padding-top:14px;border-top:1px solid var(--border-soft);width:100%;}
  .card .meaning[dir=rtl]{font-size:1.4rem;}
  .card .erk{font-size:.92rem;color:var(--muted);line-height:1.6;margin:0;max-width:56ch;}
  .card .box{font-size:.75rem;color:var(--muted);font-weight:600;letter-spacing:.04em;}
  .actions{display:flex;flex-wrap:wrap;gap:10px;justify-content:center;margin-top:14px;}
  .btn{border:1px solid var(--ink);border-radius:4px;min-height:44px;padding:0 20px;background:var(--ink);color:#fff;font-weight:600;cursor:pointer;}
  .btn:hover{background:#333;}
  .btn.ghost{background:#fff;color:var(--ink);}
  .btn.ghost:hover{background:var(--accent-bg);}
  .btn.good{background:var(--good);border-color:var(--good);}
  .btn.good:hover{background:#25562e;}
  .btn.again{background:#fff;color:var(--bad);border-color:var(--bad);}
  .btn.again:hover{background:var(--bad-bg);}
  .btn:focus-visible,select:focus-visible,.rm:focus-visible,.file:focus-within{outline:2px solid var(--accent);outline-offset:2px;}
  .hint{font-size:.84rem;color:var(--muted);line-height:1.6;margin:10px 0 0;text-align:center;}
  .empty{border:1px dashed var(--border);border-radius:4px;padding:22px;line-height:1.6;color:var(--body);}
  .empty a,.list a{color:var(--ink);font-weight:600;text-decoration:underline;text-decoration-color:var(--accent);text-decoration-thickness:2px;text-underline-offset:3px;}
  .list{list-style:none;margin:0;padding:0;}
  .list li{display:grid;grid-template-columns:minmax(0,1fr) auto;gap:4px 12px;align-items:center;padding:10px 0;border-top:1px solid var(--border-soft);}
  .list li:first-child{border-top:none;}
  .list .de{font-weight:600;color:var(--ink);overflow-wrap:anywhere;}
  .list .sub{display:block;font-size:.84rem;color:var(--muted);line-height:1.5;margin-top:2px;overflow-wrap:anywhere;}
  .list .sub[dir=rtl]{text-align:right;}
  .rm{border:1px solid var(--border);background:#fff;color:var(--ink);border-radius:4px;min-height:36px;padding:0 12px;font-size:.84rem;font-weight:600;cursor:pointer;}
  .rm:hover{border-color:var(--bad);color:var(--bad);}
  .tools{display:flex;flex-wrap:wrap;gap:10px;align-items:center;}
  .file{position:relative;overflow:hidden;display:inline-flex;align-items:center;}
  .file input{position:absolute;inset:0;opacity:0;cursor:pointer;}
  .msg{font-size:.88rem;margin:12px 0 0;line-height:1.5;}
  .msg.ok{color:var(--good);} .msg.err{color:var(--bad);}
  .note{margin-top:28px;padding-top:14px;border-top:1px solid var(--border);font-size:.78rem;color:var(--muted);line-height:1.7;}
  @media(max-width:720px){
    body{padding:16px 16px 80px;}
    h1{font-size:1.85rem;}
    .card{padding:22px 14px;}
    .card .word{font-size:1.65rem;}
    .actions .btn{flex:1 1 0;}
  }
</style>
</head>
<body>
<main class="wrap">
  <div class="top">
    <p class="back"><a href="index.html">&larr; Alle Lektionen</a><span>&middot;</span><a href="woerterbuch.html">Wörterbuch</a><span>&middot;</span><a href="verben-mit-praepositionen.html">Verben + Präpositionen</a><span>&middot;</span><a href="sprechen-b2.html">Sprechen B2</a><span>&middot;</span><a href="lesen.html">Lesen A1–C1</a></p>
    <label class="lang">Übersetzung <select id="lang">__OPTIONS__</select></label>
  </div>
  <h1>Wiederholen</h1>
  <p class="intro">Hier übst du die Wörter, die du in den Lektionen oder im Wörterbuch mit dem Lesezeichen gespeichert hast. Was du weißt, kommt später wieder – was du noch nicht weißt, schon morgen.</p>
  <div class="stats" id="stats" aria-live="polite"></div>

  <section aria-labelledby="h-karten">
    <span class="label">Karteikarten</span>
    <h2 id="h-karten">Heute fällig</h2>
    <div id="review"></div>
  </section>

  <section aria-labelledby="h-liste">
    <span class="label">Deine Wörter</span>
    <h2 id="h-liste">Gespeicherte Wörter</h2>
    <div id="list"></div>
  </section>

  <section aria-labelledby="h-daten">
    <span class="label">Daten</span>
    <h2 id="h-daten">Auf ein anderes Gerät mitnehmen</h2>
    <p class="hint" style="text-align:left;margin:0 0 12px;">Dein Fortschritt (gelesene Lektionen, gespeicherte Wörter, gelesene Texte) ist nur in diesem Browser gespeichert. Lade ihn als Datei herunter und lies ihn auf dem anderen Gerät wieder ein. Beim Einlesen wird nichts gelöscht, die Daten werden zusammengeführt.</p>
    <div class="tools">
      <button type="button" class="btn ghost" id="export">Daten exportieren</button>
      <label class="btn ghost file">Daten importieren<input type="file" id="import" accept="application/json,.json" aria-label="Datei mit Fortschritt auswählen"></label>
    </div>
    <p class="msg" id="msg" role="status" aria-live="polite"></p>
  </section>

  <p class="note">Die Übersetzungen sind maschinell erstellt und nicht von Muttersprachlern geprüft – im Zweifel gilt die deutsche Erklärung.</p>
</main>

<script>
__CORE__
const DATA = __DATA__;
const RTL = ["ar","fa"], LANG_KEY = "dg-lang", LESEN_DONE = "dg-lesen-done";
const $ = id => document.getElementById(id);
const langSel = $("lang");
function esc(v){return String(v).replace(/[&<>"']/g, c => ({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"})[c]);}
try{const l = localStorage.getItem(LANG_KEY); if(l && [...langSel.options].some(o => o.value === l)) langSel.value = l;}catch(e){}
function meaning(de){const w = DATA.words[de]; return w ? (w.t[langSel.value] || w.t.en || "—") : "—";}
function dirAttr(){return RTL.includes(langSel.value) ? ' dir="rtl" lang="'+langSel.value+'"' : "";}
function n(k, one, many){return k + " " + (k === 1 ? one : many);}
function fmtDate(iso){const [y,m,d] = iso.split("-").map(Number); return d+"."+m+"."+y;}

let queue = [], current = null, shown = false, sessionDone = 0;

function known(){return dgProgress.saved().filter(w => DATA.words[w.de]);}
function due(){const t = dgProgress.today(); return known().filter(w => w.due <= t).sort((a,b) => a.due.localeCompare(b.due) || a.added.localeCompare(b.added));}
function startSession(){queue = due().map(w => w.de); sessionDone = 0; nextCard();}
function nextCard(){current = queue.length ? queue.shift() : null; shown = false; render();}

function renderStats(){
  const all = known(), d = due().length;
  const doneLessons = dgProgress.done().filter(x => DATA.lessons.includes(x)).length;
  $("stats").innerHTML = `<span><b>${all.length}</b> ${all.length === 1 ? "gespeichertes Wort" : "gespeicherte Wörter"}</span><span><b>${d}</b> heute fällig</span><span><b>${doneLessons}</b> von ${DATA.lessons.length} Lektionen gelesen</span>`;
}

function renderReview(){
  const box = $("review"), all = known();
  if(!all.length){
    const newest = DATA.lessons[DATA.lessons.length - 1];
    box.innerHTML = `<div class="empty">Du hast noch keine Wörter gespeichert. Öffne eine Lektion, geh zum Tab <b>Vokabular</b> und tippe neben einem Wort auf das Lesezeichen. Im <a href="woerterbuch.html">Wörterbuch</a> geht das auch.${newest ? ` Zum Beispiel in der <a href="German_Lesson_${newest}.html">neuesten Lektion</a>.` : ""}</div>`;
    return;
  }
  const word = current && all.find(w => w.de === current);
  if(!word){
    const next = all.map(w => w.due).sort()[0];
    const msg = sessionDone ? `Geschafft: ${sessionDone} ${sessionDone === 1 ? "Karte" : "Karten"} wiederholt.` : "Für heute ist nichts mehr fällig.";
    box.innerHTML = `<div class="empty">${msg} ${next ? `Die nächste Wiederholung ist am <b>${fmtDate(next)}</b>.` : ""}</div>`;
    return;
  }
  const w = DATA.words[word.de];
  box.innerHTML = `<div class="card" aria-live="polite"><span class="box">Box ${word.box} von 5</span><div class="word" lang="de">${esc(word.de)}</div>${w.bsp ? `<p class="bsp" lang="de">${esc(w.bsp)}</p>` : ""}`
    + (shown ? `<p class="meaning"${dirAttr()}>${esc(meaning(word.de))}</p>${w.erk ? `<p class="erk" lang="de">${esc(w.erk)}</p>` : ""}` : "")
    + `</div><div class="actions">`
    + (shown ? `<button type="button" class="btn again" id="again">Nochmal</button><button type="button" class="btn good" id="knew">Gewusst</button>`
             : `<button type="button" class="btn" id="show">Bedeutung zeigen</button>`)
    + `</div><p class="hint">${shown ? "Tasten: 1 = Nochmal, 2 = Gewusst" : "Taste: Leertaste = Bedeutung zeigen"} · noch ${queue.length + 1} ${queue.length ? "Karten" : "Karte"}</p>`;
}

function renderList(){
  const all = known().slice().sort((a,b) => a.de.localeCompare(b.de, "de"));
  if(!all.length){$("list").innerHTML = `<p class="hint" style="text-align:left;margin:0;">Noch keine Wörter.</p>`; return;}
  $("list").innerHTML = `<ul class="list">${all.map(w => {
    const lesson = w.date && DATA.lessons.includes(w.date) ? ` · <a href="German_Lesson_${w.date}.html">Lektion vom ${fmtDate(w.date)}</a>` : "";
    return `<li><div><span class="de" lang="de">${esc(w.de)}</span><span class="sub"><span${dirAttr()}>${esc(meaning(w.de))}</span> · Box ${w.box}${lesson}</span></div><button type="button" class="rm" data-rm="${esc(w.de)}" aria-label="${esc(w.de)} entfernen">Entfernen</button></li>`;
  }).join("")}</ul>`;
}

function render(){renderStats(); renderReview(); renderList();}

function grade(knew){
  const list = dgProgress.saved(), w = list.find(x => x.de === current);
  if(!w){nextCard(); return;}
  const t = dgProgress.today();
  if(knew){w.box = Math.min(5, w.box + 1); w.due = dgProgress.addDays(t, DATA.intervals[w.box - 1]); sessionDone++;}
  else{w.box = 1; w.due = t; queue.push(w.de);}
  dgProgress.setSaved(list);
  nextCard();
}

document.addEventListener("click", e => {
  const b = e.target.closest("button");
  if(!b) return;
  if(b.id === "show"){shown = true; render(); return;}
  if(b.id === "knew") return grade(true);
  if(b.id === "again") return grade(false);
  if(b.dataset.rm !== undefined){
    const de = b.dataset.rm;
    dgProgress.setSaved(dgProgress.saved().filter(w => w.de !== de));
    queue = queue.filter(x => x !== de);
    if(current === de) nextCard(); else render();
    return;
  }
  if(b.id === "export") return exportData();
});
document.addEventListener("keydown", e => {
  const t = e.target instanceof Element ? e.target : document.body;
  if(!current || t.closest("input,select,textarea,label") || e.altKey || e.ctrlKey || e.metaKey) return;
  if(!shown && (e.key === " " || e.key === "Enter") && !t.closest("button,a")){e.preventDefault(); shown = true; render();}
  else if(shown && e.key === "1"){grade(false);}
  else if(shown && e.key === "2"){grade(true);}
});
langSel.addEventListener("change", () => {try{localStorage.setItem(LANG_KEY, langSel.value);}catch(e){} render();});
document.addEventListener("dg-progress-change", () => {if(!current) startSession(); else render();});

function lesenDone(){try{const v = JSON.parse(localStorage.getItem(LESEN_DONE) || "[]"); return Array.isArray(v) ? v.filter(x => typeof x === "string" && x.length <= 80) : [];}catch(e){return [];}}
function msg(text, ok){const m = $("msg"); m.textContent = text; m.className = "msg " + (ok ? "ok" : "err");}

function exportData(){
  const data = {app: "deutsch-taeglich", version: 1, exported: dgProgress.today(),
                done: dgProgress.done(), saved: dgProgress.saved(), lesenDone: lesenDone()};
  try{
    const blob = new Blob([JSON.stringify(data, null, 2)], {type: "application/json"});
    const a = document.createElement("a");
    a.href = URL.createObjectURL(blob); a.download = "deutsch-taeglich-fortschritt-" + data.exported + ".json";
    document.body.appendChild(a); a.click(); a.remove();
    setTimeout(() => URL.revokeObjectURL(a.href), 1000);
    msg(`Exportiert: ${n(data.done.length, "Lektion", "Lektionen")}, ${n(data.saved.length, "Wort", "Wörter")}.`, true);
  }catch(e){msg("Der Export hat in diesem Browser nicht funktioniert.", false);}
}

$("import").addEventListener("change", e => {
  const file = e.target.files && e.target.files[0];
  e.target.value = "";
  if(!file) return;
  if(file.size > 2000000){msg("Die Datei ist zu groß. Bitte wähle eine exportierte Fortschritts-Datei.", false); return;}
  const reader = new FileReader();
  reader.onload = () => {
    let data;
    try{data = JSON.parse(reader.result);}catch(err){msg("Die Datei ist keine gültige Fortschritts-Datei.", false); return;}
    if(!data || data.app !== "deutsch-taeglich" || !Array.isArray(data.done) || !Array.isArray(data.saved)){
      msg("Die Datei ist keine gültige Fortschritts-Datei.", false); return;
    }
    const done = data.done.filter(d => typeof d === "string" && dgProgress.DATE.test(d));
    const incoming = data.saved.map(dgProgress.cleanWord).filter(Boolean).slice(0, 5000);
    const have = dgProgress.saved(), byDe = new Map(have.map(w => [w.de, w]));
    let added = 0;
    incoming.forEach(w => {if(!byDe.has(w.de)){byDe.set(w.de, w); added++;}});
    const doneBefore = dgProgress.done().length;
    const okA = dgProgress.setDone(dgProgress.done().concat(done));
    const okB = dgProgress.setSaved(Array.from(byDe.values()));
    if(Array.isArray(data.lesenDone)){
      const merged = Array.from(new Set(lesenDone().concat(data.lesenDone.filter(x => typeof x === "string" && x.length <= 80))));
      try{localStorage.setItem(LESEN_DONE, JSON.stringify(merged));}catch(err){}
    }
    if(!okA || !okB){msg("Der Browser erlaubt hier kein Speichern (privates Fenster?).", false); return;}
    const newDone = dgProgress.done().length - doneBefore;
    msg(`Eingelesen: ${n(newDone, "neue Lektion", "neue Lektionen")}, ${n(added, "neues Wort", "neue Wörter")}.`, true);
    startSession();
  };
  reader.onerror = () => msg("Die Datei konnte nicht gelesen werden.", false);
  reader.readAsText(file);
});

startSession();
</script>
</body>
</html>
'''

html = (TEMPLATE.replace("__OPTIONS__", options).replace("__CORE__", CORE_JS)
        .replace("__DATA__", payload))
(OUT / "wiederholen.html").write_text(html, encoding="utf-8")
print(f"wiederholen.html -> {OUT}  ({len(words)} words, {len(lessons)} lessons)")
