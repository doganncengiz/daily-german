# Content feed: schema and validation (draft 1, 2026-12-09)

The files the app downloads. Built from the parent project's sources
(`../lesen/*.json`, `../lesen_woerterbuch.json`, `../audio/`) by a build
script; never edited by hand. Status: **decisions settled 2026-12-09 (all
five as proposed). Codex implements it (`CODEX_APP.md` Task 2), Claude
reviews the sample package.** Data for decisions 3 and 4 comes from
`CODEX_LESEN.md` Tasks 10 and 9.

## Measured source (2026-12-09)

- 101 topics, 505 texts. 65 everyday-life topics (`stand`), 36 lesson-based
  (`datum`, 15 of them also `artikel`). The 3 topics that had neither field
  (`gaehnen`, `gummibaer`, `oktopus`) got `stand: "2026-12"`.
- 9 values of `bereich`.
- Every text has exactly 5 `*marked*` words and 5 `woerter`, 3 questions.
- All ids match `^[a-z0-9-]+$` and are unique; file name ends in the id.
- Text words: 100% resolved by the dictionary (9,807 forms, 2.0 MB, 0.48 MB
  gzipped).
- Question, option and title words: 1,058 forms (1,279 occurrences) are not
  in the dictionary.
- 550 of 8,987 sentences end in a verb particle (`fiel … aus`, `nahm … zu`).
  In most of them a tap on the verb shows the meaning of the base verb, which
  is wrong (`fiel` → "fallen", should be "ausfallen").

## Layout

```
feed/v1/index.json
feed/v1/topics/<id>.json
audio/lesen-<id>-<level>.mp3        (existing files, unchanged)
```

The schema version is part of the path. A breaking change goes to
`feed/v2/`; the build keeps producing `v1` until the apps in use have moved
on. Additive changes (new optional fields) stay in `v1`; the app ignores
fields it does not know.

## index.json

```json
{
  "schema": 1,
  "generated": "2026-12-09T18:00:00Z",
  "audioBase": "../../audio/",
  "areas": ["Ämter und Papiere", "Arbeit und Geld", "..."],
  "topics": [
    {
      "id": "anmeldung",
      "v": "3f9a1c0b7e2d",
      "bytes": 81234,
      "kurz": "Anmeldung",
      "untertitel": "Mina meldet ihre neue Wohnung an",
      "bereich": "Ämter und Papiere",
      "kind": "everyday",
      "stand": "2026-12",
      "datum": null,
      "audio": {
        "A1": {"file": "lesen-anmeldung-A1.mp3", "bytes": 332352, "v": "1ab27ac45dde"},
        "A2": {"file": "...", "bytes": 0, "v": "..."},
        "B1": {"file": "...", "bytes": 0, "v": "..."}
      }
    }
  ]
}
```

- `v`: first 12 hex digits of the SHA-256 of the topic file's bytes. The
  app re-downloads a topic only when `v` changes, and keeps the old copy
  until the new one is complete and valid.
- `audio`: only levels whose MP3 is listed (with `bytes`) in the manifest. `v` is the fingerprint prefix from
  `audio/manifest.json`, so a re-narrated file replaces the cached one.
- Optional `audio[level].marks` (added 2026-12-14, schema still 1): strictly
  increasing finite seconds, first value 0, one start for the whole title and
  then each paragraph's sentences split by the literal rule `(?<=[.!?:]) `.
  Questions/options are excluded. Example: `"marks": [0, 3.42, 8.19]`.
  `lesen_timings.py` decodes local reader MP3s to mono PCM16/16 kHz via macOS
  `afconvert`, finds pauses from 10 ms RMS frames (2.5% of the file's 75th
  percentile RMS, minimum silent run 180 ms), and aligns the longest pauses
  to paragraph gaps first, then sentence gaps. Missing boundaries use
  character-proportional estimates between observed anchors.
  `audio/timings.json` stores MP3-name → `{fingerprint, starts, estimated}`;
  `estimated` counts starts without a detected pause. A matching fingerprint
  is required for export; invalid counts/order are dropped with a warning,
  even in strict mode. No marks means ordinary playback without highlighting.
  This is pause-based estimation, not speech recognition or verified forced
  alignment. Regenerate after narration with `python3 lesen_timings.py`;
  unchanged fingerprints are skipped (`--force` retunes existing files).
- Optional `image` (added 2026-12-14, schema still 1): one hand-picked
  Unsplash photo per topic, from the committed `lesen_bilder.json`
  (written by `lesen_bilder.py apply`, which also sends Unsplash's required
  download event). Shape:
  `{"url": "https://images.unsplash.com/photo-…?ixid=…", "color": "#404026",
  "alt": "…", "author": "Valentin Karisch", "authorLink": "https://unsplash.com/@…?utm_source=lexicon_atlas&utm_medium=referral",
  "photoLink": "https://unsplash.com/photos/…?utm_source=…"}`.
  Unsplash API rules: the app must hotlink `url` (never re-host it), may
  append its own size parameters (`&w=…&h=…&fit=crop&auto=format&q=…`),
  and must show the credit „Foto: <author> / Unsplash“ with `authorLink`
  and an Unsplash link. `color` is the photo's average colour for a
  placeholder. The build accepts only `https://images.unsplash.com/` URLs,
  `https://unsplash.com/` links and `#rrggbb` colours; anything else is
  dropped with a warning. Topics without a photo have no `image`.
- `audioBase` is a URL reference resolved against the URL of `index.json`.
  It defaults to `lesen_audio.BASE`, the separate audio site
  https://doganncengiz.github.io/daily-german-audio/ (decision p2-03,
  2026-12-13). Changing that one value moves audio to another host without
  an app release.
- `kind`: `everyday` (has `stand`) or `lesson` (has `datum`).
- Topics are listed newest first by `datum`/`stand`, then by id.

## topics/<id>.json

Self-contained: everything needed to read the topic offline, including the
dictionary entries for the words it uses (about 82 KB, 25 KB gzipped; 8.5 MB
for all 101).

```json
{
  "schema": 1,
  "id": "anmeldung",
  "kurz": "Anmeldung",
  "untertitel": "Mina meldet ihre neue Wohnung an",
  "bereich": "Ämter und Papiere",
  "levels": {
    "A1": {
      "titel": [{"t": "Mina", "d": "Mina"}, " ", {"t": "geht", "d": "geht"}, " …"],
      "absaetze": [
        [{"t": "Mina", "d": "Mina"}, " ", {"t": "wohnt", "d": "wohnt"}, " … ",
         {"t": "Adresse", "d": "Adresse", "kw": 0}, ". …"]
      ],
      "woerter": [{"de": "die Adresse", "en": "address", "tr": "adres", "sq": "…", "uk": "…", "ar": "…", "fa": "…"}],
      "fragen": [{"q": [/* segments */], "o": [[/* segments */], [], []], "c": 1}]
    }
  },
  "dict": {
    "Adresse": {"lemma": "die Adresse", "en": "address", "tr": "adres", "sq": "…", "uk": "…", "ar": "…", "fa": "…"}
  }
}
```

- Text is **pre-tokenised by the build**, so the app does no German word
  splitting and cannot drift from the coverage checker. A segment is either
  a plain string (spaces, punctuation, digits, unresolved words) or a word
  object:
  - `t`: the word as written;
  - `d`: its key in `dict` (exact form, else lower-case first letter);
  - `kw`: index into `woerter` for the five marked words (the `*` marks are
    gone from the output). A multiword marked span gives every word in
    that span the same `kw` index; punctuation stays a plain string;
  - reserved for separable verbs, see decision 3: `sep` (the same number on
    both parts of one verb in the paragraph, except shared-verb groups below), with `d` of both parts
    pointing at the combined entry under `sep:<lemma>` (including `sich`
    for reflexive verbs). Pair numbers start at 0 independently in each
    paragraph. A later record with `sharedVerb: true` leaves the shared verb
    token attached to the first record in file order; only its particle gets
    the later `sep` number and combined dictionary key. That particle also
    carries `sharedVerb: true` in the feed, identifying a valid one-token group.
    Without `lesen_trennbar.json`, no `sep` fields are emitted.
- Joining all `t` and plain strings of a paragraph gives the source
  paragraph without `*`.
- `dict` holds exactly the keys used by any `d` in the file.

## Learner data on the phone (not in the feed)

Fixed now so feed changes cannot break it:
- Progress: key `"<id>:<level>"` → `{read: bool, answers: [0|1|2|null ×3],
  updated, done?: true}`. `read`: the end of the text was on screen (at
  least 10 s open). `answers`: one try per question; "Nochmal" clears them.
  `done`: all three were right once; it stays after a retry.
- Opened topics: list of ids, for the "NEU" tag (dated lessons from the
  last 7 days that were never opened).
- Saved word: key = lemma → `{lemma, translations: {en,tr,sq,uk,ar,fa},
  from: "<id>:<level>", saved}`. Translations are copied at save time, so
  flashcards work even if the topic changes or disappears. As built:
  `{lemma, translations, sentence, box?, due?}`; `box`/`due` (local date)
  schedule the flashcards: "Gewusst" moves up a box (1, 3, 7, 14, 30 days),
  "Nochmal" starts over today.
- Rewards (additive, 2026-12-14): preferences `points` is a nonnegative safe
  integer (default 0); `streak` is `{count, last}` with a local ISO date
  (default `{count: 0, last: ""}`). Progress may have `earned: boolean[3]`
  and `bonus: true`; saved words may have `rewarded: YYYY-MM-DD`.
  Correct answers award 10 once per question, completion awards 20 once,
  Gewusst awards 2 once per saved word/local day. Retry preserves reward
  flags; flashcards alone do not advance the streak. Reading or answering
  advances it on consecutive local days; display an expired streak as 0
  without changing stored history until the next activity. Existing users
  start with zero points; existing `done` levels receive no retroactive bonus.
  Invalid new values default safely; existing fields retain their meaning.
- Nothing stores paragraph indexes, word positions, text or file names.
- A topic that disappears from the index stays readable from the phone's
  copy; its progress is kept.

## Stable ids

- `../lesen_ids.json` (committed) lists every id ever published, with
  `"live"` or `"retired"`. The build adds new ids, and fails when a
  published id has no file and is not marked retired, or when a retired id
  comes back.

## Validation (the build fails on any error)

Source, per topic:
1. Valid JSON; `id` matches `^[a-z0-9-]+$`, is unique and is the end of the
   file name.
2. `kurz`, `untertitel`, `bereich` non-empty; `bereich` is one of the
   known areas (a new area needs a deliberate edit of the list).
3. Exactly one of `stand` (`YYYY-MM`) or `datum` (`YYYY-MM-DD`).
4. Levels exactly `A1 A2 B1 B2 C1`; each with non-empty `titel` and
   `absaetze`.
5. Exactly 5 `*marked*` words per text, balanced `*`, and 5 `woerter`, each
   with non-empty `de en tr sq uk ar fa`.
6. Exactly 3 questions, each with 3 distinct non-empty options and `c` in
   0–2.
7. Every word of `absaetze` resolves in the dictionary. Until the Task 9
   dictionary additions are available, unresolved words in `titel`,
   questions and options stay plain strings and are reported as warnings.
   `--strict` turns these warnings into errors. Resolved entries require
   a non-empty lemma and all six translations in either mode.

Output:
8. Every file in the index exists; `v` and `bytes` match the file; every
   `audio` file exists with the stated size.
9. Each topic file round-trips: joined segments equal the source text.
10. Every `d` exists in the topic's `dict`, which contains exactly the
    referenced keys. Every `kw` is 0–4 and identifies exactly one source
    marked span per text. All words in a multiword span share its index;
    consequently an index can occur on more than one word object. A `sep`
    group contains exactly two tokens pointing to the same combined entry,
    or exactly one particle token marked `sharedVerb: true`. The latter must
    correspond to an explicitly shared overlay record; the original verb
    remains owned by an earlier record. Output annotations are checked against
    the resolved source overlay, so arbitrary marked singletons are rejected.
11. A full index lists every live id in `lesen_ids.json` and nothing else.
    With `--only`, the sample index lists exactly the selected live ids.
    The global registry and all sources are still validated; omitted sample
    topics remain live and are not retired.

## Decisions (settled 2026-12-09 by the user: all as proposed)

Decision 5 is done: the three topics have `stand: "2026-12"`.

1. Self-contained topic files with their own dictionary part (proposed),
   or one shared 2 MB dictionary file.
2. Pre-tokenised text in the feed (proposed), or tokenising in the app.
3. Separable verbs: the schema reserves `sep` now. Filling it needs an
   overlay file in the parent project (`lesen_trennbar.json`: topic, level,
   paragraph, verb form, particle, combined lemma and translations), about
   550 candidates to check, plus dictionary entries for the combined
   verbs. Proposed: before launch, as a Codex task.
4. Questions: make their words tappable like the text (needs the 1,058
   missing forms in the dictionary, a Codex task like Task 8), proposed;
   or translate the questions; or leave them as they are.
5. Topic order and the 3 topics without a date: proposed to give them a
   `stand`.

## Implementation details (2026-12-09)

- Commands: `python3 build_feed.py` builds `website/feed/v1/`;
  `python3 build_feed.py --only anmeldung apotheke bahn --out app/feed-sample`
  builds `app/feed-sample/v1/`. `--out` is the parent of the version folder.
- The build validates all source topics, referenced dictionary entries,
  registry, optional separable overlay and present audio metadata before
  creating any output. An absent registry is initialised; new valid ids are
  added only after the output passes validation. A missing live id must be
  explicitly retired by editing the committed registry.
- Output is staged and read back for validation, then topic files are
  replaced and the index published last. The registry is replaced only
  after success. This is a local build procedure, not an atomic deployment
  protocol; it is not connected to `build_site.py` yet.
- Topic JSON uses UTF-8, no ASCII escaping, fixed field order, sorted
  dictionary keys and compact separators. Its hash includes only data used
  by that topic, including its selected dictionary translations. Only the
  index has a generation timestamp. Reported bytes include index and topic
  JSON, exclude MP3s; gzip bytes sum independently compressed files.
- Sorting uses descending ISO `datum` or `stand`, then ascending id for
  ties. On a shared month prefix, a dated topic sorts before month-only
  entries. The fixed area list uses the source reader's nine areas.
- Audio metadata comes from `audio/manifest.json`, not from files on disk
  (the MP3s are git-ignored and published to the audio site). Each listed
  reader MP3 needs a 64-digit lowercase SHA-256 fingerprint and a positive
  `bytes`; a local copy, if present, must have that size; a local MP3 with
  no manifest entry is an error. The index uses the fingerprint's first 12
  digits. Audio is never
  copied. The build trusts the manifest's synthesis fingerprint, which is
  not a checksum of the MP3 bytes.
- The separable overlay follows Task 10's paragraph/sentence indexes after
  removing asterisks, using `(?<=[.!?:]) ` exactly. Optional fields:
  - `verbIndex`: zero-based exact whole-word occurrence of `verb` in `s`;
    required when the verb repeats.
  - `particleS`: particle's sentence-fragment index in the **same paragraph**;
    defaults to `s`. This handles dates and abbreviations splitting a pair.
  - `particleIndex`: zero-based exact whole-word occurrence of `particle`
    in the **whole** particle sentence, including matches before the verb
    and matches used as prepositions/articles. Required if it repeats.
  - `sharedVerb`: boolean, default false. True requires an earlier record
    owning exactly this verb token. Only the new particle is linked; all other
    overlaps (including reused particles) fail. File order decides ownership.
  Indices must be nonnegative integers (not booleans); matching is case-sensitive.
  A particle may precede its verb. `check_trennbar.resolve_records` is the
  shared resolver used by the checker, builder and output validator.
  Conflicting translations for one topic's combined lemma fail too.
- Unresolved warning totals count occurrences and distinct written forms in
  selected titles/questions/options, using the same exact-first lookup as
  paragraphs. Warnings are emitted with source file, level and field; source
  errors always fail, including errors in non-selected topics.
- A small sample is intentionally not an offline audio bundle. It contains
  all text dictionaries and quiz data for its selected topics. Downloading,
  cache replacement and preservation of learner data remain app work.
