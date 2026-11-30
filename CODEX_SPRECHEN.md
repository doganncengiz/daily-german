# Codex task: review the B2 speaking phrase bank

Read `AGENTS.md` first. This task concerns one file only:
`sprechen_themen.json` (schema under "Data schemas" in `AGENTS.md`). It feeds
`website/sprechen-b2.html` via `build_sprechen.py`.

## Background

The class sits the **Deutsch-Test für den Beruf B2** in January 2027. In
Sprechen Teil 1A each candidate gets two of eight fixed work topics, picks
one, and speaks freely for about two minutes with no preparation time. In
Teil 1B the examiner asks follow-up questions; in Teil 1C the partner
explains one point of what was said.

`sprechen_themen.json` is the phrase bank students read before they write
their own talks. Claude wrote all of it in one pass on 2026-11-28. Nobody
else has checked it. You are the second reader.

## What to do

Edit `sprechen_themen.json` in place. Work through every entry and fix what
is wrong; leave what is fine untouched.

1. **German correctness.** Article, case, preposition, verb position,
   separable verbs, adjective endings, comma rules. A student will memorise
   these sentences, so one wrong ending is a real cost.
2. **Naturalness.** Each phrase should be something a competent speaker
   would actually say aloud in an exam at B2. Rewrite anything stiff,
   bookish, translated-sounding, or above the level (C1 essay style).
3. **The `fehler` entries.** Check three things for each: the "falsch"
   sentence is a mistake learners really make, the "richtig" sentence is
   correct, and the German reason in the third slot is accurate. Two to
   look at closely:
   - topic 2: the Lohn / Gehalt distinction as stated;
   - topic 6: the claim that "Interview" is used rather for press and media.
     If that is too strong for current usage, replace the entry with a
     clearer mistake.
4. **Translations.** English and Turkish must mean the same as the German
   and keep the `…` gap in a sensible place. Turkish suffixes after a gap
   (`…'da`, `…'nın`) are placeholders; make them read naturally.
5. **Coverage.** For each topic, check that every hint point in brackets
   in `aufgabe` has a group and that the group gives enough to speak about
   it for 25–30 seconds. Add up to two phrases per group where it is thin.
   Do not add new groups, and do not exceed six phrases in a group.
6. **Variety.** Across one topic the phrases should not all share one
   sentence pattern. Where they do, vary a few (Relativsatz, Passiv,
   Konjunktiv II, zweiteilige Konnektoren, Nomen-Verb-Verbindungen).

## Do not change

- The `aufgabe` texts. They are quoted from telc's official Übungstest 1.
- The schema: phrases and vocabulary stay `[German, English, Turkish]`
  triples; `fehler` stays `[falsch, richtig, German reason]`.
- Topic numbers, order, and `kurz` labels.
- Any file other than `sprechen_themen.json`. In particular, do not touch
  `website/`, `build_sprechen.py`, `vocab.json`, or the lesson files.

## When you are done

1. Run `python3 -c "import json;json.load(open('sprechen_themen.json',encoding='utf-8'))"`
   and `python3 build_sprechen.py website` and confirm both succeed.
2. Do not commit.
3. End with a change list, grouped by topic (and "allgemein"): for every
   edit, the old German, the new German, and a one-line reason. List added
   phrases separately. If you checked a topic and changed nothing, say so.
   Name anything you were unsure about and left alone.
