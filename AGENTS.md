# AGENTS.md — Daily German course site

Canonical project brief for AI coding agents working in this repo (Claude Code
and Codex both read this). If you're an agent: read this whole file before
editing anything. If either tool's understanding of the project drifts from
what's written here, fix this file, don't let a second copy diverge.

## What this project is

A static website for a B1/B2 German class of working adults in Germany, whose
first languages include English, Turkish, Albanian, Ukrainian, Arabic,
Persian, Spanish, French, and Italian. Each weekday there's a new "lesson":
a short reading text built from
current German news, plus vocabulary, useful phrases, grammar notes, and an
exercise. Students open the site, read the day's lesson, and work through the
exercise. There's also a searchable class-wide dictionary.

The public-facing course name is **BSK70 – Deutsch täglich**, with the tagline
**Lesen · Wortschatz · Übungen**.

The end goal (not yet fully reached — see Gaps below): every lesson page
should let a student read the text *and* do an exercise with instant
feedback, not just read.

## Status snapshot (2026-12-11)

- 143 lessons exist (2026-07-09 → 2026-12-11), all as HTML in `lektionen/`.
  The first 14 (07-09 → 07-23) started as plain `.md` and were backfilled
  into the standard HTML lesson format by `convert_md_lessons.py` — see
  Build pipeline. Both the `.md` source and the generated `.html` are kept.
- There is intentionally no lesson for 2026-11-14/15. The user decided on
  2026-11-17 to skip that weekend, so it should not be backfilled.
- **90 lessons** (2026-09-10 → 2026-12-11) have a real exercise
  (multiple-choice + a "Lösungen" answers tab). The other 53 have five tabs
  but no graded exercise — see Gaps.
- `vocab.json` has 1047 entries. Six target languages cover all 143 lessons;
  Spanish, French, and Italian begin with the 2026-09-17 lesson and continue
  forward. The July gap was closed on 2026-09-16 by adding 91 deduplicated
  entries with merged date arrays.
- A separate **Verben mit Präpositionen** reference contains 154 connections
  across 14 prepositions, with three examples per entry, search/filter tools,
  a shared-language dropdown (English only so far, see Data schemas below),
  and a mistake-weighted ten-question game with a saved best score and best
  streak. Its source data lives in `praepositionsverben.json`;
  `build_prep_verbs.py` generates the page.
- A **Sprechen B2** exam-prep page (added 2026-11-28, class exam is in
  January 2027) covers "Sprechen Teil 1A – Über ein Thema sprechen" of the
  Deutsch-Test für den Beruf B2: exam format, general Redemittel, and for
  each of the 8 official topics phrase groups, vocabulary, sample examiner
  questions and typical mistakes. Source data: `sprechen_themen.json`;
  `build_sprechen.py` generates `website/sprechen-b2.html`. See Data schemas.
  The phrases were written by Claude and reviewed once by Codex on
  2026-11-30 (brief: `CODEX_SPRECHEN.md`); the two example talks per topic
  were added after that review. Nothing has been checked by a teacher yet.
  On 2026-12-09 the page got **Teil 2 (Mit Kolleginnen und Kollegen
  sprechen) and Teil 3 (Lösungswege diskutieren)**: a Teil 1/2/3 switch
  on top, each Teil with the same three numbered steps (Prüfung verstehen,
  Redemittel, Übungsaufgaben with model dialogues). Source:
  `sprechen_teil23.json`. Its two `"offiziell": true` tasks are copied from
  the official Übungstest 1 (pp. 28–29); the format text follows pp. 26 and
  44–45. All other content is written by Codex (brief: `CODEX_SPRECHEN_3.md`).
  On 2026-12-15 Claude added Teil 2 cards 13–20 (new small-talk themes:
  seasons, birthdays, pets, health, shopping, volunteering, family,
  trips), Teil 3 tasks 11–15 (doctor's office data breach, near miss in
  production, garage bill dispute, new time-tracking app, delayed
  refrigerated truck) without model dialogues, reworded card 10's
  question 1, and a "60 Punkte" card on Teil 1's Prüfung step. The points
  come from the official Übungstest 1 (2022), p. 47 and 49: Kriterium I
  1A 5, 1B 5, 1C 2, Teil 2 8, Teil 3 10; Kriterien II–IV 10 each.
- A **Lesen A1–C1** graded reader (added 2026-12-06, modelled on the app
  "Readle") offers each topic as five short texts, one per level A1, A2, B1,
  B2 and C1 (about 105 / 140 / 190 / 235 / 280 words; the user found a
  first, shorter version too short). 103 topics as of 2026-12-11 (newest lesson-based: Firmenpleiten, 2026-12-11, and Organspende, 2026-12-10, told through a nurse without the vote, parties or names; neither has narration yet because the December reader budget is used up). Topics should come
  from **our own daily lesson preparations** (user's wish, 2026-12-06):
  Wölfe (lesson 2026-11-24), Stromautobahn (2026-12-04) and Nikolaus
  (2026-12-05) do; Oktopus, Gummibärchen and Gähnen are older free topics.
  **No politics** (user's rule): pick lesson topics about nature,
  technology, everyday life, customs or sport, and retell them so they stay
  true later (say "im Dezember 2026", not "heute"). Each text has five
  tappable vocabulary words, three multiple-choice questions and narration. Source data:
  `lesen/*.json`, one file per topic; `build_lesen.py` generates `website/lesen.html`. See
  Data schemas. Texts and translations were written by Claude and are not
  yet reviewed by Codex or a teacher. A **trial back to the start of
  November 2026** was produced on 2026-12-07 by Claude subagents: 16 more
  lesson-based topics (1 November to 7 December), with narration. The
  purpose is to **build up a stock of levelled texts** for a Readle-like
  app while credit is available (user, 2026-12-07); publishing them is not
  the goal yet. Names of politicians, ministries and one arms-industry
  sponsor (BVB topic) were left out on purpose; several C1 texts end with a
  sentence or two of commentary that is not from the lesson.
  `CODEX_LESEN.md` holds the production rules and the lesson list; reuse it
  for further batches and for the still-open review of all 22 topics.
- **Reader content on 2026-12-09: 101 topics, 505 texts.** 39 retell a
  lesson (October to December 2026), 62 are "evergreen" everyday-life topics
  (`frei_*`: Anmeldung, Mietvertrag, Krankmeldung, Kita ...) written from
  general knowledge, not from a lesson. Codex reviewed the first 37 topics
  (`lesen/REVIEW_TASK2.md`); Claude then did a fluency pass on all B2/C1
  texts because that review left filler sentences and references to "die
  Lektion". Working pattern the user agreed to: **Claude writes, Codex
  reviews** (the user pastes a one-line prompt into Codex; tasks live in
  `CODEX_LESEN.md`). Codex fact-checked the 33 evergreen topics against
  official sources on 2026-12-08 (`lesen/REVIEW_TASK3.md`, 27 files
  changed); Claude read the result, removed 78 in-text "(Stand 2026)" marks
  (the date now lives in the field `stand`) and repaired a dozen clumsy
  sentences. Codex then wrote 14 more evergreen topics (Task 4, `lesen/REVIEW_TASK4.md`;
  Claude read them, no changes needed): 85 topics, 425 texts. Codex checked the word dictionary on 2026-12-09 (Task 5,
  `lesen/REVIEW_TASK5.md`: all Albanian entries, 643 legal terms, all
  lemmas); Claude applied 522 of its 538 corrections and kept plural lemmas
  such as `die Möbel (Pl.)`. Codex wrote 15 more evergreen topics the same day (Task 6,
  `lesen/REVIEW_TASK6.md`); Claude read all A1 and C1 texts: facts and
  language hold, but all five levels share the same three questions and the
  C1 texts read hedged, like disclaimers. Codex then rewrote the A2–C1
  questions per level (Task 7, `lesen/REVIEW_TASK7.md`; Claude checked
  them). Still open: the hedged C1 style of those 15 topics; the new C1
  questions rest on those sentences, so text and questions must be revised
  together. No Codex task is open. The user's checklist of all work, in
  Turkish, is `app/TAKIP.md`; keep it current. The same list is
  published for the user as an artifact
  (https://claude.ai/artifact/HdoS8c8xVEqdzV5khcygnc; Claude updates its
  task rows after each change). Positioning: topics from real life in
  Germany, sorted by `bereich`.
- **Reader word dictionary, started 2026-12-08** (for the app's "tap any
  word", see `app/PLAN.md` phase 1). `lesen_woerterbuch.json` maps a word
  form as it appears in a text to `lemma` plus `en`, `tr`, `sq`, `uk`, `ar`,
  `fa`. Lookup: exact form, then with a lower-case first letter. On
  2026-12-11 it holds 10,968 forms and covers every word of all 103 topics
  including titles, questions and options (`python3 lesen_woerter.py --all`
  shows 0 unresolved; Codex Task 9 added the 1,037 title/question forms,
  sampled by Claude). The 918 forms before that were
  checked in full by Codex, Task 8: 40 forms corrected, 7 rejected because
  they split holiday names or gave a rare technical base verb)
  (written by Opus subagents, sampled by Claude, not yet checked by native
  speakers; the agents named Albanian as their weakest language). Forms
  from topics added later are missing until the next top-up. `python3 lesen_woerter.py` reports coverage, `--tsv <level>`
  lists the missing forms with an example sentence. Rule for entries: a
  verb stem or prefix that occurs detached (`ruft … an`) gets the base
  verb's meaning plus the separable verb in brackets, never only the
  separable verb; prepositions keep their general meaning. Not yet read by
  the build or the website.
- **Azure speech, 2026-12-09:** key and region are in `.env` (git-ignored;
  Python's `urllib` fails on this machine's TLS chain, call the API with
  `curl`). Voice samples are in `stimmproben/` (git-ignored). The user
  chose the standard de-DE voices except Bernd and Gisela (15 voices; no Austrian or Swiss accents). Reader audio is made by
  `generate_lesen_audio.py` (voice pools per level: naturally slow voices for
  A1/A2, fast ones for B2/C1, picked by hash of topic id and level; small
  rate correction per voice; monthly character budget logged in
  `azure_usage.json`); `generate_audio.py` now only makes lesson audio
  (still Piper) and keeps the `lesen-*` manifest entries. December 2026:
  A1–B1 generated (303 files, 48 kbit, 134 MB); B2–C1 follow in January. Decided: stay on the free tier (500,000
  characters a month), spend at most 350,000 a month on reader texts and
  keep the rest for the daily lessons, which will also move to Azure.
- **Reader narration is paused (user, 2026-12-07).** The user wants a more
  natural voice than Piper and chose **Microsoft Azure neural voices** for
  the reader (free tier: 0.5 million characters a month for standard neural
  voices; our 185 texts are about 250,000). Waiting for the user's Azure
  Speech key and region; nothing is implemented yet. Until then do **not**
  generate more `audio/lesen-*.mp3` with Piper: 151 of 185 texts have Piper
  audio, the 34 missing ones are October topics, and Piper aborted
  (SIGABRT) on repeated runs there. Lesson narration stays on Piper.
- A **mobile app** version of the reader is being planned (user,
  2026-12-07): public App Store, iPhone first. It lives in `app/` and has
  its own brief, **`app/AGENTS.md`**; read that before touching anything
  there. Planning only so far, no code. October 2026 was added to the reader
  the same day (15 topics), so there are 37 topics.
- Existing translations are machine-generated and **not yet checked by
  native speakers**. `PROMPTS.md` has a ready-to-use ChatGPT prompt for a
  first-pass QA sweep.
- The site is live on GitHub Pages at
  `https://doganncengiz.github.io/daily-german/`. The public homepage, latest
  lesson, and dictionary were verified with HTTP 200 responses on 2026-09-16.
- A local git repository was initialized on 2026-09-16 and is connected to
  `https://github.com/doganncengiz/daily-german`. The Pages workflow at
  `.github/workflows/pages.yml` builds and publishes `website/` after every
  push to `main`.

## Two lesson formats (since 2026-09-19)

Which format a lesson uses depends on the weekday. The scheduled task's prompt
decides this first, before anything else.

**Monday–Friday — Tagesausgabe.** One topic, one reading text of 200–350 words,
5–10 vocabulary words (1–2 of them `(Wiederholung)`), 3–5 expressions,
1–2 grammar points, 3 multiple-choice questions, 3 writing tasks, 1 Sprechanlass.
This is the original format; every lesson up to 2026-09-18 uses it.

**Saturday and Sunday — Wochenend-Ausgabe.** A newspaper-style issue with three
short articles inside the `lese` panel, ~200–230 words each (~600–700 total),
in a fixed order: **Wirtschaft**, **Freizeit**, **Sport**. Each article sits in
its own `.card` with an `.art-kicker` (the section name) and an `.art-title`
(its own headline); the panel's single `<h2 class="heading">` is the issue
headline and is what the archive index shows. Then 12–14 vocabulary words
grouped by section with **one `(Wiederholung)` per section**, 5–6 expressions,
2 grammar points, 6 multiple-choice questions (two per article), 4 writing
tasks, 1 Sprechanlass. First examples: `German_Lesson_2026-09-19.html` and
`German_Lesson_2026-09-20.html`.

The weekend layout needs four extra CSS rules appended after the shared style
block — `.art-kicker`, `.art-title`, `.card + .card`, `th.group`. Everything
else (the `<style>` prefix, the whole `<script>`, the five source tabs, the
five-entry `tabOrder`, the single vocabulary table, the
`<h3>Verständnisfragen</h3>` + `<ol>` block) is identical to a weekday lesson,
because the patch scripts depend on all of it. In the weekend vocabulary table
the three groups are separated by `<tr><th class="group" colspan="4">Wirtschaft</th></tr>`
rows; `patch_vocab_lang.py` skips any row that is not four `<td>` cells, so
these pass through harmlessly.

## Read-aloud (lesson narration, added 2026-09-30)

Every `.card` inside `<section id="lese">` gets a custom player (one per
card — one for a weekday lesson, three for a weekend one, one per article):
accessible play/pause, -15s, +15s, a saved 0.75×/1×/1.25× speed control,
and an elapsed/total time readout, styled to match
the site's button style (black play button, bordered secondary buttons) (not the browser's native `<audio
controls>` widget — `patch_audio.py` hides the real `<audio>` element and
drives it from four buttons instead). Plays a pre-generated MP3 of that
card's paragraph text, read aloud in German.

**v1 was browser-based `window.speechSynthesis` (no files, but poor/uneven
quality and no punctuation-aware pacing). Replaced same-day** after hearing
the actual quality — too inconsistent across devices, didn't pause properly
at commas/periods. v2 (2026-09-30) used Piper, a local offline TTS engine
with the voice "Thorsten". **v3 (2026-12-10, user: "from now on") uses
Azure neural voices:**

- **`generate_audio.py`** (plain `python3`, no venv) writes one MP3 per
  Lesetext card to `audio/<lesson-date>-<card-index>.mp3` with Azure. The
  Azure plumbing (`.env` key, curl, `VOICES`, usage log) is imported from
  `generate_lesen_audio.py`. Voice: `LESSON_VOICE` (Seraphina, normal pace;
  picked by Claude, the user may change it); `voice_overrides.json` (`{}` by
  default) can map a lesson date to another `VOICES` key.
- **Old lessons keep their Piper MP3** as long as the card text is
  unchanged: the script still computes the old Piper fingerprint to
  recognise them, but Piper itself is no longer needed. A new card or a
  changed text gets Azure audio. Converting all 186 old cards would cost
  about 330,000 characters; not decided yet. From 2026-12-10 on, lessons are
  Azure. `.venv-audio/`, `.tts-voices/`, `.tts-espeak-data/` are leftovers
  of Piper and can be deleted once nobody wants Piper back.
- **Budget:** reader (`generate_lesen_audio.py`, up to 350,000 a month) plus
  "other" (lessons and Sprechen dialogues) stop at `TOTAL_MONTHLY_LIMIT`
  (490,000; free tier is 500,000), logged in `azure_usage.json`. A lesson
  card costs about 2,000 characters.
- **`generate_sprechen_audio.py`** narrates the Sprechen Teil 2/3 model
  dialogues as `audio/sprechen-t<teil>-<aufgabe>.mp3`, A and B with two
  voices (pair picked by hash from `PAIRS`), slightly slow (B1 pace). The
  Sprechen page shows a native `<audio>` player above a dialogue whose MP3
  exists.
- **`audio/*.mp3` files and `audio/manifest.json` ARE committed** — they cost
  budget to produce. Each generator keeps the other generators' manifest
  entries (`lesen-*`, `sprechen-*`, lesson dates).
- Generation is incremental: a fingerprint of text, voice, rate and format
  is stored per file, so a rerun only requests new or changed texts.
- `build_site.py` copies `audio/*.mp3` into `website/audio/` before running
  `patch_audio.py`, which only inserts a player for a card if that MP3
  already exists in the target — a lesson with no generated audio yet
  simply gets no player (same "best effort" pattern as `patch_uebung.py`
  and its `uebungen/uebung_*.json` files). **So: after adding a new lesson, run
  `python3 generate_audio.py` before `python3 build_site.py`**, or the new lesson will publish without narration until
  the next time both are run.

`patch_audio.py` only touches `website/*.html` (like the other patch
scripts) — it does not modify `lektionen/` sources. It's idempotent (skips
files that already have a `.lese-player` element) — and since website/
lesson HTML is always freshly copied from `lektionen/` at the start of
every `build_site.py` run, a player-design change here takes effect on the
very next build with no extra step.

## Repository layout

```
lektionen/                      all source lesson files, see below
vocab.json                      master dictionary: vocab from all 142 lessons
praepositionsverben.json        154 verb/preposition entries imported from the teacher workbook
uebungen/                       dated exercise data, kept out of the project root
  uebung_YYYY-MM-DD.json        exercise content for one lesson (one per lesson since W1, 2026-12-24)
build_site.py                   orchestrator: builds website/index.html + copies lessons, then calls the five scripts below
lesson_theme.css                editorial CSS overrides inlined into every copied lesson by build_site.py (not a file in website/)
build_dict.py                   generates website/woerterbuch.html from vocab.json
build_prep_verbs.py             generates website/verben-mit-praepositionen.html (reference + 10-question game)
sprechen_themen.json            B2 speaking-exam phrase bank: general Redemittel + the 8 official Teil 1A topics
sprechen_teil23.json            B2 speaking exam Teil 2 and 3: Redemittel, practice tasks, model dialogues
build_sprechen.py               generates website/sprechen-b2.html from both sprechen_*.json files
lesen/                          graded reader: one JSON file per topic, five texts each (A1, A2, B1, B2, C1)
build_lesen.py                  generates website/lesen.html from lesen/*.json
lesen_timings.py                derives reader sentence starts from MP3 pauses (macOS afconvert; standard library)
audio/timings.json             fingerprint-matched sentence starts + estimate counts, exported as optional feed audio marks
lesen_bilder.py                Unsplash photo search (`search`) and recording of hand-picked photos (`apply`); key from .env
lesen_bilder_suche.json        English Unsplash search term per topic
lesen_bilder.json              chosen photo per topic (hotlink URL, colour, credit), exported as optional feed `image` and shown above the open text on lesen.html
lesen_audio.py                  address of the reader-audio site; publish_lesen_audio.py copies MP3s there
build_feed.py                   app content feed website/feed/v1/ (index + one file per topic), run by build_site.py with --strict; spec in app/FEED.md
lesen_trennbar.json             separable-verb pairs per topic/level for the feed (check with check_trennbar.py)
patch_vocab_lang.py             injects the language dropdown into each lesson's vocab table (mutates website/*.html)
patch_uebung.py                 converts a lesson's exercise into a/b/c multiple choice + adds a Lösungen tab (mutates website/*.html), only for lessons with a matching uebungen/uebung_*.json
patch_audio.py                  inserts an <audio> player into every Lesetext card that has a matching audio/*.mp3 (mutates website/*.html) — see below
generate_audio.py               generates audio/<date>-<i>.mp3 lesson narration with Azure (Piper until 2026-12-09), see below
generate_sprechen_audio.py      generates audio/sprechen-t<teil>-<nr>.mp3 for the Sprechen model dialogues (Azure, two voices)
voice_overrides.json            {} by default — maps specific lesson dates to another Azure voice key, see below
audio/                          generated MP3 narration, one file per Lesetext card — COMMITTED (unlike website/), see below
audio/manifest.json             generated fingerprints that keep MP3 narration in sync with lesson text and voice settings — COMMITTED
convert_md_lessons.py           one-off/rerunnable: turns a lektionen/German_Lesson_*.md into the standard *.html format (see below)
website/                        GENERATED OUTPUT — this is what would be uploaded to a static host
CODEX_WEBSITE.md                Codex specs for the website update (W1-W4: old exercises, reader photos, search, progress)
lesson_index.py                 lesson metadata for the index search (title, words, grammar headings, GRAMMAR_TOPICS) and the shared headword cleanup
archive.js                      index search/filter script, inlined into index.html by build_site.py
progress_ui.py                  shared localStorage helpers for personal progress (dg-done, dg-saved), bookmark button
patch_progress.py               adds the "Als gelesen markieren" toggle and a bookmark per vocab row to every lesson (mutates website/*.html)
build_review.py                 generates website/wiederholen.html (flashcards for saved words, export/import)
PROMPTS.md                      ready-to-paste prompts: ChatGPT translation/text QA, Claude Design visual-design prompt
README.md                       short project/build/publishing overview for GitHub
.github/workflows/pages.yml     builds the site and deploys website/ to GitHub Pages
material/                       background reference only — NOT wired into the build, see below
```

### `lektionen/` — source lesson files

```
German_Lesson_YYYY-MM-DD.html   one per lesson, 143 total (2026-07-09 → 2026-12-11)
German_Lesson_YYYY-MM-DD.md     the 14 earliest lessons (07-09..07-23) in their original
                                 plain-Markdown form, kept alongside the .html generated
                                 from them — treat the .md as the source of truth for
                                 those dates; if you need to fix content, consider
                                 whether to edit the .md and reconvert, or edit the .html
                                 directly (simpler for a one-off fix, but drifts from the .md)
```
`build_site.py` reads lessons from `lektionen/` (falls back to the project
root if that folder doesn't exist, for backward compatibility). Everything
else — `vocab.json`, `praepositionsverben.json`, and all the scripts — stays
at the project root. Exercise files live together in `uebungen/`.

### `material/` — the physical coursebook track (separate from the website pipeline)

This is a second, older material track that predates the daily-news-lesson
website and is **not currently connected to it** — nothing in `build_site.py`
reads from `material/`, and none of its vocabulary has been cross-checked
against `vocab.json`. Treat it as reference the teacher works from, not as
build input, unless the user explicitly asks to wire it in.

```
material/notizen/           BSK70_2026-07-16.docx, ...-07-20.docx, ...-07-21.docx
                             Teacher's own dated class notes: grammar points
                             (e.g. "demnach"/"zufolge" + dative, "denken an/über"),
                             short writing tasks, and answers to workbook
                             exercises (referenced as "KB 82", "KB 84" — page
                             numbers in the printed Kursbuch). Renamed from the
                             original "BSK70.docx" / "BSK70 (1).docx" / "BSK70
                             (2).docx" to carry the class date, matching the
                             German_Lesson_YYYY-MM-DD naming convention.
material/kursbuch-seiten/   17 photographed pages from the class's printed
                             coursebook (a B1/B2 workplace-German Kursbuch).
                             Mostly "Wortschatz" fill-in-the-blank vocabulary
                             pages (seen: pages 182, 272, 302, 303) organized
                             by Modul/topic (e.g. "Pendeln oder umziehen?",
                             "Das ist mir wichtig", "Mit freundlichen Grüßen"),
                             plus at least one "Schreibtraining" spread
                             (pages 288-289, formal workplace reports/Berichte).
                             Filenames are just capture timestamps — not yet
                             sorted or labeled by page number.
```

If the goal ever becomes "pull coursebook vocabulary into `vocab.json`" or
"turn a Kursbuch module into a lesson", that's new work (OCR/transcription +
a decision on how it merges with the news-lesson format), not something the
current build already does.

## Build pipeline

Run from the project root:

```
python3 build_site.py
```

### Git and deployment handoff

- GitHub repository: `https://github.com/doganncengiz/daily-german`
- Live site: `https://doganncengiz.github.io/daily-german/`
- `.github/workflows/pages.yml` rebuilds the source and deploys `website/`
  whenever `main` is pushed. Do not commit `website/`; it is ignored and
  regenerated in GitHub Actions.
- The user publishes through GitHub Desktop. HTTPS pushes from the terminal
  are not authenticated on this Mac and fail with a username/credential
  error. Do not replace the remote, create tokens, or alter authentication
  unless the user explicitly asks; make local commits and ask the user to
  click **Push origin** in GitHub Desktop.
- `material/` is intentionally gitignored because it contains local teaching
  references and photographed coursebook pages that should not be placed in
  the public repository.

This regenerates everything under `website/`:
1. Copies each `lektionen/German_Lesson_*.html` into `website/`, adding a
   mobile viewport tag, the top link row ("← Alle Lektionen" etc.), the Google
   Fonts links and the contents of `lesson_theme.css` as a second inline
   `<style id="lesson-theme">` after the lesson's own one (the editorial look,
   overriding all older style variants; `lektionen/` stays untouched).
2. Copies `audio/*.mp3` into `website/audio/`, if the `audio/` folder exists.
3. Builds `website/index.html` (archive, newest first, grouped by month).
4. Calls `build_dict.py` → `website/woerterbuch.html`.
5. Calls `build_prep_verbs.py` → generates the searchable prepositional-verbs
   reference and its random ten-question game.
   It then calls `build_sprechen.py` → `website/sprechen-b2.html` and
   `build_lesen.py` → `website/lesen.html`.
6. Calls `patch_vocab_lang.py` → adds the language dropdown to every lesson's
   vocab table in `website/`.
7. Calls `patch_uebung.py` → adds the MCQ exercise + Lösungen tab to any
   lesson in `website/` that has a matching
   `uebungen/uebung_YYYY-MM-DD.json`.
8. Calls `patch_audio.py` → adds an `<audio>` player to every `.card` inside
   each lesson's `lese` panel that has a matching `audio/*.mp3`. See
   "Read-aloud" below — **you need to run `generate_audio.py` separately
   first**, this step only wires up files that already exist.

**Never hand-edit files inside `website/`.** They're regenerated from
scratch (well, mutated in place by the patch scripts) every run. Edit the
source in `lektionen/`, `vocab.json`, or `uebungen/uebung_*.json`, then rerun
`build_site.py`. If you change a patch script's logic, delete and
re-copy the affected `website/*.html` first (the patch scripts are
idempotent-guarded — they check for a marker like `id="loesungen"` and skip
already-patched files — so re-running after a script change won't re-apply
your fix).

**`convert_md_lessons.py`** is separate from the main pipeline — it's what
turned the 14 early `.md` lessons into `.html`. It skips any `.md` that
already has a matching `.html` next to it, so it's safe to rerun; it only
does something if a new `.md`-only lesson shows up in `lektionen/` again.
Run it manually (`python3 convert_md_lessons.py`) before `build_site.py` if
that happens.

## Data schemas

**`vocab.json`** — flat array, one object per word/phrase:
```json
{
  "de": "abbilden",
  "en": "to reflect, to represent",
  "erk": "Etwas zeigt in Zahlen, wie die Realität aussieht.",
  "bsp": "Diese Kennzahl bildet den Aufwand nicht richtig ab.",
  "dates": ["2026-09-09"],
  "sq": "...", "tr": "...", "uk": "...", "ar": "...", "fa": "...",
  "es": "...", "fr": "...", "it": "..."
}
```
`dates` accumulates every lesson date the word appeared in (shown as an "n×"
badge in the dictionary). `erk` = simple German explanation, `bsp` = example
sentence. `sq/tr/uk/ar/fa` are Albanian/Turkish/Ukrainian/Arabic/Persian and
are required for every entry. `es/fr/it` are Spanish/French/Italian and are
required for entries used on or after 2026-09-17; older entries may omit them.

**`uebungen/uebung_YYYY-MM-DD.json`** — one file per lesson with an exercise:
```json
{
  "mc": [ { "q": "...", "o": ["optA","optB","optC"], "c": 1, "why": "..." } ],
  "schreib": ["example sentence with <b>highlighted</b> pattern", "..."],
  "sprech": { "phrases": ["...", "..."], "modell": "model answer paragraph" }
}
```
`mc` = comprehension multiple-choice (`c` = index of correct option, `why` =
explanation shown after answering). `schreib` = model written sentences.
`sprech` = speaking-prompt phrases + one model answer.

**`praepositionsverben.json`** — flat array imported from the teacher's
`Preposition mit Verben.xlsx` workbook. Each entry stores the verb,
preposition and case, Präteritum, Perfekt, exactly three German examples, a
source sheet/row pointer, and two **per-language objects**:
```json
"meaning": {"en": "...", "de": "...", "tr": "", "sq": "", "uk": "", "ar": "", "fa": "", "es": "", "fr": "", "it": ""},
"explanation": {"en": "...", "de": "...", "tr": "", ...}
```
The page offers German plus the same 9 translation languages used elsewhere
and shares `localStorage["dg-lang"]` with the dictionary and lesson vocabulary
tables (see Design system below). The page-only `de` choice is ignored safely
by selectors that do not offer it. **"de" and "en" are populated as of
2026-10-07**; the page's JS falls back to English for any other language that
is still `""`. `PROMPTS.md` section 4 has a ready-to-paste Codex prompt for
the remaining eight-language translation pass, matching the pattern already
used for `vocab.json` (section 3).

The generated page is searchable and grouped by preposition; its game picks
ten entries per round and its question-selection is **mistake-weighted**,
not purely random: `localStorage["dg-prep-mistakes"]` tracks a per-entry
miss count (keyed `verb|prep`), halved on a correct answer and incremented
on a wrong one, and entries with more past misses get proportionally more
likely to reappear (simple spaced repetition). Best score
(`localStorage["dg-prep-best"]`) and best streak-within-a-round
(`localStorage["dg-prep-best-streak"]`) are both tracked across sessions.
Each of the 14 prepositions has a stable muted pastel accent used on group
headings and verb pills in the reference view. Game options deliberately stay
neutral so color cannot reveal the answer. The written preposition and case
always remain visible, so color is a supplementary learning cue rather than
the only way information is communicated.

A content bug worth knowing about if you touch this data: `denken|an`,
`denken|über`, and `nachdenken|über` are three separate, legitimately
different entries (different meanings) — a prior AI-assisted import mixed
up a `denken|über` example sentence with `nachdenken`'s (the sentence used
the separable prefix "nach"); that one instance was fixed 2026-10-07, but
given this came from a bulk Excel import, there could be other
example/verb mismatches not yet caught — same caveat as the unreviewed
`vocab.json` translations.

**`sprechen_themen.json`** — phrase bank for the B2 speaking exam:
```json
{
  "allgemein": [ { "titel": "...", "hinweis": "...", "phrasen": [PHRASE] } ],
  "themen": [ {
    "nr": 1, "kurz": "Arbeitgeber", "aufgabe": "official task text", "tipp": "...",
    "gruppen": [ { "titel": "Branche", "phrasen": [PHRASE] } ],
    "wortschatz": [PHRASE],
    "fragen": ["sample examiner question (Teil 1B), German only"],
    "fehler": [["falsch", "richtig", "short German reason"]],
    "beispiele": [ { "titel": "Beispiel A · ...", "teile": [["Einstieg", "talk text with *reused Redemittel* in asterisks"]] } ]
  } ]
}
```
`PHRASE` is one object per phrase or vocabulary entry:
`{"de": "...", "en": "...", "tr": "...", "sq": "...", "uk": "...", "ar": "...", "fa": "..."}`
(changed from `[de, en, tr]` triples on 2026-12-01). `…` marks a gap the
student fills; every translation keeps the same number of gaps as `de`.
The sq/uk/ar/fa translations were machine-written by Claude on 2026-12-01
and not checked by native speakers; the page says so in its footnote. `gruppen`
follow the hint points in brackets of the official task, framed by an
"Einstieg" and a "Schluss" group. `beispiele` holds two short model talks
per topic (125–170 words, German only), split into the same sections;
text between `*asterisks*` is a phrase taken from the bank and is rendered
bold, the rest is the speaker's own content. The `aufgabe` texts, the exam format and
the four assessment criteria on the page are taken from telc's official
Übungstest 1 (Deutsch-Test für den Beruf B2); everything else is our own
wording. The page's language select offers "Nur Deutsch", English, Turkish,
Albanian, Ukrainian, Arabic and Persian (ar/fa render `dir="rtl"`); it
reads the shared `dg-lang` key and shows English when es/fr/it is saved,
without overwriting it. The last opened topic is kept in
`localStorage["dg-sprechen-thema"]`. Navigation is three numbered parts
(1 Prüfung verstehen, 2 Sätze für jedes Thema, 3 Die 8 Themen; last one
opened is kept in `localStorage["dg-sprechen-view"]`), each ending in a
"Weiter" button. Inside a topic only one section shows at a time
(Bausteine, Beispielvorträge, Wortschatz, Prüferfragen, Typische Fehler)
via sticky sub-tabs — keep that rather than one long scroll: the user
could not find things on the first, flat version.

**`sprechen_teil23.json`** — Teil 2 and 3 of the speaking exam:
```json
{
  "teil2": { "redemittel": [ { "titel", "hinweis", "phrasen": [PHRASE] } ],
             "aufgaben":  [ { "nr", "thema", "offiziell", "frage1", "frage2" } ],
             "beispiele": [ { "titel", "aufgabe": nr, "dialog": [["A", "text with *Redemittel*"], ["B", "..."]] } ],
             "fehler":    [ ["falsch", "richtig", "reason"] ] },
  "teil3": { same, but aufgaben are
             { "nr", "kurz", "offiziell", "situation", "aufgabe", "stichpunkte": [...], "wortschatz": [PHRASE] } }
}
```
`PHRASE` as above (7 languages). Tasks and dialogues are German only.
Never edit the `"offiziell": true` entries (official telc wording). The
page keeps the last Teil/step in `dg-sprechen-view` and the chosen card per
Teil in `dg-sprechen-t2` / `dg-sprechen-t3`.

**`lesen/*.json`** — graded reader (page "Lesen A1–C1"), one topic per
file. A topic that retells a lesson is named `<lesson date>_<id>.json` and
carries that date; a free topic is named `frei_<id>.json` and has no date:
```json
{
  "id": "woelfe", "kurz": "Wölfe", "untertitel": "...",
  "datum": "2026-11-24",
  "artikel": "Freizeit",
  "bereich": "Natur und Wissen",
  "texte": { "A1": {
    "titel": "...",
    "absaetze": ["paragraph with *marked* words", "..."],
    "woerter": [ {"de": "das Meer", "en": "...", "tr": "...", "sq": "...", "uk": "...", "ar": "...", "fa": "..."} ],
    "fragen": [ {"q": "...", "o": ["a", "b", "c"], "c": 1} ]
  } }
}
```
`artikel` is only set when the source is one article of a weekend lesson.
`bereich` is required (added 2026-12-07) and is the area of life the topic
belongs to: `Ämter und Papiere`, `Unterwegs`, `Arbeit und Geld`,
`Feste und Bräuche`, `Freizeit und Sport`, `Natur und Wissen`, `Wohnen`,
`Gesundheit und Alltag` or `Familie und Lernen`. The website
does not show it yet; the planned app (`app/AGENTS.md`) sorts topics by it.
`stand` (optional, `"2026-12"`) is the month in which the rules in an
evergreen topic were last checked against official sources; the build
ignores it, the app can show it. Never write "(Stand 2026)" inside a text.
The page lists topics in a dropdown grouped by the month of `datum`, newest
first, with free topics last under "Weitere Themen", and links each dated
topic back to its lesson. (The first version used one chip per topic; the
dropdown replaced it so the list can grow to dozens of topics.)
Every topic needs all five levels. A word between `*asterisks*` in
`absaetze` becomes a tappable word; the n-th marked word belongs to
`woerter[n]` (dictionary form, nouns with article), so the counts must match
— `build_lesen.py` stops with an error if they don't, or if a translation
is missing. `id` is used in file names and localStorage, so keep it
lowercase ASCII and never rename it. The page offers English, Turkish,
Albanian, Ukrainian, Arabic and Persian through the shared `dg-lang` key
(es/fr/it fall back to English without being overwritten, as on Sprechen
B2). Tapping a word shows its translation in a bar fixed to the bottom of
the screen. A level counts as done (✓ on its chip) once all three questions
are answered correctly; state lives in `localStorage["dg-lesen-thema"]`,
`["dg-lesen-niveau"]` and `["dg-lesen-done"]`. Narration comes from
`generate_lesen_audio.py` (Azure), which writes `audio/lesen-<id>-<level>.mp3`
and records its size in `audio/manifest.json`. These MP3s are git-ignored and
published in a separate repository, `daily-german-audio` (GitHub Pages,
https://doganncengiz.github.io/daily-german-audio/, decided 2026-12-13;
address in `lesen_audio.py`). The page and the app feed show a player for
texts the manifest lists, playing from that site; the page shares the saved
speed `dg-audio-rate` with the lessons.
**After adding or editing reader texts: `python3 generate_lesen_audio.py`,
then `python3 publish_lesen_audio.py` (copies into `../daily-german-audio`),
then push the audio repository before (or with) this one.** Move to another
host (Cloudflare R2 planned past ~800 MB or a few hundred users) by changing
`lesen_audio.BASE` only.

## Design system / hard constraints

These are load-bearing — breaking any of them breaks the site for students on
phones or with screen readers. (Same list lives in `PROMPTS.md`'s Claude
Design prompt; keep both in sync if either changes.)

- **Every page is one self-contained HTML file.** Inline CSS and JS only. No
  external files, no CDN, no framework, no build step, no React/Tailwind.
  Plain HTML/CSS/vanilla JS — this is intentional so the whole thing is just
  a folder of files on a static host. **One exception (user, 2026-12-15):**
  Google Fonts `<link>` lines for Inter and Source Serif 4. Every font stack
  must fall back to system fonts (Georgia / -apple-system) so a page still
  works when Google Fonts does not load. Shared lesson CSS
  (`lesson_theme.css`) is inlined at build time, never linked.
- **Must work on phones** — many students have no laptop. The vocab table
  collapses to stacked cards under 760px; preserve that breakpoint pattern
  for any new tabular content.
- **Arabic and Persian are RTL.** Translation cells in `ar`/`fa` carry
  `dir="rtl"` and stay right-aligned.
- **Language selection is shared via `localStorage["dg-lang"]`** across the
  dictionary page and every lesson's vocab table. Don't change this key or
  the mechanism. Personal progress uses `dg-done` (read lesson dates) and
  `dg-saved` (saved words `{de, date, added, box, due}`, Leitner boxes 1–5);
  see `progress_ui.py`. The index remembers its filter in `dg-index-filter`. Lessons before 2026-09-17 expose the six fully backfilled
  languages; lessons from that date onward also expose Spanish, French, and
  Italian.
- **Tabs swap a CSS `active` class**, no page reload, no routing. Tab order
  is `['lese','vokabular','ausdruecke','grammatik','uebung']`, extended to
  `[...,'loesungen']` once `patch_uebung.py` has run on a lesson.
- **German stays the UI language everywhere.** Only the vocab meaning column
  (and the dictionary's translation column) switches language.
- **Visual style (redesign 2026-12-15, user-approved, loosely inspired by
  The Athletic's editorial look):** white page, ink `#121212`, one accent
  `#c4420f` used sparingly (small uppercase labels, active markers), borders
  `#dcdbd6` / `#ebeae5`, grey blocks `#f6f5f1`. Serif headings and reading
  text (Source Serif 4), UI and body in Inter. Flat sections separated by
  1px black rules instead of cream cards; h1 has a 3px black top rule. Chips
  white with border, active black; primary buttons black, radius 4px; tabs
  underlined. **Everything clickable must look clickable** (user request):
  the top nav is pill buttons (first one black), list rows and cards get a
  hover state and an arrow/chevron. Right/wrong answers stay green/red. The
  reference implementation is the CSS in `build_sprechen.py`; the old cream
  palette in `PROMPTS.md` is historical.

## Gaps / open tasks

Roughly in priority order for reaching the "read + do an exercise" goal:

1. ~~Older lessons without exercises~~ — done 2026-12-24 (W1): every lesson
   from 2026-07-09 on has an `uebungen/uebung_*.json`.
2. **887 existing vocab translations are unreviewed machine output.**
   `PROMPTS.md`'s ChatGPT prompt does a first pass in batches of 30-50; real
   reliability needs a native speaker per language, which hasn't happened yet.
3. **No automated verification.** Testing is manual: open the generated file
   in a browser. If you add JS logic (new exercise types etc.), sanity-check
   it in a real browser before calling it done.
4. ~~Website update W1–W4~~ — done 2026-12-24 (`CODEX_WEBSITE.md`): older
   exercises, reader photos, index search and grammar-topic filter, personal
   progress (done lessons, saved words, `wiederholen.html`).
5. **`material/` (coursebook photos + teacher's notes) isn't connected to
   the site at all.** It's unsorted (screenshots aren't labeled by page
   number) and untranscribed. Whether/how it should feed into `vocab.json`
   or become its own lesson track is an open question, not a plan yet.

## Working here — rules for both agents

- Treat this file as the shared source of truth. `CLAUDE.md` in this repo is
  just a pointer to this file — don't fork content into it.
- Edit sources, not `website/` output (see Build pipeline above).
- Keep the single-file-HTML-no-framework constraint even when adding new
  exercise types — follow the existing pattern (a small per-lesson JSON +
  a patch script), don't introduce a bundler or framework to do it.
- After any change to lesson content, vocab, or exercises, rerun
  `python3 build_site.py` and spot-check the relevant page in `website/`
  before considering the task done.
- After adding a new lesson, also run
  `python3 generate_audio.py` (before `build_site.py`) so
  it gets narration too — it's a separate step on purpose, see "Read-aloud".
- **Daily reader topic (user's wish, 2026-12-07).** When you prepare a new
  lesson, also write its five-level reader version as
  `lesen/<date>_<id>.json`, following the rules in `CODEX_LESEN.md`
  ("Rules for each topic") and the `lesen/*.json` schema. On weekends use
  the Freizeit article unless another one suits better. Skip the day if the
  topic is political (coalitions, budget, pensions, strikes, taxes, defence,
  court rulings) or a match report, or if the same subject already has a
  reader topic. Check with `python3 build_lesen.py website`. Narration for
  it comes from `generate_lesen_audio.py` (Azure, monthly budget).
  Since the feed build runs with `--strict`, `build_site.py` now **stops**
  if any word of the new topic is missing from `lesen_woerterbuch.json`:
  add the forms that `python3 lesen_woerter.py --tsv-all <level>` lists,
  and add detached separable verbs of the topic to `lesen_trennbar.json`
  (check with `python3 check_trennbar.py`).
- **Scheduled cloud runs (noted 2026-12-24).** Their shell on the user's Mac
  cannot delete files or reach Azure. `build_feed.py` then crashes while
  removing its temporary folder, before it updates `lesen_ids.json`: run
  `build_site.py` in a copy outside the connected folder and copy `website/`
  and `lesen_ids.json` back. `generate_audio.py` has to be run on the Mac
  itself, followed by `build_site.py`.
- If you're about to do something structural (restructure folders, change the
  hosting target, rewrite a build script's approach), check with the user
  first — this file documents current state, it doesn't pre-authorize
  architecture changes.

## Reference

`PROMPTS.md` — ready-to-paste prompts for: (1) ChatGPT translation/text QA
review of `vocab.json` and lesson texts, (2) a Claude Design prompt for
visual design work on the archive/dictionary/header, written with the same
hard constraints listed above baked in.
