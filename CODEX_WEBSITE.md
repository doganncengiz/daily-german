# Codex tasks: website update (planned 2026-12-24)

Read `AGENTS.md` first, especially "Design system / hard constraints",
"Build pipeline", "Data schemas" and "Working here". Every rule there applies:
one self-contained HTML file per page, inline CSS/JS, no framework, no build
step, works on phones (760px breakpoint), German UI, RTL for ar/fa, the
editorial look (reference CSS in `build_sprechen.py`).

Do **one task per run**, in the order below unless the user says otherwise.
Edit sources and build scripts, never `website/` (it is generated and not
committed). Do not commit; the user commits after Claude has reviewed.
At the end of each task write `REPORT_WEB<N>.md` in the project root: what
changed, which files, how you checked it, anything left open.

Done means: `python3 build_site.py` runs cleanly, `python3 -m unittest
discover -s tests` passes, and you opened the changed pages in a browser at
desktop width and at 390px width.

Shared `localStorage` rules for all tasks:
- Existing keys stay as they are: `dg-lang`, `dg-audio-rate`,
  `dg-lesen-done`, `dg-lesen-niveau`, `dg-lesen-thema`.
- New keys use the `dg-` prefix and hold JSON. Every read and write is
  wrapped in `try/catch`, and the page works fully without storage
  (private mode, blocked storage).

---

## Task W1: exercises for the 53 older lessons

**Status:** done 2026-12-24 by Codex (`REPORT_WEB1.md`), reviewed by Claude:
approved after small fixes (giveaway "laut Text" in two correct options on
2026-08-14, one length-unbalanced question on 2026-07-16).

The 53 lessons from `2026-07-09` to `2026-09-09` have no
`uebungen/uebung_<date>.json`, so they get no multiple choice and no
Lösungen tab. Write the missing files. List them with:

```
python3 -c "import glob,re;L={re.search(r'\d{4}-\d\d-\d\d',f)[0] for f in glob.glob('lektionen/German_Lesson_*.html')};U={re.search(r'\d{4}-\d\d-\d\d',f)[0] for f in glob.glob('uebungen/uebung_*.json')};print(sorted(L-U))"
```

Rules:
- Same schema as the existing files (see "Data schemas" in `AGENTS.md`;
  `uebungen/uebung_2026-09-10.json` to `uebung_2026-09-18.json` are good
  weekday examples). All 53 lessons are weekday format.
- `mc`: one entry per existing `Verständnisfragen` question of that lesson,
  in the same order, normally 3. Keep the lesson's question wording as `q`.
  Three options, one correct (`c`), the wrong ones plausible but clearly
  wrong **according to the text**. `why` quotes or paraphrases the text
  and explains why the distractors are wrong.
- `schreib`: one model answer per writing task, in the same order. Each
  model answer uses the grammar point the task asks for and marks it with
  `<b>`.
- `sprech`: 3–4 `phrases` (Redemittel with `…`) and one `modell` answer of
  80–130 words, using 2–3 of the lesson's vocabulary words in `<b>`.
- Level B1/B2, natural German, no facts that are not in the lesson text.
- Do not change the lesson HTML files.

Check: `build_site.py` then open five of the lessons, spread over the
range, and confirm the a/b/c questions, the Lösungen tab and the
explanations show.

---

## Task W2: topic photos on the reader page

**Status:** done 2026-12-24 by Claude with the user (not Codex). Decided
together: the topic dropdown stays (a native `<select>` cannot show images), so
there are no thumbnails, only the large photo with credit above the open text.
Implemented in `build_lesen.py` (topic field `bild`, via `build_feed.image_metadata`).
The original spec below is kept for reference.

`lesen_bilder.json` holds one Unsplash photo per reader topic (hotlink
URL, colour, alt text, photographer). The app already shows them; the
website's `lesen.html` (built by `build_lesen.py`) does not. Add them.

- Topic list: a small thumbnail (about 96×72, `object-fit: cover`) on
  each topic row.
- Open topic: a wide photo above the title (max height about 260px on
  desktop, 200px on phones), full width of the text column.
- Build the image URL from the stored `url` with
  `w=<px>&h=<px>&fit=crop&auto=format&q=70`, requesting 2× the CSS size
  for retina screens, width capped at 1600. Add `loading="lazy"`,
  `decoding="async"`, explicit `width`/`height`, and the stored `alt`.
- While loading, the box shows the stored `color` as its background.
- Credit under the large photo, small grey text: `Foto: <Name> / Unsplash`,
  with the name linking to `author_link` and "Unsplash" to `photo_link`.
  Both links get `?utm_source=lexicon_atlas&utm_medium=referral` and
  `target="_blank" rel="noopener"`. These are Unsplash API terms, so
  they are required.
- A topic without a record, or a photo that fails to load, shows no box
  at all (no empty grey space, no broken image icon).
- Use the same validation as `build_feed.py`'s `image_metadata()`; reuse
  that function or its regexes instead of writing new ones.
- No photos in the daily lessons. They have no photo data.

---

## Task W3: search and filters on the index page

**Status:** done 2026-12-24 by Codex (`REPORT_WEB3.md`), reviewed by Claude: approved.
Claude changed the grammar dropdown: raw headings almost never repeat (only 7
appeared twice), so it now lists 18 broad topics (`GRAMMAR_TOPICS` in
`lesson_index.py`, keyword rules, every lesson has at least one).

The index (`website/index.html`, built in `build_site.py`) lists 158+
lessons by month. Add search and filters so an older lesson is easy to
find.

At build time, write a small JSON array into the index page
(`<script type="application/json" id="lesson-data">`, every `<` written
as `\u003c`), one entry per lesson:
`{date, title, format: "tag"|"wochenende", words: [vocab de forms],
grammar: [grammar point headings], hasExercise, hasAudio}`.
Take `words` from the lesson's vocabulary table and `grammar` from the
headings in its `grammatik` panel (look at a few lessons from July,
September and December first; the markup varies slightly).

Page behaviour (vanilla JS):
- A search field above the list. It matches the title, the vocabulary
  words and the grammar headings, case-insensitive and ignoring umlauts
  (`ä`=`a`/`ae`, `ß`=`ss`). Results update while typing.
- Filter chips: `Alle`, `Wochentag`, `Wochenende`, `Mit Übung`, plus a
  `Grammatik` dropdown listing every grammar heading that occurs in two
  or more lessons, sorted alphabetically.
- When a search or filter is active, show a flat result list (newest
  first) with the match count ("12 Lektionen") and, under each title,
  the matched word or grammar point. With nothing active, the normal
  month view returns unchanged, including the collapsed older months.
- Remember the last filter in `localStorage["dg-index-filter"]`, but
  **not** the search text.
- Without JavaScript the page still shows the normal list.
- "Keine Lektion gefunden" message plus a "Filter zurücksetzen" button
  when nothing matches.

Add a unit test in `tests/` for the data extraction (one weekday and one
weekend lesson).

---

## Task W4: personal progress (done lessons, saved words, flashcards)

**Status:** done 2026-12-24 by Claude (not Codex): `progress_ui.py`,
`patch_progress.py`, `build_review.py`, changes in `build_dict.py`,
`archive.js` and `build_site.py`. Import merges instead of replacing, and the
export also carries the reader's `dg-lesen-done`. The spec below is kept for
reference.

All data stays in the visitor's own browser. No accounts, no server.

**1. Mark a lesson as done.** At the end of every lesson (after the
Übung/Lösungen panels, visible from every tab) add a button
`Als gelesen markieren` / `✓ Gelesen` (toggle). Store the dates in
`localStorage["dg-done"]` as a JSON array of `YYYY-MM-DD`. Insert it in a
new patch step called from `build_site.py`, like `patch_audio.py`.

**2. Show progress on the index.** A ✓ next to each done lesson in the
list and in search results, and a line at the top:
`12 von 158 Lektionen gelesen`. Add a `Gelesen` / `Ungelesen` filter chip
to W3's chips.

**3. Save words.** In every lesson's vocabulary table add a small
bookmark button per row (accessible label `Wort speichern`). Saved words
go to `localStorage["dg-saved"]`, a JSON array of
`{de, date, added, box, due}`, keyed by `de`. The meaning is **not**
stored: it is looked up in `vocab.json` data at review time, so the
chosen language (`dg-lang`) always applies. The dictionary page
(`woerterbuch.html`) gets the same button per entry.

**4. Review page.** New page `wiederholen.html` (`Wiederholen`), built by
a new `build_review.py` called from `build_site.py`, with the vocab data
it needs (`de`, `en`, the other languages, `bsp`) embedded at build time.
Add it to the top navigation (`BACK_LINK` in `build_site.py` and the
other pages' nav) as `Wiederholen`.
- Shows the count of saved words and how many are due today.
- Flashcard: German word and example sentence first; tap/`Leertaste`
  shows the meaning in the chosen language; then two buttons
  `Gewusst` / `Nochmal`.
- Simple Leitner boxes 1–5 with intervals 1, 2, 4, 8, 16 days. `Gewusst`
  moves a card up one box, `Nochmal` back to box 1 and shows it again
  later in the same session.
- A list of all saved words below, each with a remove button and a link
  to its lesson.
- Empty state: a short German explanation of how to save words, with a
  link to the newest lesson.
- `Daten exportieren` / `Daten importieren` buttons that download and
  read back one JSON file with `dg-done` and `dg-saved`, so a visitor
  can move to another device. Validate the import before writing it.

Check: mark two lessons as done, save five words from two lessons and the
dictionary, review them, switch `dg-lang` to Arabic and confirm the
meanings change and show RTL, reload and confirm everything persisted,
then test export and import in a fresh private window.
