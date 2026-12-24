"""Shared pieces for personal progress (W4 in CODEX_WEBSITE.md).

Everything stays in the visitor's browser (localStorage), no accounts:
  dg-done   JSON array of lesson dates "YYYY-MM-DD" marked as read
  dg-saved  JSON array of saved words {de, date, added, box, due}
            (de matches a vocab.json "de"; the meaning is looked up at
            review time so the chosen dg-lang always applies)

Used by patch_progress.py (lessons), build_dict.py (dictionary) and
build_review.py (wiederholen.html). Every storage access is wrapped in
try/catch, so pages keep working when storage is blocked.
"""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DONE_KEY = "dg-done"
SAVED_KEY = "dg-saved"
INTERVALS = [1, 2, 4, 8, 16]  # days until the next review, per Leitner box 1-5


def vocab_lookup():
    """vocab.json entries by "de", plus a helper that maps a table cell's
    word to an entry (exact, or without a trailing note in brackets)."""
    vocab = json.loads((ROOT / "vocab.json").read_text(encoding="utf-8"))
    by_de = {e["de"]: e for e in vocab}

    def match(word):
        word = word.strip()
        if word in by_de:
            return word
        short = re.sub(r"\s*\([^()]*\)\s*$", "", word).strip()
        return short if short in by_de else None

    return vocab, by_de, match


# Bookmark icon: outline when not saved, filled when saved (CSS swaps fill).
BOOKMARK_SVG = ('<svg viewBox="0 0 24 24" width="18" height="18" aria-hidden="true" focusable="false">'
                '<path d="M6 3h12v18l-6-4.5L6 21z" stroke="currentColor" stroke-width="2" '
                'stroke-linejoin="round"/></svg>')

SAVE_CSS = """
.dg-save{display:inline-flex;align-items:center;justify-content:center;vertical-align:-4px;
  width:30px;height:30px;margin:-6px 0 -6px 4px;padding:0;border:none;border-radius:4px;
  background:none;color:#8a8a85;cursor:pointer;}
.dg-save svg path{fill:none;}
.dg-save:hover{color:#121212;background:#f6f5f1;}
.dg-save[aria-pressed="true"]{color:#c4420f;}
.dg-save[aria-pressed="true"] svg path{fill:currentColor;}
.dg-save:focus-visible{outline:2px solid #c4420f;outline-offset:1px;}
"""

# window.dgProgress: read/write helpers plus click handling for every
# .dg-save button (data-de, data-date) on the page.
CORE_JS = r"""
window.dgProgress = (function(){
  const DONE = "dg-done", SAVED = "dg-saved", DATE = /^\d{4}-\d{2}-\d{2}$/;
  function pad(n){return String(n).padStart(2,"0");}
  function today(){const d = new Date(); return d.getFullYear()+"-"+pad(d.getMonth()+1)+"-"+pad(d.getDate());}
  function addDays(iso, n){const [y,m,d] = iso.split("-").map(Number); const t = new Date(y, m-1, d+n); return t.getFullYear()+"-"+pad(t.getMonth()+1)+"-"+pad(t.getDate());}
  function readArr(key){try{const v = JSON.parse(localStorage.getItem(key) || "[]"); return Array.isArray(v) ? v : [];}catch(e){return [];}}
  function writeArr(key, v){try{localStorage.setItem(key, JSON.stringify(v)); return true;}catch(e){return false;}}
  function cleanWord(w){
    if(!w || typeof w.de !== "string" || !w.de || w.de.length > 200) return null;
    const box = Number.isInteger(w.box) && w.box >= 1 && w.box <= 5 ? w.box : 1;
    const t = today();
    return {de: w.de, date: DATE.test(w.date) ? w.date : "", added: DATE.test(w.added) ? w.added : t,
            box: box, due: DATE.test(w.due) ? w.due : t};
  }
  function done(){return readArr(DONE).filter(d => typeof d === "string" && DATE.test(d));}
  function saved(){const seen = new Set(); return readArr(SAVED).map(cleanWord).filter(w => w && !seen.has(w.de) && seen.add(w.de));}
  function setDone(list){return writeArr(DONE, Array.from(new Set(list)).sort());}
  function setSaved(list){return writeArr(SAVED, list);}
  function isDone(date){return done().includes(date);}
  function toggleDone(date){const l = done(); const on = !l.includes(date); setDone(on ? l.concat(date) : l.filter(d => d !== date)); return on;}
  function isSaved(de){return saved().some(w => w.de === de);}
  function toggleSaved(de, date){
    const l = saved(), on = !l.some(w => w.de === de);
    const t = today();
    setSaved(on ? l.concat({de: de, date: date || "", added: t, box: 1, due: t}) : l.filter(w => w.de !== de));
    return on;
  }
  function syncButtons(root){
    const set = new Set(saved().map(w => w.de));
    (root || document).querySelectorAll(".dg-save").forEach(b => {
      const on = set.has(b.dataset.de);
      b.setAttribute("aria-pressed", String(on));
      b.setAttribute("aria-label", (on ? "Gespeichert: " : "Wort speichern: ") + b.dataset.de);
      b.title = on ? "Gespeichert – noch einmal tippen zum Entfernen" : "Wort speichern";
    });
  }
  document.addEventListener("click", e => {
    const b = e.target.closest && e.target.closest(".dg-save");
    if(!b) return;
    e.preventDefault();
    toggleSaved(b.dataset.de, b.dataset.date);
    syncButtons();
    document.dispatchEvent(new CustomEvent("dg-progress-change"));
  });
  // Another tab (e.g. the review page) changed the data: redraw.
  window.addEventListener("storage", e => {
    if(e.key === SAVED || e.key === DONE || e.key === null){syncButtons(); document.dispatchEvent(new CustomEvent("dg-progress-change"));}
  });
  return {today, addDays, done, saved, setDone, setSaved, isDone, toggleDone, isSaved, toggleSaved, syncButtons, cleanWord, DATE};
})();
"""


def save_button(de, date=""):
    """Server-side markup for one bookmark button (de is HTML-escaped)."""
    import html
    return (f'<button type="button" class="dg-save" data-de="{html.escape(de, quote=True)}" '
            f'data-date="{date}" aria-pressed="false" aria-label="Wort speichern: {html.escape(de, quote=True)}">'
            f'{BOOKMARK_SVG}</button>')
