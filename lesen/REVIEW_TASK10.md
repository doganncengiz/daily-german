# Task 10 — Detached separable verbs

Reviewed 2026-12-10. Output: `lesen_trennbar.json`; validator: `check_trennbar.py`.

## Result

All 101 topic files / 505 texts were scanned, using only `absaetze`.
The output contains **1,144 records**, in **1,096 distinct sentence fragments**,
covering all 101 topics and 376 distinct lemmas (including reflexive forms).

| Level | Records |
|---|---:|
| A1 | 122 |
| A2 | 137 |
| B1 | 201 |
| B2 | 297 |
| C1 | 387 |
| **Total** | **1,144** |

Each record has six translations. Glosses describe the sentence's sense;
for example, `ausfallen` usually means “turn out”, `einstellen` means “set”,
and `zuziehen` means “draw closed” in the curtain example. Translations are
identical for a given lemma within a topic. Where that topic uses two senses
(`nachtarbeit`: `ausfallen`; `winterzeit`: `zurückgehen`), the shared gloss
includes both senses. Reflexive lemmas retain `sich`.

The review included particles before commas, questions, quoted text,
fronted particles (`Hinzu kommen`, `Fest steht`, `Übrig blieb`), particles
followed by another clause, and productive directional compounds. It excluded
unsplit finite forms, joined infinitives and participles.

## Rejected candidates

The broad scan covered 8,987 sentence fragments. Context review covered
**2,419 distinct candidate fragments** across punctuation, lexical and
supplementary particle passes. Of those, **1,096** contain an included
pair, **7** contain a real pair broken by the required splitter, and
**1,316** were rejected as false candidates. These are counts
of fragments with no accepted pair, not counts of individual prepositions;
a sentence containing a valid pair can also contain rejected particle-like words.

Five examples:

| Topic / level | Example | Reason for rejection |
|---|---|---|
| `alkoholverbot` A2 | “… auf den Bahnsteigen, an den Eingängen …” | `auf` and `an` introduce noun phrases; neither belongs to `gilt`. |
| `herbstfeste` A2 | “Es soll aus dem Jahr 852 kommen.” | `aus dem Jahr 852` is a prepositional phrase; this is not `auskommen`. |
| `alkoholverbot` B1 | “Das Feierabendbier am Gleis war vorbei …” | Predicative adverb with `war`, not a detached verb prefix. |
| `fuehrerschein` A1 | “Dann bleibt die Karte zu Hause.” | `zu Hause` is a location phrase, not `zubleiben`. |
| `kindergeld` B2 | “… brachte sie dazu, sich … an den Computer zu setzen.” | Causative `jemanden dazu bringen`, plus infinitive `zu`; no detached `zubringen` or `zusetzen`. |

## Seven pairs that the schema cannot represent

The exact required split is `re.split(r"(?<=[.!?:]) ", paragraph.replace("*", ""))`.
Dates, ordinal numbers and `Dr.` can split a grammatical sentence into several
fragments. These pairs were identified but **not inserted with invalid indices**:

| Topic | Level | Paragraph | Verb fragment → particle fragment | Pair |
|---|---|---:|---|---|
| `herbstfeste` | A2 | 1 | s=0 → s=2 | `fand … statt` (`stattfinden`), split at `12.` and `19.` |
| `herbstfeste` | C1 | 2 | s=0 → s=2 | `lud … ein` (`einladen`), split at `16.` and `17.` |
| `fuenfzigpluseins` | B2 | 0 | s=0 → s=1 | `kamen … zusammen` (`zusammenkommen`), split at `2.` |
| `hausarzt` | B2 | 0 | s=1 → s=2 | `rief … an` (`anrufen`), split at `Dr.` |
| `hausarzt` | C1 | 0 | s=3 → s=4 | `rief … an` (`anrufen`), split at `Dr.` |
| `urlaub` | B1 | 2 | s=1 → s=3 | `trug … ein` (`eintragen`), split at `17.` and `28.` |
| `urlaub` | B2 | 2 | s=1 → s=3 | `trug … ein` (`eintragen`), split at `17.` and `28.` |

All indices above are zero-based. Supporting these seven needs a schema extension
for separate verb/particle sentence indices, or a coordinated change to the
consumer's splitter. Neither change is part of this task.

## Uncertainties and consumer limitations

- `fehlerkultur` B1 p=1 s=1 says `rief eine kurze Besprechung ein`.
  The annotation preserves the apparent lemma `einrufen`. The usual wording here
  is `berief … ein` / `einberufen`; a teacher should confirm or correct the source.
  It was not silently normalized to `einberufen`.
- Productive directional compounds such as `darauflegen`, `danebenlegen`,
  `darüberlegen`, `dahinterstellen` and `daruntersetzen` are included with literal
  contextual glosses. Adverb/verb spelling can depend on stress; the written
  source cannot settle every such boundary. Duden explicitly lists
  [darauflegen](https://www.duden.de/rechtschreibung/darauflegen) and explains the
  [stress-dependent compound spelling](https://www.duden.de/rechtschreibung/darauf).
  Pure noun-phrase modifiers (e.g. `auf eine freie Fläche daneben`) and
  prepositional complements (`sich daran halten`) were not paired.
- `verlorengehen` is included even where the source writes `verloren geht`;
  [Duden allows both infinitive spellings](https://www.duden.de/rechtschreibung/verloren_Partizip_von_verlieren).
  `zugrunde liegen` and `zustande kommen` retain their conventional multiword
  lemmas. `kennenlernen` is included; ordinary two-verb constructions such as
  `spazieren gehen` are outside the detached-prefix inventory.
- `fahrrad` C1 p=2 s=2 has two occurrences of `stehe`; the `freistehen` record
  carries `verbIndex: 1`. The checker also enforces this rule for future records.
- Some particles recur as articles or prepositions in the same sentence.
  The requested schema provides `verbIndex` but no `particleIndex`. In particular,
  `gehaltsabrechnung` C1 contains both `fügte … hinzu` and `komme … hinzu`, and
  `nebenkosten` C1 contains both `stand … aus` and `schöpften … aus` in one
  fragment. A consumer must not blindly associate every matching particle with
  every record. Adding a particle occurrence index would make this unambiguous.
- Ellipsis is retained: one `stellt` governs both `vor` and `zurück` in
  `winterzeit` B1, one `geht` both `hoch` and `runter` in `sparkasse` A1, and
  one `legte` both `daneben` and `darüber` in `supermarkt` C1. These need two
  records for the shared verb token, not a fabricated second `verbIndex`.
- The six-language glosses received an agent review, not native-speaker review.
  Albanian idiomatic glosses (`aufsitzen`, `sich anbieten`, `freistehen`) and
  figurative Arabic/Persian glosses (`sich niederschlagen`, `ummünzen`,
  `aufgeben` in `Rätsel aufgeben`) merit particular attention in language QA.

## Validation and file scope

- `python3 check_trennbar.py` passes for all 1,144 records: exact whole-word,
  case-sensitive verb and particle matches, paragraph/sentence bounds,
  duplicate detection, repeated verb indices, required language fields and
  per-topic translation consistency.
- Temporary negative fixtures confirmed rejection of missing/substring-only words,
  missing translations, invalid/bool/out-of-range indices, omitted or invalid
  repeated-verb indices, duplicate records, inconsistent translations and pairs
  split by `Dr.`. Valid fronted-particle and repeated-verb fixtures pass;
  the CLI returns nonzero on invalid data.
- `python3 build_lesen.py website` succeeds: 101 topics / 505 texts.
- No topic file or dictionary was edited by this task. A comparison with the
  initial snapshot confirmed that every `absaetze` sentence remained unchanged.
  Six input files changed elsewhere during the task (five topic files and the
  dictionary); those changes did not alter the reviewed paragraph sentences.
- No audio was generated and no commit was made. Only the two requested root
  files and this report were authored; the required build regenerated its page.
