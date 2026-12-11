# Task 2: feed build, validation and sample package

Completed 2026-12-09. Ready for Claude's independent review (step 4).
No app scaffolding, dependency installation, audio generation or commit.
The feed is not integrated into `build_site.py`.

## Files written

- `build_feed.py`: standard-library CLI, source validation, tokenisation,
  optional separable-verb overlay, deterministic topic serialization,
  staged output validation, index generation and ID registry maintenance.
- `lesen_ids.json`: all 101 current IDs marked `live`. Future new IDs are
  added only on a successful build; retirement is an explicit manual change.
- `tests/__init__.py`, `tests/test_feed.py`: discoverable unittest suite.
- `app/feed-sample/v1/index.json` and three topic files:
  `anmeldung.json`, `apotheke.json`, `bahn.json`. These are commit-ready
  sample artifacts; their MP3 references are metadata only.
- `app/FEED.md`: documented implementation details, including relative audio
  URLs, multiword keywords, `sep:` keys, warning/strict behavior and sample
  registry validation.
- `app/TAKIP.md`: marked the feed implementation and its tests complete,
  with Claude's review still pending.
- This report.

The full build generated ignored output under `website/feed/v1/`.
`lesen/*.json`, the master dictionary, `audio/` and other build scripts
were not edited. The default reader check temporarily generated root
`lesen.html`; that generated artifact was removed after the successful check.

## Commands and measured results

| Command | Result |
|---|---|
| `python3 build_feed.py` | Pass: 101 topics; 11,902,734 bytes; 2,905,562 gzip bytes |
| `python3 build_feed.py --only anmeldung apotheke bahn --out app/feed-sample` | Pass: 3 topics; 347,617 bytes; 86,286 gzip bytes |
| `python3 -m unittest` | Pass: 16 tests, 18.129 seconds |
| `python3 build_lesen.py` | Pass: 101 topics, 505 texts, 303 with audio |

Bytes include index and topic JSON, not referenced MP3s. Gzip totals are
computed per file with a fixed gzip timestamp. Topic files contain no
build timestamp; only the index does. Index compression can vary slightly
with its timestamp.

Full feed: **1,279 unresolved title/question/option word occurrences**, across
**1,046 distinct written forms**. Sample: **27 occurrences / 25 forms**.
Every reading-paragraph word resolves. Each warning includes source file,
level and title/question/option location. Unknown words remain visible
plain strings. `--strict` makes these failures; this behavior is covered by
tests, and a production strict build remains blocked on Task 9's additions.
The measurement here supersedes the earlier estimate of 1,058 missing forms.

There are 303 audio references in the full index and nine in the sample,
all checked against repository MP3 sizes and manifest fingerprints.
No MP3 was copied. The sample is about 348 KB, larger than the brief's
approximate 250 KB; the actual current dictionaries and tokenised quiz/title
content were retained in full.

## FEED.md validation mapping

| Rule | Enforcement |
|---|---|
| 1: JSON, ID syntax, uniqueness, filename | `read_json`, `validate_sources`; invalid JSON and duplicate IDs are collected alongside other errors. |
| 2: metadata and known area | `validate_sources`, fixed `AREAS`; all three fields non-empty. |
| 3: one valid date field | `validate_sources`; exactly one key, required format and actual calendar validity. |
| 4: five levels, title, paragraphs | `validate_sources`; exact level set, non-empty title and paragraph list, every paragraph non-empty. |
| 5: marked spans and vocabulary | `marked_text`, `validate_sources`; five balanced spans across a level, whole-word boundaries, non-empty spans, five entries with all seven required language/form fields. |
| 6: questions/options/correct answer | `validate_sources`; three questions, three non-empty distinct options, integer index 0–2 (booleans rejected). |
| 7: dictionary coverage | `dictionary_key` calls imported `resolve`; imported `WORD` drives both validation and `tokenise`. All paragraph words resolve; titles/quiz unresolved words warn unless strict. Referenced entries require lemma plus all six languages. |
| 8: indexed files, hashes, sizes, audio | `audio_metadata` checks source audio and fingerprint before writing; `validate_output` reads staged and final files, checks topic bytes/SHA-256 and actual audio file sizes. |
| 9: source/output round trips | `validate_output`, `join_segments`, `segment_lists`; all paragraphs, titles, question prompts and options compared to source minus asterisks; output paragraph/question counts checked. |
| 10: dictionary and keyword references | `validate_output` checks every `d`, exact used-key set, dictionary field completeness, whole-word tokens, and each `kw` against its source character range. `apply_separable` checks overlay references/conflicts; output validation checks two-token pairs. |
| 11: registry/index agreement | `validate_registry` checks all source IDs globally; `validate_output` checks full index equals all live IDs, or sample index equals selected live IDs. |

Source errors are collected before any output directories, files or registry
updates are written. Error lines identify file, level and paragraph (or
quiz/title field); `-` denotes a topic-wide or registry issue.
Source coverage is checked even for topics omitted by `--only`.
The output is written to a temporary staging directory, validated, promoted
with index last, and validated again. Only then is the registry updated.

## Tests

All tests operate on temporary source copies. They never alter live content.
Audio-specific tests use tiny fixture files rather than editing real MP3s.

1. All 505 texts: paragraph round trips, token equality with `WORD`, shared
   lookup equality; also title/question/option round trips.
2. Rebuilding: every topic file byte-identical.
3. Changing one dictionary entry: only topics referencing that key change `v`.
4. Live ID with no source: fails before output creation.
5. Retired ID returning: fails before output creation.
6. New IDs added, retired IDs retained, sample index limited to selection.
7. Missing marked span, `c = 3` and unknown area: all errors reported together.
8. Invalid JSON, wrong field types and boolean correct-answer index: readable failures.
9. Unknown paragraph word: always fails.
10. Unknown title/quiz words: preserved as plain strings, warnings normally,
    errors in strict mode.
11. Multiword keyword shares one index; exact dictionary match wins over
    lowercase fallback, which is also tested.
12. Separable overlay links both parts to `sep:sich anmelden`; dictionary
    contains exactly referenced keys after overrides.
13. Repeated verb form is rejected without `verbIndex`; explicit occurrence
    links the intended token.
14. Audio without fingerprint fails; valid fingerprint produces expected
    metadata without copying audio.
15. Tampered output is rejected for hash and round-trip mismatch.
16. Failed staged validation leaves the previously published index untouched.

## Clarifications and remaining limits

- **Rule 10 originally conflicted with the source and task:** a multiword
  span such as `*außen vor*` must give both words the same `kw`. Validation
  therefore counts five marked spans, not exactly one token per index.
  The schema note now states this explicitly.
- **Rule 7 versus Task 2:** Task 2 expressly allows temporary title warnings
  as well as question warnings. That exception is now reflected in FEED.md.
- **Rule 11 versus `--only`:** the complete ID registry is never reduced for
  a sample. Global live/retired checks still apply; only the sample index is
  projected onto selected IDs.
- **Separable overlay ambiguity:** Task 10 provides `verbIndex` but no
  `particleIndex`. More than one matching particle after the selected verb
  in the sentence is rejected rather than guessed. If Task 10 encounters
  such cases, its schema needs a deliberate occurrence selector. Conflicting
  translations for one topic's combined lemma and overlapping pairs also
  fail. There was no overlay in the real source at implementation time;
  synthetic tests cover its supported format.
- **Audio fingerprints:** the requested version is the manifest synthesis
  fingerprint prefix, not an MP3-content hash. The build verifies its format
  and file size but trusts the manifest's association with the audio bytes.
- **Relative audio in the sample:** `../../audio/` works at the intended
  hosted `/feed/v1/index.json` URL. Serving the sample folder alone will not
  provide audio; arrange the audio directory at the resolved path or rebuild
  with `--audio-base` pointing to the eventual audio host. No host migration
  or hosting decision was made here.
- **Publishing and cache behavior:** staged local writes prevent a validation
  failure from replacing a prior build, but promotion of multiple files is
  not a transactional network deployment. Unindexed old topic files may
  remain locally; the index is authoritative. Atomic downloads, cache
  replacement and learner-data retention are future app responsibilities.
- **Phone testing:** no mobile UI was built. There is nothing to validate on
  a phone yet; the later prototype must test word taps, wrapping, RTL
  translations, audio URL resolution and offline behavior using this sample.
