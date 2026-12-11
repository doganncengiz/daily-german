# App Task 3 — Separable-verb feed support

Completed 2026-12-10; ready for Claude review.

## Result

The full strict build succeeds for **101 topics / 505 texts**, with **1,151
`sep` groups**: **1,148 two-token pairs** and **3 shared-verb singleton
particle groups**, comprising **2,299 linked tokens**. There are no errors
or unresolved title/question/option words.

## Cases and changes

| Case | Records | Handling |
|---|---:|---|
| Repeated particle word | 30 | Explicit `particleIndex`, counted over the entire particle sentence, with exact case-sensitive whole-word matching. Each sentence was read to choose the prefix rather than a preposition/article. |
| Particle before verb | 22 | Resolved across the whole sentence; no extra record field needed merely for order. Includes fronted particles and conventional multiword verbs. |
| Shared verb | 3 | Later record has `sharedVerb: true`; first record retains the verb token, later group contains only its particle. |
| Split fragments | 7 | Added records with `particleS`, without changing the existing sentence splitter or paragraph boundaries. |

Case counts describe the final data and need not sum to the old 46 build
errors: error count and annotation count measure different things.

**42 records changed: 35 existing records updated, 7 added.** Of the 35,
30 gained `particleIndex`, 3 gained `sharedVerb`, and 2 had translations
aligned with the corrected B1 `einberufen` entry. Claude's B1
`berief … ein` record is unchanged, and JSON retains indent 1.
The old Task 10 report called the shared clock example B1; its actual source
location is **winterzeit A2 p=2 s=5**, which is what was annotated.

The newly added `fuenfzigpluseins` `zusammenkommen` gloss means “gather,
meet”; it does not reuse the unrelated “add up” sense from other topics.
All seven added records use existing topic glosses where available.

### Changed record inventory

Indices below are zero-based. Rows identify records by topic, level,
paragraph, verb sentence and exact verb/particle. Translation changes list
only the fields whose values actually changed.

| Topic | Level | p | s | Pair | Change |
|---|---|---:|---:|---|---|
| bahn | C1 | 1 | 0 | geht … ein | particleIndex |
| bahn | C1 | 1 | 2 | taucht … auf | particleIndex |
| deutschlandticket | C1 | 2 | 3 | räumen … ein | particleIndex |
| ehrenamt | A2 | 1 | 0 | passen … auf | particleIndex |
| fahrgastrechte | C1 | 2 | 2 | zahle … aus | particleIndex |
| fahrrad | C1 | 2 | 0 | wandte … ein | particleIndex |
| fehlerkultur | B2 | 1 | 1 | berief … ein | en, tr, sq, ar, fa |
| fehlerkultur | C1 | 1 | 3 | beruft … ein | en, tr, sq, ar, fa |
| fuehrungszeugnis | B2 | 3 | 1 | brachte … mit | particleIndex |
| fuenfzigpluseins | B2 | 0 | 0 | kamen … zusammen | added |
| gaehnen | C1 | 0 | 3 | reißen … auf | particleIndex |
| gehaltsabrechnung | C1 | 3 | 1 | fügte … hinzu | particleIndex |
| gehaltsabrechnung | C1 | 3 | 1 | komme … hinzu | particleIndex |
| hausarzt | B2 | 0 | 1 | rief … an | added |
| hausarzt | C1 | 0 | 3 | rief … an | added |
| herbstfeste | A2 | 1 | 0 | fand … statt | added |
| herbstfeste | C1 | 2 | 0 | lud … ein | added |
| kita | A1 | 0 | 5 | passen … auf | particleIndex |
| minijob | A2 | 2 | 4 | zog … an | particleIndex |
| nachsendeauftrag | B1 | 3 | 0 | brachte … an | particleIndex |
| nachsendeauftrag | B2 | 3 | 1 | traf … ein | particleIndex |
| nachtarbeit | A1 | 1 | 4 | passen … auf | particleIndex |
| nebenkosten | C1 | 0 | 1 | stand … aus | particleIndex |
| nebenkosten | C1 | 0 | 1 | schöpften … aus | particleIndex |
| nobelpreis | C1 | 1 | 3 | Schleust … ein | particleIndex |
| oktopus | B2 | 2 | 2 | passt … an | particleIndex |
| rundfunkbeitrag | C1 | 1 | 2 | knüpft … an | particleIndex |
| schneiderei | B2 | 0 | 4 | nahm … zu | particleIndex |
| schneiderei | C1 | 0 | 3 | nahm … zu | particleIndex |
| sonntag | B2 | 2 | 2 | bieten … an | particleIndex |
| sparkasse | A1 | 3 | 4 | geht … runter | sharedVerb |
| sparkasse | C1 | 3 | 3 | säße … auf | particleIndex |
| sportverein | B2 | 3 | 5 | sagte … zu | particleIndex |
| supermarkt | C1 | 3 | 2 | legte … darüber | sharedVerb |
| totensonntag | C1 | 2 | 3 | legten … ein | particleIndex |
| urlaub | B1 | 2 | 1 | trug … ein | added |
| urlaub | B2 | 2 | 1 | trug … ein | added |
| winterzeit | A2 | 2 | 5 | stellt … zurück | sharedVerb |
| winterzeit | B1 | 0 | 6 | stellen … um | particleIndex |
| winterzeit | B2 | 1 | 6 | sprachen … aus | particleIndex |
| winterzeit | C1 | 1 | 5 | sprachen … aus | particleIndex |
| woelfe | C1 | 1 | 0 | schloss … ein | particleIndex |

## Implementation

- `check_trennbar.py`: shared `resolve_records` helper, using `WORD` imported
  from `lesen_woerter.py`. Resolves character offsets in the original
  asterisk-free paragraph, validates index types/ranges and exact matches,
  rejects ambiguous words, orphan shared records, duplicate particles and
  all other overlaps. Topic-level translation consistency remains enforced.
- `build_feed.py`: uses the same resolver for building and checking output.
  File order decides verb ownership. A shared singleton particle carries
  `sharedVerb: true` in the feed, with its own `sep` number and combined
  `sep:<lemma>` dictionary entry. The output validator checks both group
  shape and exact correspondence with the source overlay; an invented
  singleton marker does not make a malformed group valid.
- `lesen_trennbar.json`: annotations and seven additions listed above.
- `tests/test_feed.py`: eight additional tests (24 total), covering all four
  cases, repeated words before/after the verb, case sensitivity, explicit
  ownership order, orphan/overlap/duplicate errors, malformed indices,
  forbidden cross-paragraph fields, checker/build agreement, malformed or
  forged output singleton markers, and full-overlay deterministic output.
- `app/FEED.md` and `CODEX_LESEN.md` Task 10: documented optional fields,
  defaults, exact indexing rules and singleton output semantics.
- `app/feed-sample/v1/`: rebuilt index and three topic packages.
- `app/TAKIP.md` and `app/CODEX_APP.md`: task status updated.

## Checks

| Command | Result |
|---|---|
| `python3 check_trennbar.py` | Pass: 1,151 records; A1=122, A2=138, B1=202, B2=300, C1=389 |
| `python3 build_feed.py --strict` | Pass: 101 topics; 12,188,073 bytes; 2,968,467 gzip bytes; 0 unresolved occurrences/forms |
| `python3 build_feed.py --strict --only anmeldung apotheke bahn --out app/feed-sample` | Pass: 3 topics; 354,425 bytes; 87,778 gzip bytes; 0 unresolved occurrences/forms |
| `python3 -m unittest` | Pass: 24 tests |
| Focused output-tampering test after adding the forged-singleton fixture | Pass |
| `python3 build_lesen.py website` | Pass: 101 topics / 505 texts |

Byte totals include index JSON, exclude audio. Topic output is deterministic;
only the index timestamp changes. Counts above were independently counted
from generated full-feed files, not only inferred from the overlay.

No lesson/topic source, master dictionary or audio was edited. No packages
were installed, audio generated, publishing integration added, or commit made.
This task changes feed data/build logic only; no phone test is needed for
these validations. The future reader must honor shared-verb singletons when
showing combined meanings; its interaction still needs device testing once
implemented. The previously noted stale `fehlerkultur` B1 narration remains
on the existing January regeneration checklist.
