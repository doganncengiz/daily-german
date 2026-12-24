#!/usr/bin/env python3
"""Generate the searchable prepositional-verbs reference and practice game."""

import json
import sys
from collections import Counter
from html import escape
from pathlib import Path


GEN = Path(__file__).parent
OUT = Path(sys.argv[1]) if len(sys.argv) > 1 else GEN
entries = json.loads((GEN / "praepositionsverben.json").read_text(encoding="utf-8"))

PREP_ORDER = ["an", "bei", "mit", "auf", "vor", "aus", "in", "von",
              "über", "unter", "zu", "für", "gegen", "um"]
PREP_PALETTE = {
    "an":    ("#e8f1fb", "#315d87", "#c6d9ee"),
    "bei":   ("#f2ebfb", "#634d83", "#d9cbed"),
    "mit":   ("#e7f3ec", "#35634a", "#c5dfd0"),
    "auf":   ("#fdf0dc", "#795527", "#ead2ab"),
    "vor":   ("#f8e6e6", "#7a4242", "#e4c1c1"),
    "aus":   ("#e4f3f3", "#2f6464", "#bddddd"),
    "in":    ("#edf0fa", "#4b5680", "#ced4eb"),
    "von":   ("#f3eadf", "#70523a", "#deccb9"),
    "über":  ("#eee8f5", "#614d76", "#d5c8e2"),
    "unter": ("#e8efe4", "#4d6642", "#cbd9c3"),
    "zu":    ("#f8eadf", "#76513a", "#e4c8b5"),
    "für":   ("#e9f0f7", "#3f5f7a", "#c8d8e7"),
    "gegen": ("#f5e7e1", "#7a4939", "#dfc2b7"),
    "um":    ("#f2ead6", "#6d592f", "#ddcfaa"),
}
prep_css = "\n".join(
    f"  .prep-{i}{{--prep-bg:{bg};--prep-text:{text};--prep-border:{border};}}"
    for i, prep in enumerate(PREP_ORDER)
    for bg, text, border in [PREP_PALETTE[prep]]
)
counts = Counter(entry["preposition"] for entry in entries)
filter_options = "\n".join(
    f'<option value="{escape(prep)}">{escape(prep)} ({counts[prep]})</option>'
    for prep in PREP_ORDER if counts[prep]
)
prep_answers = list(dict.fromkeys(entry["prep"] for entry in entries))
payload = json.dumps(entries, ensure_ascii=False, separators=(",", ":"))

# The nine translation languages use the same shared "dg-lang" localStorage
# key as woerterbuch.html and the lesson vocab tables. This page additionally
# offers German learner definitions. Other pages safely ignore that page-only
# "de" choice and retain their own default. Missing translations fall back to
# English until the remaining languages are filled (see PROMPTS.md).
LANGS = [
    ("de", "Deutsch (Deutsch–Deutsch)", 0),
    ("en", "English", 0),
    ("tr", "Türkçe", 0),
    ("sq", "Shqip", 0),
    ("uk", "Українська", 0),
    ("ar", "العربية", 1),
    ("fa", "فارسی", 1),
    ("es", "Español", 0),
    ("fr", "Français", 0),
    ("it", "Italiano", 0),
]
lang_options = "\n".join(
    f'<option value="{code}"{" selected" if code == "en" else ""}>{native}</option>'
    for code, native, _ in LANGS
)
rtl_langs = json.dumps([code for code, _, rtl in LANGS if rtl])

template = r'''<!DOCTYPE html>
<html lang="de">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Verben mit Präpositionen — Deutsch täglich</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=Source+Serif+4:opsz,wght@8..60,400;8..60,600;8..60,700&display=swap" rel="stylesheet">
<style>
  :root{color-scheme:light;
    --page-bg:#fff;--card-bg:#fff;--accent-bg:#f6f5f1;--accent-strong:#ebe9e3;--card-strong:#ebe9e3;
    --ink:#121212;--accent:#c4420f;--heading:#121212;--body:#2b2b2b;
    --blue:#121212;--blue-soft:#6e6e6a;--cream:#f6f5f1;
    --muted:#6e6e6a;--border:#dcdbd6;--border-soft:#ebeae5;--rule:#121212;
    --serif:"Source Serif 4",Georgia,"Times New Roman",serif;
    --sans:"Inter",-apple-system,"Segoe UI",Helvetica,Arial,sans-serif;
    --good:#2f6b3a;--good-bg:#e7f0e6;--bad:#a1321f;--bad-bg:#f8e8e4;}
__PREP_CSS__
  *{box-sizing:border-box;}
  html{font-size:15px;}
  body{font-family:var(--sans);background:var(--page-bg);-webkit-font-smoothing:antialiased;
    color:var(--body);margin:0;padding:22px 24px 80px;}
  button,input,select{font:inherit;}
  .wrap{max-width:980px;margin:0 auto;}
  .back{font-size:.82rem;margin:0 0 18px;display:flex;flex-wrap:wrap;gap:8px;align-items:center;
    font-weight:600;letter-spacing:.01em;}
  .back a{display:inline-flex;align-items:center;gap:6px;color:var(--ink);text-decoration:none;
    background:#fff;border:1px solid var(--border);border-radius:999px;padding:7px 14px;
    box-shadow:0 1px 2px rgba(0,0,0,.06);transition:border-color .15s,background .15s;}
  .back a:hover{border-color:var(--ink);background:var(--accent-bg);}
  .back a:active{background:var(--accent-strong);}
  .back a:first-child{background:var(--ink);border-color:var(--ink);color:#fff;}
  .back a:first-child:hover{background:#333;}
  .back span{display:none;}
  .meta-row{display:flex;flex-wrap:wrap;gap:8px 18px;margin-bottom:10px;}
  .badge{display:inline-block;padding:0;border-radius:0;background:none;color:var(--muted);
    font-size:.7rem;font-weight:700;text-transform:uppercase;letter-spacing:.12em;}
  .badge:first-child{color:var(--accent);}
  h1{font-family:var(--serif);font-weight:700;font-size:2.35rem;line-height:1.12;letter-spacing:-.01em;
    color:var(--heading);margin:0 0 12px;padding-top:18px;border-top:3px solid var(--rule);}
  .intro{font-family:var(--serif);font-size:1.12rem;line-height:1.6;color:#3d3d3a;margin:0 0 24px;max-width:760px;}

  .mode-tabs{display:flex;gap:2px;margin:0 0 20px;border-bottom:1px solid var(--border);}
  .mode-tabs button{border:none;border-bottom:3px solid transparent;margin-bottom:-1px;border-radius:0;
    background:none;padding:10px 14px;color:var(--muted);font-weight:600;cursor:pointer;white-space:nowrap;}
  .mode-tabs button:hover{color:var(--ink);border-bottom-color:var(--border);}
  .mode-tabs button.active{background:none;color:var(--ink);border-bottom-color:var(--accent);}
  .primary,.next-game{border:1px solid var(--ink);border-radius:4px;padding:11px 18px;
    background:var(--ink);color:#fff;font-weight:600;cursor:pointer;}
  .primary:hover,.next-game:hover{background:#333;}
  .mode-tabs button:focus-visible,.primary:focus-visible,.next-game:focus-visible,
  .answer:focus-visible,input:focus-visible,select:focus-visible,summary:focus-visible{outline:2px solid var(--accent);outline-offset:2px;}
  .view{display:none;}.view.active{display:block;}

  .controls{display:flex;flex-wrap:wrap;gap:10px;align-items:center;margin-bottom:8px;}
  .controls input,.controls select{background:#fff;border:1px solid var(--border);
    color:var(--ink);border-radius:4px;padding:10px 14px;outline:none;font-size:.92rem;}
  .controls input{flex:1 1 280px;min-width:0;}
  .controls input:hover,.controls select:hover{border-color:#a9a8a2;}
  .controls input:focus,.controls select:focus{border-color:var(--ink);}
  .controls select{cursor:pointer;font-weight:600;}
  .count{font-size:.8rem;color:var(--muted);margin:0 0 18px;}
  .group{margin:0 0 34px;}
  .group-head{display:flex;align-items:baseline;gap:10px;margin:0 0 4px;padding:0;}
  .group-head::before{content:"";width:9px;height:9px;border-radius:50%;
    background:var(--prep-text,var(--ink));flex:0 0 auto;align-self:center;}
  .group-head h2{font-family:var(--serif);font-weight:700;font-size:1.5rem;color:var(--heading);margin:0;line-height:1.22;}
  .group-head span{font-size:.7rem;color:var(--muted);text-transform:uppercase;letter-spacing:.12em;font-weight:700;}
  .verb-grid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:0 28px;}
  .verb-card{background:none;border:none;border-top:1px solid var(--rule);border-radius:0;
    padding:16px 0 20px;min-width:0;}
  .verb-top{display:flex;gap:10px;align-items:flex-start;justify-content:space-between;margin-bottom:6px;}
  .verb-name{font-family:var(--serif);font-size:1.2rem;font-weight:700;color:var(--heading);line-height:1.3;}
  .prep-pill{flex:0 0 auto;background:#fff;border:1px solid var(--prep-border,var(--border));
    color:var(--prep-text,var(--ink));border-radius:999px;padding:4px 10px;font-size:.75rem;
    font-weight:700;white-space:nowrap;}
  .meaning{font-size:.92rem;color:#3d3d3a;font-weight:500;margin:0 0 12px;line-height:1.5;}
  .meaning[dir="rtl"],.explanation[dir="rtl"],.question-meaning[dir="rtl"]{text-align:right;}
  .forms{display:grid;grid-template-columns:1fr 1fr;gap:0;margin-bottom:12px;
    border-top:1px solid var(--border-soft);border-bottom:1px solid var(--border-soft);}
  .form{background:none;border-radius:0;padding:8px 12px 8px 0;min-width:0;}
  .form + .form{border-left:1px solid var(--border-soft);padding-left:12px;}
  .form small{display:block;text-transform:uppercase;letter-spacing:.1em;color:var(--accent);
    font-size:.62rem;font-weight:700;margin-bottom:3px;}
  .form span{display:block;font-size:.86rem;overflow-wrap:anywhere;color:var(--ink);}
  details{border-top:none;padding-top:0;}
  summary{display:inline-flex;align-items:center;gap:6px;list-style:none;color:var(--ink);font-size:.84rem;
    font-weight:600;cursor:pointer;border-bottom:1px solid var(--border);padding-bottom:1px;}
  summary::-webkit-details-marker{display:none;}
  summary::after{content:"\2192";font-size:.9em;transition:transform .15s;}
  details[open] summary::after{transform:rotate(90deg);}
  summary:hover{border-bottom-color:var(--ink);}
  .explanation{font-size:.86rem;line-height:1.6;color:#4a4a47;margin:12px 0 8px;}
  .examples{padding-left:19px;margin:0;color:#3d3d3a;font-family:var(--serif);font-size:.98rem;line-height:1.55;}
  .examples li{margin:0 0 6px;}.examples li:last-child{margin-bottom:0;}
  .examples li::marker{font-family:var(--sans);font-size:.8em;color:var(--muted);}
  .empty{background:none;border-top:1px solid var(--rule);border-radius:0;padding:30px 0;text-align:center;
    color:var(--muted);font-style:italic;}

  .game-shell{background:var(--accent-bg);border:none;border-top:3px solid var(--rule);border-radius:0;
    padding:22px 26px 26px;max-width:720px;}
  .game-shell h2{font-family:var(--serif);font-weight:700;font-size:1.5rem;margin:0 0 10px;color:var(--heading);line-height:1.22;}
  .game-shell p{line-height:1.7;color:#3d3d3a;}
  .game-stats{display:flex;flex-wrap:wrap;gap:6px;margin-bottom:18px;}
  .stat{background:#fff;border:1px solid var(--border);border-radius:999px;
    padding:5px 11px;color:var(--ink);font-size:.76rem;font-weight:600;}
  .question-label,.game-shell .question-label{text-transform:uppercase;letter-spacing:.12em;color:var(--accent);
    font-size:.7rem;font-weight:700;margin:0 0 6px;}
  .question-verb{font-family:var(--serif);font-size:1.9rem;color:var(--heading);font-weight:700;margin:0 0 4px;line-height:1.2;}
  .question-meaning,.game-shell .question-meaning{color:var(--muted);font-weight:500;margin:0 0 18px;}
  .answers{display:grid;grid-template-columns:1fr 1fr;gap:8px;}
  .answer{border:1px solid var(--border);border-radius:4px;padding:12px 14px;background:#fff;
    color:var(--ink);font-weight:600;cursor:pointer;text-align:left;transition:border-color .15s,background .15s;}
  .answer:hover:not(:disabled){border-color:var(--ink);}
  .answer.correct{background:var(--good-bg);border-color:var(--good);color:var(--good);box-shadow:inset 3px 0 0 var(--good);}
  .answer.wrong{background:var(--bad-bg);border-color:var(--bad);color:var(--bad);box-shadow:inset 3px 0 0 var(--bad);}
  .answer:disabled{cursor:default;}
  .answer:disabled:not(.correct):not(.wrong){color:var(--muted);}
  .feedback{margin-top:18px;border-top:1px solid var(--rule);padding-top:14px;}
  .feedback strong.good{color:var(--good);}.feedback strong.bad{color:var(--bad);}
  .feedback .examples{margin:10px 0 16px;}
  .result-score{font-family:var(--serif);font-size:3rem;font-weight:700;color:var(--ink);margin:10px 0 2px;line-height:1;}
  .note{margin-top:28px;padding-top:14px;border-top:1px solid var(--border);font-size:.78rem;
    color:var(--muted);line-height:1.7;}

  @media(max-width:720px){
    body{padding:16px 16px 70px;}
    h1{font-size:1.85rem;}
    .group-head h2{font-size:1.3rem;}
    .verb-grid{grid-template-columns:1fr;}
    .game-shell{padding:18px 16px 22px;margin:0 -16px;}
    .question-verb{font-size:1.6rem;}
    .answers{grid-template-columns:1fr;}
  }
</style>
</head>
<body>
<main class="wrap">
  <p class="back"><a href="index.html">&larr; Alle Lektionen</a><span>&middot;</span><a href="woerterbuch.html">Wörterbuch</a><span>&middot;</span><a href="sprechen-b2.html">Sprechen B2</a><span>&middot;</span><a href="lesen.html">Lesen A1–C1</a><span>&middot;</span><a href="wiederholen.html">Wiederholen</a></p>
  <div class="meta-row"><span class="badge">__COUNT__ Verbindungen</span><span class="badge">__PREP_COUNT__ Präpositionen</span></div>
  <h1>Verben mit Präpositionen</h1>
  <p class="intro">Schlage feste Verbindungen nach, vergleiche Präteritum und Perfekt und öffne zu jedem Verb drei Beispiele. Im 10er-Spiel wählst du die passende Präposition und den richtigen Kasus.</p>

  <nav class="mode-tabs" aria-label="Bereich wählen">
    <button type="button" class="active" data-view="reference">Nachschlagen</button>
    <button type="button" data-view="game">10er-Spiel</button>
  </nav>

  <section id="reference" class="view active">
    <div class="controls">
      <input id="search" type="search" placeholder="Verb oder Bedeutung suchen …" autocomplete="off">
      <select id="prepFilter" aria-label="Nach Präposition filtern">
        <option value="">Alle Präpositionen</option>
__FILTER_OPTIONS__
      </select>
      <select id="langSelect" aria-label="Sprache der Bedeutung">
__LANG_OPTIONS__
      </select>
    </div>
    <p class="count" id="count"></p>
    <div id="groups"></div>
  </section>

  <section id="game" class="view">
    <div class="game-shell" id="gameBox"></div>
  </section>

  <p class="note">Grundlage: „Preposition mit Verben.xlsx“. Die Beispielsätze wurden auf genau drei pro Verbindung vereinheitlicht und teilweise sprachlich bereinigt. Bedeutung und Erklärung gibt es auf Deutsch und Englisch vollständig; weitere Sprachen werden ergänzt — ohne Übersetzung wird automatisch Englisch angezeigt.</p>
</main>

<script>
const DATA = __DATA__;
const PREP_ANSWERS = __PREP_ANSWERS__;
const PREP_ORDER = __PREP_ORDER__;
const PREP_INDEX = Object.fromEntries(PREP_ORDER.map((prep,index)=>[prep,index]));
const RTL_LANGS = __RTL_LANGS__;
const BEST_KEY = "dg-prep-best";
const LANG_KEY = "dg-lang";
const groupsEl = document.getElementById("groups");
const searchEl = document.getElementById("search");
const prepFilterEl = document.getElementById("prepFilter");
const langSelectEl = document.getElementById("langSelect");
const countEl = document.getElementById("count");
const gameBox = document.getElementById("gameBox");

function esc(value){return String(value).replace(/[&<>"']/g, c => ({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"})[c]);}
function shuffle(items){const a=[...items];for(let i=a.length-1;i>0;i--){const j=Math.floor(Math.random()*(i+1));[a[i],a[j]]=[a[j],a[i]];}return a;}
function currentLang(){return langSelectEl.value||"en";}
// Translations are filled in gradually (see PROMPTS.md) — fall back to
// English for any entry that doesn't have the selected language yet.
function localized(entry,field){const lang=currentLang();return entry[field][lang]||entry[field].en;}
function rtlAttr(){return RTL_LANGS.includes(currentLang())?' dir="rtl"':"";}

try{const saved=localStorage.getItem(LANG_KEY);if(saved)langSelectEl.value=saved;}catch(e){}
document.querySelectorAll("[data-view]").forEach(button => button.addEventListener("click", () => {
  document.querySelectorAll("[data-view]").forEach(b => b.classList.toggle("active", b===button));
  document.querySelectorAll(".view").forEach(view => view.classList.toggle("active", view.id===button.dataset.view));
}));

function card(entry){
  return `<article class="verb-card prep-${PREP_INDEX[entry.preposition]}">
    <div class="verb-top"><div class="verb-name">${esc(entry.verb)}</div><span class="prep-pill">${esc(entry.prep)}</span></div>
    <p class="meaning"${rtlAttr()}>${esc(localized(entry,"meaning"))}</p>
    <div class="forms"><div class="form"><small>Präteritum</small><span>${esc(entry.praeteritum)}</span></div><div class="form"><small>Perfekt</small><span>${esc(entry.perfekt)}</span></div></div>
    <details><summary>Erklärung und 3 Beispiele</summary><p class="explanation"${rtlAttr()}>${esc(localized(entry,"explanation"))}</p><ol class="examples">${entry.examples.map(x=>`<li>${esc(x)}</li>`).join("")}</ol></details>
  </article>`;
}

function renderReference(){
  const term=searchEl.value.trim().toLocaleLowerCase("de");
  const prep=prepFilterEl.value;
  const hits=DATA.filter(entry => (!prep || entry.preposition===prep) && (!term || [entry.verb,entry.prep,localized(entry,"meaning"),localized(entry,"explanation"),...entry.examples].some(value=>value.toLocaleLowerCase("de").includes(term))));
  countEl.textContent=term||prep ? `${hits.length} von ${DATA.length} Verbindungen` : `${DATA.length} Verbindungen insgesamt`;
  const sections=PREP_ORDER.map(name=>[name,hits.filter(entry=>entry.preposition===name)]).filter(([,items])=>items.length);
  groupsEl.innerHTML=sections.length ? sections.map(([name,items])=>`<section class="group prep-${PREP_INDEX[name]}"><div class="group-head"><h2>${esc(name)}</h2><span>${items.length} Verbindungen</span></div><div class="verb-grid">${items.map(card).join("")}</div></section>`).join("") : `<div class="empty">Keine Treffer.</div>`;
}
langSelectEl.addEventListener("change",()=>{try{localStorage.setItem(LANG_KEY,langSelectEl.value);}catch(e){}renderReference();});
searchEl.addEventListener("input",renderReference);
prepFilterEl.addEventListener("change",renderReference);
renderReference();

const STREAK_KEY="dg-prep-best-streak";
const MISTAKES_KEY="dg-prep-mistakes";
let questions=[];let questionIndex=0;let score=0;let streak=0;let peakStreak=0;let answered=false;
function getBest(){try{return Number(localStorage.getItem(BEST_KEY)||0);}catch(e){return 0;}}
function saveBest(value){try{localStorage.setItem(BEST_KEY,String(value));}catch(e){}}
function getBestStreak(){try{return Number(localStorage.getItem(STREAK_KEY)||0);}catch(e){return 0;}}
function saveBestStreak(value){try{localStorage.setItem(STREAK_KEY,String(value));}catch(e){}}
function entryKey(entry){return entry.verb+"|"+entry.prep;}
function loadMistakes(){try{return JSON.parse(localStorage.getItem(MISTAKES_KEY)||"{}");}catch(e){return {};}}
function saveMistakes(map){try{localStorage.setItem(MISTAKES_KEY,JSON.stringify(map));}catch(e){}}
function recordAnswer(entry,wasCorrect){
  const mistakes=loadMistakes();const key=entryKey(entry);
  const current=mistakes[key]||0;
  mistakes[key]=wasCorrect?Math.max(0,Math.floor(current/2)):current+1;
  saveMistakes(mistakes);
}
// Verben mit mehr vergangenen Fehlern erscheinen häufiger (einfache Spaced Repetition).
function weightedSample(items,weights,count){
  const pool=items.map((item,i)=>({item,weight:weights[i]}));
  const picked=[];
  for(let n=0;n<count&&pool.length;n++){
    const total=pool.reduce((s,p)=>s+p.weight,0);
    let r=Math.random()*total;let idx=0;
    for(;idx<pool.length-1;idx++){r-=pool[idx].weight;if(r<=0)break;}
    picked.push(pool[idx].item);pool.splice(idx,1);
  }
  return picked;
}
function gameStartScreen(){
  gameBox.innerHTML=`<h2>Präpositionen trainieren</h2><p>Du bekommst zehn Verben — Wörter, bei denen du bisher öfter danebenlagst, kommen etwas häufiger dran. Wähle jeweils die passende Präposition mit Kasus. Nach jeder Antwort siehst du sofort die Lösung und drei Beispielsätze.</p><div class="game-stats"><span class="stat">10 Fragen</span><span class="stat">Bestwert: ${getBest()}/10</span><span class="stat">Beste Serie: ${getBestStreak()}</span></div><button class="primary" type="button" id="startGame">Spiel starten</button>`;
  document.getElementById("startGame").addEventListener("click",startGame);
}
function startGame(){
  const mistakes=loadMistakes();
  const weights=DATA.map(e=>1+(mistakes[entryKey(e)]||0)*2);
  questions=weightedSample(DATA,weights,10);
  questionIndex=0;score=0;streak=0;peakStreak=0;showQuestion();
}
function optionSet(correct){return shuffle([correct,...shuffle(PREP_ANSWERS.filter(x=>x!==correct)).slice(0,3)]);}
function showQuestion(){
  answered=false;
  const q=questions[questionIndex];
  gameBox.innerHTML=`<div class="game-stats"><span class="stat">Frage ${questionIndex+1}/10</span><span class="stat" id="scoreStat">Punkte: ${score}</span><span class="stat" id="streakStat">Serie: ${streak}</span><span class="stat">Bestwert: ${getBest()}/10</span><span class="stat">Beste Serie: ${getBestStreak()}</span></div><p class="question-label">Welche Präposition + welcher Kasus?</p><div class="question-verb">${esc(q.verb)}</div><p class="question-meaning"${rtlAttr()}>${esc(localized(q,"meaning"))}</p><div class="answers">${optionSet(q.prep).map(option=>`<button type="button" class="answer" data-answer="${esc(option)}">${esc(option)}</button>`).join("")}</div><div id="feedback" aria-live="polite"></div>`;
  gameBox.querySelectorAll(".answer").forEach(button=>button.addEventListener("click",()=>answerQuestion(button,q)));
}
function answerQuestion(button,q){
  if(answered)return;answered=true;
  const chosen=button.dataset.answer;const correct=chosen===q.prep;
  if(correct){score++;streak++;if(streak>peakStreak)peakStreak=streak;}else{streak=0;}
  recordAnswer(q,correct);
  document.getElementById("scoreStat").textContent=`Punkte: ${score}`;
  document.getElementById("streakStat").textContent=`Serie: ${streak}`;
  gameBox.querySelectorAll(".answer").forEach(b=>{b.disabled=true;if(b.dataset.answer===q.prep)b.classList.add("correct");});
  if(!correct)button.classList.add("wrong");
  document.getElementById("feedback").innerHTML=`<div class="feedback"><strong class="${correct?"good":"bad"}">${correct?"Richtig!":"Noch nicht."}</strong> Die Lösung ist <b>${esc(q.prep)}</b>.<ol class="examples">${q.examples.map(x=>`<li>${esc(x)}</li>`).join("")}</ol><button type="button" class="next-game" id="nextQuestion">${questionIndex===9?"Ergebnis anzeigen":"Nächste Frage"}</button></div>`;
  document.getElementById("nextQuestion").addEventListener("click",()=>{questionIndex++;questionIndex<10?showQuestion():showResult();});
}
function showResult(){
  const best=Math.max(getBest(),score);saveBest(best);
  const bestStreak=Math.max(getBestStreak(),peakStreak);saveBestStreak(bestStreak);
  const text=score>=9?"Sehr stark!":score>=7?"Gut gemacht!":score>=5?"Guter Anfang — noch eine Runde hilft.":"Übe zuerst einige Gruppen und versuche es dann erneut.";
  gameBox.innerHTML=`<h2>Runde beendet</h2><div class="result-score">${score}/10</div><p>${text}</p><div class="game-stats"><span class="stat">Bestwert: ${best}/10</span><span class="stat">Beste Serie: ${bestStreak}</span></div><button class="primary" type="button" id="restartGame">Neue 10 Fragen</button>`;
  document.getElementById("restartGame").addEventListener("click",startGame);
}
gameStartScreen();
</script>
</body>
</html>
'''

html = (template
        .replace("__PREP_CSS__", prep_css)
        .replace("__COUNT__", str(len(entries)))
        .replace("__PREP_COUNT__", str(len(counts)))
        .replace("__FILTER_OPTIONS__", filter_options)
        .replace("__LANG_OPTIONS__", lang_options)
        .replace("__DATA__", payload)
        .replace("__PREP_ANSWERS__", json.dumps(prep_answers, ensure_ascii=False))
        .replace("__PREP_ORDER__", json.dumps(PREP_ORDER, ensure_ascii=False))
        .replace("__RTL_LANGS__", rtl_langs))

(OUT / "verben-mit-praepositionen.html").write_text(html, encoding="utf-8")
print(f"verben-mit-praepositionen.html -> {OUT}  ({len(entries)} entries)")
