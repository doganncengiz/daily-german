# Codex tasks for "Lesen A1–C1"

Read `AGENTS.md` first (the reader's file format is under "Data schemas",
`lesen/*.json`). These tasks only add and edit files in `lesen/`. They feed
`website/lesen.html` via `build_lesen.py` and, later, the mobile app
described in `app/AGENTS.md`.

Tasks 1–9 are finished (2026-12-07 to 2026-12-10; Task 9's entries are
merged into `lesen_woerterbuch.json` and the source fixes from its report
are applied). Task 10 is finished (1,144 records); its follow-up is
`app/CODEX_APP.md` Task 3. Do only the task the user names.

## Background

"Lesen A1–C1" is a graded reader modelled on the app Readle: one topic, told
five times, once per level A1, A2, B1, B2 and C1. A student reads the level
that feels easy, then moves one step up; the content is already familiar, so
only the language gets harder. Each text has five tappable vocabulary words
and three multiple-choice questions.

The reader is for people who live in Germany or plan to. On 2026-12-07 it
has 37 topics (185 texts): 34 retell one of our daily lessons from October
to December 2026 (`<lesson date>_<id>.json`), three are older free topics
(`frei_*.json`). All were written by Claude. Nobody has reviewed them.

## Task 1: write four everyday-life topics

These are "evergreen" topics: no source lesson, so no `datum` and no
`artikel`, and the files are named `frei_<id>.json`.

| File | `id` | Topic | `bereich` |
|---|---|---|---|
| `lesen/frei_anmeldung.json` | `anmeldung` | Die Anmeldung: Termin im Bürgeramt nach dem Umzug | Ämter und Papiere |
| `lesen/frei_rundfunkbeitrag.json` | `rundfunkbeitrag` | Der Rundfunkbeitrag: der Brief, den jeder Haushalt bekommt | Ämter und Papiere |
| `lesen/frei_krankmeldung.json` | `krankmeldung` | Krank und Arbeit: die Krankmeldung beim Arbeitgeber | Arbeit und Geld |
| `lesen/frei_fahrkarte.json` | `fahrkarte` | Fahrkarte kaufen und entwerten in Bus und Bahn | Unterwegs |

Use `lesen/2026-12-01_ummelden.json` and `lesen/frei_oktopus.json` as the
pattern for the schema. Follow "Rules for each topic" below, plus:

- Tell each topic through a person in a concrete situation, not as a list of
  regulations.
- State only rules you are sure of and that are stable. Avoid exact fees,
  fines and amounts; where a number is essential, write "Stand 2026" or
  describe it without the number. Where details differ between cities or
  employers, say so.
- No opinion on whether a rule is fair, and no commentary at the end of the
  C1 text.

## Task 2: review the 37 existing topics

Edit the files in place. Fix what is wrong; leave what is fine. Work month
by month (October, November, December, then `frei_*`) and run the check
after each month. Look for:

- **Level.** A1 and A2 texts that are too hard are the usual failure. C1
  texts should not end with the writer's own opinion; several November
  topics do (Bahn, Weihnachtsmarkt, 50+1, Fahrplan, Allerheiligen,
  Martinstag). Cut or neutralise those sentences and keep the length in
  range.
- **German.** Grammar, idiom, register.
- **Facts.** For dated topics compare with the source lesson,
  `lektionen/German_Lesson_<datum>.html`; for weekend lessons the `artikel`
  field names the article. Remove anything not supported by the lesson
  unless it is timeless background you are sure of.
- **Questions.** Exactly one option is correct from the text alone.
- **Translations** in `en`, `tr`, `sq`, `uk`, `ar`, `fa`: the meaning the
  word has in this text. The rarer B2 and C1 words are the most likely to be
  wrong.

Do not rewrite a text for style alone, and do not change `id`, `datum`,
`artikel`, `bereich` or file names.

## Task 3: fact-check the everyday-life topics

On 2026-12-08 Claude wrote 29 more everyday-life topics, so there are now 33
`lesen/frei_*.json` files about life in Germany (all except `frei_gaehnen`,
`frei_gummibaer` and `frei_oktopus`). They have no source lesson; the facts
come from the writer's general knowledge. People will rely on them for real
appointments and paperwork, so this task is about **facts first**.

For each of the 33 files, in all five levels:

- **Check every rule, procedure and number against an official or primary
  source** (the responsible authority's own website, the law, the transport
  company's or insurer's own pages). Where the text is wrong, correct it.
  Where a rule changed recently or differs by Bundesland, city, insurer or
  employer, make the text say so. Where you cannot confirm a claim, soften
  it or remove it.
- These claims were flagged as uncertain by their writers; check them in
  particular:
  - `integrationskurs`: who may take part voluntarily in 2026, who issues
    the Berechtigungsschein, the cost contribution.
  - `aufenthaltstitel`: the document list, the Fiktionsbescheinigung and
    travel, whether the old card is taken at pick-up.
  - `hausarzt`: whether a referral is required or only usual (a
    GP-first rule may have come into force), paper or electronic referral.
  - `umschreiben`: the six-month limit, which countries need tests, the
    document list (first-aid certificate).
  - `fahrgastrechte`: the 25 % / 50 % compensation at 60 / 120 minutes, the
    claim deadline, exceptions.
  - `pfand`: 25 Cent single-use deposit, which shops must take back what.
  - `einbuergerungstest`: 33 questions, 3 about the Bundesland, 60 minutes,
    17 correct to pass.
  - `mietvertrag` and `nebenkosten`: deposit of at most three Kaltmieten in
    three instalments, three months' notice in writing, the twelve-month
    periods for the statement and for objections.
  - `kindergeld`: who signs, the documents, retroactive payment.
  - `krankenkasse`: who registers whom, co-payments.
  - `steuerid`: how a lost ID is re-sent, withholding without an ID.
  - `sonntag`, `apotheke`, `ruhezeiten`, `muelltrennung`: rules that differ
    by Bundesland, city or house must be presented as such.
  - `kita`, `schulsystem`: legal entitlement to a place, measles proof,
    length of Grundschule, the school-entry examination.
- Keep a number only if you confirmed it.
- Then the usual checks from Task 2: level (A1 and A2 really easy), German,
  questions with exactly one correct answer, translations. The Albanian
  (`sq`) entries and the B2/C1 legal terms are the most likely to be wrong.

Keep the texts readable while you correct them. In Task 2 the review left
empty, over-cautious filler sentences in many C1 texts, and eight sentences
referred to "die Lektion"; both had to be cleaned up afterwards. See the
rule "The text stands on its own" below: when you remove a claim, put a
concrete detail of the person's situation in its place, and state a caveat
once, not after every sentence.

Do not change `id`, `bereich`, file names, the person or the storyline.
Work in batches by `bereich` and run the check after each. Write the report
as `lesen/REVIEW_TASK3.md`, with the source you used for each corrected or
confirmed claim.

## Task 4: write fourteen more everyday-life topics

The areas `Gesundheit und Alltag`, `Freizeit und Sport`, `Familie und
Lernen` and `Wohnen` have the fewest topics. Write these new files; do not
edit any existing file in `lesen/` (Claude is checking them at the same
time).

| File | Topic | `bereich` |
|---|---|---|
| `frei_zahnarzt.json` | Beim Zahnarzt: Termin, Kontrolle, Bonusheft | Gesundheit und Alltag |
| `frei_supermarkt.json` | An der Supermarktkasse: schnell einpacken, Karte oder bar, Pfandbon | Gesundheit und Alltag |
| `frei_paket.json` | Das Paket war nicht da: Benachrichtigung, Abholung in Filiale oder Packstation | Gesundheit und Alltag |
| `frei_handyvertrag.json` | Handyvertrag: Laufzeit, Kündigung, Prepaid als Alternative | Gesundheit und Alltag |
| `frei_elternabend.json` | Der Elternabend in der Schule | Familie und Lernen |
| `frei_bibliothek.json` | Die Stadtbibliothek: Ausweis, Ausleihe, Lernort | Familie und Lernen |
| `frei_volkshochschule.json` | Ein Kurs an der Volkshochschule | Familie und Lernen |
| `frei_sportverein.json` | Mitglied im Sportverein werden | Freizeit und Sport |
| `frei_schwimmbad.json` | Schwimmkurs und Seepferdchen | Freizeit und Sport |
| `frei_kleingarten.json` | Der Kleingarten: Warteliste, Verein, Regeln | Freizeit und Sport |
| `frei_flohmarkt.json` | Auf dem Flohmarkt kaufen und verkaufen | Freizeit und Sport |
| `frei_strom.json` | Strom anmelden: Zählerstand, Grundversorger, Anbieterwechsel | Wohnen |
| `frei_uebergabe.json` | Die Wohnungsübergabe: Protokoll, Schlüssel, Zählerstände | Wohnen |
| `frei_nachsendeauftrag.json` | Umzug: Nachsendeauftrag und Adressänderungen | Wohnen |

The `id` is the file name without `frei_` and `.json`. Use
`lesen/frei_pfand.json` as the pattern, including the top-level field
`"stand": "2026-12"` (the month the facts were checked). Follow "Rules for
each topic" and the three extra rules of Task 1, plus:

- Check each rule against an official or primary source before you write
  it, as in Task 3. Present what differs by city, provider, club or
  contract as this person's case, not as a national rule.
- **Never write "(Stand 2026)" in a text or a question.** The `stand` field
  carries the date. Task 3 put the phrase after 78 sentences, even after
  "elf Ziffern"; all were removed.
- Write as a magazine would: a person, a place, a small problem, how it is
  solved. No sentence that only qualifies the one before it.

Report as `lesen/REVIEW_TASK4.md`: per file the word counts, the sources for
the rules, and anything you could not confirm.

## Task 5: check the word dictionary

`lesen_woerterbuch.json` (repository root) is the app's dictionary for "tap
any word": about 8,900 word forms exactly as they appear in the texts, each
with `lemma` (dictionary form) and translations `en`, `tr`, `sq`, `uk`,
`ar`, `fa`. Claude subagents wrote it from one example sentence per form;
only small samples have been read. `python3 lesen_woerter.py --tsv <level>`
shows how forms and example sentences are collected.

**Do not edit `lesen_woerterbuch.json`** (Claude is still merging into it).
Write corrections to a new file `lesen_woerterbuch_korrekturen.json`:

```json
{"Überweisung": {"sq": "udhëzim (te specialisti)"}, "falle": {"lemma": "fallen", "en": "fall"}}
```

Only the fields you change, keyed by the form exactly as in the dictionary.

Check, in this order:

1. **Albanian (`sq`), all entries.** The writers named it their weakest
   language: wrong or invented words, Italian or Serbian words in place of
   Albanian ones, verbs not in the first person singular present, missing
   `ë`/`ç`. Standard Albanian.
2. **Legal and administrative terms in all six languages**: every entry
   whose lemma is a compound about offices, contracts, insurance, tax,
   residence or tenancy (`Rechtsbehelfsbelehrung`, `Fiktionsbescheinigung`,
   `Kündigungsverzicht`, `Kaltmiete`, `Zuzahlung` ...). The translation must
   say what the thing is; a short explanation is better than a literal
   calque.
3. **Lemma errors**: wrong article or gender, plural given as lemma, a verb
   form attached to the wrong verb (`gelangen` → `gelingen` or `gelangen`
   depends on the sentence), participles, fragments of hyphenated words
   (`Arbeits`, `Seh`, `Geburts`).
4. **Forms with two everyday meanings** (`Bank`, `Kasse`, `Land`, `Leitung`,
   `Schloss`, `Titel`, `Überweisung`, `Band`): the translation should give
   both, the one used in our texts first.
5. **300 random entries per language** for `tr`, `uk`, `ar`, `fa` and `en`
   (the same 300 forms are fine): right meaning, citation form, natural
   wording.

Rules the entries follow (keep them): nouns with article in the nominative
singular; verbs in the infinitive; a finite verb whose prefix stands
detached (`ruft … an`) has the base verb as lemma and reads
`call; (anrufen) phone`; prepositions keep their general meaning; proper
names are given in each language's usual spelling or script; a
fragment of a multi-word name (`Christi` in `Christi Himmelfahrt`, `Buß-`
in `Buß- und Bettag`) keeps the whole name as lemma and meaning; Arabic and
Persian separate alternatives with `،`.

Report as `lesen/REVIEW_TASK5.md`: how many entries you read per check, how
many you corrected per language, the twenty most serious errors with old
and new value, and what you could not judge.

## Task 6: write fifteen more everyday-life topics

Same rules as Task 4 (new files only, `"stand": "2026-12"`, official
sources, never "(Stand 2026)" in a text, report as
`lesen/REVIEW_TASK6.md`). This brings the reader to 100 topics. Before you
start, list the existing `id`s and skip any topic that already exists.

| File | Topic | `bereich` |
|---|---|---|
| `frei_parken.json` | Parken in der Stadt: Parkschein, Parkscheibe, Anwohnerparken | Unterwegs |
| `frei_hauptuntersuchung.json` | Das Auto muss zum TÜV: die Hauptuntersuchung | Unterwegs |
| `frei_escooter.json` | Mit dem E-Scooter fahren: was erlaubt ist | Unterwegs |
| `frei_fernbus.json` | Mit dem Fernbus reisen: Buchung, Gepäck, Verspätung | Unterwegs |
| `frei_steuererklaerung.json` | Die erste Steuererklärung als Arbeitnehmer | Ämter und Papiere |
| `frei_wohngeld.json` | Wohngeld beantragen | Ämter und Papiere |
| `frei_beglaubigung.json` | Beglaubigte Kopien und Übersetzungen | Ämter und Papiere |
| `frei_fuehrungszeugnis.json` | Das Führungszeugnis für den neuen Job | Ämter und Papiere |
| `frei_anerkennung.json` | Den ausländischen Berufsabschluss anerkennen lassen | Arbeit und Geld |
| `frei_minijob.json` | Der Minijob: was anders ist als bei einer normalen Stelle | Arbeit und Geld |
| `frei_arbeitszeugnis.json` | Das Arbeitszeugnis und seine Sprache | Arbeit und Geld |
| `frei_arbeitslos.json` | Nach der Kündigung: arbeitsuchend und arbeitslos melden | Arbeit und Geld |
| `frei_haftpflicht.json` | Die private Haftpflichtversicherung | Gesundheit und Alltag |
| `frei_geburtstag.json` | Geburtstag in Deutschland: gratulieren, einladen, Kuchen im Büro | Feste und Bräuche |
| `frei_einladung.json` | Zum Essen eingeladen: Pünktlichkeit, Gastgeschenk, Schuhe aus? | Feste und Bräuche |

The no-politics rule still holds: `steuererklaerung`, `wohngeld`, `minijob`
and `arbeitslos` describe what one person does and which office helps, not
whether rates or laws are right, and no amounts that change every year.

## Task 7: level-specific questions for the fifteen Task 6 topics

The fifteen topics from Task 6 (`frei_parken`, `frei_hauptuntersuchung`,
`frei_escooter`, `frei_fernbus`, `frei_steuererklaerung`, `frei_wohngeld`,
`frei_beglaubigung`, `frei_fuehrungszeugnis`, `frei_anerkennung`,
`frei_minijob`, `frei_arbeitszeugnis`, `frei_arbeitslos`,
`frei_haftpflicht`, `frei_geburtstag`, `frei_einladung`) use the same three
questions at all five levels. A C1 reader is asked "Wo beginnt Leyla ihren
Minijob?" after a 290-word text. The other 86 topics ask different
questions per level; `frei_zahnarzt.json` is a good model.

Rewrite the `fragen` of **A2, B1, B2 and C1** in these fifteen files. Keep
the A1 questions.

- Each level asks about what that level's text adds: A2 about a reason or
  an order of events; B1 about a condition or a consequence; B2 and C1
  about a distinction the text draws, a rule and its limit, or what a
  person concluded and why. A question that the A1 text could already
  answer does not belong at B1 or above.
- The question and its options use the grammar and vocabulary of that
  level. No option may be answerable only with knowledge from outside the
  text.
- Within one topic no two levels share a question.
- Exactly one option is clearly correct from that level's text alone; wrong
  options are plausible, about the same length as the right one, and not
  arguable. Across each file the correct position (`c`) is spread evenly
  over 0, 1 and 2.
- Change nothing else: not `absaetze`, not `woerter`, not the top-level
  fields, and no other file in `lesen/`.

Finish with `python3 build_lesen.py website` and a script that confirms: in
each of the fifteen files the five levels have fifteen distinct question
texts, and `absaetze` and `woerter` are byte-identical to before. Report in
`lesen/REVIEW_TASK7.md`: per file, one line per level naming what the three
new questions test, and any question you were unsure is unambiguous.

## Task 8: check the 918 new dictionary entries

On 2026-12-09 Claude subagents added 918 word forms to
`lesen_woerterbuch.json` for the sixteen newest topics. Nobody has checked
them. The forms, each with one example sentence, are listed in
`lesen_woerterbuch_task8.tsv` (repository root).

Check **all 918 entries in all six languages**, with the same five checks
and the same entry rules as Task 5 (read that section). Two additions:

- Natural plural nouns keep a plural lemma (`die Möbel (Pl.)`,
  `die Antragsunterlagen (Pl.)`, `die Zahnschmerzen (Pl.)`); do not turn
  them into a rare singular.
- The writers named these as uncertain: Albanian for `duftet`, `Auslage`,
  `Lageralltag`, `Minijobberin`, `Minijobber`, `abzuarbeiten`,
  `Betriebserlaubnis`, `ausstand`, `stattfinde`, `mündete`,
  `Haushaltsmitglied`, `qualifizierten`; Ukrainian for `Minijob`,
  `Pflegefachperson`; Arabic and Persian for `lautet`, `mitlaufen`,
  `Kita-Träger`, `Registereinträge`, `Sachverhalt`; the Arabic and Ukrainian
  spelling of the names `Nadia` and `Navid`.

**Do not edit `lesen_woerterbuch.json`.** Write corrections to
`lesen_woerterbuch_korrekturen.json` in the Task 5 format (only changed
fields, keyed by the form). Report as `lesen/REVIEW_TASK8.md`: corrections
per language, the twenty most serious errors with old and new value, and
what you could not judge.

## Task 9: dictionary entries for titles, questions and options

In the app, words in titles, questions and answer options become tappable
like the text (`app/FEED.md`, decision 4). About 1,058 forms there are not
in `lesen_woerterbuch.json`.

1. Extend `lesen_woerter.py` with an option `--all` that also collects the
   words of `titel`, `fragen[].q` and `fragen[].o[]` (same `WORD` regex,
   same `resolve`), and `--tsv-all <level>` that prints the missing forms of
   all fields for that level with one example (the question or title where
   the form first appears, plus the question's text level). Without the
   options the script behaves as today.
2. Write entries for **every** missing form, following the entry rules in
   Task 5 and the plural rule in Task 8. Translate the meaning the form has
   in its question or title.
3. **Do not edit `lesen_woerterbuch.json`.** Write the new entries to
   `lesen_woerterbuch_neu.json` (same format as the dictionary: form →
   `{lemma, en, tr, sq, uk, ar, fa}`), keyed by the form exactly as it
   appears (sentence-initial capital only if the lower-case form is not also
   used). Claude merges it.
4. Check: merging your file into a copy of the dictionary in a temporary
   folder leaves `lesen_woerter.py --all` with 0 unresolved forms. Do not
   leave that copy in the repository.

Report as `lesen/REVIEW_TASK9.md`: number of entries, the forms you were
unsure of per language, and any question or option whose German you think
is wrong (do not change the topic files).

## Task 10: separable verbs

When a verb's prefix stands detached (`Die Bilanz fiel nüchterner aus`), a
tap on `fiel` today shows `fallen` with a hint, and a tap on `aus` shows the
preposition. The app should show the combined verb (`ausfallen`, "turn out")
on both parts. Do Task 9 first.

1. Find every detached-prefix verb in the `absaetze` of all 505 texts. A
   simple search finds about 550 sentences that end in a particle (`an`,
   `auf`, `aus`, `ein`, `mit`, `zu`, `zurück`, `vor`, `fest`, `weiter` …);
   also look before commas and in questions, and drop false hits
   (prepositions, `zu` + infinitive, adverbs like `vorbei` used alone).
   Read each sentence; do not decide by pattern alone.
2. Write `lesen_trennbar.json` (repository root):

   ```json
   {
     "wiesn": {
       "C1": [
         {"p": 1, "s": 3, "verb": "fiel", "particle": "aus",
          "lemma": "ausfallen",
          "en": "turn out", "tr": "sonuçlanmak", "sq": "…", "uk": "…",
          "ar": "…", "fa": "…"}
       ]
     }
   }
   ```

   `p` = paragraph index, `s` = sentence index inside the paragraph with
   the split rule of `lesen_woerter.py` (`(?<=[.!?:]) ` after removing
   `*`), `verb` and `particle` exactly as written in that sentence. If the
   verb form occurs twice in the sentence, add `"verbIndex"` (0-based
   occurrence). Optional `particleIndex` similarly selects the zero-based
   exact whole-word occurrence of `particle` across its **whole sentence**,
   including prepositions/articles and matches before the verb; without it,
   the particle must occur exactly once. Optional `particleS` gives the
   particle's sentence-fragment index (default `s`), always in paragraph `p`.
   This supports dates/abbreviations that split a pair. Particles may precede
   their verb. All indices are nonnegative integers, not booleans.

   If two records share a verb token, the first in file order owns it. Mark
   the later record with `"sharedVerb": true`: its particle alone forms the
   later feed `sep` group, carrying `sharedVerb: true` on that token. The
   earlier verb keeps its original group and dictionary meaning. A shared
   record requires an earlier owner; other token overlaps are invalid.
   `sharedVerb` defaults to false and must be boolean. For example,
   `geht hoch und runter` has `hochgehen` first, then `runtergehen` with
   `sharedVerb: true`. No cross-paragraph pair is permitted.

   Reflexive verbs keep `sich` in the lemma (`sich anmelden`).
   Translations give the meaning in this sentence; the same lemma within one
   topic gets the same translation.
3. Do not edit the topic files or the dictionary.
4. Check: a short script that, for every record, finds `verb` and
   `particle` in the stated sentence (and fails otherwise); include it as
   `check_trennbar.py`.

Report as `lesen/REVIEW_TASK10.md`: number of records per level, the
false hits you rejected (count and five examples), and cases you were
unsure of.

## Rules for each topic

- **Facts come from the source lesson** when there is one. You may add
  timeless background you are sure of (who Sankt Martin was, how a ski lift
  works). Do not add news figures that are not in the lesson.
- **No politics**: no coalitions, cabinet decisions, budget, pensions,
  strikes, taxes, defence, court rulings; no names of politicians, parties
  or ministries.
- **Retell it so it stays true later.** Write "im November 2026", not "heute"
  or "morgen". Leave out details that only mattered on the day.
- **The text stands on its own.** Never mention "die Lektion", "der Text"
  or "die Quelle"; the reader has only this text. When you remove a sentence,
  replace it with content, not with a sentence that only restates or
  qualifies what was just said ("Die leuchtenden Gegenstände sind damit Teil
  des beschriebenen Brauchs"). Hedge a fact once, not in every sentence.
- **All five levels tell the same story.** Higher levels add detail and
  nuance; they do not switch to a different subject.
- **Levels and lengths** (words in `absaetze`, asterisks removed, split on
  spaces):
  - A1: present tense, main clauses, everyday words, 90–115 words.
  - A2: simple past of common verbs, `weil`/`wenn`/`dass`, 130–150 words.
  - B1: subordinate and relative clauses, Präteritum, 180–200 words.
  - B2: longer sentences, passive, nominal style in places, 225–250 words.
  - C1: Konjunktiv I/II, complex syntax, idiomatic and abstract vocabulary,
    270–300 words.
  Count with a script; do not estimate.
- **Per text:** `titel`, 2–4 `absaetze`, exactly 5 `woerter`, exactly 3
  `fragen` with three options each.
- **Words.** Mark each vocabulary word once in the text with `*asterisks*`,
  in the order of `woerter`. Entries are in dictionary form, nouns with
  article. For a separable verb mark only the conjugated part and write the
  entry as `ausliefern (lieferte … aus)`. Choose words a learner at that
  level probably does not know yet, and do not repeat a word that another
  level of the same topic already explains.
- **Translations** (`en`, `tr`, `sq`, `uk`, `ar`, `fa`) give the meaning the
  word has in this text.
- **Questions.** Exactly one option is clearly correct from the text alone;
  the wrong options are plausible but not arguable. Vary the position of the
  correct answer (`c`, counted from 0).
- **Top-level fields:** `id` (lowercase ASCII, same as in the file name),
  `kurz` (one or two words for the topic list), `untertitel`, `datum` (the
  lesson date, only for lesson-based topics), `artikel` (`"Wirtschaft"`,
  `"Freizeit"` or `"Sport"`) only when the source is one article of a
  weekend lesson, and `bereich`, the area of life, exactly one of:
  `Ämter und Papiere`, `Unterwegs`, `Arbeit und Geld`, `Feste und Bräuche`,
  `Freizeit und Sport`, `Natur und Wissen`, `Wohnen`,
  `Gesundheit und Alltag`, `Familie und Lernen`.

## Check before you finish

Run `python3 build_lesen.py website`. It stops with a clear message if a file
is not valid JSON, an `id` is used twice, a level is missing, `bereich` is
missing or unknown, the number of marked words and `woerter` differ, a
translation is empty or a `c` index is out of range.

Do not generate audio, do not edit files outside `lesen/`, and do not
commit. Exception: Tasks 9 and 10 write exactly the root files named in
their sections (`lesen_woerter.py`, `lesen_woerterbuch_neu.json`,
`lesen_trennbar.json`, `check_trennbar.py`) and their reports.

## Report

- Task 1: the four files, the word count per level, and every factual claim
  you were not fully sure of.
- Task 2: per file, what you changed and why, in one or two lines; and
  anything you think is wrong but did not change.
- Task 3: in `lesen/REVIEW_TASK3.md`, per file: each claim you corrected,
  softened or confirmed, with its source; then other changes in one line;
  then anything still unverified.
- Tasks 4 to 10: see the end of each task's section.
