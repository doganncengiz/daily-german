#!/usr/bin/env python3
"""Generate the B2 speaking-exam page (Sprechen Teil 1, 2 and 3, DTB B2).

Reads sprechen_themen.json (Teil 1: general Redemittel and one phrase set
per official topic) and sprechen_teil23.json (Teil 2 and 3: Redemittel,
practice tasks, model dialogues) and writes <out>/sprechen-b2.html.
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
teil23 = json.loads((GEN / "sprechen_teil23.json").read_text(encoding="utf-8"))
phrase_count += sum(len(g["phrasen"]) for k in ("teil2", "teil3") for g in teil23[k]["redemittel"])
data["teil2"] = teil23["teil2"]
data["teil3"] = teil23["teil3"]
# Dialogue narration made by generate_sprechen_audio.py; build_site.py copies
# audio/*.mp3 into website/audio/. Only files that exist get a player.
data["audio"] = sorted(f.name for f in (GEN / "audio").glob("sprechen-*.mp3"))
payload = json.dumps(data, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")

template = r'''<!DOCTYPE html>
<html lang="de">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Sprechen B2 – Mündliche Prüfung — Deutsch täglich</title>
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
    color:var(--body);margin:0;padding:22px 24px 80px;}
  button,select{font:inherit;}
  .wrap{max-width:820px;margin:0 auto;}
  .back{font-size:.82rem;margin:0 0 16px;display:flex;flex-wrap:wrap;gap:8px;align-items:center;
    font-weight:600;letter-spacing:.01em;}
  .back a{display:inline-flex;align-items:center;gap:6px;color:var(--ink);text-decoration:none;
    background:#fff;border:1px solid var(--border);border-radius:999px;padding:7px 14px;
    box-shadow:0 1px 2px rgba(0,0,0,.06);transition:border-color .15s,background .15s;}
  .back a:hover{border-color:var(--ink);background:var(--accent-bg);}
  .back a:active{background:var(--accent-strong);}
  .back a:first-child{background:var(--ink);border-color:var(--ink);color:#fff;}
  .back a:first-child:hover{background:#333;}
  .back span{display:none;}
  h1{font-family:var(--serif);font-weight:700;font-size:2.35rem;line-height:1.12;letter-spacing:-.01em;
    color:var(--heading);margin:0 0 12px;padding-top:18px;border-top:3px solid var(--rule);}
  .intro{font-family:var(--serif);font-size:1.12rem;line-height:1.6;color:#3d3d3a;margin:0 0 24px;}

  .top{display:flex;flex-wrap:wrap;gap:8px 16px;align-items:center;justify-content:space-between;margin:0 0 14px;}
  .top .back{margin:0;}
  .lang{display:flex;align-items:center;gap:8px;font-size:.8rem;color:var(--muted);font-weight:600;}
  .lang select{background:#fff;border:1px solid var(--border);color:var(--ink);
    border-radius:4px;padding:7px 12px;font-weight:600;cursor:pointer;}
  .nav3{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:0;margin:0 0 28px;
    border-bottom:1px solid var(--border);}
  .nav3 button{display:flex;gap:12px;align-items:flex-start;text-align:left;border:none;
    border-left:1px solid var(--border);border-radius:0;padding:14px 16px;background:#fff;
    color:var(--body);cursor:pointer;box-shadow:inset 0 3px 0 transparent;}
  .nav3 button:first-child{border-left:none;}
  .nav3 .num{flex:none;font-family:var(--serif);font-size:1.6rem;line-height:1;font-weight:700;
    color:#b8b7b1;width:auto;height:auto;background:none;}
  .nav3 b{display:block;color:var(--heading);font-size:.95rem;line-height:1.3;}
  .nav3 small{display:block;color:var(--muted);font-size:.78rem;line-height:1.45;margin-top:3px;}
  .nav3 button.active{box-shadow:inset 0 3px 0 var(--accent);background:#fff;}
  .nav3 button.active .num{color:var(--accent);background:none;}
  .chip{border:1px solid var(--border);border-radius:999px;
    padding:10px 17px;background:#fff;color:var(--ink);font-weight:600;cursor:pointer;}
  .chip:hover{border-color:var(--ink);}
  .chip.active{background:var(--ink);border-color:var(--ink);color:#fff;}
  .pick{font-size:.72rem;text-transform:uppercase;letter-spacing:.12em;color:var(--muted);
    font-weight:700;margin:0 0 8px;}
  .subtabs{display:flex;gap:2px;overflow-x:auto;border-bottom:1px solid var(--border);margin:0 0 14px;
    position:sticky;top:0;background:var(--page-bg);z-index:2;padding-top:6px;}
  .subtabs button{flex:none;border:none;background:none;padding:10px 12px;font-weight:600;color:var(--muted);
    cursor:pointer;border-bottom:3px solid transparent;margin-bottom:-1px;white-space:nowrap;}
  .subtabs button.active{color:var(--ink);border-bottom-color:var(--accent);}
  .subtabs small{font-weight:500;opacity:.75;margin-left:4px;}
  .next{display:flex;justify-content:flex-end;margin-top:22px;}
  .next button{border:1px solid var(--ink);border-radius:4px;padding:11px 18px;
    background:var(--ink);color:#fff;font-weight:600;cursor:pointer;text-align:left;}
  .next button:hover{background:#333;}
  .toc{display:flex;flex-wrap:wrap;gap:6px;margin:0 0 16px;}
  .toc .chip{padding:6px 12px;font-size:.82rem;font-weight:600;}
  button:focus-visible,select:focus-visible,summary:focus-visible{outline:2px solid var(--accent);outline-offset:2px;}
  .view{display:none;}.view.active{display:block;}

  .card{background:var(--card-bg);border-radius:0;padding:18px 0 26px;margin:0;
    border-top:1px solid var(--rule);}
  .card.accent{background:var(--accent-bg);padding:20px 22px 24px;border-top:3px solid var(--rule);}
  .label{text-transform:uppercase;letter-spacing:.12em;font-size:.7rem;
    color:var(--accent);font-weight:700;margin:0 0 6px;display:block;}
  h2{font-family:var(--serif);font-weight:700;font-size:1.5rem;letter-spacing:-.005em;
    color:var(--heading);margin:0 0 10px;line-height:1.22;}
  h3{font-family:var(--serif);font-size:1.15rem;color:var(--heading);margin:0 0 4px;}
  p{line-height:1.7;margin:0 0 10px;}
  p:last-child{margin-bottom:0;}
  .hint{font-size:.84rem;color:var(--muted);margin:0 0 12px;}
  ul.plain,ol.plain{margin:0;padding-left:20px;line-height:1.7;}
  ul.plain li,ol.plain li{margin:0 0 6px;}

  .steps{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:0;margin:16px 0 4px;
    border-top:1px solid var(--border);}
  .step{background:none;border-radius:0;padding:12px 14px 4px;border-left:1px solid var(--border);}
  .step:first-child{border-left:none;padding-left:0;}
  .step b{display:block;font-family:var(--serif);color:var(--heading);font-size:1.12rem;margin-bottom:3px;}
  .step small{display:block;color:var(--accent);font-size:.68rem;font-weight:700;
    text-transform:uppercase;letter-spacing:.1em;margin-bottom:6px;}
  .step span{font-size:.86rem;line-height:1.5;display:block;color:#4a4a47;}

  ul.phrases{list-style:none;margin:0;padding:0;}
  ul.phrases li{padding:11px 0;border-top:1px solid var(--border-soft);}
  ul.phrases li:first-child{border-top:none;padding-top:4px;}
  .de{font-size:1rem;line-height:1.55;color:var(--heading);font-weight:600;}
  .tx{font-size:.86rem;line-height:1.5;color:var(--muted);margin-top:3px;}
  .tx[dir=rtl]{font-size:1rem;line-height:1.7;}
  body.no-tx .tx{display:none;}

  .chips{display:flex;flex-wrap:wrap;gap:8px;margin:0 0 16px;}
  .chip{padding:7px 14px;font-size:.86rem;}
  .task{font-family:var(--serif);font-size:1.15rem;line-height:1.55;color:var(--heading);font-weight:600;margin:0 0 12px;}
  .tip{background:var(--accent-bg);border-left:3px solid var(--accent);border-radius:0;padding:12px 16px;
    font-size:.9rem;line-height:1.6;}
  .tip b{color:var(--ink);}

  dl.vocab{margin:0;display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);gap:0 24px;}
  dl.vocab div{padding:9px 0;border-top:1px solid var(--border-soft);min-width:0;}
  dl.vocab dt{font-weight:600;color:var(--heading);overflow-wrap:anywhere;}
  dl.vocab dd{margin:2px 0 0;font-size:.86rem;color:var(--muted);}
  .mistake{padding:11px 0;border-top:1px solid var(--border-soft);}
  .mistake:first-of-type{border-top:none;padding-top:4px;}
  .mistake .bad{color:var(--bad);text-decoration:line-through;text-decoration-thickness:1px;}
  .mistake .good{color:var(--good);font-weight:600;margin-top:2px;}
  .mistake .why{font-size:.84rem;color:var(--muted);margin-top:3px;}
  details.ex{border-top:1px solid var(--border-soft);padding:13px 0;}
  details.ex:first-of-type{border-top:none;}
  details.ex summary{cursor:pointer;color:var(--heading);font-family:var(--serif);font-weight:700;font-size:1.08rem;}
  details.ex summary small{font-family:var(--sans);color:var(--muted);font-weight:500;font-size:.8rem;margin-left:6px;}
  .part{margin-top:12px;}
  .part small{display:block;text-transform:uppercase;letter-spacing:.1em;color:var(--accent);
    font-size:.66rem;font-weight:700;margin-bottom:3px;}
  .part p{margin:0;line-height:1.7;color:#4a4a47;}
  .part p b{color:var(--heading);font-weight:600;}
  .note{margin-top:28px;padding-top:14px;border-top:1px solid var(--border);font-size:.78rem;
    color:var(--muted);line-height:1.7;}
  .note a{color:inherit;}

  .teilnav{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:0;margin:0;
    border:none;border-bottom:1px solid var(--border);border-radius:0;overflow:visible;}
  .teilnav button{border:none;background:none;color:var(--muted);
    padding:12px 10px 13px;cursor:pointer;text-align:left;line-height:1.3;
    border-bottom:4px solid transparent;margin-bottom:-1px;}
  .teilnav b{display:block;font-family:var(--serif);font-size:1.3rem;color:inherit;}
  .teilnav small{display:block;font-size:.78rem;color:var(--muted);font-weight:500;}
  .teilnav button:hover{color:var(--ink);}
  .teilnav button.active{background:none;color:var(--ink);border-bottom-color:var(--ink);}
  .teilnav button.active small{color:var(--muted);}
  .teil{display:none;}.teil.active{display:block;}
  .karte{background:#fff;border:1px solid var(--border);box-shadow:0 1px 0 var(--border),0 6px 18px rgba(0,0,0,.05);
    border-radius:4px;padding:16px 20px;margin:12px 0 0;font-family:var(--serif);font-size:1.15rem;
    line-height:1.55;color:var(--heading);}
  .karte small{display:block;font-family:var(--sans);font-size:.68rem;text-transform:uppercase;letter-spacing:.1em;
    color:var(--muted);font-weight:700;margin-bottom:6px;}
  .karte ul{margin:0;padding:0;list-style:none;}
  .karte li{padding:8px 0;border-top:1px solid var(--border-soft);}
  .karte li:first-child{border-top:none;padding-top:0;}
  .badge{display:inline-block;font-family:var(--sans);font-size:.64rem;font-weight:700;text-transform:uppercase;letter-spacing:.08em;
    background:var(--accent);color:#fff;border-radius:2px;padding:2px 6px;margin-left:6px;vertical-align:3px;}
  .dialog{margin:10px 0 0;}
  .turn{display:flex;gap:12px;padding:8px 0;}
  .turn .who{flex:none;width:24px;height:24px;border-radius:50%;display:grid;place-items:center;
    font-weight:700;font-size:.78rem;background:var(--ink);color:#fff;margin-top:2px;}
  .turn.B .who{background:#fff;color:var(--ink);box-shadow:inset 0 0 0 1.5px var(--ink);}
  .turn p{margin:0;line-height:1.65;color:#3d3d3a;}
  .turn p b{color:var(--heading);font-weight:600;}
  .toolbar{display:flex;flex-wrap:wrap;gap:8px;align-items:center;margin:0 0 12px;}
  .empty{color:var(--muted);font-style:italic;}
  audio.dlg{display:block;width:100%;margin:8px 0 4px;}

  @media(max-width:720px){
    body{padding:16px 16px 70px;}
    h1{font-size:1.85rem;}
    h2{font-size:1.3rem;}
    .card.accent{padding:18px 16px 20px;margin:0 -16px;}
    .steps{grid-template-columns:1fr 1fr;}
    .step:nth-child(3){border-left:none;padding-left:0;}
    dl.vocab{grid-template-columns:1fr;}
    .nav3{grid-template-columns:1fr;}
    .nav3 button{border-left:none;border-top:1px solid var(--border);padding:12px 4px;box-shadow:inset 3px 0 0 transparent;}
    .nav3 button:first-child{border-top:none;}
    .nav3 button.active{box-shadow:inset 3px 0 0 var(--accent);padding-left:14px;}
    .teilnav small{display:none;}
  }
  @media(max-width:420px){.steps{grid-template-columns:1fr;}.step{border-left:none;padding-left:0;}}
</style>
</head>
<body>
<main class="wrap">
  <div class="top">
    <p class="back"><a href="index.html">&larr; Alle Lektionen</a><span>&middot;</span><a href="woerterbuch.html">Wörterbuch</a><span>&middot;</span><a href="verben-mit-praepositionen.html">Verben + Präpositionen</a><span>&middot;</span><a href="lesen.html">Lesen A1–C1</a><span>&middot;</span><a href="wiederholen.html">Wiederholen</a></p>
    <label class="lang">Übersetzung
      <select id="langSelect">
        <option value="de">Nur Deutsch</option>
        <option value="en" selected>English</option>
        <option value="tr">Türkçe</option>
        <option value="sq">Shqip</option>
        <option value="uk">Українська</option>
        <option value="ar">العربية</option>
        <option value="fa">فارسی</option>
      </select>
    </label>
  </div>
  <h1>Sprechen B2 – Mündliche Prüfung</h1>
  <p class="intro">Die mündliche Prüfung im <b>Deutsch-Test für den Beruf B2</b> hat drei Teile und dauert etwa 16 Minuten, zu zweit und ohne Vorbereitungszeit. Wähl zuerst den Prüfungsteil, dann geh die drei Schritte darunter beim ersten Mal der Reihe nach durch.</p>

  <nav class="teilnav" id="teilnav" aria-label="Prüfungsteil wählen">
    <button type="button" class="active" data-teil="teil1"><b>Teil 1</b><small>Über ein Thema sprechen</small></button>
    <button type="button" data-teil="teil2"><b>Teil 2</b><small>Mit Kollegen sprechen</small></button>
    <button type="button" data-teil="teil3"><b>Teil 3</b><small>Lösungswege diskutieren</small></button>
  </nav>

  <div class="teil active" id="teil1">
  <nav class="nav3" aria-label="Schritt in Teil 1 wählen">
    <button type="button" class="active" data-view="pruefung"><span class="num">1</span><span><b>Prüfung verstehen</b><small>Ablauf, Bauplan für zwei Minuten, Bewertung</small></span></button>
    <button type="button" data-view="allgemein"><span class="num">2</span><span><b>Sätze für jedes Thema</b><small>Einstieg, Überleitung, Meinung, Schluss, Zeit gewinnen</small></span></button>
    <button type="button" data-view="themen"><span class="num">3</span><span><b>Die 8 Themen</b><small>Pro Thema: Bausteine, 2 Beispielvorträge, Wortschatz, Prüferfragen</small></span></button>
  </nav>

  <section id="pruefung" class="view active">
    <div class="card accent">
      <span class="label">So läuft Teil 1 ab</span>
      <h2>Zwei Themen werden angeboten – eines wählst du</h2>
      <p>Die mündliche Prüfung ist eine Paarprüfung und dauert insgesamt etwa 16 Minuten. Es gibt keine Vorbereitungszeit. Auf deinem Aufgabenblatt stehen <b>zwei der acht Themen</b>; du wählst eines davon.</p>
      <div class="steps">
        <div class="step"><small>ca. 2 Min.</small><b>Teil 1A</b><span>Du sprichst frei über dein Thema.</span></div>
        <div class="step"><small>ca. 2 Min.</small><b>Teil 1B</b><span>Die Prüferin / der Prüfer stellt dir vertiefende Fragen.</span></div>
        <div class="step"><small>ca. ½ Min.</small><b>Teil 1C</b><span>Deine Partnerin / dein Partner erklärt einen Punkt aus deinen Antworten – und du später einen aus ihren.</span></div>
        <div class="step"><small>danach</small><b>Teil 2 und 3</b><span>Mit Kollegen sprechen (ca. 3 Min.) und Lösungswege diskutieren (ca. 4–5 Min.) – oben umschalten.</span></div>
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
      <span class="label">Punkte</span>
      <h2>60 Punkte im Sprechen – so verteilen sie sich</h2>
      <p>Sprechen ist ein Viertel der Prüfung (60 von 240 Punkten). Die Hälfte gibt es für die Aufgaben selbst, die andere Hälfte für deine Sprache in der ganzen Prüfung:</p>
      <div class="steps">
        <div class="step"><small>Kriterium I</small><b>Teil 1: 12</b><span>1A 5 · 1B 5 · 1C 2 Punkte</span></div>
        <div class="step"><small>Kriterium I</small><b>Teil 2: 8</b><span>Mit Kollegen sprechen</span></div>
        <div class="step"><small>Kriterium I</small><b>Teil 3: 10</b><span>Lösungswege diskutieren – der größte Einzelteil</span></div>
        <div class="step"><small>Kriterien II–IV</small><b>30</b><span>Aussprache, Richtigkeit, Spektrum – je 10</span></div>
      </div>
      <p class="hint" style="margin-top:12px;">Bestanden ist die Prüfung mit 144 von 240 Punkten. Außerdem müssen drei der vier Prüfungsteile (Lesen, Hören, Schreiben, Sprechen) über 60 % liegen, im Sprechen also bei mindestens 36 Punkten. Ein Teil darf schwächer sein, aber nicht unter 40 %.</p>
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
    <div class="next"><button type="button" data-view="allgemein" data-scroll>Weiter zu 2: Sätze für jedes Thema &rarr;</button></div>
  </section>

  <section id="allgemein" class="view">
    <p class="hint">Diese Sätze funktionieren bei jedem der acht Themen. Such dir aus jeder Gruppe ein bis zwei aus, die zu dir passen, und benutze immer dieselben – dann kommen sie in der Prüfung automatisch.</p>
    <p class="pick">Direkt zu einer Gruppe</p>
    <div class="toc" id="allgemeinToc"></div>
    <div id="allgemeinBox"></div>
    <div class="next"><button type="button" data-view="themen" data-scroll>Weiter zu 3: Die 8 Themen &rarr;</button></div>
  </section>

  <section id="themen" class="view">
    <p class="pick">Thema wählen</p>
    <div class="chips" id="chips" role="tablist" aria-label="Thema wählen"></div>
    <div id="themaBox"></div>
  </section>
  </div>

  <div class="teil" id="teil2">
  <nav class="nav3" aria-label="Schritt in Teil 2 wählen">
    <button type="button" class="active" data-view="t2-pruefung"><span class="num">1</span><span><b>Prüfung verstehen</b><small>Ablauf, Gesprächstechnik, Bewertung</small></span></button>
    <button type="button" data-view="t2-redemittel"><span class="num">2</span><span><b>Redemittel</b><small>Reagieren, nachfragen, erzählen, typische Fehler</small></span></button>
    <button type="button" data-view="t2-aufgaben"><span class="num">3</span><span><b>Übungskarten</b><small>Fragekarten und Beispielgespräche</small></span></button>
  </nav>

  <section id="t2-pruefung" class="view">
    <div class="card accent">
      <span class="label">So läuft Teil 2 ab</span>
      <h2>Ein lockeres Pausengespräch – ca. 3 Minuten für euch beide</h2>
      <p>Ihr spielt zwei Kolleginnen oder Kollegen, die sich in der Pause unterhalten. Es gibt <b>zwei Fragekarten</b>; sie sind in der Du-Form geschrieben, ihr dürft euch aber auch siezen.</p>
      <div class="steps">
        <div class="step"><small>Start</small><b>Karte 1</b><span>B bekommt Frage 1 und liest sie vor oder sagt sie mit eigenen Worten.</span></div>
        <div class="step"><small>ca. 1½ Min.</small><b>Runde 1</b><span>A antwortet, ihr sprecht beide über das Thema.</span></div>
        <div class="step"><small>dann</small><b>Karte 2</b><span>A bekommt Frage 2 und beginnt die zweite Runde.</span></div>
        <div class="step"><small>ca. 1½ Min.</small><b>Runde 2</b><span>B antwortet, ihr sprecht wieder beide.</span></div>
      </div>
    </div>

    <div class="card">
      <span class="label">Strategie</span>
      <h2>Ein Gespräch, kein Interview</h2>
      <p>Jeder Beitrag hat drei kleine Schritte: <b>reagieren</b> („Ach, echt?“), <b>von dir erzählen</b> (ein, zwei Sätze mit Beispiel) und <b>den Ball zurückgeben</b> (eine Gegenfrage). So bleibt das Gespräch in Bewegung und ihr sprecht beide ungefähr gleich viel.</p>
      <p>Schau deine Gesprächspartnerin oder deinen Gesprächspartner an, nicht die Prüfenden. Die Prüfenden greifen nur ein, wenn das Gespräch stockt.</p>
    </div>

    <div class="card">
      <span class="label">Bewertung</span>
      <h2>Was in Teil 2 zählt</h2>
      <ul class="plain">
        <li><b>Situation und Ton:</b> Es ist ein informelles Gespräch unter Kollegen. Locker und freundlich ist richtig, zu förmlich wirkt unpassend. Bleib bei einer Anrede – du oder Sie.</li>
        <li><b>Auf die andere Person eingehen:</b> Nimm auf, was sie sagt, und frag nach. Zwei Monologe nacheinander sind kein Gespräch.</li>
        <li><b>Flüssig sprechen:</b> Kurze, natürliche Sätze sind besser als lange, die abbrechen. Wenn dir ein Wort fehlt, umschreib es.</li>
      </ul>
      <p class="hint" style="margin-top:12px;">Kommunikative Aufgabenbewältigung wird für Teil 2 einzeln bewertet (bis zu 8 Punkte); Aussprache, formale Richtigkeit und Spektrum gelten für die ganze Prüfung.</p>
    </div>
    <div class="next"><button type="button" data-view="t2-redemittel" data-scroll>Weiter zu 2: Redemittel &rarr;</button></div>
  </section>

  <section id="t2-redemittel" class="view">
    <p class="hint">Such dir aus jeder Gruppe ein bis zwei Sätze aus und benutze immer dieselben – dann kommen sie in der Prüfung automatisch.</p>
    <p class="pick">Direkt zu einer Gruppe</p>
    <div class="toc" id="t2Toc"></div>
    <div id="t2Box"></div>
    <div class="next"><button type="button" data-view="t2-aufgaben" data-scroll>Weiter zu 3: Übungskarten &rarr;</button></div>
  </section>

  <section id="t2-aufgaben" class="view">
    <div id="t2Aufgaben"></div>
  </section>
  </div>

  <div class="teil" id="teil3">
  <nav class="nav3" aria-label="Schritt in Teil 3 wählen">
    <button type="button" class="active" data-view="t3-pruefung"><span class="num">1</span><span><b>Prüfung verstehen</b><small>Ablauf, Fahrplan, Bewertung</small></span></button>
    <button type="button" data-view="t3-redemittel"><span class="num">2</span><span><b>Redemittel</b><small>Vorschlagen, widersprechen, Aufgaben verteilen</small></span></button>
    <button type="button" data-view="t3-aufgaben"><span class="num">3</span><span><b>Übungsaufgaben</b><small>Situationen, Wortschatz, Beispielgespräche</small></span></button>
  </nav>

  <section id="t3-pruefung" class="view">
    <div class="card accent">
      <span class="label">So läuft Teil 3 ab</span>
      <h2>Gemeinsam ein Problem am Arbeitsplatz lösen – ca. 4–5 Minuten</h2>
      <p>Ihr bekommt ein Aufgabenblatt mit einer <b>Situation</b> (z. B. Kundenbeschwerde, falsche Lieferung, neue Kollegin einarbeiten), einer <b>Aufgabe</b> und einigen <b>Stichpunkten</b>. Ihr sollt:</p>
      <div class="steps">
        <div class="step"><small>jetzt</small><b>Sofort-Lösungen</b><span>Was tun wir in dieser Situation?</span></div>
        <div class="step"><small>später</small><b>Langfristig</b><span>Wie verhindern wir das Problem in Zukunft?</span></div>
        <div class="step"><small>gemeinsam</small><b>Eingehen</b><span>Eigene Ideen einbringen und auf die Vorschläge der anderen Person reagieren.</span></div>
        <div class="step"><small>am Ende</small><b>Wer macht was?</b><span>Klären, was zu tun ist und wer welche Aufgabe übernimmt.</span></div>
      </div>
    </div>

    <div class="card">
      <span class="label">Fahrplan</span>
      <h2>Die Stichpunkte sind eure Gliederung</h2>
      <ol class="plain">
        <li><b>Einstieg:</b> Eine Person fasst das Problem in einem Satz zusammen und macht einen ersten Vorschlag.</li>
        <li><b>Pro Stichpunkt:</b> Vorschlag → Reaktion (zustimmen, Bedenken, Alternative) → kurze Einigung. Dann zum nächsten Stichpunkt überleiten.</li>
        <li><b>„…?“:</b> Der letzte Stichpunkt ist offen – hier könnt ihr eine eigene Idee einbringen.</li>
        <li><b>Schluss:</b> Ergebnis zusammenfassen: Wer macht was, bis wann?</li>
      </ol>
      <p class="hint" style="margin-top:12px;">Ihr müsst nicht sofort einer Meinung sein. Ein höflicher Einwand mit Begründung und danach ein Kompromiss zeigt mehr Sprache als „Ja, gute Idee“ nach jedem Vorschlag.</p>
    </div>

    <div class="card">
      <span class="label">Bewertung</span>
      <h2>Was in Teil 3 zählt</h2>
      <ul class="plain">
        <li><b>Aufgabe erfüllen:</b> Sofort-Lösungen <i>und</i> langfristige Verbesserungen besprechen und am Ende die Aufgaben verteilen.</li>
        <li><b>Ton am Arbeitsplatz:</b> höflich, aber direkt. „Das ist keine gute Idee“ klingt hart; „Ich weiß nicht, ob das reicht, weil …“ klingt kollegial.</li>
        <li><b>Zusammenarbeit:</b> Nimm Vorschläge auf („Wenn wir das machen, dann …“), statt nur eigene Ideen aufzuzählen.</li>
      </ul>
      <p class="hint" style="margin-top:12px;">Kommunikative Aufgabenbewältigung wird für Teil 3 einzeln bewertet (bis zu 10 Punkte, mehr als jeder andere Teil); Aussprache, formale Richtigkeit und Spektrum gelten für die ganze Prüfung.</p>
    </div>
    <div class="next"><button type="button" data-view="t3-redemittel" data-scroll>Weiter zu 2: Redemittel &rarr;</button></div>
  </section>

  <section id="t3-redemittel" class="view">
    <p class="hint">Die Gruppen stehen in der Reihenfolge eines Gesprächs: vom Einstieg über Vorschläge und Einwände bis zur Aufgabenverteilung.</p>
    <p class="pick">Direkt zu einer Gruppe</p>
    <div class="toc" id="t3Toc"></div>
    <div id="t3Box"></div>
    <div class="next"><button type="button" data-view="t3-aufgaben" data-scroll>Weiter zu 3: Übungsaufgaben &rarr;</button></div>
  </section>

  <section id="t3-aufgaben" class="view">
    <div id="t3Aufgaben"></div>
  </section>
  </div>

  <p class="note">Ablauf, Themen, Bewertungskriterien, Punkte und die mit „offiziell“ markierten Aufgaben in Teil 2 und 3 nach dem offiziellen Übungstest 1 „Deutsch-Test für den Beruf B2“ (telc gGmbH / BAMF). Die übrigen Übungsaufgaben, die Redemittel, Beispielvorträge, Beispielgespräche, Prüferfragen und Fehlerbeispiele sind eigene Formulierungen für diesen Kurs und noch nicht von einer Lehrkraft gegengelesen; die Prüferfragen sind Beispiele, keine offiziellen Fragen. Die Übersetzungen sind maschinell erstellt und nicht von Muttersprachlern geprüft – im Zweifel gilt der deutsche Satz.</p>
</main>

<script>
const DATA = __DATA__;
const LANG_KEY = "dg-lang";
const TOPIC_KEY = "dg-sprechen-thema";
const VIEW_KEY = "dg-sprechen-view";
const langSelectEl = document.getElementById("langSelect");
const OFFERED = ["de","en","tr","sq","uk","ar","fa"];
const RTL = ["ar","fa"];

function esc(value){return String(value).replace(/[&<>"']/g, c => ({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"})[c]);}
// Shared "dg-lang" key: a saved language this page does not offer (es/fr/it)
// falls back to English without overwriting it.
try{const saved=localStorage.getItem(LANG_KEY);langSelectEl.value=OFFERED.includes(saved)?saved:"en";}catch(e){}
function tx(item){return item[langSelectEl.value]||item.en;}
function txDir(){return RTL.includes(langSelectEl.value)?' dir="rtl" lang="'+langSelectEl.value+'"':"";}
function phraseList(items){
  return `<ul class="phrases">${items.map(p=>`<li><div class="de">${esc(p.de)}</div><div class="tx"${txDir()}>${esc(tx(p))}</div></li>`).join("")}</ul>`;
}
function groupCard(group,label,id){
  return `<div class="card"${id?` id="${id}"`:""}>${label?`<span class="label">${esc(label)}</span>`:""}<h3>${esc(group.titel)}</h3>${group.hinweis?`<p class="hint">${esc(group.hinweis)}</p>`:""}${phraseList(group.phrasen)}</div>`;
}

// Example talks mark reused Redemittel with *asterisks*; escape first, then bold them.
function mark(text){return esc(text).replace(/\*(.+?)\*/g,"<b>$1</b>");}
function words(ex){return ex.teile.map(p=>p[1].replace(/\*/g,"")).join(" ").split(/\s+/).length;}
function exampleCard(t){
  if(!t.beispiele||!t.beispiele.length)return "";
  return `<div class="card"><h3>Beispielvorträge</h3><p class="hint">Abschnitt für Abschnitt aus den Bausteinen gebaut. <b>Fett</b> = Redemittel aus der Liste, normal = eigener Inhalt. Die Beispiele sind bewusst kurz (ca. 1½ Minuten): Ersetze den Inhalt durch deine eigene Geschichte und ergänze pro Abschnitt ein Detail, dann bist du bei zwei Minuten.</p>${t.beispiele.map((ex,i)=>`<details class="ex"${i===0?" open":""}><summary>${esc(ex.titel)}<small>${words(ex)} Wörter</small></summary>${ex.teile.map(p=>`<div class="part"><small>${esc(p[0])}</small><p>${mark(p[1])}</p></div>`).join("")}</details>`).join("")}</div>`;
}

function renderAllgemein(){
  document.getElementById("allgemeinToc").innerHTML=DATA.allgemein.map((g,i)=>`<button type="button" class="chip" data-goto="allg-${i}">${esc(g.titel)}</button>`).join("");
  document.getElementById("allgemeinBox").innerHTML=DATA.allgemein.map((g,i)=>groupCard(g,"",`allg-${i}`)).join("");
  document.querySelectorAll("#allgemeinToc [data-goto]").forEach(b=>b.addEventListener("click",()=>{
    document.getElementById(b.dataset.goto).scrollIntoView({behavior:"smooth",block:"start"});
  }));
}

let current=1;
try{const n=Number(localStorage.getItem(TOPIC_KEY));if(DATA.themen.some(t=>t.nr===n))current=n;}catch(e){}
// Inside a topic only one section is shown at a time, in study order.
const SECTIONS=[["bausteine","Bausteine"],["beispiele","Beispielvorträge"],["wortschatz","Wortschatz"],["fragen","Prüferfragen"],["fehler","Typische Fehler"]];
let section="bausteine";
function goTopic(nr,scroll){
  current=nr;
  try{localStorage.setItem(TOPIC_KEY,String(current));}catch(e){}
  renderChips();renderThema();
  if(scroll)document.getElementById("chips").scrollIntoView({behavior:"smooth",block:"start"});
}
function renderChips(){
  document.getElementById("chips").innerHTML=DATA.themen.map(t=>`<button type="button" role="tab" aria-selected="${t.nr===current}" class="chip${t.nr===current?" active":""}" data-nr="${t.nr}">${t.nr}. ${esc(t.kurz)}</button>`).join("");
  document.querySelectorAll("#chips .chip").forEach(b=>b.addEventListener("click",()=>goTopic(Number(b.dataset.nr),false)));
}
function sectionCount(t,key){
  if(key==="bausteine")return t.gruppen.reduce((n,g)=>n+g.phrasen.length,0);
  if(key==="beispiele")return (t.beispiele||[]).length;
  return t[key].length;
}
function sectionHtml(t){
  if(section==="bausteine")return `<p class="hint">Die Bausteine stehen in der Reihenfolge deines Vortrags. Nimm aus jedem ein bis zwei Sätze und füll die Lücken (…) mit deinem eigenen Inhalt.</p>`+t.gruppen.map((g,i)=>groupCard(g,`Baustein ${i+1} von ${t.gruppen.length}`)).join("");
  if(section==="beispiele")return exampleCard(t);
  if(section==="wortschatz")return `<div class="card"><h3>Wortschatz</h3><dl class="vocab">${t.wortschatz.map(w=>`<div><dt>${esc(w.de)}</dt><dd class="tx"${txDir()}>${esc(tx(w))}</dd></div>`).join("")}</dl></div>`;
  if(section==="fragen")return `<div class="card"><h3>Mögliche Prüferfragen (Teil 1B)</h3><p class="hint">Beantworte jede Frage laut in zwei bis drei Sätzen.</p><ul class="plain">${t.fragen.map(q=>`<li>${esc(q)}</li>`).join("")}</ul></div>`;
  return `<div class="card"><h3>Typische Fehler</h3>${t.fehler.map(f=>`<div class="mistake"><div class="bad">${esc(f[0])}</div><div class="good">${esc(f[1])}</div><div class="why">${esc(f[2])}</div></div>`).join("")}</div>`;
}
function renderThema(){
  const t=DATA.themen.find(x=>x.nr===current);
  const at=SECTIONS.findIndex(s=>s[0]===section);
  const last=at===SECTIONS.length-1;
  const nextTopic=DATA.themen[(DATA.themen.indexOf(t)+1)%DATA.themen.length];
  const nextLabel=last?`Nächstes Thema: ${nextTopic.nr}. ${esc(nextTopic.kurz)} →`:`Weiter: ${SECTIONS[at+1][1]} →`;
  document.getElementById("themaBox").innerHTML=
    `<div class="card accent"><span class="label">Thema ${t.nr} · Aufgabe</span><p class="task">${esc(t.aufgabe)}</p><div class="tip"><b>Tipp:</b> ${esc(t.tipp)}</div></div>`
    + `<div class="subtabs" id="subtabs" role="tablist" aria-label="Abschnitt des Themas">${SECTIONS.map(s=>`<button type="button" role="tab" aria-selected="${s[0]===section}" class="${s[0]===section?"active":""}" data-sec="${s[0]}">${s[1]}<small>${sectionCount(t,s[0])}</small></button>`).join("")}</div>`
    + sectionHtml(t)
    + `<div class="next"><button type="button" id="nextBtn">${nextLabel}</button></div>`;
  document.querySelectorAll("#subtabs [data-sec]").forEach(b=>b.addEventListener("click",()=>{section=b.dataset.sec;renderThema();}));
  document.getElementById("nextBtn").addEventListener("click",()=>{
    if(last){section=SECTIONS[0][0];goTopic(nextTopic.nr,true);}
    else{section=SECTIONS[at+1][0];renderThema();document.getElementById("subtabs").scrollIntoView({behavior:"smooth",block:"start"});}
  });
}
// ---- Teil 2 and 3: Redemittel, practice cards, model dialogues ----
function fehlerCard(list){
  if(!list.length)return "";
  return `<div class="card" id="${list===DATA.teil2.fehler?"t2-fehler":"t3-fehler"}"><h3>Typische Fehler</h3>${list.map(f=>`<div class="mistake"><div class="bad">${esc(f[0])}</div><div class="good">${esc(f[1])}</div><div class="why">${esc(f[2])}</div></div>`).join("")}</div>`;
}
function renderRedemittel(k){
  const part=DATA[k], pre=k==="teil2"?"t2":"t3";
  const toc=document.getElementById(pre+"Toc"), box=document.getElementById(pre+"Box");
  if(!part.redemittel.length){toc.innerHTML="";box.innerHTML=`<div class="card"><p class="empty">Die Redemittel für diesen Teil werden gerade erstellt.</p></div>`;return;}
  toc.innerHTML=part.redemittel.map((g,i)=>`<button type="button" class="chip" data-goto="${pre}-g${i}">${esc(g.titel)}</button>`).join("")
    +(part.fehler.length?`<button type="button" class="chip" data-goto="${pre}-fehler">Typische Fehler</button>`:"");
  box.innerHTML=part.redemittel.map((g,i)=>groupCard(g,"",`${pre}-g${i}`)).join("")+fehlerCard(part.fehler);
  toc.querySelectorAll("[data-goto]").forEach(b=>b.addEventListener("click",()=>{
    document.getElementById(b.dataset.goto).scrollIntoView({behavior:"smooth",block:"start"});
  }));
}
function dialogWords(ex){return ex.dialog.map(t=>t[1].replace(/\*/g,"")).join(" ").split(/\s+/).length;}
function dialogCard(ex,k){
  const file=`sprechen-t${k.slice(-1)}-${ex.aufgabe}.mp3`;
  const player=DATA.audio.includes(file)?`<audio class="dlg" controls preload="none" src="audio/${file}"></audio>`:"";
  return `<div class="card"><h3>${esc(ex.titel)} <small class="hint">${dialogWords(ex)} Wörter</small></h3>${player}<p class="hint"><b>Fett</b> = Redemittel aus Schritt 2. Lest das Gespräch zu zweit laut, dann tauscht die Rollen – und danach sprecht frei mit eurem eigenen Inhalt.</p><div class="dialog">${ex.dialog.map(t=>`<div class="turn ${t[0]==="B"?"B":"A"}"><span class="who">${esc(t[0])}</span><p>${mark(t[1])}</p></div>`).join("")}</div></div>`;
}
const CARD_KEY={teil2:"dg-sprechen-t2",teil3:"dg-sprechen-t3"};
const cardNr={teil2:1,teil3:1};
["teil2","teil3"].forEach(k=>{try{const n=Number(localStorage.getItem(CARD_KEY[k]));if(DATA[k].aufgaben.some(a=>a.nr===n))cardNr[k]=n;}catch(e){}});
function goCard(k,nr,scroll){
  cardNr[k]=nr;
  try{localStorage.setItem(CARD_KEY[k],String(nr));}catch(e){}
  renderAufgaben(k);
  if(scroll)document.getElementById(k==="teil2"?"t2Aufgaben":"t3Aufgaben").scrollIntoView({behavior:"smooth",block:"start"});
}
function renderAufgaben(k){
  const part=DATA[k], t2=k==="teil2", box=document.getElementById(t2?"t2Aufgaben":"t3Aufgaben");
  const list=part.aufgaben, a=list.find(x=>x.nr===cardNr[k])||list[0];
  const withEx=new Set(part.beispiele.map(e=>e.aufgabe));
  const name=x=>t2?x.thema:x.kurz;
  let html=`<p class="pick">${t2?"Karte":"Aufgabe"} wählen</p><div class="chips" role="tablist">${list.map(x=>`<button type="button" role="tab" aria-selected="${x.nr===a.nr}" class="chip${x.nr===a.nr?" active":""}" data-card="${x.nr}">${x.nr}. ${esc(name(x))}${withEx.has(x.nr)?" ▸":""}</button>`).join("")}</div>`;
  if(list.length>1)html+=`<div class="toolbar"><button type="button" class="chip" id="${k}Random">Zufällige ${t2?"Karte":"Aufgabe"} wie in der Prüfung</button><span class="hint" style="margin:0">▸ = mit Beispielgespräch</span></div>`;
  const badge=a.offiziell?`<span class="badge">offiziell</span>`:"";
  if(t2){
    html+=`<div class="card accent"><span class="label">Karte ${a.nr} · ${esc(a.thema)}${badge}</span>`
      +`<div class="karte"><small>Frage 1 · Teilnehmer/in B beginnt</small>${esc(a.frage1)}</div>`
      +`<div class="karte"><small>Frage 2 · Teilnehmer/in A beginnt</small>${esc(a.frage2)}</div>`
      +`<div class="tip" style="margin-top:14px"><b>So übt ihr:</b> Stellt eine Stoppuhr auf drei Minuten. B liest Frage 1 vor, nach etwa anderthalb Minuten liest A Frage 2 vor. Jeder Beitrag: reagieren – von dir erzählen – Gegenfrage.</div></div>`;
  }else{
    html+=`<div class="card accent"><span class="label">Aufgabe ${a.nr} · ${esc(a.kurz)}${badge}</span>`
      +`<p><b>Situation</b><br>${esc(a.situation)}</p><p><b>Aufgabe</b><br><i>${esc(a.aufgabe)}</i></p>`
      +`<div class="karte"><small>Diese Stichpunkte helfen Ihnen</small><ul>${a.stichpunkte.map(x=>`<li>${esc(x)}</li>`).join("")}</ul></div>`
      +`<div class="tip" style="margin-top:14px"><b>So übt ihr:</b> Stoppuhr auf vier bis fünf Minuten. Geht die Stichpunkte der Reihe nach durch, widersprecht mindestens einmal höflich und verteilt am Ende die Aufgaben.</div></div>`;
    if(a.wortschatz&&a.wortschatz.length)html+=`<div class="card"><h3>Wortschatz zu dieser Aufgabe</h3><dl class="vocab">${a.wortschatz.map(w=>`<div><dt>${esc(w.de)}</dt><dd class="tx"${txDir()}>${esc(tx(w))}</dd></div>`).join("")}</dl></div>`;
  }
  const exs=part.beispiele.filter(e=>e.aufgabe===a.nr);
  if(exs.length)html+=exs.map(ex=>dialogCard(ex,k)).join("");
  else if(withEx.size)html+=`<p class="hint">Zu dieser ${t2?"Karte":"Aufgabe"} gibt es kein Beispielgespräch. Beispiele gibt es bei ${[...withEx].sort((x,y)=>x-y).map(n=>`<a href="#" data-card="${n}">Nr. ${n}</a>`).join(", ")}.</p>`;
  const next=list[(list.indexOf(a)+1)%list.length];
  if(list.length>1)html+=`<div class="next"><button type="button" data-card="${next.nr}" data-scroll>Nächste ${t2?"Karte":"Aufgabe"}: ${next.nr}. ${esc(name(next))} &rarr;</button></div>`;
  box.innerHTML=html;
  box.querySelectorAll("[data-card]").forEach(b=>b.addEventListener("click",ev=>{ev.preventDefault();goCard(k,Number(b.dataset.card),b.hasAttribute("data-scroll")||b.tagName==="A");}));
  const rnd=document.getElementById(k+"Random");
  if(rnd)rnd.addEventListener("click",()=>{const others=list.filter(x=>x.nr!==a.nr);goCard(k,others[Math.floor(Math.random()*others.length)].nr,false);});
}

function renderAll(){
  document.body.classList.toggle("no-tx",langSelectEl.value==="de");
  renderAllgemein();renderChips();renderThema();
  renderRedemittel("teil2");renderRedemittel("teil3");renderAufgaben("teil2");renderAufgaben("teil3");
}
langSelectEl.addEventListener("change",()=>{try{localStorage.setItem(LANG_KEY,langSelectEl.value);}catch(e){}renderAll();});
// Three exam parts (Teil 1–3), each with three numbered steps. The last step
// opened is remembered per Teil; VIEW_KEY keeps the last one overall, which
// also tells which Teil to open on the next visit.
const TEILE={teil1:["pruefung","allgemein","themen"],teil2:["t2-pruefung","t2-redemittel","t2-aufgaben"],teil3:["t3-pruefung","t3-redemittel","t3-aufgaben"]};
const lastView={teil1:"pruefung",teil2:"t2-pruefung",teil3:"t3-pruefung"};
function teilOf(id){return Object.keys(TEILE).find(k=>TEILE[k].includes(id));}
function setView(id,scroll){
  const teil=teilOf(id);
  lastView[teil]=id;
  document.querySelectorAll("#teilnav button").forEach(b=>{const on=b.dataset.teil===teil;b.classList.toggle("active",on);b.setAttribute("aria-selected",on);});
  document.querySelectorAll(".teil").forEach(el=>el.classList.toggle("active",el.id===teil));
  const nav=document.querySelector("#"+teil+" .nav3");
  nav.querySelectorAll("button").forEach(b=>{const on=b.dataset.view===id;b.classList.toggle("active",on);b.setAttribute("aria-current",on?"step":"false");});
  document.querySelectorAll(".view").forEach(view=>view.classList.toggle("active",view.id===id));
  try{localStorage.setItem(VIEW_KEY,id);}catch(e){}
  if(scroll)nav.scrollIntoView({behavior:"smooth",block:"start"});
}
document.querySelectorAll("[data-view]").forEach(b=>b.addEventListener("click",()=>setView(b.dataset.view,b.hasAttribute("data-scroll"))));
document.querySelectorAll("#teilnav [data-teil]").forEach(b=>b.addEventListener("click",()=>setView(lastView[b.dataset.teil],false)));
setView("pruefung",false);
try{const v=localStorage.getItem(VIEW_KEY);if(teilOf(v))setView(v,false);}catch(e){}
renderAll();
</script>
</body>
</html>
'''

html = template.replace("__DATA__", payload)
(OUT / "sprechen-b2.html").write_text(html, encoding="utf-8")
print(f"sprechen-b2.html -> {OUT}  ({len(data['themen'])} topics, {phrase_count} phrases)")
