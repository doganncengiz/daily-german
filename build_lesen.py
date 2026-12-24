#!/usr/bin/env python3
"""Generate the graded reader (same topic at A1, A2, B1, B2 and C1).

Reads every lesen/*.json (one topic per file) and writes <out>/lesen.html: pick a topic and a
level, read the text, tap marked words for a translation, answer three
comprehension questions with instant feedback.
"""

import json
import sys
from pathlib import Path


GEN = Path(__file__).parent
OUT = Path(sys.argv[1]) if len(sys.argv) > 1 else GEN
NIVEAUS = ["A1", "A2", "B1", "B2", "C1"]
MONTHS = ["Januar", "Februar", "März", "April", "Mai", "Juni", "Juli",
          "August", "September", "Oktober", "November", "Dezember"]

# One topic per file. Topics that retell a lesson carry its date ("datum")
# and are listed newest first; free topics without a date come last.
themen = []
for f in sorted((GEN / "lesen").glob("*.json")):
    try:
        thema = json.loads(f.read_text(encoding="utf-8"))
    except json.JSONDecodeError as err:
        sys.exit(f"lesen/{f.name}: kein gültiges JSON ({err})")
    thema["_file"] = f.name
    themen.append(thema)
ids = [t["id"] for t in themen]
for dup in {i for i in ids if ids.count(i) > 1}:
    sys.exit(f'lesen/: die id "{dup}" kommt mehrfach vor')
# "bereich" is the area of life a topic belongs to; the planned app sorts by it.
BEREICHE = ["Ämter und Papiere", "Unterwegs", "Arbeit und Geld",
            "Feste und Bräuche", "Freizeit und Sport", "Natur und Wissen",
            "Wohnen", "Gesundheit und Alltag", "Familie und Lernen"]
for t in themen:
    if t.get("bereich") not in BEREICHE:
        sys.exit(f'lesen/{t["_file"]}: "bereich" fehlt oder ist unbekannt '
                 f'(erlaubt: {", ".join(BEREICHE)})')
dated = sorted((t for t in themen if t.get("datum")), key=lambda t: t["datum"], reverse=True)
themen = dated + [t for t in themen if not t.get("datum")]
for thema in themen:
    datum = thema.get("datum")
    if datum:
        y, m, d = (int(x) for x in datum.split("-"))
        thema["gruppe"] = f"{MONTHS[m - 1]} {y}"
        thema["tag"] = f"{d}.{m}."
        thema["lektion"] = (f"German_Lesson_{datum}.html"
                            if (GEN / "lektionen" / f"German_Lesson_{datum}.html").exists() else "")
    else:
        thema["gruppe"] = "Weitere Themen"
data = {"niveaus": NIVEAUS, "themen": themen}

# Each *marked* word in a text belongs to the vocabulary entry at the same
# position, so the two counts have to match.
LANGS = ("de", "en", "tr", "sq", "uk", "ar", "fa")
text_count = 0
for thema in data["themen"]:
    for niveau in data["niveaus"]:
        where = f'{thema["_file"]} {niveau}'
        text = thema.get("texte", {}).get(niveau)
        if text is None:
            sys.exit(f"lesen/{where} fehlt")
        stars = sum(p.count("*") for p in text["absaetze"])
        if stars % 2 or stars // 2 != len(text["woerter"]):
            sys.exit(f"lesen/{where} hat {stars / 2:g} markierte Wörter, "
                     f'aber {len(text["woerter"])} Einträge in "woerter"')
        for wort in text["woerter"]:
            missing = [k for k in LANGS if not wort.get(k)]
            if missing:
                sys.exit(f'lesen/{where} "{wort.get("de")}" ohne {missing}')
        for frage in text["fragen"]:
            if not 0 <= frage["c"] < len(frage["o"]):
                sys.exit(f'lesen/{where} Frage "{frage["q"]}" hat ungültiges "c"')
        text_count += 1

# Narration is optional: a text gets a player only if audio/manifest.json
# lists its MP3; the files are served from the audio site (lesen_audio.py).
import lesen_audio
_published = lesen_audio.published(Path(__file__).resolve().parent)
audio = [f'{t["id"]}|{n}' for t in data["themen"] for n in data["niveaus"]
         if f'lesen-{t["id"]}-{n}.mp3' in _published]

# Optional hand-picked Unsplash photo per topic (lesen_bilder.json, same
# records and validation as the app feed). Unsplash's API terms require the
# hotlinked URL and a credit linking the photographer and the photo page.
from build_feed import image_metadata
UTM = "utm_source=lexicon_atlas&utm_medium=referral"
def with_utm(link):
    return link if "utm_source=" in link else link + ("&" if "?" in link else "?") + UTM
_bilder_path = GEN / "lesen_bilder.json"
_bilder = json.loads(_bilder_path.read_text(encoding="utf-8")) if _bilder_path.exists() else {}
_photo_warnings = []
for thema in themen:
    bild = image_metadata(_bilder.get(thema["id"]), thema["id"], _photo_warnings)
    if bild:
        bild["authorLink"] = with_utm(bild["authorLink"])
        bild["photoLink"] = with_utm(bild["photoLink"])
        thema["bild"] = bild
for warning in _photo_warnings:
    print("Warnung:", warning, file=sys.stderr)
photo_count = sum(1 for t in themen if "bild" in t)

for thema in themen:
    del thema["_file"]
payload = json.dumps(data, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")

template = r'''<!DOCTYPE html>
<html lang="de">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Lesen A1–C1 — Deutsch täglich</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=Source+Serif+4:opsz,wght@8..60,400;8..60,600;8..60,700&display=swap" rel="stylesheet">
<style>
  :root{color-scheme:light;
    --page-bg:#fff;--card-bg:#fff;--accent-bg:#f6f5f1;--accent-strong:#ebe9e3;
    --ink:#121212;--accent:#c4420f;--accent-soft:#c4420f;--heading:#121212;--body:#2b2b2b;
    --muted:#6e6e6a;--border:#dcdbd6;--border-soft:#ebeae5;--rule:#121212;
    --serif:"Source Serif 4",Georgia,"Times New Roman",serif;
    --sans:"Inter",-apple-system,"Segoe UI",Helvetica,Arial,sans-serif;
    --good:#2f6b3a;--good-bg:#e7f0e6;--bad:#a1321f;--bad-bg:#f8e8e4;}
  *{box-sizing:border-box;}
  html{font-size:15px;}
  body{font-family:var(--sans);background:var(--page-bg);-webkit-font-smoothing:antialiased;
    color:var(--body);margin:0;padding:22px 24px 110px;}
  button,select{font:inherit;}
  .wrap{max-width:760px;margin:0 auto;}
  .top{display:flex;flex-wrap:wrap;gap:8px 16px;align-items:center;justify-content:space-between;margin:0 0 14px;}
  .back{font-size:.82rem;margin:0;display:flex;flex-wrap:wrap;gap:8px;align-items:center;
    font-weight:600;letter-spacing:.01em;}
  .back a{display:inline-flex;align-items:center;gap:6px;color:var(--ink);text-decoration:none;background:#fff;
    border:1px solid var(--border);border-radius:999px;padding:7px 14px;box-shadow:0 1px 2px rgba(0,0,0,.06);
    transition:border-color .15s,background .15s;}
  .back a:hover{border-color:var(--ink);background:var(--accent-bg);}
  .back a:active{background:var(--accent-strong);}
  .back a:first-child{background:var(--ink);border-color:var(--ink);color:#fff;}
  .back a:first-child:hover{background:#333;}
  .back span{display:none;}
  .lang{display:flex;align-items:center;gap:8px;font-size:.8rem;color:var(--muted);font-weight:600;}
  .lang select{background:#fff;border:1px solid var(--border);color:var(--ink);
    border-radius:4px;padding:7px 12px;font-weight:600;cursor:pointer;}
  h1{font-family:var(--serif);font-weight:700;font-size:2.35rem;line-height:1.12;letter-spacing:-.01em;
    color:var(--heading);margin:0 0 12px;padding-top:18px;border-top:3px solid var(--rule);}
  .intro{font-family:var(--serif);font-size:1.12rem;line-height:1.6;color:#3d3d3a;margin:0 0 24px;}
  .pick{font-size:.72rem;text-transform:uppercase;letter-spacing:.12em;color:var(--muted);
    font-weight:700;margin:0 0 8px;}
  .chips{display:flex;flex-wrap:wrap;gap:8px;margin:0 0 22px;}
  .chip{border:1px solid var(--border);border-radius:999px;padding:8px 16px;background:#fff;
    color:var(--ink);font-weight:600;cursor:pointer;font-size:.9rem;}
  .chip:hover{border-color:var(--ink);}
  .chip.active{background:var(--ink);border-color:var(--ink);color:#fff;}
  .topicbar{display:flex;gap:8px;margin:0 0 18px;}
  .topicbar select{flex:1;min-width:0;background:#fff;border:1px solid var(--border);color:var(--ink);
    border-radius:4px;padding:9px 14px;font-weight:600;font-size:.95rem;cursor:pointer;}
  .topicbar select:hover{border-color:var(--ink);}
  .topicbar .chip{flex:none;border-radius:4px;padding:8px 14px;}
  .src{font-size:.84rem;color:var(--muted);margin:-4px 0 14px;}
  .src a{color:var(--ink);font-weight:600;text-decoration:underline;text-decoration-color:var(--accent);
    text-decoration-thickness:2px;text-underline-offset:3px;}
  .src a::after{content:" →";}
  .src a:hover{color:var(--accent);}
  .note a{color:inherit;}
  .chip .ok{margin-left:5px;font-weight:700;color:var(--accent);}
  .chip.active .ok{color:#fff;}
  .levels .chip{min-width:58px;text-align:center;}
  button:focus-visible,select:focus-visible{outline:2px solid var(--accent);outline-offset:2px;}

  .card{background:var(--card-bg);border-radius:0;padding:18px 0 26px;margin:0;
    border-top:1px solid var(--rule);}
  .label{text-transform:uppercase;letter-spacing:.12em;font-size:.7rem;
    color:var(--accent);font-weight:700;margin:0 0 6px;display:block;}
  h2{font-family:var(--serif);font-weight:700;font-size:1.75rem;letter-spacing:-.005em;
    color:var(--heading);margin:0 0 12px;line-height:1.2;}
  h3{font-family:var(--serif);font-weight:700;font-size:1.25rem;color:var(--heading);margin:0 0 4px;}
  .photo-wrap{margin:0 0 18px;}
  .photo{margin:0;height:260px;border-radius:4px;overflow:hidden;}
  .photo img{display:block;width:100%;height:100%;object-fit:cover;}
  .credit{font-size:.75rem;color:var(--muted);margin:6px 0 0;}
  .credit a{color:inherit;text-decoration:underline;text-decoration-color:var(--border);text-underline-offset:2px;}
  .credit a:hover{color:var(--ink);text-decoration-color:var(--ink);}
  .text p{font-family:var(--serif);font-size:1.2rem;line-height:1.75;color:#1f1f1f;margin:0 0 16px;}
  .text p:last-child{margin-bottom:0;}
  .hint{font-size:.84rem;color:var(--muted);line-height:1.6;margin:0 0 12px;}
  .w{border:none;background:none;padding:0;color:inherit;cursor:pointer;font-weight:600;
    border-bottom:2px dotted var(--accent);line-height:1.3;}
  .w:hover{border-bottom-style:solid;}
  .nw{white-space:nowrap;}
  .w.on{background:var(--accent-strong);border-bottom-style:solid;border-radius:2px 2px 0 0;}

  .player{display:flex;align-items:center;flex-wrap:wrap;gap:8px;margin:0 0 20px;}
  .pl{border:1px solid var(--border);background:#fff;color:var(--ink);border-radius:4px;
    height:40px;padding:0 14px;font-weight:600;font-size:.86rem;cursor:pointer;}
  .pl:hover{border-color:var(--ink);}
  .pl.play{min-width:110px;background:var(--ink);border-color:var(--ink);color:#fff;}
  .pl.play:hover{background:#333;}
  .pl-time{font-size:.8rem;color:var(--muted);font-variant-numeric:tabular-nums;margin-left:2px;}

  dl.vocab{margin:0;display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);gap:0 24px;}
  dl.vocab div{padding:9px 0;border-top:1px solid var(--border-soft);min-width:0;}
  dl.vocab dt{font-weight:600;color:var(--heading);overflow-wrap:anywhere;}
  dl.vocab dd{margin:2px 0 0;font-size:.86rem;color:var(--muted);line-height:1.5;}
  dl.vocab dd[dir=rtl]{font-size:1rem;line-height:1.7;}

  .q{padding:14px 0;border-top:1px solid var(--border-soft);}
  .q:first-of-type{border-top:none;padding-top:6px;}
  .q p{font-family:var(--serif);font-size:1.08rem;font-weight:600;color:var(--heading);margin:0 0 10px;line-height:1.45;}
  .opts{display:grid;gap:6px;}
  .opt{display:flex;gap:10px;align-items:flex-start;text-align:left;border:1px solid var(--border);
    border-radius:4px;padding:10px 14px;background:#fff;color:var(--body);cursor:pointer;line-height:1.5;}
  .opt:hover:not(:disabled){border-color:var(--ink);}
  .opt b{flex:none;color:var(--muted);font-weight:600;}
  .opt:disabled{cursor:default;color:var(--muted);}
  .opt.right{background:var(--good-bg);border-color:var(--good);color:var(--good);font-weight:600;}
  .opt.wrong{background:var(--bad-bg);border-color:var(--bad);color:var(--bad);}
  .opt.right b,.opt.wrong b{color:inherit;}
  .result{margin-top:14px;padding:12px 16px;border-radius:0;background:var(--accent-bg);
    border-left:3px solid var(--accent);line-height:1.6;font-weight:600;color:var(--ink);font-size:.92rem;}
  .actions{display:flex;flex-wrap:wrap;gap:10px;justify-content:flex-end;margin-top:20px;}
  .btn{border:1px solid var(--ink);border-radius:4px;padding:11px 18px;background:var(--ink);
    color:#fff;font-weight:600;cursor:pointer;}
  .btn:hover{background:#333;}
  .btn.ghost{background:#fff;color:var(--ink);}
  .btn.ghost:hover{background:var(--accent-bg);}

  .gloss{position:fixed;left:0;right:0;bottom:0;z-index:5;padding:0 12px 12px;display:none;pointer-events:none;}
  .gloss.show{display:block;}
  .gloss-in{max-width:760px;margin:0 auto;background:var(--ink);color:#fff;border-radius:4px;
    border-top:3px solid var(--accent);box-shadow:0 8px 24px rgba(0,0,0,.18);
    padding:13px 16px;display:flex;gap:12px;align-items:flex-start;pointer-events:auto;}
  .gloss-in div{flex:1;min-width:0;}
  .gloss-in b{display:block;font-family:var(--serif);font-size:1.12rem;}
  .gloss-in span{display:block;font-size:.95rem;line-height:1.5;opacity:.88;margin-top:2px;}
  .gloss-in span[dir=rtl]{font-size:1.1rem;}
  .gloss-in button{flex:none;border:none;background:rgba(255,255,255,.14);color:#fff;border-radius:4px;
    width:32px;height:32px;cursor:pointer;font-size:1.1rem;line-height:1;}
  .note{margin-top:28px;padding-top:14px;border-top:1px solid var(--border);font-size:.78rem;
    color:var(--muted);line-height:1.7;}

  @media(max-width:720px){
    body{padding:16px 16px 110px;}
    h1{font-size:1.85rem;}
    h2{font-size:1.4rem;}
    .text p{font-size:1.12rem;line-height:1.7;}
    .photo{height:200px;}
    dl.vocab{grid-template-columns:1fr;}
    .levels{display:grid;grid-template-columns:repeat(5,minmax(0,1fr));gap:6px;}
    .levels .chip{min-width:0;padding:8px 4px;}
  }
</style>
</head>
<body>
<main class="wrap">
  <div class="top">
    <p class="back"><a href="index.html">&larr; Alle Lektionen</a><span>&middot;</span><a href="woerterbuch.html">Wörterbuch</a><span>&middot;</span><a href="verben-mit-praepositionen.html">Verben + Präpositionen</a><span>&middot;</span><a href="sprechen-b2.html">Sprechen B2</a><span>&middot;</span><a href="wiederholen.html">Wiederholen</a></p>
    <label class="lang">Übersetzung
      <select id="langSelect">
        <option value="en" selected>English</option>
        <option value="tr">Türkçe</option>
        <option value="sq">Shqip</option>
        <option value="uk">Українська</option>
        <option value="ar">العربية</option>
        <option value="fa">فارسی</option>
      </select>
    </label>
  </div>
  <h1>Lesen A1–C1</h1>
  <p class="intro">Jedes Thema gibt es fünfmal: von <b>A1</b> (ganz einfach) bis <b>C1</b> (anspruchsvoll). Lies zuerst ein Niveau, das dir leichtfällt, und geh dann eine Stufe höher – den Inhalt kennst du dann schon. Tippe auf ein <span style="border-bottom:2px dotted var(--accent-soft);font-weight:650;">markiertes Wort</span>, um die Übersetzung zu sehen.</p>

  <p class="pick">Thema wählen</p>
  <div class="topicbar" id="topics">
    <button type="button" class="chip" id="prevTopic" aria-label="Vorheriges Thema">&larr;</button>
    <select id="topicSelect" aria-label="Thema wählen"></select>
    <button type="button" class="chip" id="nextTopic" aria-label="Nächstes Thema">&rarr;</button>
  </div>
  <p class="pick">Niveau wählen</p>
  <div class="chips levels" id="levels" role="tablist" aria-label="Niveau wählen"></div>

  <div id="box"></div>

  <p class="note">Die Texte sind eigene Formulierungen für diesen Kurs; die Zuordnung zu den Niveaus A1–C1 ist eine Einschätzung und nicht von einer Lehrkraft geprüft. Die Übersetzungen sind maschinell erstellt und nicht von Muttersprachlern geprüft – im Zweifel gilt das deutsche Wort.</p>
</main>

<div class="gloss" id="gloss" role="status" aria-live="polite">
  <div class="gloss-in"><div><b id="glossDe"></b><span id="glossTx"></span></div><button type="button" id="glossClose" aria-label="Übersetzung schließen">&times;</button></div>
</div>

<script>
const DATA = __DATA__;
const LANG_KEY = "dg-lang";
const TOPIC_KEY = "dg-lesen-thema";
const LEVEL_KEY = "dg-lesen-niveau";
const DONE_KEY = "dg-lesen-done";
const AUDIO_BASE = __AUDIO_BASE__;
const AUDIO = __AUDIO__;            // "topic|level" keys that have narration
const RATE_KEY = "dg-audio-rate";   // shared with the lesson players
const RATES = [1, 0.75, 1.25];
const OFFERED = ["en","tr","sq","uk","ar","fa"];
const RTL = ["ar","fa"];
const LETTERS = ["a","b","c","d"];
const $ = id => document.getElementById(id);
const langSelectEl = $("langSelect");

function esc(value){return String(value).replace(/[&<>"']/g, c => ({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"})[c]);}
function load(key){try{return localStorage.getItem(key);}catch(e){return null;}}
function save(key,value){try{localStorage.setItem(key,value);}catch(e){}}

// Shared "dg-lang" key: a saved language this page does not offer (es/fr/it)
// falls back to English without overwriting it.
const savedLang = load(LANG_KEY);
langSelectEl.value = OFFERED.includes(savedLang) ? savedLang : "en";
function tx(item){return item[langSelectEl.value] || item.en;}
function txDir(){return RTL.includes(langSelectEl.value) ? ' dir="rtl" lang="'+langSelectEl.value+'"' : "";}

let topic = DATA.themen.some(t => t.id === load(TOPIC_KEY)) ? load(TOPIC_KEY) : DATA.themen[0].id;
let level = DATA.niveaus.includes(load(LEVEL_KEY)) ? load(LEVEL_KEY) : DATA.niveaus[0];
let done = [];
try{const d = JSON.parse(load(DONE_KEY) || "[]"); if(Array.isArray(d)) done = d;}catch(e){}
let answers = [];   // chosen option per question of the text on screen
let openWord = -1;  // index of the word shown in the gloss bar

function thema(){return DATA.themen.find(t => t.id === topic);}
function current(){return thema().texte[level];}
function isDone(id,niveau){return done.includes(id+"|"+niveau);}

function renderChips(){
  // Topics are grouped by the month of their source lesson, newest first.
  const groups = [];
  DATA.themen.forEach(t => {
    if(!groups.length || groups[groups.length-1][0] !== t.gruppe) groups.push([t.gruppe, []]);
    const n = DATA.niveaus.filter(l => isDone(t.id,l)).length;
    const mark = n === DATA.niveaus.length ? " ✓" : n ? ` (${n}/${DATA.niveaus.length})` : "";
    groups[groups.length-1][1].push(`<option value="${esc(t.id)}"${t.id===topic?" selected":""}>${t.tag?esc(t.tag)+" · ":""}${esc(t.kurz)}${mark}</option>`);
  });
  $("topicSelect").innerHTML = groups.map(g => `<optgroup label="${esc(g[0])}">${g[1].join("")}</optgroup>`).join("");
  $("levels").innerHTML = DATA.niveaus.map(l =>
    `<button type="button" role="tab" aria-selected="${l===level}" class="chip${l===level?" active":""}" data-level="${l}">${l}${isDone(topic,l)?'<span class="ok" aria-label="gelesen">✓</span>':""}</button>`
  ).join("");
}

// Marked words (*so*) become buttons; the n-th one belongs to woerter[n].
function paragraphs(text){
  let n = 0;
  // Punctuation right after a word stays glued to it (no line break before "." etc.).
  return text.absaetze.map(p => "<p>" + esc(p).replace(/\*(.+?)\*([.,;:!?…“”"»)]*)/g, (m,word,punct) => {
    const b = `<button type="button" class="w" data-w="${n++}">${word}</button>`;
    return punct ? `<span class="nw">${b}${punct}</span>` : b;
  }) + "</p>").join("");
}
function wordCount(text){return text.absaetze.join(" ").replace(/\*/g,"").split(/\s+/).filter(Boolean).length;}

function questionHtml(text){
  return text.fragen.map((f,i) => {
    const chosen = answers[i];
    const locked = chosen !== undefined;
    return `<div class="q"><p>${i+1}. ${esc(f.q)}</p><div class="opts">${f.o.map((o,j) => {
      let cls = "opt";
      if(locked && j === f.c) cls += " right";
      else if(locked && j === chosen) cls += " wrong";
      return `<button type="button" class="${cls}" data-q="${i}" data-o="${j}"${locked?" disabled":""}><b>${LETTERS[j]})</b><span>${esc(o)}</span></button>`;
    }).join("")}</div></div>`;
  }).join("");
}

// One Audio object for the whole page; the buttons are redrawn with the card.
const player = new Audio();
player.preload = "metadata";
let rate = RATES.includes(Number(load(RATE_KEY))) ? Number(load(RATE_KEY)) : 1;
function fmt(s){if(!isFinite(s) || s < 0) return "0:00"; s = Math.round(s); return Math.floor(s/60)+":"+String(s%60).padStart(2,"0");}
function rateLabel(){return String(rate).replace(".",",")+"×";}
function hasAudio(){return AUDIO.includes(topic+"|"+level);}
function playerHtml(){
  if(!hasAudio()) return "";
  return `<div class="player"><button type="button" class="pl play" id="plPlay"></button><button type="button" class="pl" id="plBack" aria-label="10 Sekunden zurück">−10</button><button type="button" class="pl" id="plRate"></button><span class="pl-time" id="plTime"></span></div>`;
}
function syncPlayer(){
  const b = $("plPlay");
  if(!b) return;
  const on = !player.paused && !player.ended;
  b.textContent = on ? "⏸ Pause" : "▶ Vorlesen";
  b.setAttribute("aria-pressed", String(on));
  $("plRate").textContent = rateLabel();
  $("plRate").setAttribute("aria-label", "Geschwindigkeit: "+rateLabel());
  $("plTime").textContent = fmt(player.currentTime)+" / "+fmt(player.duration);
}
function loadAudio(){
  player.pause();
  if(hasAudio()){player.src = AUDIO_BASE+"lesen-"+topic+"-"+level+".mp3"; player.playbackRate = rate; player.defaultPlaybackRate = rate;}
  else player.removeAttribute("src");
}
["play","pause","ended","timeupdate","loadedmetadata"].forEach(ev => player.addEventListener(ev, syncPlayer));
player.addEventListener("loadedmetadata", () => {player.playbackRate = rate;});

function nextStep(){
  const li = DATA.niveaus.indexOf(level);
  if(li < DATA.niveaus.length - 1) return {topic, level: DATA.niveaus[li+1], label: `Weiter: ${DATA.niveaus[li+1]} →`};
  const t = DATA.themen[(DATA.themen.indexOf(thema()) + 1) % DATA.themen.length];
  return {topic: t.id, level: DATA.niveaus[0], label: `Nächstes Thema: ${t.kurz} →`};
}

// Topic photo: hotlinked from Unsplash with size parameters (2x for retina,
// width capped at 1600); the box shows the photo's colour while it loads.
const PHOTO_WIDTHS = [480, 760, 1140, 1520];
function photoUrl(url, w){
  w = Math.min(w, 1600);
  return url + (url.includes("?") ? "&" : "?") + "w=" + w + "&h=" + Math.round(w * 0.4) + "&fit=crop&auto=format&q=70";
}
function safeLink(url){return /^https:\/\/unsplash\.com\//.test(url) ? url : "";}
function photoHtml(t){
  const b = t.bild;
  if(!b || !/^https:\/\/images\.unsplash\.com\//.test(b.url)) return "";
  const color = /^#[0-9a-fA-F]{6}$/.test(b.color) ? b.color : "#ebeae5";
  const srcset = PHOTO_WIDTHS.map(w => esc(photoUrl(b.url, w)) + " " + w + "w").join(", ");
  const author = safeLink(b.authorLink), page = safeLink(b.photoLink);
  const name = author ? `<a href="${esc(author)}" target="_blank" rel="noopener">${esc(b.author)}</a>` : esc(b.author);
  const site = page ? `<a href="${esc(page)}" target="_blank" rel="noopener">Unsplash</a>` : "Unsplash";
  return `<div class="photo-wrap"><figure class="photo" style="background:${color}"><img src="${esc(photoUrl(b.url, 760))}" srcset="${srcset}" sizes="(max-width:720px) 100vw, 760px" width="760" height="304" alt="${esc(b.alt || "")}" decoding="async"></figure><p class="credit">Foto: ${name} / ${site}</p></div>`;
}
// A photo that fails to load leaves no empty box behind.
document.addEventListener("error", e => {
  const img = e.target;
  if(img && img.tagName === "IMG" && img.closest(".photo-wrap")) img.closest(".photo-wrap").remove();
}, true);

function renderText(){
  const t = thema(), text = current();
  const total = text.fragen.length;
  const answered = answers.filter(a => a !== undefined).length;
  const right = text.fragen.filter((f,i) => answers[i] === f.c).length;
  let result = "";
  if(answered === total){
    const msg = right === total ? "Alles richtig – dieses Niveau ist geschafft."
      : right === 0 ? "Lies den Text noch einmal in Ruhe und versuch es dann erneut."
      : "Fast! Schau dir die grünen Antworten an und lies die Stelle im Text nach.";
    result = `<div class="result">${right} von ${total} richtig. ${msg}</div>`;
  }
  const next = nextStep();
  $("box").innerHTML =
    `<div class="card">${photoHtml(t)}<span class="label">${esc(t.kurz)} · ${level} · ${wordCount(text)} Wörter</span><h2>${esc(text.titel)}</h2>${t.lektion?`<p class="src">Thema aus der <a href="${esc(t.lektion)}">Lektion vom ${esc(t.tag)}</a>${t.artikel?" ("+esc(t.artikel)+")":""}</p>`:""}${playerHtml()}<div class="text" id="text">${paragraphs(text)}</div></div>`
    + `<div class="card"><h3>Wörter aus dem Text</h3><p class="hint">In der Reihenfolge, in der sie im Text vorkommen.</p><dl class="vocab">${text.woerter.map(w => `<div><dt>${esc(w.de)}</dt><dd${txDir()}>${esc(tx(w))}</dd></div>`).join("")}</dl></div>`
    + `<div class="card" id="fragen"><h3>Hast du alles verstanden?</h3><p class="hint">Drei Fragen zum Text. Du siehst sofort, ob deine Antwort stimmt.</p>${questionHtml(text)}${result}`
    + `<div class="actions">${answered?'<button type="button" class="btn ghost" id="retry">Noch einmal</button>':""}<button type="button" class="btn" id="next">${esc(next.label)}</button></div></div>`;
  syncPlayer();
}

function showGloss(i){
  const w = current().woerter[i];
  document.querySelectorAll("#text .w").forEach(b => b.classList.toggle("on", Number(b.dataset.w) === i));
  if(!w){openWord = -1; $("gloss").classList.remove("show"); return;}
  openWord = i;
  $("glossDe").textContent = w.de;
  const el = $("glossTx");
  el.textContent = tx(w);
  if(RTL.includes(langSelectEl.value)){el.dir = "rtl"; el.lang = langSelectEl.value;}
  else{el.removeAttribute("dir"); el.removeAttribute("lang");}
  $("gloss").classList.add("show");
}

function go(newTopic,newLevel,scroll){
  topic = newTopic; level = newLevel; answers = [];
  save(TOPIC_KEY,topic); save(LEVEL_KEY,level);
  loadAudio(); renderChips(); renderText(); showGloss(-1);
  if(scroll) $("topics").scrollIntoView({behavior:"smooth",block:"start"});
}

document.addEventListener("click", e => {
  const b = e.target.closest("button");
  if(!b) return;
  if(b.id === "prevTopic" || b.id === "nextTopic"){
    const n = DATA.themen.length, i = DATA.themen.indexOf(thema()) + (b.id === "nextTopic" ? 1 : -1);
    return go(DATA.themen[(i + n) % n].id, level, false);
  }
  if(b.dataset.level) return go(topic, b.dataset.level, false);
  if(b.dataset.w !== undefined){const i = Number(b.dataset.w); return showGloss(i === openWord ? -1 : i);}
  if(b.id === "glossClose") return showGloss(-1);
  if(b.id === "plPlay"){if(player.paused){const p = player.play(); if(p) p.catch(syncPlayer);} else player.pause(); return;}
  if(b.id === "plBack"){player.currentTime = Math.max(0, player.currentTime - 10); return;}
  if(b.id === "plRate"){
    rate = RATES[(RATES.indexOf(rate) + 1) % RATES.length];
    player.playbackRate = rate; player.defaultPlaybackRate = rate;
    save(RATE_KEY, String(rate)); syncPlayer(); return;
  }
  if(b.dataset.q !== undefined){
    answers[Number(b.dataset.q)] = Number(b.dataset.o);
    const text = current();
    if(text.fragen.every((f,i) => answers[i] === f.c) && !isDone(topic,level)){
      done.push(topic+"|"+level); save(DONE_KEY, JSON.stringify(done)); renderChips();
    }
    const keep = openWord; renderText(); showGloss(keep);
    return;
  }
  if(b.id === "retry"){answers = []; renderText(); showGloss(-1); $("fragen").scrollIntoView({behavior:"smooth",block:"start"}); return;}
  if(b.id === "next"){const n = nextStep(); return go(n.topic, n.level, true);}
});
$("topicSelect").addEventListener("change", e => go(e.target.value, level, false));
langSelectEl.addEventListener("change", () => {
  save(LANG_KEY, langSelectEl.value);
  const keep = openWord; renderText(); showGloss(keep);
});

loadAudio(); renderChips(); renderText();
</script>
</body>
</html>
'''

html = template.replace("__DATA__", payload).replace("__AUDIO__", json.dumps(audio)).replace("__AUDIO_BASE__", json.dumps(lesen_audio.BASE))
(OUT / "lesen.html").write_text(html, encoding="utf-8")
print(f"lesen.html -> {OUT}  ({len(data['themen'])} topics, {text_count} texts, {len(audio)} with audio, {photo_count} with photo)")
