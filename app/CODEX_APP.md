# Codex tasks: the reader app

Tasks for the mobile app in `app/`. Read `app/AGENTS.md` first (brief,
stack, design, rules). Do only the task the user names. Claude reviews the
result and the user tests it on an iPhone with Expo Go.

## Task 8: topic photos in the list and the reader (status: done 2026-12-15, reviewed by Claude: approved; iPhone: photos and credit show; report `REPORT_TASK8.md`)

Agreed with the user on 2026-12-14. Claude chose the photos with the user
and the feed already carries them: every index row may have an optional
`image` (see `app/FEED.md`, „Optional `image`“). Only app work is left.

### Feed parsing (`src/feed/sync.ts`, no Expo imports)

- Add `image?: TopicImage` to `IndexRow`,
  `TopicImage = {url, color, alt, author, authorLink, photoLink}`.
- Keep it only if `url` starts with `https://images.unsplash.com/`, both
  links start with `https://unsplash.com/`, `color` matches `#rrggbb`,
  `author` is a non-empty string ≤ 100 chars, `alt` a string (default
  `''`). Otherwise drop `image` silently; the row stays valid.
- `imageUrl(image, width, height)` (pure): append
  `&w=<w>&h=<h>&fit=crop&auto=format&q=70` with `w`/`h` = rounded device
  pixels (layout size × `PixelRatio`, capped at 1600 wide). Tests in
  `check-feed.mjs` for parsing (valid, bad host, `http:`, bad colour,
  missing) and `imageUrl`.

### Where photos appear

1. **Lesen list** (`(tabs)/index.tsx`): `TopicCard` already has an
   `image` prop with `heroImage` (first card, full width, 220 high) and
   `thumbnail` (104×78) styles. Feed it from `topic.image` with
   **expo-image** (`expo-image` is already installed; replace RN `Image`
   there). Thumbnails get a small radius (6) and the card's text keeps its
   width when a topic has no photo.
2. **Reader** (`topic/[id].tsx`): the photo at the top of the scroll
   content, full width, aspect 3:2, max height 280, above the title. Under
   it, small and muted: „Foto: **<author>** / **Unsplash**“; author opens
   `authorLink`, „Unsplash“ opens
   `https://unsplash.com/?utm_source=lexicon_atlas&utm_medium=referral`
   (`Linking.openURL` or `expo-web-browser` if installed; no new package).
   Accessible: the image uses `alt` as its label (fallback „Foto zum Thema
   <kurz>“), the credit links have role `link`.
3. The list does not show the credit (Unsplash accepts the credit on the
   detail view); the reader always does.

### Loading, caching, offline

- `expo-image` with `placeholder={{ backgroundColor: image.color }}` style
  (or a View behind it), `transition={200}` (0 when reduced motion is on),
  `contentFit="cover"`, `cachePolicy="disk"`, and a stable
  `recyclingKey` = topic id.
- After a successful feed sync (in `FeedProvider`, not on every render),
  prefetch the hero size of the first card and the thumbnail size for all
  rows with `Image.prefetch(urls, 'disk')`, at most once per `image.url`
  per app run (≈6 MB in total, mobile data allowed). Failure is silent.
- Offline or failed load: the colour placeholder stays; no error text, no
  broken-image icon, layout does not jump.

### Rules

- Change only files in `app/` (the feed side is done). Do not edit
  `lesen_bilder.json` or `build_feed.py`.
- No new packages. Hotlink only the feed URL plus size parameters; never
  download photos into app storage yourself (the expo-image disk cache is
  fine).
- Keep the agreed design and the du tone; dark mode must keep the credit
  readable.

### Checks before you finish

1. `npx tsc --noEmit`, `node scripts/check-reader.mjs`,
   `node scripts/check-feed.mjs` pass.
2. `npx expo export --platform ios` bundles.
3. Report `app/REPORT_TASK8.md`: what changed, check results, and a phone
   test list (first card hero, thumbnails, reader photo and credit links,
   airplane mode after one online launch, a topic without photo, dark
   mode, large text).

## Task 7: questions after the text, points and streak, sentence highlighting (status: done 2026-12-14, reviewed by Claude: approved; Claude added weak-boundary runs to the timing alignment: dates and abbreviations no longer take a pause)

Agreed with the user on 2026-12-13. Three parts; do them in order and keep
each part's checks green before the next. Claude does topic pictures
separately (needs network).

### Part A: questions only after the text

- The three questions stay hidden while reading. At the end of the text
  (after the "read" marker) show a button **„Fragen beantworten“**;
  tapping it reveals the questions below, as they look today.
- If the level already has answers or is `done`, show the questions
  directly (no button), so a returning user sees the result.
- Changing level hides them again unless that level has answers.

### Part B: points and a daily streak

Rules (decided, keep exactly):
- **+10** for a correct answer, **once per question ever** (topic, level,
  question index). A correct answer after „Nochmal“ earns the 10 only if
  that question never earned it before. Wrong answers: 0.
- **+20 bonus** the first time a level becomes `done`.
- **+2** for „Gewusst“ on a flashcard, at most once per word per day.
- **Streak**: consecutive local days with at least one level marked read
  or one question answered. Same day: unchanged; the day after the last
  active day: +1; a later day: back to 1. A day without activity does not
  reset the stored value until the next activity (show the stored streak
  as 0 if the last active day is before yesterday).
- Store in the preferences object, additive and validated in
  `parsePreferences` (bad values → defaults): `points: number`,
  `streak: {count, last}` (`last` = local `YYYY-MM-DD`), per progress entry
  `earned?: boolean[3]` and `bonus?: true`, per saved word `rewarded?:
  YYYY-MM-DD`. Existing users start at 0 points (no back-pay). Never touch
  existing fields.
- Pure functions in `model.ts` (`award…`, `touchStreak`), used by
  `answer`, `markRead` and the flashcard rating. Tests in
  `check-reader.mjs` for: once-per-question, retry after Nochmal, bonus
  once, flashcard daily cap, streak same day / next day / gap / year
  change, parsing bad values.
- UI: a compact chip in the Lesen header next to the level picker:
  points and streak (SF Symbols `star.fill` and `flame.fill` via
  `Icon.tsx`, add Android/web equivalents), e.g. „★ 120 · 🔥 3“ drawn with
  icons, not emoji. VoiceOver label „120 Punkte, 3 Tage in Folge“.
  On a correct answer show „+10“ (and „+20“ for the bonus) briefly in the
  answered option; on Gewusst a small „+2“. Respect reduced motion.

### Part C: highlight the sentence being read

Timing data does not exist yet. Build it from the pauses in the MP3s.

1. **`lesen_timings.py`** (repository root, standard library only; may
   call macOS `afconvert`, which is built in; no ffmpeg, no new
   packages). For each reader MP3 listed with `bytes` in
   `audio/manifest.json` and present in `audio/`:
   - Decode to 16 kHz mono PCM (`afconvert -f WAVE -d LEI16@16000 -c 1`)
     into a temporary file; compute loudness per 10 ms frame; find silent
     runs (threshold relative to the file's own level; tune it).
   - The narration (see `generate_lesen_audio.py`, `paragraphs_of` and
     `ssml_for`) is: title (with a final full stop), then each paragraph
     with `*` removed, joined by a fixed `PARAGRAPH_BREAK_MS` pause.
     Units = the title, then the sentences of each paragraph, split with
     the feed's rule `(?<=[.!?:]) ` (as in `app/FEED.md`).
   - Align: paragraph boundaries first (the longest pauses, one per
     paragraph gap, in order), then inside each paragraph the k−1
     longest pauses in order for k sentences. If a span has too few
     pauses, place the missing starts proportionally by character count
     and count the file as `estimated`.
   - Write `audio/timings.json`: `{ "<mp3 name>": { "fingerprint": <the
     manifest fingerprint>, "starts": [seconds, 2 decimals, one per unit,
     first 0] , "estimated": n } }`, sorted, UTF-8, `indent=1`. Keyed by
     fingerprint so a re-narrated file is recomputed. Skip unchanged
     files on re-runs.
   - Put the alignment in a pure function and test it with synthetic
     pause lists (`tests/test_timings.py`, `unittest`).
   - Print a summary: files done, files with estimates, worst cases.
2. **Feed** (`build_feed.py`, `app/FEED.md`): when `audio/timings.json`
   has an entry with the same fingerprint, add `marks: [...]` to that
   level's `audio` row in `index.json` (additive, schema 1). Drop it with
   a warning (not an error) if its length differs from the level's unit
   count or it is not ascending. Extend `tests/test_feed.py`.
3. **App**: `sync.ts` keeps `marks` when valid (optional). The reader
   maps units to text ranges (title, then sentences per paragraph, same
   boundary rule as `sentenceFor`) and, while audio plays, gives the
   current sentence a soft background (a new theme token that keeps
   the text readable). `AudioBar` reports `currentTime` to the
   reader (no extra timers beyond its existing status updates). If the
   sentence is off screen, scroll it into view gently, but not while the
   user is scrolling or the word panel is open. No marks → no highlight.
   Test the unit-to-range mapping in `check-reader.mjs`.
4. Run the script on the 303 existing files and commit nothing; report
   the numbers. Claude regenerates the feed and the user checks a few
   texts by ear on the phone.

### Rules

- Allowed outside `app/` for this task: new `lesen_timings.py`, new
  `audio/timings.json`, `build_feed.py`, `tests/`, `app/FEED.md`, and the
  file list in the root `AGENTS.md`. Do not change any MP3,
  `audio/manifest.json`, the reader texts or `generate_lesen_audio.py`.
- No new packages. Keep `src/feed/sync.ts` free of Expo imports.
- Keep the agreed design; German UI texts in the same short du tone.

### Checks before you finish

1. `npx tsc --noEmit`, `node scripts/check-reader.mjs`,
   `node scripts/check-feed.mjs` pass; `python3 -m unittest discover -s
   tests` passes; `python3 build_feed.py --strict --out /tmp/feedcheck`
   passes with marks present.
2. `npx expo export --platform ios` bundles.
3. Report `app/REPORT_TASK7.md`: what changed per part, the timing
   summary (how many files exact / estimated, the worst five), check
   results, and a phone test list.

## Task 6: review Claude's steps and polish the app for TestFlight (status: implemented by Codex 2026-12-13; expo-doctor, Claude review and device checks pending; report `REPORT_TASK6.md`)

### Why

Codex had no credit on 2026-12-13, so Claude built Phase 3 steps 2, 3, 6, 7
and 9 alone (commits `9fdfe41`, `ac9bdef`, `961e4da`, `a80c60d`, and the
step 9 commit after them). `app/AGENTS.md` principle 7 asks for a review by
the other agent. Next comes a TestFlight build, so a few polish items must
be finished first. Two parts: review, then polish. Do part A first.

### Part A: review (report first, then fix)

Read `REPORT_TASK5.md`, the decisions in `app/FEED.md` ("Learner data")
and these files: `src/feed/*`, `src/reader/model.ts`,
`src/app/(tabs)/index.tsx`, `src/app/(tabs)/words.tsx`,
`src/app/topic/[id].tsx`, `src/app/practice.tsx`, `src/reader/AudioBar.tsx`,
`scripts/check-feed.mjs`, `scripts/check-reader.mjs`. Look for:

- Feed: a path that loses a good stored copy; a new index saved before all
  its topics are stored; races between two syncs or an audio download and
  the stale-audio cleanup; unbounded memory; ids or file names from the
  network used unsafely.
- Learner data: anything that could wipe or corrupt saved words, progress,
  answers or the flashcard schedule (`parsePreferences`, `update` calls).
- Reader: the "read" check (end of text visible + 10 s), questions (one
  try, "Nochmal", `done` kept after a retry), flashcard queue.
- React: hooks with stale closures, effects that re-run every render,
  missing cleanup.

Write each finding in the report (file, line, what goes wrong, how
likely). Fix the ones that are clearly bugs, with a test in the check
scripts where the logic is pure. List the rest for Claude to decide.

### Part B: polish

1. **Remove a saved word in the Wörter list.** Long-press a row → a
   confirmation ("„gehen“ entfernen?" with "Entfernen" / "Abbrechen",
   React Native `Alert`). Also make it reachable for VoiceOver (an
   accessibility action on the row). Removing also drops its flashcard
   schedule.
2. **Right-to-left translations.** When the language is Arabic or Persian,
   every translation text (word panel, Wörter list, flashcard back) is
   right-aligned with `writingDirection: 'rtl'`; German text and the app
   layout stay left-to-right. Check all three places and make them
   consistent (a small shared helper is fine).
3. **Audio keeps playing with the screen locked, with lock-screen
   controls.** In `app.json`, set the expo-audio plugin's
   `enableBackgroundPlayback` to `true`. In `AudioBar.tsx`, call
   `setAudioModeAsync({ playsInSilentMode: true, shouldPlayInBackground:
   true, interruptionMode: 'doNotMix' })` before playing, and
   `player.setActiveForLockScreen(true, { title: <text title>, artist:
   'Daily German · <level>' })` while it plays; turn it off when the
   reader closes. Read `node_modules/expo-audio/build/Audio.types.d.ts`
   for the exact API. This only works in a real build (TestFlight), not in
   Expo Go: guard the calls so Expo Go neither crashes nor warns the user.
   Pass the title and level from the reader to `AudioBar`.
4. **Small consistency pass.** Every pressable target is at least 44 pt;
   every button has an `accessibilityLabel` or visible text; German texts
   use the same tone (du, short sentences). No new features.

### Rules

- Only edit inside `app/`. No new packages (no network in your sandbox).
- Do not change the feed format, the stored data format (except removing
  a word), the design, or `app.json` beyond the audio plugin option.
- Keep `src/feed/sync.ts` free of Expo imports.

### Checks before you finish

1. `npx tsc --noEmit`, `node scripts/check-reader.mjs`,
   `node scripts/check-feed.mjs` pass.
2. `npx expo export --platform ios` bundles; `npx expo-doctor` passes.
3. Report `app/REPORT_TASK6.md`: part A findings (fixed / for Claude),
   part B changes with file and function, check results, and what the
   user should try on the phone (the lock-screen part only after the
   TestFlight build).

## Task 5: download and store the feed, work offline (status: done 2026-12-13 by Claude, Codex had no credit; report `REPORT_TASK5.md`; tested on the iPhone, works)

### Why

The prototype reads three topics bundled into the app (`src/data/topics.ts`,
`src/data/audio.ts`, `assets/audio/`). Principle 2 in `app/AGENTS.md`: the
app ships no texts. This task replaces the bundle with the live feed, so
all 103 topics, and every new daily topic, reach the phone without an app
release, and the app keeps working offline (principle 1). This is Phase 3,
step 2 in `PLAN.md`; screens stay as they are apart from the states below.

### Sources

- Feed: `https://doganncengiz.github.io/daily-german/feed/v1/index.json`
  and `topics/<id>.json` next to it. Schema and rules: `app/FEED.md`.
  Today: 103 topics, about 12 MB (3 MB compressed in transfer).
- Audio: `audioBase` from the index (now
  `https://doganncengiz.github.io/daily-german-audio/`) + `audio[level].file`.
  Resolve `audioBase` against the index URL (`new URL(base, indexUrl)`),
  never hard-code the audio host.
- Put the index URL in one constant (`src/feed/config.ts`).
- Claude installed `expo-file-system` (~58.0); use its current `File` /
  `Directory` / `Paths` API. `File.digest('SHA-256')` hashes a file
  natively, so no crypto package. No other new packages.

### Behaviour (decided; do not change without asking)

1. **Text: download everything.** On first launch, fetch the index, then
   every topic file (at most 4 requests at a time). The home screen shows
   progress ("Themen werden geladen … 37 / 103") until done. After that the
   whole reading side works offline.
2. **Updates.** On each launch and when the app returns to the foreground
   (at most once per 30 minutes; pull-to-refresh on the home screen forces
   it), fetch the index and download only topics whose `v` changed or are
   new. Failures are silent when a usable copy exists; the next check
   retries.
3. **Never lose a good copy.** Write each download to a temporary file,
   check it, then replace the old one. Check: byte length equals `bytes`,
   SHA-256 of the file's bytes starts with `v`, JSON parses,
   `schema === 1`, `id` matches. A failing file is discarded and the old
   copy kept. Save the new index locally only after all its topics are
   stored; until then keep using the previous local index. A topic missing
   from a newer index stays on the phone and stays in the list (FEED.md,
   "Learner data").
4. **Unknown schema.** If the index `schema` is not 1, keep the local copy
   and do not update (later: tell the user to update the app).
5. **Audio: on demand, then cached.** When the user plays a level with
   audio: if the cached file exists, play it; otherwise play the remote URL
   and download it to the cache in the background. Cache name includes the
   audio `v` (`lesen-<id>-<level>-<v>.mp3`); when `v` changes, delete the
   old file. Offline with no cached file: the player shows that the audio
   needs a connection; the text still works. No "download all audio"
   button yet.
6. **Memory.** Do not keep all topic files in memory. The home screen
   uses the index rows plus a small per-topic summary that you compute when
   a topic file is stored (title and reading minutes per level, needed by
   the current cards) and keep in a local summary file. The reader loads
   one topic file when it opens.
7. **First launch offline.** No content yet: a full-screen message ("Keine
   Verbindung. Zum ersten Laden brauchst du Internet.") with a retry
   button. Download error with a usable copy: no blocking message.

### Code shape

- `src/feed/sync.ts`: pure functions, no Expo imports, so Node can test
  them: parse and check an index, decide what to download and which cached
  audio to delete (old local index + new index → plan), check a topic
  file's text against its row, resolve audio URLs, build a topic summary.
- `src/feed/storage.ts`: files on the phone (`Paths.document`/feed/…:
  `index.json`, `summary.json`, `topics/<id>.json`; audio under
  `Paths.cache`). Only this file touches expo-file-system.
- `src/feed/FeedProvider.tsx` (or a hook): state for the screens
  (`loading` with progress, `ready`, `offline-empty`, `error-empty`), the
  refresh trigger, `loadTopic(id)`, `audioSource(id, level)`.
- Replace the use of `src/data/topics.ts` and `src/data/audio.ts` in the
  screens. Then delete those two files, `assets/audio/` and
  `scripts/copy-sample-audio.mjs`. Keep `feed-sample/` for the tests.
- Learner data (`preferences.tsx`, saved words) is untouched; it never
  points at file names or positions.

### Rules

- Only edit inside `app/`. Do not touch `../lesen/`, `../audio/`, the
  website or the build scripts.
- No backend, no paid service, no analytics.
- Must work on Android too (principle 4): no iOS-only API.
- Keep the agreed design (Task 4); new texts in German, short, in the
  same style.

### Checks before you finish

1. `npx tsc --noEmit` passes.
2. `node scripts/check-reader.mjs` still passes.
3. New `node scripts/check-feed.mjs` tests `sync.ts` with fixtures built
   from `feed-sample/`: first install (everything to fetch); one topic
   changed; a topic removed from the index (kept); a file with the wrong
   length or hash (rejected); unknown schema (no update); audio `v`
   changed (old cache file listed for deletion); audioBase relative and
   absolute.
4. `npx expo export --platform ios` builds (bundle check; no device
   needed).
5. Network test you cannot do (no network in your sandbox): describe in
   the report exactly what the user should try on the phone (first launch
   online; flight mode; reopen; play audio online, then offline).

### Report

`app/REPORT_TASK5.md`: what changed, how each behaviour above is
implemented (file and function), the check results, anything you were
unsure about, and the phone test list.

## Task 4: apply the agreed design to the prototype (status: done 2026-12-11, reviewed by Claude)

### Why

The user tested Task 1 on an iPhone: word meanings and feel are good, but
the colours, the layout and the way text is set were not. The user chose
an editorial look like The Athletic's app and approved a mockup. Rebuild
the prototype's screens to match it. The logic you wrote in Task 1
(selection, separable groups, preferences, audio) stays; this task is
layout, type, colour and navigation.

### The mockup

Three phone screens, 390×844. Claude wrote them as HTML; read the source
in `app/design/` (copied there for you): `Start.html` (home), `Lesen.html`
(reader), `Wort.html` (reader with a word tapped). Inline styles give exact
sizes, weights, spacing and colours. Match them closely; where React
Native differs from HTML, keep the look, not the markup. Ignore
`{{…}}` holes: `{{accent}}` is `#1f3b57`, `{{tint}}` is `#dbe4ee`.

### What to build

- **Tabs.** Expo Router tabs at the bottom: Lesen, Wörter, Einstellungen,
  drawn as the mockup's floating rounded bar (system tab bar is fine if
  you style it to match; say which you chose). Wörter lists saved lemmas
  with their translation (simple list; flashcards come later).
- **Start (Lesen tab).** Header "Lesen" (serif, heavy), search icon
  (no function yet, hide it if it has no action: say which), and the level
  pill "A2 ▾" that opens a small menu or sheet with A1–C1. The chosen
  level is stored and every topic opens at it.
  Area circles in a horizontal scroll: "Für dich" first, then the nine
  areas from the feed (`bereich`; short labels: Ämter, Unterwegs, Arbeit,
  Feste, Sport, Wissen, Wohnen, Gesundheit, Familie). Tapping an area
  filters the list; "Für dich" shows topics from followed areas (all
  areas when none are followed). Long-press or a "Bearbeiten" action to
  follow/unfollow areas is enough; keep it simple and say what you did.
  Topic list as in the mockup: first topic as a large card, the rest as
  rows. **No photos yet** (they come later): the large card shows no
  image, rows show no thumbnail, but keep the components able to take an
  optional image later without a redesign.
- **Reader.** As `Lesen.html`: back to Lesen, level pill "A2 ▾" in the
  header (switches level in place, as the user asked: compare levels),
  "Aa" for text size (three sizes is enough, stored), area eyebrow,
  serif title, subtitle, a meta line, body in serif 20/32, marked words
  with a dotted underline (not bold colour). Floating dark audio bar at
  the bottom as in the mockup, only where audio exists.
- **Word panel.** As `Wort.html`: tapped words tinted, the surface form
  ("nimmt … mit"), lemma in serif, a small label ("Verb · trennbar" only
  for `sep` groups; otherwise leave the label out, the feed has no word
  classes), the translation in the chosen language, an "Im Text" box with
  the sentence the word is in (cut the paragraph at the sentence
  boundaries around the tapped word, using the rule in `app/FEED.md`),
  and "Wort speichern". **No language chips** in the panel.
- **Einstellungen.** Translation language (six languages, written in their
  own script: English, Türkçe, Shqip, Українська, العربية, فارسی), level,
  text size. Right-to-left only for Arabic and Persian translation text.
- **Saved words keep their sentence.** When a word is saved, store the
  lemma, the translation in all six languages and the "Im Text" sentence,
  so the Wörter tab and later flashcards can show it.

### Type and colour

- Serif: the iOS system serif (New York). React Native on iOS accepts
  `fontFamily: 'ui-serif'`; confirm in `node_modules/react-native` that SDK
  58 supports it, else use `'Georgia'` and say so. Do not add font
  packages (no network). Sans: the system font.
- Colours: ink `#1a1a1a`, muted `#6b6b6b`, accent `#1f3b57`, selected tint
  `#dbe4ee`, light fill `#f0efec`, hairline `#e6e4df`, white ground.
  Put them in `src/reader/theme.ts`; remove the old purple palette.
- Keep 44-point tap targets, safe areas and Dynamic Type limits from Task 1.

### Rules

- No new packages, no network. If something truly needs a package, stop
  and name it in the report.
- Do not edit anything outside `app/` and do not touch `app/AGENTS.md`,
  `app/PLAN.md`, `app/TAKIP.md` or this file.
- Do not copy The Athletic's name, logo, fonts or artwork; the look is a
  reference only.

### Checks before you finish

- `npx tsc --noEmit` passes; `node scripts/check-reader.mjs` passes and
  is extended with a test for the "Im Text" sentence cut (including a
  sentence split across `sep` parts and one with "Dr." or a date).
- `npx expo export --platform ios` bundles (delete the output afterwards).
- Write `app/CODEX_APP_REPORT.md` (replace the Task 1 text): what changed,
  choices you made where this spec left room, what still differs from the
  mockup, and what the user should look at on the phone.

## Task 3: separable-verb records the feed cannot place yet (status: done 2026-12-10; awaiting Claude review)

`python3 build_feed.py --strict` now stops with 46 errors from
`lesen_trennbar.json` (Task 10 of `CODEX_LESEN.md`; read its report
`lesen/REVIEW_TASK10.md`). The records are right; the format and the build
are too narrow. Three cases, plus the seven pairs Task 10 left out:

1. **Ambiguous particle**: the particle word occurs more than once in the
   sentence (`auf` as prefix and as preposition). Add an optional
   `particleIndex`: 0-based occurrence among the whole-word matches of
   `particle` in its sentence, counted over the **whole** sentence. Without
   it, the particle must occur exactly once in that sentence.
2. **Particle before the verb** (`Hinzu kommen …`, `Fest steht …`): the
   build currently searches only after the verb. Search the whole sentence;
   `particleIndex` decides when needed.
3. **One verb, two particles** (`geht hoch und runter`, `stellt … vor und
   zurück`, `legte … daneben und darüber`): allow two records to share one
   verb token. The verb token links to the first of them (file order); the
   other record links only its particle, as a `sep` group of one token.
   Mark such a second record with `"sharedVerb": true`; a one-token group
   is valid only for those.
4. **Verb and particle in different fragments** (the 7 pairs in the Task 10
   report, split at dates or `Dr.`): add an optional `particleS`, the
   sentence index of the particle; `particleIndex` then counts in that
   sentence. Add the 7 records. Fragments may differ, the paragraph may not.

Then:
- Fill `particleIndex` / `sharedVerb` / `particleS` in `lesen_trennbar.json`
  wherever needed, reading each sentence (do not guess by position).
- Update `check_trennbar.py` and `build_feed.py` to the same rules (one
  shared helper if practical), extend `tests/test_feed.py` with a case for
  each of the four, update `app/FEED.md` and the record format in
  `CODEX_LESEN.md` Task 10.
- Note: Claude changed one record on 2026-12-10 (`fehlerkultur` B1: the
  source now reads `berief … ein`, lemma `einberufen`) and re-saved the file
  with indent 1; keep that.

Checks: `python3 check_trennbar.py`, `python3 build_feed.py --strict`
(all topics, 0 errors), the sample build into `app/feed-sample`,
`python3 -m unittest`, `python3 build_lesen.py website`. Report in
`app/REPORT_TASK3.md`: counts per case, records changed, test results, and
the final number of `sep` pairs in the full feed.

One-line prompt: `Read app/CODEX_APP.md and do Task 3.`

## Task 2: feed build, validation and sample package (status: done 2026-12-10, reviewed by Claude)

Implement the content feed exactly as specified in `app/FEED.md` (read it
fully; the five open decisions there are settled: all as proposed). This is
step 3 of the agreed order; Claude reviews your result as step 4.

### What to write

1. **`build_feed.py`** in the repository root, Python 3 standard library
   only (like the other build scripts).
   - `python3 build_feed.py` → `website/feed/v1/` for all topics.
   - `python3 build_feed.py --only anmeldung apotheke bahn --out app/feed-sample`
     → `app/feed-sample/v1/` (the sample package; commit-ready, about
     250 KB).
   - Validates the sources (FEED.md rules 1–7) **before writing anything**
     and the output (rules 8–11) after; exits non-zero with every error
     listed, one per line, with file, level and paragraph.
   - Tokenising and lookup: import `WORD` and `resolve` from
     `lesen_woerter.py` so the feed and the coverage checker cannot drift.
     Remove `*` before tokenising; every word inside a `*…*` span gets that
     span's `kw` index (spans are numbered in order, 0–4).
   - Questions, options and titles are tokenised too. Unresolved words there
     stay plain strings and are counted as a **warning** for now (a Codex
     dictionary task is adding them); `--strict` turns the warning into an
     error. Text words (`absaetze`) must always resolve.
   - `audioBase` defaults to the relative `../../audio/`, resolved against
     the URL of `index.json` (works on GitHub Pages; FEED.md allows a
     relative value, note it there). Audio files are only referenced, never
     copied; check them in the repository's `audio/` folder and read their
     fingerprint from `audio/manifest.json`.
   - Separable verbs (`sep`): read `lesen_trennbar.json` if it exists (format
     in `CODEX_LESEN.md`, Task 10) and apply it; without the file, emit no
     `sep`. Combined entries go into the topic's `dict` under the key
     `sep:<lemma>`.
   - Deterministic output: same input → byte-identical topic files (sorted
     `dict` keys, fixed key order, `ensure_ascii=False`, compact
     separators). Only `index.json` carries a timestamp.
2. **`lesen_ids.json`** in the repository root: every current id as
   `"live"`, with the registry rules from FEED.md.
3. **Tests** in `tests/test_feed.py` (`python3 -m unittest`):
   - every paragraph round-trips (joined segments = source without `*`);
   - feed tokens equal `lesen_woerter.py` tokens for all 505 texts;
   - building twice gives identical topic files;
   - changing one dictionary entry changes `v` only for topics that use
     that form;
   - a live id without a file fails; a retired id that comes back fails;
   - a broken source (5th marked word missing, `c` = 3, unknown `bereich`)
     fails with a readable message.
   Tests work on temporary copies, never on the real sources.
4. Update `app/FEED.md` where the implementation made a detail concrete
   (relative `audioBase`, `sep:` keys, warning vs error). Do not change the
   design otherwise; if something in it is wrong, say so in the report.

### Do not

- Edit `lesen/*.json`, `lesen_woerterbuch.json`, `audio/` or the other
  build scripts. Do not hook `build_feed.py` into `build_site.py` yet (step
  5, after review).
- Generate audio, install packages, commit.

### Checks before you finish

- `python3 build_feed.py` (all topics) passes; print the totals (topics,
  bytes, gzip bytes, question-word warnings).
- The sample build passes and `python3 -m unittest` passes.
- `python3 build_lesen.py` still passes.

### Report

`app/REPORT_TASK2.md`: files written, how each FEED.md rule is enforced
(rule number → function), test list with results, totals, and anything in
FEED.md you think is wrong or underspecified.

One-line prompt: `Read app/CODEX_APP.md and do Task 2.`

## Task 1: reading-screen prototype (status: open since 2026-12-10; the feed schema is reviewed and the full feed builds)

Note (2026-12-09): use the sample package from
Task 2 (`app/feed-sample/v1/`) instead of the `make-sample.mjs` script
below, and render the pre-tokenised segments instead of tokenising in the
app. Separable verbs (2026-12-10): a word object with `sep` belongs to a
group in its paragraph (see `app/FEED.md`, word objects). Tapping either
part highlights every token of that group and shows the combined entry
(the `d` key it carries, `sep:<lemma>`), e.g. "rief … an" → anrufen.
`bahn` C1 paragraph 2 has two groups to test with.

### Why

The user worries that a React Native app will not feel as good as a native
iPhone app. This prototype answers that question early, before the content
feed and the other screens exist. It is judged by feel on a real iPhone:
tapping words, scrolling, the word panel, the audio player. Polish of these
few interactions matters more than breadth. Anything not listed here is out
of scope (questions, flashcards, settings screen, downloads, onboarding).

### Project

**Setup already done by Claude (2026-12-10), because Codex's sandbox has
no network.** `app/` now holds a fresh `create-expo-app` project: Expo SDK
58.1.2, React Native 0.88, TypeScript, Expo Router with routes in
`app/src/app/`, and `node_modules/` installed. Every dependency listed below
is installed (plus `expo-asset`, a required peer of `expo-audio`).
`npx tsc --noEmit` passes and `npx expo-doctor` reports 20/20. So:
- Do not run `create-expo-app`, `npm install` or `npx expo install`; you
  need no network. If you find you truly need another package, stop and
  name it in the report; Claude installs it.
- The template's `AGENTS.md` (not copied) says to fetch Expo docs online.
  You cannot; read the type definitions in `node_modules/` instead
  (`expo-audio`, `expo-router`, `@gorhom/bottom-sheet`), since SDK 58 APIs
  may differ from what you remember.
- The template demo (`src/app/explore.tsx`, `src/components/*`,
  `src/hooks/*`, `src/constants/theme.ts`, `src/global.css`,
  `scripts/reset-project.js`) is yours to replace or delete.
- Skip `npx expo-doctor` (it needs the network); Claude runs it after you.

The original setup rules, kept for reference:
- Expo project with its root in `app/` (so `app/package.json`). Keep the
  existing `app/AGENTS.md`, `app/PLAN.md`, `app/TAKIP.md` and this file
  untouched. `create-expo-app` refuses a non-empty folder: create it in a
  temporary folder and move the files in.
- Latest stable Expo SDK, TypeScript strict, Expo Router with routes in
  `app/src/app/` (not `app/app/`). The user's Expo Go app supports only the
  latest SDK.
- Add every dependency with `npx expo install` so versions match the SDK.
  Only Expo Go compatible libraries (no custom native code). Expected set:
  `expo-router`, `expo-audio`, `expo-haptics`,
  `react-native-gesture-handler`, `react-native-reanimated`,
  `@gorhom/bottom-sheet`, `@react-native-async-storage/async-storage`,
  `react-native-safe-area-context`. Anything else: say why in the report.
- `node_modules/` and Expo caches must be git-ignored.
- Do not edit anything outside `app/`. Reading files from the parent folder
  is fine.

### Sample data

Write `app/scripts/make-sample.mjs` (plain Node, no dependencies). It reads
from the parent project and writes into the app:

- Topics: `../lesen/frei_anmeldung.json`, `../lesen/frei_apotheke.json`,
  `../lesen/2026-11-09_bahn.json`. Schema: `id`, `kurz`, `untertitel`,
  `bereich`, `texte` with levels `A1`–`C1`, each `titel`, `absaetze`
  (paragraph strings; `*Wort*` marks a key word), `woerter`, `fragen`.
- Dictionary: from `../lesen_woerterbuch.json` (form → `{lemma, en, tr,
  sq, uk, ar, fa}`) keep only the forms that occur in these three topics.
- Output: `app/src/data/sample.json` with `{topics, dictionary}`.
- Audio: copy `../audio/lesen-<topic id>-<level>.mp3` where the file
  exists (today A1, A2 and B1 only; B2 and C1 come in January) to
  `app/assets/audio/`, and write `app/src/data/audio.ts` mapping
  `"<id>-<level>"` to a `require(...)` of each file. A level without a
  file shows no player.
- Commit the generated JSON and MP3s (about 4 MB) so the app runs without
  running the script.

### Tokenising and lookup (must match the website and `lesen_woerter.py`)

- Remove the `*` marks for lookup; the marked words are still rendered as
  key words (see design).
- A word is `/\p{L}+(?:-\p{L}+)*/u`. Everything else (spaces, punctuation,
  digits) is plain text between words.
- Lookup: exact form first, then the form with a lower-case first letter.
  Words that do not resolve are not tappable (no dead taps).

### Screens

1. **Topic list** (`/`): the three topics as large cards: `kurz`,
   `untertitel`, `bereich`. Native large title ("Lesen"). Tap opens the
   reader at the level last used (default A1).
2. **Reader** (`/topic/[id]`):
   - Native stack header with the topic name; swipe from the left edge goes
     back.
   - Level switch A1 · A2 · B1 · B2 · C1 at the top (segmented style). A
     switch swaps the text without a jump or flash and scrolls to the top.
     Remember the last level (AsyncStorage).
   - Text title, then paragraphs. Every resolvable word is its own nested
     `<Text onPress>` inside the paragraph `<Text>`, so lines wrap exactly
     like normal text. Make sure a tap on one word never triggers the
     paragraph or a neighbour; check that long C1 paragraphs still scroll
     smoothly.
   - Tapped word: soft accent background behind that word, light haptic
     (`Haptics.selectionAsync`), and the word panel opens or updates.
   - **Word panel**: a non-modal bottom sheet (`@gorhom/bottom-sheet`), so
     the reader can tap the next word while it is open and the panel just
     updates. Shows the tapped form, the lemma (with article for nouns, as
     stored), the translation in the chosen language, and a "Speichern"
     toggle (bookmark icon). Swipe down or tap outside a word closes it and
     clears the highlight. Translation language: a small row of six chips
     (EN, TR, SQ, UK, AR, FA) in the panel; default TR; remembered. Arabic
     and Persian translations are right-aligned and right-to-left
     (`writingDirection: 'rtl'`); the rest of the layout stays left-to-right.
   - Saved words: kept in AsyncStorage as a list of lemmas. A saved word
     shows the toggle filled. No list screen yet.
   - **Audio player** (only when the level has a file): a compact bar
     pinned above the bottom safe area, which the word panel covers when
     open. Play/pause, back 10 s, speed 0.75× / 1×, a thin progress line
     with elapsed and total time. Use `expo-audio`; set the audio mode so it
     plays with the iPhone's silent switch on. Switching level or leaving
     the screen stops playback. Lock-screen controls are out of scope (they
     need a development build).
   - The text's bottom padding is large enough that the last line can be
     read above the player and the open panel.

### Design

- System font (San Francisco), body 19 pt, line height about 1.55, honour
  the phone's text size setting (`allowFontScaling`, cap with
  `maxFontSizeMultiplier` about 1.6).
- Colours from the website reader: background `#f1ecf6`, accent `#5a4578`,
  soft accent `#8a78a6`; text near-black on the background with at least
  4.5:1 contrast. Put them in one `theme.ts`. Light mode only for now.
- Key words (`*…*`): medium weight in the accent colour, no underline.
- Tap targets at least 44 pt (level switch, player buttons, chips, toggle).
- Interface labels in short, simple German ("Lesen", "Speichern",
  "Gespeichert").
- Respect safe areas (notch, home indicator).
- Do not copy Readle's screens, names or artwork.

### Checks before you finish

- `npx tsc --noEmit` passes.
- ~~`npx expo-doctor`~~ skipped (needs network; Claude runs it).
- `npx expo export --platform ios` bundles without errors (proves the app
  builds; delete the output folder afterwards).
- A small unit test or script that tokenises every paragraph of the three
  topics and reports how many words resolve (the checker in the parent
  project resolves all of them, so expect 100% except names that are
  intentionally missing; list any that do not).
- The project is already scaffolded (see Project). Do not write
  `package.json` dependencies by hand.

### Report

Write `app/CODEX_APP_REPORT.md`: what you built, the libraries and their
versions, how to run it (`cd app && npx expo start`, scan the QR code with
the iPhone camera), check results, and anything that did not feel right or
that you could not test (you cannot touch a real phone, so say which
interactions need the user's hands).

One-line prompt for the user to paste into Codex:
`Read app/CODEX_APP.md and do Task 1.`
