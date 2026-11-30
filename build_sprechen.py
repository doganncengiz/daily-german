#!/usr/bin/env python3
"""Generate the B2 speaking-exam phrase bank (Sprechen Teil 1A, DTB B2).

Reads sprechen_themen.json and writes <out>/sprechen-b2.html: exam format,
general Redemittel, and one phrase set per official topic.
"""

import json
import sys
from pathlib import Path


GEN = Path(__file__).parent
OUT = Path(sys.argv[1]) if len(sys.argv) > 1 else GEN
data = json.loads((GEN / "sprechen_themen.json").read_text(encoding="utf-8"))

phrase_count = (
    sum(len(g["phrasen"]) for g in data["allgemein"])
    + sum(len(g["phrasen"]) for t in data["themen"] for g in t["gruppen"])
)
example_count = sum(len(t.get("beispiele", [])) for t in data["themen"])
payload = json.dumps(data, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")

template = r'''<!DOCTYPE html>
<html lang="de">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Sprechen B2 – Über ein Thema sprechen — Deutsch täglich</title>
<style>
  :root{color-scheme:light;
    --page-bg:#fff;--card-bg:#f6f2e9;--accent-bg:#f8ece4;--accent-strong:#f1dccf;
    --accent:#7a4a35;--accent-soft:#a9806c;--heading:#1c1c1c;--body:#2c2c2a;
    --muted:#77736b;--border:#eadccf;--border-soft:#eae5d6;
    --good:#3f6b3f;--good-bg:#e6f0e1;--bad:#8b3e32;--bad-bg:#f6e7e3;}
  *{box-sizing:border-box;}
  html{font-size:14px;}
  body{font-family:"Segoe UI",Helvetica,Arial,sans-serif;background:var(--page-bg);
    color:var(--body);margin:0;padding:26px 24px 80px;}
  button,select{font:inherit;}
  .wrap{max-width:860px;margin:0 auto;}
  .back{font-size:.85rem;margin:0 0 16px;display:flex;flex-wrap:wrap;gap:8px;align-items:center;}
  .back a{color:#8c8778;text-decoration:none;}
  .back span{color:#cfc8b4;}
  .meta-row{display:flex;flex-wrap:wrap;gap:10px;margin-bottom:18px;}
  .badge{display:inline-block;padding:8px 16px;border-radius:999px;
    font-size:.85rem;font-weight:600;background:var(--accent-strong);color:var(--accent);}
  h1{font-size:1.65rem;line-height:1.25;color:var(--heading);margin:0 0 8px;}
  .intro{font-size:.98rem;line-height:1.7;color:#55514a;margin:0 0 20px;}

  .bar{display:flex;flex-wrap:wrap;gap:8px;align-items:center;margin:0 0 18px;}
  .mode-tabs{display:flex;flex-wrap:wrap;gap:8px;flex:1 1 auto;}
  .mode-tabs button,.chip{border:1px solid var(--border);border-radius:999px;
    padding:10px 17px;background:#fff;color:var(--accent);font-weight:700;cursor:pointer;}
  .mode-tabs button.active,.chip.active{background:var(--accent);border-color:var(--accent);color:#fff;}
  .bar select{background:#fff;border:1px solid var(--border);color:var(--body);
    border-radius:999px;padding:10px 16px;font-weight:600;cursor:pointer;}
  button:focus-visible,select:focus-visible,summary:focus-visible{outline:3px solid #e6c9b8;outline-offset:2px;}
  .view{display:none;}.view.active{display:block;}

  .card{background:var(--card-bg);border-radius:20px;padding:24px 28px;margin:0 0 14px;}
  .card.accent{background:var(--accent-bg);}
  .label{text-transform:uppercase;letter-spacing:.12em;font-size:.74rem;
    color:var(--accent-soft);font-weight:700;margin:0 0 8px;display:block;}
  h2{font-size:1.2rem;color:var(--heading);margin:0 0 10px;line-height:1.35;}
  h3{font-size:1.02rem;color:var(--accent);margin:0 0 4px;}
  p{line-height:1.7;margin:0 0 10px;}
  p:last-child{margin-bottom:0;}
  .hint{font-size:.86rem;color:var(--muted);margin:0 0 12px;}
  ul.plain,ol.plain{margin:0;padding-left:20px;line-height:1.7;}
  ul.plain li,ol.plain li{margin:0 0 6px;}

  .steps{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:10px;margin:14px 0 4px;}
  .step{background:rgba(255,255,255,.7);border-radius:14px;padding:12px 14px;}
  .step b{display:block;color:var(--accent);font-size:.95rem;margin-bottom:2px;}
  .step small{display:block;color:var(--muted);font-size:.74rem;font-weight:700;
    text-transform:uppercase;letter-spacing:.07em;margin-bottom:6px;}
  .step span{font-size:.86rem;line-height:1.5;display:block;}

  ul.phrases{list-style:none;margin:0;padding:0;}
  ul.phrases li{padding:10px 0;border-top:1px solid var(--border-soft);}
  ul.phrases li:first-child{border-top:none;padding-top:4px;}
  .de{font-size:1rem;line-height:1.55;color:var(--heading);font-weight:600;}
  .tx{font-size:.86rem;line-height:1.5;color:var(--muted);margin-top:3px;}
  body.no-tx .tx{display:none;}

  .chips{display:flex;flex-wrap:wrap;gap:8px;margin:0 0 16px;}
  .chip{padding:8px 14px;font-size:.9rem;}
  .task{font-size:1.02rem;line-height:1.65;color:var(--heading);font-weight:600;margin:0 0 12px;}
  .tip{background:rgba(255,255,255,.7);border-radius:14px;padding:12px 14px;font-size:.9rem;line-height:1.6;}
  .tip b{color:var(--accent);}

  dl.vocab{margin:0;display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);gap:0 18px;}
  dl.vocab div{padding:9px 0;border-top:1px solid var(--border-soft);min-width:0;}
  dl.vocab dt{font-weight:650;color:var(--heading);overflow-wrap:anywhere;}
  dl.vocab dd{margin:2px 0 0;font-size:.86rem;color:var(--muted);}
  .mistake{padding:10px 0;border-top:1px solid var(--border-soft);}
  .mistake:first-of-type{border-top:none;padding-top:4px;}
  .mistake .bad{color:var(--bad);text-decoration:line-through;text-decoration-thickness:1px;}
  .mistake .good{color:var(--good);font-weight:650;margin-top:2px;}
  .mistake .why{font-size:.84rem;color:var(--muted);margin-top:3px;}
  details.ex{border-top:1px solid var(--border-soft);padding:12px 0;}
  details.ex:first-of-type{border-top:none;}
  details.ex summary{cursor:pointer;color:var(--accent);font-weight:700;font-size:.98rem;}
  details.ex summary small{color:var(--muted);font-weight:600;margin-left:6px;}
  .part{margin-top:12px;}
  .part small{display:block;text-transform:uppercase;letter-spacing:.08em;color:var(--accent-soft);
    font-size:.68rem;font-weight:700;margin-bottom:3px;}
  .part p{margin:0;line-height:1.7;color:#55514a;}
  .part p b{color:var(--heading);font-weight:650;}
  .note{margin-top:24px;font-size:.8rem;color:#8b877f;font-style:italic;line-height:1.7;}
  .note a{color:inherit;}

  @media(max-width:720px){
    body{padding:20px 12px 70px;}
    .card{padding:20px 18px;border-radius:16px;}
    .steps{grid-template-columns:1fr 1fr;}
    dl.vocab{grid-template-columns:1fr;}
    .mode-tabs button{padding:9px 13px;}
  }
  @media(max-width:420px){.steps{grid-template-columns:1fr;}}
</style>
</head>
<body>
<main class="wrap">
  <p class="back"><a href="index.html">&larr; Alle Lektionen</a><span>&middot;</span><a href="woerterbuch.html">Wörterbuch</a><span>&middot;</span><a href="verben-mit-praepositionen.html">Verben + Präpositionen</a></p>
  <div class="meta-row"><span class="badge">8 Themen</span><span class="badge">__COUNT__ Redemittel</span><span class="badge">__EXAMPLES__ Beispielvorträge</span><span class="badge">Deutsch-Test für den Beruf B2</span></div>
  <h1>Sprechen B2 – Über ein Thema sprechen</h1>
  <p class="intro">Vorbereitung auf <b>Sprechen Teil 1A</b>: Du sprichst etwa zwei Minuten frei über ein berufliches Thema. Hier findest du den Ablauf der Prüfung, Redemittel für jeden Vortrag und fertige Bausteine und je zwei Beispielvorträge für alle acht Themen. Lies sie, wähle deine Lieblingssätze aus und baue daraus deinen eigenen Vortrag.</p>

  <div class="bar">
    <nav class="mode-tabs" aria-label="Bereich wählen">
      <button type="button" class="active" data-view="pruefung">Prüfung &amp; Aufbau</button>
      <button type="button" data-view="allgemein">Allgemeine Redemittel</button>
      <button type="button" data-view="themen">Die 8 Themen</button>
    </nav>
    <select id="langSelect" aria-label="Sprache der Übersetzung">
      <option value="de">Nur Deutsch</option>
      <option value="en" selected>English</option>
      <option value="tr">Türkçe</option>
    </select>
  </div>

  <section id="pruefung" class="view active">
    <div class="card accent">
      <span class="label">So läuft Teil 1 ab</span>
      <h2>Zwei Themen werden angeboten – eines wählst du</h2>
      <p>Die mündliche Prüfung ist eine Paarprüfung und dauert insgesamt etwa 16 Minuten. Es gibt keine Vorbereitungszeit. Auf deinem Aufgabenblatt stehen <b>zwei der acht Themen</b>; du wählst eines davon.</p>
      <div class="steps">
        <div class="step"><small>ca. 2 Min.</small><b>Teil 1A</b><span>Du sprichst frei über dein Thema.</span></div>
        <div class="step"><small>ca. 2 Min.</small><b>Teil 1B</b><span>Die Prüferin / der Prüfer stellt dir vertiefende Fragen.</span></div>
        <div class="step"><small>ca. ½ Min.</small><b>Teil 1C</b><span>Deine Partnerin / dein Partner erklärt einen Punkt aus deinen Antworten – und du später einen aus ihren.</span></div>
        <div class="step"><small>danach</small><b>Teil 2 und 3</b><span>Gespräch unter Kollegen (ca. 3 Min.) und Lösungswege diskutieren (ca. 4 Min.).</span></div>
      </div>
    </div>

    <div class="card">
      <span class="label">Strategie</span>
      <h2>Wie viele Themen muss ich vorbereiten?</h2>
      <p>Weil du nur zwei der acht Themen zur Auswahl bekommst, bist du erst mit <b>sieben vorbereiteten Themen</b> ganz sicher, dass eines davon dabei ist. Der Aufwand ist kleiner, als er klingt: Viele Bausteine passen zu mehreren Themen (Arbeitgeber ↔ Arbeitsumfeld, Arbeitssuche ↔ Bewerbungsgespräch, Produkt ↔ Geschäftsidee).</p>
      <p>Während die andere Person spricht, mach dir <b>Notizen</b> – in Teil 1C musst du einen Punkt aus ihren Aussagen mit eigenen Worten erklären.</p>
    </div>

    <div class="card">
      <span class="label">Bauplan</span>
      <h2>Zwei Minuten in vier Schritten</h2>
      <ol class="plain">
        <li><b>Einstieg (ca. 15 Sekunden):</b> Thema nennen, ein Satz Überblick.</li>
        <li><b>Drei bis vier Punkte (je ca. 25–30 Sekunden):</b> Nimm die Stichpunkte aus der Aufgabe in Klammern als Gliederung. Pro Punkt: Aussage → Begründung → Beispiel.</li>
        <li><b>Persönliche Bewertung:</b> Was denkst du selbst darüber? Ein Vergleich (früher/heute, Heimatland/Deutschland) wirkt differenziert.</li>
        <li><b>Schluss (ca. 10 Sekunden):</b> ein Satz Zusammenfassung oder Ausblick.</li>
      </ol>
      <p class="hint" style="margin-top:12px;">Faustregel: Zwei Minuten sind ungefähr 200 bis 250 gesprochene Wörter. Sprich deinen Vortrag einmal mit Stoppuhr – wer nach einer Minute fertig ist, braucht mehr Beispiele.</p>
    </div>

    <div class="card">
      <span class="label">Bewertung</span>
      <h2>Darauf achten die Prüfenden</h2>
      <ul class="plain">
        <li><b>Kommunikative Aufgabenbewältigung:</b> Sprichst du wirklich zum Thema, ausführlich genug und im passenden Ton? Dieses Kriterium wird in jedem Prüfungsteil einzeln bewertet.</li>
        <li><b>Aussprache und Intonation:</b> Deutlich und in ruhigem Tempo sprechen ist wichtiger als schnell sprechen.</li>
        <li><b>Formale Richtigkeit:</b> Verbposition, Kasus, Endungen. Eigene Fehler selbst zu korrigieren ist ausdrücklich positiv.</li>
        <li><b>Spektrum sprachlicher Mittel:</b> Abwechslung zeigen – Nebensätze, Konnektoren, treffender Wortschatz statt immer „gut“ und „wichtig“.</li>
      </ul>
      <p class="hint" style="margin-top:12px;">Die letzten drei Kriterien gelten für die gesamte mündliche Prüfung, nicht nur für Teil 1.</p>
    </div>

    <div class="card">
      <span class="label">Häufige Fehler</span>
      <h2>Was Punkte kostet</h2>
      <ul class="plain">
        <li><b>Auswendig gelernt aufsagen.</b> Lerne Bausteine und Stichwörter, keinen ganzen Text – bei der ersten Prüferfrage fällt es sonst auf.</li>
        <li><b>Zu allgemein bleiben.</b> „Ein gutes Team ist wichtig“ reicht nicht; sag, warum, und gib ein Beispiel.</li>
        <li><b>Nur aufzählen.</b> „Zuerst …, dann …, dann …“ ohne Begründung klingt nach B1.</li>
        <li><b>Kein Schluss.</b> Mit „Das ist alles“ aufzuhören verschenkt den letzten Eindruck.</li>
      </ul>
    </div>
  </section>

  <section id="allgemein" class="view">
    <p class="hint">Diese Sätze funktionieren bei jedem der acht Themen. Such dir aus jeder Gruppe ein bis zwei aus, die zu dir passen, und benutze immer dieselben – dann kommen sie in der Prüfung automatisch.</p>
    <div id="allgemeinBox"></div>
  </section>

  <section id="themen" class="view">
    <div class="chips" id="chips" role="tablist" aria-label="Thema wählen"></div>
    <div id="themaBox"></div>
  </section>

  <p class="note">Ablauf, Themen und Bewertungskriterien nach dem offiziellen Übungstest 1 „Deutsch-Test für den Beruf B2“ (telc gGmbH / BAMF). Die Redemittel, Beispielvorträge, Prüferfragen und Fehlerbeispiele sind eigene Formulierungen für diesen Kurs und noch nicht von einer Lehrkraft gegengelesen; die Prüferfragen sind Beispiele, keine offiziellen Fragen.</p>
</main>

<script>
const DATA = __DATA__;
const LANG_KEY = "dg-lang";
const TOPIC_KEY = "dg-sprechen-thema";
const langSelectEl = document.getElementById("langSelect");
const OFFERED = ["de","en","tr"];

function esc(value){return String(value).replace(/[&<>"']/g, c => ({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"})[c]);}
// Shared "dg-lang" key: this page only has English and Turkish translations,
// so any other saved language falls back to English without overwriting it.
try{const saved=localStorage.getItem(LANG_KEY);langSelectEl.value=OFFERED.includes(saved)?saved:"en";}catch(e){}
function tx(item){const lang=langSelectEl.value;return lang==="tr"?item[2]:item[1];}
function phraseList(items){
  return `<ul class="phrases">${items.map(p=>`<li><div class="de">${esc(p[0])}</div><div class="tx">${esc(tx(p))}</div></li>`).join("")}</ul>`;
}
function groupCard(group){
  return `<div class="card"><h3>${esc(group.titel)}</h3>${group.hinweis?`<p class="hint">${esc(group.hinweis)}</p>`:""}${phraseList(group.phrasen)}</div>`;
}

// Example talks mark reused Redemittel with *asterisks*; escape first, then bold them.
function mark(text){return esc(text).replace(/\*(.+?)\*/g,"<b>$1</b>");}
function words(ex){return ex.teile.map(p=>p[1].replace(/\*/g,"")).join(" ").split(/\s+/).length;}
function exampleCard(t){
  if(!t.beispiele||!t.beispiele.length)return "";
  return `<div class="card"><h3>Beispielvorträge</h3><p class="hint">Abschnitt für Abschnitt aus den Bausteinen oben gebaut. <b>Fett</b> = Redemittel aus der Liste, normal = eigener Inhalt. Die Beispiele sind bewusst kurz (ca. 1½ Minuten): Ersetze den Inhalt durch deine eigene Geschichte und ergänze pro Abschnitt ein Detail, dann bist du bei zwei Minuten.</p>${t.beispiele.map((ex,i)=>`<details class="ex"${i===0?" open":""}><summary>${esc(ex.titel)}<small>${words(ex)} Wörter</small></summary>${ex.teile.map(p=>`<div class="part"><small>${esc(p[0])}</small><p>${mark(p[1])}</p></div>`).join("")}</details>`).join("")}</div>`;
}

function renderAllgemein(){
  document.getElementById("allgemeinBox").innerHTML=DATA.allgemein.map(groupCard).join("");
}

let current=1;
try{const n=Number(localStorage.getItem(TOPIC_KEY));if(DATA.themen.some(t=>t.nr===n))current=n;}catch(e){}
function renderChips(){
  document.getElementById("chips").innerHTML=DATA.themen.map(t=>`<button type="button" role="tab" aria-selected="${t.nr===current}" class="chip${t.nr===current?" active":""}" data-nr="${t.nr}">${t.nr}. ${esc(t.kurz)}</button>`).join("");
  document.querySelectorAll("#chips .chip").forEach(b=>b.addEventListener("click",()=>{
    current=Number(b.dataset.nr);
    try{localStorage.setItem(TOPIC_KEY,String(current));}catch(e){}
    renderChips();renderThema();
  }));
}
function renderThema(){
  const t=DATA.themen.find(x=>x.nr===current);
  document.getElementById("themaBox").innerHTML=
    `<div class="card accent"><span class="label">Thema ${t.nr} · Aufgabe</span><p class="task">${esc(t.aufgabe)}</p><div class="tip"><b>Tipp:</b> ${esc(t.tipp)}</div></div>`
    + t.gruppen.map(groupCard).join("")
    + exampleCard(t)
    + `<div class="card"><h3>Wortschatz</h3><dl class="vocab">${t.wortschatz.map(w=>`<div><dt>${esc(w[0])}</dt><dd class="tx">${esc(tx(w))}</dd></div>`).join("")}</dl></div>`
    + `<div class="card"><h3>Mögliche Prüferfragen (Teil 1B)</h3><p class="hint">Beantworte jede Frage laut in zwei bis drei Sätzen.</p><ul class="plain">${t.fragen.map(q=>`<li>${esc(q)}</li>`).join("")}</ul></div>`
    + `<div class="card"><h3>Typische Fehler</h3>${t.fehler.map(f=>`<div class="mistake"><div class="bad">${esc(f[0])}</div><div class="good">${esc(f[1])}</div><div class="why">${esc(f[2])}</div></div>`).join("")}</div>`;
}
function renderAll(){
  document.body.classList.toggle("no-tx",langSelectEl.value==="de");
  renderAllgemein();renderChips();renderThema();
}
langSelectEl.addEventListener("change",()=>{try{localStorage.setItem(LANG_KEY,langSelectEl.value);}catch(e){}renderAll();});
document.querySelectorAll("[data-view]").forEach(button=>button.addEventListener("click",()=>{
  document.querySelectorAll("[data-view]").forEach(b=>b.classList.toggle("active",b===button));
  document.querySelectorAll(".view").forEach(view=>view.classList.toggle("active",view.id===button.dataset.view));
}));
renderAll();
</script>
</body>
</html>
'''

html = template.replace("__COUNT__", str(phrase_count)).replace("__EXAMPLES__", str(example_count)).replace("__DATA__", payload)
(OUT / "sprechen-b2.html").write_text(html, encoding="utf-8")
print(f"sprechen-b2.html -> {OUT}  ({len(data['themen'])} topics, {phrase_count} phrases)")
