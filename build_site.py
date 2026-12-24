#!/usr/bin/env python3
"""Build a static site from the Daily German lesson HTML files.

Creates <folder>/website/ containing:
  - index.html  (archive page, newest first)
  - woerterbuch.html and verben-mit-praepositionen.html
  - one copy of each German_Lesson_YYYY-MM-DD.html

Re-run any time after new lessons are added.
"""
import re, shutil, sys
from pathlib import Path
from datetime import date
from html import escape
from lesson_index import lesson_data, lesson_json

BASE = Path(sys.argv[1] if len(sys.argv) > 1 else ".").resolve()
LESSON_DIR = BASE / "lektionen" if (BASE / "lektionen").is_dir() else BASE
OUT = BASE / "website"
OUT.mkdir(exist_ok=True)

MONTHS = ["Januar","Februar","März","April","Mai","Juni","Juli",
          "August","September","Oktober","November","Dezember"]
DAYS = ["Montag","Dienstag","Mittwoch","Donnerstag","Freitag","Samstag","Sonntag"]

lessons = []
for f in sorted(LESSON_DIR.glob("German_Lesson_*.html")):
    m = re.match(r"German_Lesson_(\d{4})-(\d{2})-(\d{2})\.html$", f.name)
    if not m:
        continue
    y, mo, d = (int(x) for x in m.groups())
    html = f.read_text(encoding="utf-8", errors="replace")
    day = date(y, mo, d)
    data = lesson_data(html, day, Path(__file__).parent / "uebungen", BASE / "audio")
    lessons.append({"file": f, "date": day, "title": escape(data["title"]), "data": data})

lessons.sort(key=lambda x: x["date"], reverse=True)

BACK_LINK = (
    '<p class="back">'
    '<a href="index.html">&larr; Alle Lektionen</a><span>&middot;</span>'
    '<a href="woerterbuch.html">Wörterbuch</a><span>&middot;</span>'
    '<a href="verben-mit-praepositionen.html">Verben + Präpositionen</a><span>&middot;</span>'
    '<a href="sprechen-b2.html">Sprechen B2</a><span>&middot;</span>'
    '<a href="lesen.html">Lesen A1–C1</a><span>&middot;</span>'
    '<a href="wiederholen.html">Wiederholen</a></p>'
)
VIEWPORT = '<meta name="viewport" content="width=device-width, initial-scale=1">'
FONT_LINKS = (
    '<link rel="preconnect" href="https://fonts.googleapis.com">\n'
    '<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>\n'
    '<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700'
    '&family=Source+Serif+4:opsz,wght@8..60,400;8..60,600;8..60,700&display=swap" rel="stylesheet">'
)
# shared editorial look for all lessons (lesson_theme.css), injected as a
# second inline <style> AFTER each lesson's own one, so it overrides the older
# style variants without editing lektionen/ and pages stay self-contained
THEME_CSS = (Path(__file__).parent / "lesson_theme.css").read_text(encoding="utf-8")
THEME_BLOCK = '<style id="lesson-theme">\n' + THEME_CSS + '</style>'

def prepare(html):
    """Make a lesson page web/phone friendly: add viewport, back link, theme."""
    if 'name="viewport"' not in html:
        html = html.replace("<meta charset=\"UTF-8\">",
                            "<meta charset=\"UTF-8\">\n" + VIEWPORT, 1)
    if 'href="index.html"' not in html:
        html = html.replace("<body>", "<body>\n" + BACK_LINK, 1)
    if 'id="lesson-theme"' not in html:
        html = html.replace("</style>",
                            "</style>\n" + FONT_LINKS + "\n" + THEME_BLOCK, 1)
    return html

for L in lessons:
    (OUT / L["file"].name).write_text(
        prepare(L["file"].read_text(encoding="utf-8", errors="replace")),
        encoding="utf-8")

# copy generated lesson narration (see generate_audio.py), if any exists yet
AUDIO_SRC = BASE / "audio"
if AUDIO_SRC.is_dir():
    AUDIO_OUT = OUT / "audio"
    AUDIO_OUT.mkdir(exist_ok=True)
    for f in AUDIO_SRC.glob("*.mp3"):
        if f.name.startswith("lesen-"):
            continue  # reader narration is served from the audio site (lesen_audio.py)
        shutil.copy2(f, AUDIO_OUT / f.name)

# group by month
groups = []
for L in lessons:
    key = (L["date"].year, L["date"].month)
    if not groups or groups[-1][0] != key:
        groups.append((key, []))
    groups[-1][1].append(L)

# Only the newest month is open; older months are collapsed <details>
# blocks (no JS) so the page stays short as the archive grows.
rows = []
for gi, ((y, mo), items) in enumerate(groups):
    if gi == 0:
        rows.append(f'<div class="month">{MONTHS[mo-1]} {y}</div>')
    else:
        if gi == 1:
            rows.append('<div class="archive-label">Frühere Monate</div>')
        rows.append('<details class="older">')
        rows.append(f'<summary><span class="mname">{MONTHS[mo-1]} {y}</span>'
                    f'<span class="mcount">{len(items)} Lektionen</span></summary>')
    rows.append('<ul class="lessons">')
    for L in items:
        dt = L["date"]
        label = f"{DAYS[dt.weekday()]}, {dt.day}. {MONTHS[dt.month-1]}"
        rows.append(
            f'<li><a href="{L["file"].name}">'
            f'<span class="d">{label}</span>'
            f'<span class="t">{L["title"]}</span></a></li>'
        )
    rows.append("</ul>")
    if gi > 0:
        rows.append("</details>")
listing = "\n".join(rows)

newest = lessons[0] if lessons else None
latest_block = ""
if newest:
    dt = newest["date"]
    latest_block = (
        f'<a class="latest" href="{newest["file"].name}">'
        f'<span class="label">Neueste Lektion</span>'
        f'<span class="lt">{newest["title"]}</span>'
        f'<span class="ld">{DAYS[dt.weekday()]}, {dt.day}. {MONTHS[dt.month-1]} {dt.year}</span>'
        f'</a>'
    )

archive_js = (Path(__file__).parent / "archive.js").read_text(encoding="utf-8")
index = f"""<!DOCTYPE html>
<html lang="de">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>BSK70 – Deutsch täglich | Lesen &amp; Üben</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=Source+Serif+4:opsz,wght@8..60,400;8..60,600;8..60,700&display=swap" rel="stylesheet">
<style>
  :root{{color-scheme:light;
    --page-bg:#fff;--accent-bg:#f6f5f1;--accent-strong:#ebe9e3;
    --ink:#121212;--accent:#c4420f;--heading:#121212;--body-text:#2b2b2b;
    --muted:#6e6e6a;--border:#dcdbd6;--border-soft:#ebeae5;--rule:#121212;
    --serif:"Source Serif 4",Georgia,"Times New Roman",serif;
    --sans:"Inter",-apple-system,"Segoe UI",Helvetica,Arial,sans-serif;}}
  *{{box-sizing:border-box;}}
  html{{font-size:15px;}}
  body{{font-family:var(--sans);background:var(--page-bg);-webkit-font-smoothing:antialiased;
    color:var(--body-text);margin:0;padding:26px 24px 80px;}}
  .wrap{{max-width:760px;margin:0 auto;}}
  :focus-visible{{outline:2px solid var(--accent);outline-offset:2px;}}
  .meta-row{{display:flex;flex-wrap:wrap;gap:8px 14px;align-items:center;margin-bottom:14px;}}
  .badge{{display:inline-block;font-size:.72rem;font-weight:700;text-transform:uppercase;
    letter-spacing:.12em;}}
  .badge-date{{color:var(--accent);}}
  .badge-level{{color:var(--muted);padding-left:14px;border-left:1px solid var(--border);}}
  .label{{text-transform:uppercase;letter-spacing:.12em;font-size:.7rem;
    color:var(--accent);font-weight:700;margin-bottom:6px;display:block;}}
  h1{{font-family:var(--serif);font-weight:700;font-size:2.6rem;line-height:1.1;letter-spacing:-.015em;
    color:var(--heading);margin:0 0 10px;padding-top:18px;border-top:3px solid var(--rule);}}
  .tagline{{text-transform:uppercase;letter-spacing:.12em;font-size:.72rem;
    color:var(--muted);font-weight:700;margin:0 0 14px;}}
  .intro{{font-family:var(--serif);font-size:1.15rem;line-height:1.6;color:#3d3d3a;margin:0 0 30px;}}

  /* section links: 2x2 grid of bordered boxes, whole box clickable */
  .tools{{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:14px;margin:0 0 40px;}}
  a.dict,a.prep,a.sprech,a.lesen{{position:relative;display:flex;flex-direction:column;text-decoration:none;
    padding:18px 20px 60px;border:1px solid var(--border);border-top:3px solid var(--rule);
    background:#fff;color:inherit;cursor:pointer;
    transition:background .15s,border-color .15s,transform .15s,box-shadow .15s;}}
  a.dict::after,a.prep::after,a.sprech::after,a.lesen::after,a.latest::after{{content:"→";
    position:absolute;right:12px;top:50%;transform:translateY(-50%);
    width:32px;height:32px;border-radius:50%;border:1px solid var(--border);
    display:grid;place-items:center;font-size:1rem;color:var(--ink);background:#fff;
    transition:background .15s,color .15s,border-color .15s;}}
  a.dict::after,a.prep::after,a.sprech::after,a.lesen::after{{top:auto;bottom:16px;right:16px;transform:none;}}
  a.dict:hover,a.prep:hover,a.sprech:hover,a.lesen:hover{{background:var(--accent-bg);
    border-color:var(--ink);transform:translateY(-2px);box-shadow:0 6px 16px rgba(0,0,0,.06);}}
  a.dict:hover::after,a.prep:hover::after,a.sprech:hover::after,a.lesen:hover::after,a.latest:hover::after{{
    background:var(--ink);border-color:var(--ink);color:#fff;}}
  a.dict .dt,a.prep .pt,a.sprech .st,a.lesen .rt{{display:block;font-family:var(--serif);
    font-size:1.3rem;font-weight:700;line-height:1.25;color:var(--heading);margin:2px 0 5px;}}
  a.dict .dd,a.prep .pd,a.sprech .sd,a.lesen .rd{{display:block;font-size:.84rem;
    color:var(--muted);line-height:1.6;}}
  a.dict:hover .dt,a.prep:hover .pt,a.sprech:hover .st,a.lesen:hover .rt{{
    text-decoration:underline;text-decoration-thickness:1px;text-underline-offset:4px;}}

  /* newest lesson: grey block with accent bar, like a tip */
  a.latest{{position:relative;display:block;background:var(--accent-bg);border-left:3px solid var(--accent);
    padding:20px 64px 22px 22px;text-decoration:none;margin-bottom:40px;cursor:pointer;
    transition:background .15s;}}
  a.latest:hover{{background:var(--accent-strong);}}
  a.latest::after{{right:18px;}}
  a.latest .lt{{display:block;font-family:var(--serif);font-size:1.6rem;font-weight:700;
    color:var(--heading);margin:4px 0 8px;line-height:1.2;}}
  a.latest .ld{{display:block;font-size:.84rem;color:var(--muted);}}
  a.latest:hover .lt{{text-decoration:underline;text-decoration-thickness:1px;text-underline-offset:4px;}}

  .wrap > .label{{margin:0;padding-top:16px;border-top:3px solid var(--rule);}}
  #filters{{margin:14px 0 22px;}}
  #filters input,#filters select,#filters button,#reset{{font:inherit;color:var(--ink);
    background:white;border:1px solid var(--border);border-radius:4px;min-height:44px;}}
  #filters input{{width:100%;font-size:16px;padding:10px 12px;border-color:var(--muted);}}
  .filter-row,.chips{{display:flex;align-items:center;gap:8px;flex-wrap:wrap;}}
  .filter-row{{margin-top:10px;}}
  #filters select{{flex:1;min-width:0;padding:0 10px;cursor:pointer;text-overflow:ellipsis;}}
  #filters button,#reset{{padding:8px 14px;cursor:pointer;font-size:.88rem;font-weight:600;}}
  #filters button{{border-radius:24px;}}
  #filters button:hover,#filters select:hover,#reset:hover{{border-color:var(--ink);background:var(--accent-bg);}}
  #filters [aria-pressed="true"],#filters [aria-pressed="true"]:hover,#reset{{background:var(--ink);color:white;}}
  #reset:hover{{color:var(--ink);}}
  #reset{{margin-top:14px;}}
  .tools a.review{{grid-column:1/-1;}}
  .progress-line{{margin:12px 0 0;font-size:.9rem;font-weight:600;color:var(--good,#2f6b3a);}}
  .done-mark{{margin-left:8px;color:#2f6b3a;font-weight:700;}}
  .sr-only{{position:absolute;width:1px;height:1px;overflow:hidden;clip:rect(0 0 0 0);white-space:nowrap;}}
  .match{{display:block;font-size:.88rem;line-height:1.5;color:var(--muted);margin-top:4px;overflow-wrap:anywhere;}}
  @media (max-width:760px){{
    #filters select{{flex-basis:100%;width:100%;font-size:16px;}}
    .chips{{width:100%;gap:5px;}}
    #filters button{{flex:auto;padding:7px 8px;font-size:.84rem;}}
  }}
  .month{{font-family:var(--serif);font-size:1.25rem;font-weight:700;color:var(--heading);
    margin:22px 0 4px;padding-bottom:8px;border-bottom:1px solid var(--rule);}}
  .archive-label{{margin:44px 0 0;padding-top:16px;border-top:3px solid var(--rule);color:var(--accent);
    font-size:.7rem;font-weight:700;letter-spacing:.12em;text-transform:uppercase;}}
  details.older{{border-bottom:1px solid var(--border);}}
  details.older summary{{list-style:none;display:flex;align-items:baseline;gap:14px;cursor:pointer;
    padding:16px 40px 16px 4px;position:relative;transition:background .15s;}}
  details.older summary::-webkit-details-marker{{display:none;}}
  details.older summary:hover{{background:var(--accent-bg);}}
  details.older summary::after{{content:"+";position:absolute;right:12px;top:50%;transform:translateY(-50%);
    font-size:1.4rem;line-height:1;color:var(--ink);}}
  details.older[open] summary::after{{content:"−";}}
  details.older[open] summary{{border-bottom:1px solid var(--rule);}}
  details.older .mname{{font-family:var(--serif);font-size:1.25rem;font-weight:700;color:var(--heading);}}
  details.older .mcount{{font-size:.8rem;color:var(--muted);}}
  details.older ul.lessons li:last-child{{border-bottom:0;}}
  ul.lessons{{list-style:none;padding:0;margin:0;}}
  ul.lessons li{{border-bottom:1px solid var(--border-soft);}}
  ul.lessons a{{position:relative;display:flex;gap:16px;align-items:baseline;padding:12px 32px 12px 4px;
    text-decoration:none;cursor:pointer;transition:background .15s;}}
  ul.lessons a::after{{content:"›";position:absolute;right:10px;top:50%;transform:translateY(-52%);
    font-size:1.35rem;line-height:1;color:#b8b7b1;transition:color .15s,right .15s;}}
  ul.lessons a:hover{{background:var(--accent-bg);}}
  ul.lessons a:hover::after{{color:var(--ink);right:6px;}}
  ul.lessons .d{{flex:0 0 150px;font-size:.8rem;color:var(--muted);}}
  ul.lessons .t{{font-size:1rem;color:var(--heading);font-weight:600;line-height:1.45;}}
  ul.lessons a:hover .t{{text-decoration:underline;text-decoration-thickness:1px;text-underline-offset:3px;}}
  .foot{{margin-top:40px;padding-top:14px;border-top:1px solid var(--border);font-size:.78rem;
    color:var(--muted);line-height:1.7;}}
  @media (max-width:560px){{
    body{{padding:16px 16px 70px;}}
    h1{{font-size:2rem;}}
    .intro{{font-size:1.06rem;}}
    a.latest .lt{{font-size:1.35rem;}}
    a.latest{{padding:18px 56px 20px 16px;}}
    a.latest::after{{right:14px;}}
    ul.lessons a{{flex-direction:column;gap:2px;}}
    ul.lessons .d{{flex:none;}}
    .tools{{grid-template-columns:1fr;gap:10px;}}
    a.dict,a.prep,a.sprech,a.lesen{{padding:16px 60px 18px 16px;}}
    a.dict::after,a.prep::after,a.sprech::after,a.lesen::after{{top:50%;bottom:auto;transform:translateY(-50%);}}
  }}
</style>
</head>
<body>
<div class="wrap">

  <div class="meta-row">
    <span class="badge badge-date">{len(lessons)} Lektionen</span>
    <span class="badge badge-level">B1/B2 Niveau</span>
  </div>

  <h1>BSK70 – Deutsch täglich</h1>
  <p class="tagline">Lesen &middot; Wortschatz &middot; Übungen</p>
  <p class="intro">Jeden Morgen eine kurze Lektion auf B1/B2-Niveau: ein
  aktueller Lesetext, Schlüsselvokabular, nützliche Ausdrücke, ein wenig
  Grammatik und eine Mini-Übung. Alle Themen kommen aus aktuellen deutschen
  Nachrichten — Wirtschaft, Sport, Technik und Alltag in Deutschland.</p>

  <div class="tools">
  <a class="dict" href="woerterbuch.html">
    <span class="label">Wörterbuch</span>
    <span class="dt">Alle Vokabeln an einem Ort</span>
    <span class="dd">Suchbar &middot; 6 Sprachen für alle Lektionen
    &middot; ab 17. September zusätzlich Español, Français und Italiano</span>
  </a>

  <a class="prep" href="verben-mit-praepositionen.html">
    <span class="label">Verben + Präpositionen</span>
    <span class="pt">154 Verbindungen nachschlagen und üben</span>
    <span class="pd">14 Präpositionen &middot; 3 Beispiele pro Verb
    &middot; zufälliges 10er-Spiel mit sofortigem Feedback</span>
  </a>

  <a class="sprech" href="sprechen-b2.html">
    <span class="label">Sprechen B2 · Prüfungsvorbereitung</span>
    <span class="st">Mündliche Prüfung Teil 1, 2 und 3: Redemittel und Übungsaufgaben</span>
    <span class="sd">Teil 1: Bausteine und Beispielvorträge für alle 8 Themen
    &middot; Teil 2: Fragekarten für das Pausengespräch &middot; Teil 3: Problemlösungs-Aufgaben mit Beispielgesprächen</span>
  </a>

  <a class="lesen" href="lesen.html">
    <span class="label">Lesen A1–C1</span>
    <span class="rt">Dasselbe Thema auf fünf Niveaus lesen</span>
    <span class="rd">Kurze Texte von A1 bis C1 &middot; markierte Wörter antippen
    &middot; drei Fragen mit sofortigem Feedback</span>
  </a>

  <a class="lesen review" href="wiederholen.html">
    <span class="label">Wiederholen</span>
    <span class="rt">Gespeicherte Wörter mit Karteikarten üben</span>
    <span class="rd" id="review-info">Wörter in den Lektionen mit dem Lesezeichen speichern
    &middot; was du weißt, kommt später wieder</span>
  </a>
  </div>

  {latest_block}

  <span class="label">Archiv</span>
  <p id="progress-line" class="progress-line" hidden></p>
  <div id="filters" role="search" aria-label="Lektionen" hidden>
    <input type="search" id="query" aria-label="Titel, Vokabel oder Grammatik suchen"
           placeholder="Titel, Vokabel oder Grammatik suchen" autocomplete="off">
    <div class="filter-row">
      <div class="chips" role="group" aria-label="Lektionen filtern">
        <button data-filter="">Alle</button>
        <button data-filter="tag">Wochentag</button>
        <button data-filter="wochenende">Wochenende</button>
        <button data-filter="exercise">Mit Übung</button>
        <button data-filter="read">Gelesen</button>
        <button data-filter="unread">Ungelesen</button>
      </div>
      <select id="grammar" aria-label="Grammatikthema"><option value="">Grammatikthema</option></select>
    </div>
  </div>
  <div id="months">{listing}</div>
  <div id="result-count" role="status" aria-atomic="true"></div>
  <ul id="results" class="lessons" hidden></ul>
  <button id="reset" hidden>Filter zurücksetzen</button>

  <p class="foot">Die Lesetexte sind eigene Zusammenfassungen aktueller
  Nachrichtenmeldungen; die jeweilige Quelle steht am Ende jeder Lektion.</p>
</div>
<script type="application/json" id="lesson-data">{lesson_json([L["data"] for L in lessons])}</script>
<script>
{archive_js}
</script>
</body>
</html>
"""

(OUT / "index.html").write_text(index, encoding="utf-8")

# regenerate the dictionary too, if its generator sits alongside this script
import subprocess
_here = Path(__file__).parent
for _helper in ("build_dict.py", "build_prep_verbs.py", "build_sprechen.py", "build_lesen.py", "build_review.py", "patch_vocab_lang.py", "patch_uebung.py", "patch_audio.py", "patch_progress.py"):
    _p = _here / _helper
    if _p.exists():
        subprocess.run([sys.executable, str(_p), str(OUT)], check=True)
# app content feed (website/feed/v1/); strict, so any unresolved word stops the build
subprocess.run([sys.executable, str(_here / "build_feed.py"), "--strict", "--out", str(OUT / "feed")], check=True)
print(f"{len(lessons)} lessons -> {OUT}")
