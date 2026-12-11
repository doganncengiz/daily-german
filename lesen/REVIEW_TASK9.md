# Task 9 — Dictionary coverage for titles and quizzes

Completed 2026-12-10.

## Deliverables

- Extended `lesen_woerter.py` with `--all` and `--tsv-all LEVEL`.
- Added **1,037 entries**, each with `lemma` and all six translations, to `lesen_woerterbuch_neu.json` (**6,222 translation fields**).
- Left `lesen_woerterbuch.json` and all 101 topic JSON files unchanged. The additions are **not merged**; Claude can merge them after review.

The new TSV columns are `form`, `text level`, `example`, separated by tabs. Examples retain the complete title, question or answer option. Paragraph examples retain the existing sentence split. `--tsv-all` includes all fields without requiring a separate `--all`. The tokenizer and exact-form-first/lowercase-initial fallback are unchanged.

| Lowest level reported by the checker | New entries |
|---|---:|
| A1 | 83 |
| A2 | 92 |
| B1 | 189 |
| B2 | 303 |
| C1 | 370 |
| **Total** | **1,037** |

There were 1,046 unresolved written forms before case deduplication. Nine sentence-initial variants are covered by the corresponding lowercase addition. The corpus contains 11,589 distinct written forms across paragraphs, titles and quizzes. The original dictionary has 9,807 entries; the temporary merged copy had 10,844.

## Context and entry decisions

Read the missing forms with their examples, checked reused translations in all six languages, and checked additional occurrences for changes of meaning. In particular:

- `aufbringt` concerns **time**, not just raising money; `fälliger` describes a due appointment, not a payment.
- `belegter` means substantiated; `gedeckt` means covered by insurance; `Krone` is a dental crown; `Mitnahmemöglichkeit` concerns additional baggage.
- `bereitet`, `erkennt`, `springt`, `lieh`, `merkt`, `riss`, `schaltet`, `kreuzte` and `wägen` retain the base verb and add the relevant combined-verb hint. Task 10's sentence-level verb/particle records are not part of this task.
- Participial adjectives such as `beobachteten`, `bereitgestellten`, `bewilligten`, `erzielten` and `korrigierten` have adjectival translations. `verdoppelt`/`verdoppelte` cover both transitive and reflexive uses.
- `Auslagern` occurs both as an initial infinitive and as a nominalized infinitive; its entry includes both. Existing uppercase noun entries remain protected by exact lookup.
- Natural plurals include `die Schulunterlagen (Pl.)`, `die Vertragsbedingungen (Pl.)`, `die Versandkosten (Pl.)` and `die Übersetzungskosten (Pl.)`.
- `Oidn` retains the full name **die Oide Wiesn**. The unchanged tokenizer reads `C1` as `C`; that entry explains the **C1 language level**. `P` explains the parking sign.
- `Glasn` is retained as the exact erroneous source form, with lemma `das Glas` and a typo note in every translation. Fixing the source later would make that entry unnecessary.
- False answer options were translated as written, not made factually true.

## Translation uncertainties and review priorities

These are usable drafted translations, not native-speaker certification. The following forms deserve a further language review; none has been left blank.

| Language | Forms and remaining judgement calls |
|---|---|
| English (`en`) | `Papierarbeiten`: the sewing-course distractor most likely means paper crafts; paperwork is also supplied. `Behördenversand`: the compound is imprecise about sending authority versus recipient; the gloss follows the option's direct official delivery. `Feiertagsglück` and `Heimatgericht` require explanatory phrases rather than standard single-word equivalents. |
| Turkish (`tr`) | `Fahrzeugbrief`, `Wohnberechtigungsschein`, `Ausgleichsmaßnahme`: explanatory translations describe the German documents/procedure, rather than asserting identical Turkish institutions. `Behördenversand` retains the source's ambiguity. |
| Albanian (`sq`) | `Kulturlandschaft`, `Feiertagsglück`, `Empathie-Deutung`, `Eignungsnachweise`, `Wohnberechtigungsschein`: the descriptive meanings are supplied, but a native editor should check concision and idiom. `Fichten`/`Tannen`: common tree names overlap; the botanical distinction is made explicit for `Fichten`. Weather expressions `bie shi` and `bie borë` necessarily remain impersonal rather than artificial first-person forms. |
| Ukrainian (`uk`) | `Fahrzeugbrief`, `Ausgleichsmaßnahme`, `Übernahmekosten`: explanatory renderings avoid implying an exact Ukrainian administrative equivalent. `Taschensuche` refers to finding/getting hold of the shopping bag, not a search of someone's belongings. |
| Arabic (`ar`) | `Fichten`/`Tannen`: tree terminology varies; used `التنوب` versus `الشوح`. `Gabenbringer`, `Kulturlandschaft`, `Behördenversand`, `Pfandguthaben`: meaning is explained, but terminology/naturalness merits native review. |
| Persian (`fa`) | `Fichten`/`Tannen`: used `نوئل` versus `نراد`, avoiding the misleading generic `صنوبر`. `Kulturlandschaft`, `Pfandguthaben`, `Ausgleichsmaßnahme`, `Übernahmekosten`: descriptive renderings should receive a native fluency check. |

A targeted dictionary check supports the Albanian `bredh i kuq`/`Picea` usage, though common names overlap: [Albanian Academy dictionary](https://www.fjalori.online/?mode=exact&search=bredhi). The Persian fir translation `نراد` is supported by [PONS](https://en.pons.com/translate/german-persian/Tanne), and Arabic `شوح` by [Langenscheidt](https://de.langenscheidt.com/deutsch-arabisch/tanne). These checks concern these terms only, not independent validation of all translations.

## German source findings — no topic files changed

Question and option numbers below are **one-based**.

| File / level / location | Existing wording | Finding / proposed wording |
|---|---|---|
| `frei_pfand.json`, B2, question 2, option 2 | `Sie zahlen für Weinflasche aus Glasn ein niedrigeres Pfand.` | Definite error: missing article/plural ending and `Glasn` typo. Use `Sie zahlen für eine Weinflasche aus Glas ein niedrigeres Pfand.` Preserve its role as a false option. |
| `frei_einladung.json`, B2, question 2 | `Welche Haltung nimmt Navid gegenüber Evas Wunsch zum Schuheausziehen ein?` | Understandable but awkward. Prefer `Wie reagiert Navid auf Evas Bitte, die Schuhe auszuziehen?` |
| `frei_einladung.json`, B2, question 1, option 2 | `Die konkrete Schätzung ersetzt die Fahrt; weitere Nachrichten würden den Bus verspäten.` | `den Bus verspäten` is unnatural here; `die Fahrt verzögern` is clearer. The option's odd causal claim is a distractor, not a factual correction to make in the dictionary. |
| `frei_kleingarten.json`, C1, question 3, option 2 | `Sie wollte nach ersten Erfahrungen weiterentscheiden.` | Stilted compound. Prefer `Sie wollte nach ersten Erfahrungen weitere Entscheidungen treffen.` |
| `frei_uebergabe.json`, A2, question 2 | `Womit verglich Luan die Zählerzahlen?` | Not a grammatical error, but `Zählerstände` is more precise and matches the paragraph. |
| `frei_fuehrungszeugnis.json`, B2, question 3, option 1 | `Sie wartet auf den direkten Behördenversand an die Leitung und bringt nur ihren Dienstplan mit.` | `Behördenversand` is unnecessarily opaque. `Sie wartet darauf, dass die Behörde das Zeugnis direkt an die Leitung schickt …` makes the intended wrong assumption clearer. |

## Validation

All checks passed:

1. New JSON has exactly 1,037 unique keys, no overlap with the original dictionary, the seven required nonempty string fields, and Arabic/Persian comma separators.
2. Original default summary and `--tsv A1/A2/B1/B2/C1` outputs match the pre-change script **byte for byte**.
3. All 1,037 `--tsv-all` rows have three columns, the requested level, and an example containing the form.
4. A temporary copy of the dictionary plus the additions produced:

   ```text
   10844 entries; 11589 forms in all fields; 0 unresolved
     first seen in A1: 0 unresolved
     first seen in A2: 0 unresolved
     first seen in B1: 0 unresolved
     first seen in B2: 0 unresolved
     first seen in C1: 0 unresolved
   ```

5. Independently called `resolve` for **every** collected form against that merged copy, bypassing the report's case-deduplication filter: all resolved. Every merged `--tsv-all` level was empty. The temporary merged directory was removed.
6. Synthetic collector checks covered each added field, lowest-level selection, marked words, hyphens, digits, and exact-first/case-fallback lookup.
7. SHA-256 comparisons confirmed that the master dictionary and all 101 topic JSON files were unchanged.
8. `python3 build_lesen.py website` succeeded: **101 topics, 505 texts, 303 with existing audio**.

No audio was generated and no commit was made. Running `--all` against the repository's original dictionary still reports the 1,037 additions until Claude merges the new file; this is intentional.
