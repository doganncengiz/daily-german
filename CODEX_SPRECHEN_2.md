# Codex task: second read of the new translations and the example talks

Read `AGENTS.md` first (schema of `sprechen_themen.json` is under "Data
schemas"). This task concerns that one file only. It feeds
`website/sprechen-b2.html` via `build_sprechen.py`.

## Background

The class sits the Deutsch-Test für den Beruf B2 in January 2027.
`sprechen_themen.json` is the phrase bank for Sprechen Teil 1A. You reviewed
its German, English and Turkish on 2026-11-30. Two things were added after
your review and nobody has checked them:

1. **Translations into Albanian (`sq`), Ukrainian (`uk`), Arabic (`ar`) and
   Persian (`fa`)** for all 214 phrases and 81 vocabulary entries, written by
   Claude on 2026-12-01. Students whose first language is one of these read
   the translation to understand the German sentence they memorise.
2. **`beispiele`**: two model talks per topic (16 in total, German only).
   Text between `*asterisks*` is a phrase from the bank; the rest is the
   speaker's own content.

## What to do

Edit `sprechen_themen.json` in place. Fix what is wrong; leave what is fine.

### A. Translations (`sq`, `uk`, `ar`, `fa`)

- Meaning must match `de` (use `en`/`tr` only as a help). Fix mistranslations,
  wrong register (German "Sie" is formal-polite), unnatural wording,
  Russianisms in Ukrainian, non-standard spelling.
- Every translation must keep exactly as many `…` as `de`, each where the
  filler belongs in that language. Known weak spots the translators flagged:
  - "… zu …" infinitive frames (search `de` for `… zu …`): in all four
    languages the two gaps ended up adjacent (`… …`). Find a wording that
    separates them if one exists.
  - "… Jahre lang": the fixed plural noun does not agree with every number.
  - "Im Vergleich zu … ist …", "Je …, desto …", "…branche".
  - Terms with no fixed equivalent: Initiativbewerbung, Agentur für Arbeit,
    Zeugnis, Alleinstellungsmerkmal, Gewerbe anmelden, Gleitzeit,
    Umschulung, flache Hierarchien, Konzern, Wertschätzung. Check the chosen
    rendering is one a learner from that country would understand, and that
    the same term is rendered the same way in phrase and vocabulary.
- Vocabulary entries translate the meaning only (no German grammar info).
- `ar` and `fa`: no directional control characters, no prefix glued to a gap.
- Do not touch `de`, `en`, `tr` in this pass unless you find a plain error.

### B. Example talks (`beispiele`)

- German correctness: case, endings, verb position, prepositions, commas.
- Level and tone: natural spoken B2, not essay style.
- Each text in `*asterisks*` should still be a phrase (or the fixed part of a
  frame) that exists in that topic's `gruppen` or in `allgemein`. If a talk
  marks something that is not in the bank, either unmark it or reword it to
  the bank's phrase. Keep asterisks balanced.
- Keep each talk's persona, section titles and rough length (125–170 words).

## Do not change

- `aufgabe` texts (quoted from telc's official Übungstest 1), topic numbers,
  order, `kurz`, the schema, or any file other than `sprechen_themen.json`.

## When you are done

1. Run `python3 build_sprechen.py website` and confirm it succeeds. Check
   with a short script that every `sq/uk/ar/fa` value is non-empty and has
   the same number of `…` as its `de`.
2. Do not commit.
3. End with a change list: per language, the phrase's German, old → new
   translation, and a one-line reason; then the example-talk edits per
   topic. Say how many entries you actually read per language. Name
   anything you were unsure about and left alone.
