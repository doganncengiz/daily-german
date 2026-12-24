#!/usr/bin/env python3
"""Personal progress in every lesson (W4 in CODEX_WEBSITE.md).

Adds to each website/German_Lesson_*.html:
  - a bookmark button next to each word in the vocabulary table
    (saved to localStorage "dg-saved", reviewed on wiederholen.html)
  - an "Als gelesen markieren" toggle below the panels, visible from every
    tab (localStorage "dg-done")

Run after patch_vocab_lang.py, patch_uebung.py and patch_audio.py. Only
touches website/ output, like the other patch_*.py scripts, and skips files
that already have the progress bar (idempotent). A vocabulary word that is
not in vocab.json gets no button.
"""
import re
import sys
from pathlib import Path

from lesson_index import german_word
from progress_ui import CORE_JS, SAVE_CSS, save_button, vocab_lookup

OUT = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).parent / "website"
MARK = 'id="dg-progress"'

CSS = SAVE_CSS + """
.dg-progress{margin:36px 0 8px;padding:20px 0 0;border-top:1px solid #121212;display:flex;flex-wrap:wrap;
  align-items:center;gap:10px 16px;font-family:"Inter",-apple-system,"Segoe UI",Helvetica,Arial,sans-serif;}
.dg-done-btn{display:inline-flex;align-items:center;gap:8px;min-height:44px;padding:0 18px;border-radius:4px;
  border:1px solid #121212;background:#121212;color:#fff;font:600 .95rem "Inter",-apple-system,"Segoe UI",sans-serif;cursor:pointer;}
.dg-done-btn:hover{background:#333;}
.dg-done-btn[aria-pressed="true"]{background:#e7f0e6;border-color:#2f6b3a;color:#2f6b3a;}
.dg-done-btn:focus-visible{outline:2px solid #c4420f;outline-offset:2px;}
.dg-progress-note{font-size:.84rem;color:#6e6e6a;line-height:1.5;margin:0;flex:1 1 220px;}
.dg-progress-note a{color:#121212;font-weight:600;text-decoration:underline;text-decoration-color:#c4420f;
  text-decoration-thickness:2px;text-underline-offset:3px;}
"""

BAR = """<div class="dg-progress" id="dg-progress">
  <button type="button" class="dg-done-btn" id="dgDoneBtn" aria-pressed="false">Als gelesen markieren</button>
  <p class="dg-progress-note">Dein Fortschritt bleibt nur in diesem Browser gespeichert. Mit dem Lesezeichen im Vokabular speicherst du Wörter für die <a href="wiederholen.html">Wiederholung</a>.</p>
</div>
"""

JS = CORE_JS + """
(function(){
  const DATE = %s, btn = document.getElementById("dgDoneBtn");
  function draw(){
    const on = dgProgress.isDone(DATE);
    btn.setAttribute("aria-pressed", String(on));
    btn.textContent = on ? "\\u2713 Gelesen" : "Als gelesen markieren";
  }
  btn.addEventListener("click", () => {dgProgress.toggleDone(DATE); draw();});
  document.addEventListener("dg-progress-change", draw);
  dgProgress.syncButtons(); draw();
})();
"""

ROW = re.compile(r'(<tr>\s*<td>)(.*?)(</td>\s*<td class="meaning")', re.S)


def word_of(cell):
    # Same headword cleanup as patch_vocab_lang.py and the archive search.
    return german_word(cell)


def main():
    _, _, match = vocab_lookup()
    files = sorted(OUT.glob("German_Lesson_*.html"))
    patched = buttons = missing = 0
    for f in files:
        page = f.read_text(encoding="utf-8")
        if MARK in page:
            continue
        date = re.search(r"(\d{4}-\d{2}-\d{2})", f.name).group(1)

        def add_button(m):
            nonlocal buttons, missing
            de = match(word_of(m.group(2)))
            if not de:
                missing += 1
                return m.group(0)
            buttons += 1
            return f'{m.group(1)}{m.group(2)} {save_button(de, date)}{m.group(3)}'

        page = ROW.sub(add_button, page)
        end = page.rfind("</section>")
        if end < 0 or "</head>" not in page or "</body>" not in page:
            print(f"patch_progress: {f.name}: unexpected structure, skipped", file=sys.stderr)
            continue
        end += len("</section>")
        page = page[:end] + "\n" + BAR + page[end:]
        page = page.replace("</head>", f'<style id="dg-progress-css">{CSS}</style>\n</head>', 1)
        script = "<script>" + JS % ('"' + date + '"') + "</script>\n"
        i = page.rfind("</body>")
        page = page[:i] + script + page[i:]
        f.write_text(page, encoding="utf-8")
        patched += 1
    print(f"patch_progress: {patched} lessons, {buttons} save buttons"
          + (f", {missing} words not in vocab.json" if missing else ""))


if __name__ == "__main__":
    main()
