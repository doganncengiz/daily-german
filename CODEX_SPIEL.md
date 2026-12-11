# Codex tasks: grammar games ("Spiel")

Content for a later "Spiel" tab in the reader app (`app/`, see
`app/AGENTS.md`). Short grammar tests by level: one grammar topic per test,
10 multiple-choice questions, each with a short explanation in the
learner's language. The screens come in a later app version; this file
builds the question bank now. Do only the task the user names. Claude
reviews every result.

## Agreed with the user (2026-12-11)

- Levels A1, A2, B1, B2; 12 topics per level (list below), one test per
  topic, 10 questions per test: 48 tests, 480 questions. C1 is left out.
- Each question: a German sentence with one gap, one correct answer and
  three wrong ones. The player chooses easy (3 options) or hard (4
  options); easy mode drops the last wrong answer, so order the wrong
  answers from most to least tempting.
- After each answer the player sees a one- or two-sentence explanation **in
  their own language** (en, tr, sq, uk, ar, fa). At the end: score and a
  short summary of what went wrong.
- Difficulty of the pilot A2 test (below) was judged "right" by the user.

## Format

One file per test: `spiel/<level>_<slug>.json`, e.g.
`spiel/a2_dativ-praepositionen.json`. UTF-8, `indent=1`,
`ensure_ascii=False`, trailing newline.

```json
{
 "id": "a2-dativ-praepositionen",
 "level": "A2",
 "titel": "Dativ-Präpositionen",
 "regel": {"en": "…", "tr": "…", "sq": "…", "uk": "…", "ar": "…", "fa": "…"},
 "fragen": [
  {
   "satz": "Ich fahre jeden Tag mit ___ Fahrrad zur Arbeit.",
   "richtig": "dem",
   "falsch": ["den", "das", "der"],
   "erklaerung": {"en": "…", "tr": "…", "sq": "…", "uk": "…", "ar": "…", "fa": "…"}
  }
 ]
}
```

- `satz`: exactly one gap written `___` (three underscores). The answer
  may be one word or a short group ("aus der", "den Kindern").
- `regel`: the rule of the whole test in two or three sentences, shown
  before the first question and in the end summary.
- `erklaerung`: why the right answer is right, naming gender, case or rule
  ("Unterricht is masculine: der Unterricht. nach takes the dative, so
  dem."). Where useful, say why the most tempting wrong answer is wrong.
  Keep German grammar terms in German in every language (Dativ,
  Akkusativ, Nominativ, Genitiv, Perfekt, n-Deklination…) and the German
  example words in German.
- Arabic and Persian in their own script; Ukrainian in Cyrillic.

## Rules for good questions

1. **Exactly one correct answer.** Put each wrong option into the
   sentence and check it is wrong *in this context*. Gender, number and
   case must be fixed by the sentence. The pilot had a question where "mit
   dem Kind" was as correct as "mit den Kindern"; the fix was context:
   "Herr Kaya hat drei Kinder. Am Nachmittag spielt er mit ___ Fußball."
2. Wrong options are real German forms that a learner at this level would
   plausibly pick (other articles, endings, prepositions), never nonsense.
   No duplicates; the right answer is not among them.
3. Vocabulary and sentence length fit the level (A1: short main clauses,
   everyday words). Topics from everyday life in Germany, like the reader
   texts. No politics, no sad or sensitive scenes, no real brands.
4. Inside a test, vary the sentences: different nouns, genders, persons
   and, where the topic has several forms (several prepositions, several
   endings), cover them all at least once. The correct answer must not be
   the same word in more than four questions of one test.
5. German must be correct and natural: standard spelling, real
   collocations. When unsure, choose a simpler sentence.
6. For "Verben mit Präpositionen" (B1), take verb, preposition and case
   from `praepositionsverben.json` (154 verbs; its `examples` may be used
   or adapted).

## Topics

| A1 | A2 | B1 | B2 |
|---|---|---|---|
| Artikel im Nominativ (der/die/das) | Artikel im Dativ | Verben mit Präpositionen | Passiv mit Modalverben |
| ein / kein | Dativ-Präpositionen | Adjektivdeklination (alle Artikel) | Konjunktiv II Vergangenheit |
| Verbkonjugation Präsens | Akkusativ-Präpositionen | Relativsätze | Partizip als Adjektiv |
| sein und haben | Wechselpräpositionen | Passiv Präsens und Präteritum | Nomen-Verb-Verbindungen |
| Akkusativ (den/einen) | Perfekt mit haben oder sein | Konjunktiv II (würde, hätte, wäre) | Zweiteilige Konnektoren |
| Possessivartikel | Partizip II | Genitiv | Präpositionen mit Genitiv |
| Modalverben | Präteritum (war, hatte, Modalverben) | Infinitiv mit zu | Konjunktiv I (indirekte Rede) |
| Trennbare Verben | Reflexive Verben | obwohl, damit, um … zu | Relativsätze mit Präposition |
| W-Fragen und Satzstellung | Nebensätze mit weil, dass, wenn | als oder wenn | Nominalisierung |
| nicht oder kein | Komparativ und Superlativ | n-Deklination | Futur I und II |
| Zeitangaben (am, um, im) | Adjektivdeklination mit der/die/das | da- und wo-Wörter | Konnektoren (dennoch, folglich …) |
| Imperativ | Personalpronomen im Dativ | Plusquamperfekt | Adjektive und Nomen mit Präpositionen |

## Task 1: pilot, four tests and a checker (status: done 2026-12-11, reviewed by Claude: approved; A2 fixes go into Task 2)

1. Write `check_spiel.py` (repository root, standard library only). It
   checks every `spiel/*.json`: the format above; id matches the file
   name; level in A1–B2; exactly 10 questions; exactly one `___` per
   sentence; three distinct wrong answers, none equal to the right one;
   all six languages present and non-empty in `regel` and every
   `erklaerung`; ar/fa text contains Arabic script, uk contains Cyrillic;
   no answer word used as the right answer in more than four questions of
   a test. Exit code 1 on any error.
2. Write four tests:
   - `spiel/a2_dativ-praepositionen.json` from Claude's pilot questions
     below (the user played them). Keep the sentences and options;
     write `regel` and the six-language explanations.
   - `spiel/a1_akkusativ.json`
   - `spiel/b1_verben-mit-praepositionen.json` (from
     `praepositionsverben.json`)
   - `spiel/b2_praepositionen-mit-genitiv.json`
3. `python3 check_spiel.py` passes.
4. Report in `spiel/REPORT_TASK1.md`: for each question of the three new
   tests, one line saying why each wrong option is wrong in that sentence
   (this is the single-answer check), plus anything you were unsure of.

Pilot A2 questions (right answer first, then wrong ones in order):

1. Ich fahre jeden Tag mit ___ Fahrrad zur Arbeit. — dem | den, das, der
2. Nach ___ Unterricht gehen wir zusammen in die Mensa. — dem | der, den, des
3. Seit ___ Woche lerne ich jeden Abend Deutsch. — einer | einem, eine, einen
4. Am Wochenende bin ich oft bei ___ Eltern. — meinen | meine, meinem, meiner
5. Kommst du heute Abend auch ___ Party von Lena? — zur | zum, nach der, zu die
6. Dieses schöne Geschenk ist von ___ Oma. — meiner | meine, meinem, meinen
7. Ich komme ___ Türkei und lebe jetzt in Köln. — aus der | aus dem, von der, aus die
8. Ich habe seit Tagen Halsschmerzen. Morgen gehe ich ___ Arzt. — zum | zur, beim, nach dem
9. Die Apotheke ist direkt gegenüber ___ Bahnhof. — dem | den, der, des
10. Herr Kaya hat drei Kinder. Am Nachmittag spielt er mit ___ Fußball. — den Kindern | die Kinder, dem Kind, der Kinder

Note for 10: "dem Kind" is now wrong because of "drei Kinder", but say so
in the explanation ("er" plays with all three).

Do not edit anything outside `spiel/` and `check_spiel.py`.

## Task 3: make predictable tests harder to guess (status: done 2026-12-11, reviewed by Claude: approved)

Claude reviewed Task 2 by sampling six tests: correct German and single
answers, but some tests can be solved without the grammar:

- `b2_zweiteilige-konnektoren`: questions 6–9 repeat 1–4 (entweder/oder,
  weder/noch, sowohl/als auch, nicht nur/sondern) with new nouns. Use ten
  different patterns or contexts, e.g. include je … desto/umso, zwar …
  aber, einerseits … andererseits, nicht … sondern, and place the gap on
  the first part in some questions (`___ Kaffee noch Tee`).
- `b1_als-oder-wenn`: every "als" answer starts with "Damals,", so the
  cue gives the answer away. Remove such cue words; let tense and
  context (Präteritum, once vs. repeated, future) decide.

Then check all 48 tests for the same two faults and fix any you find:
(a) two questions in one test that differ only in their nouns,
(b) a word in the sentence that reveals the answer without the grammar
(the same opening word on every question with the same answer, etc.).
Keep the single-answer rule from Task 2. `python3 check_spiel.py` must
pass. Report in `spiel/REPORT_TASK3.md`: which questions you changed and
why, with the same short wrong-option check for each new question.

## Task 2: the other 44 tests (status: done 2026-12-11, reviewed by Claude: approved, follow-up in Task 3)

Claude reviewed Task 1: the three new tests and the checker are approved,
and your review flags on the A2 pilot were right.

1. **Fix the A2 pilot** (`spiel/a2_dativ-praepositionen.json`), as you
   proposed, and rewrite the affected explanations in all six languages:
   - #5: replace the wrong option `nach der` with `in der`.
   - #7: replace `von der` with `aus den`.
   - #10: replace `dem Kind` with `den Kinder`; the explanation no longer
     needs the "all three children" argument.
   `zu die` and `aus die` stay (typical learner errors).
2. **Write the remaining 44 tests** from the topic table, file names
   `spiel/<level>_<slug>.json` with ASCII slugs (ä→ae, ö→oe, ü→ue, ß→ss).
   The four existing tests count for their table cells (A1 Akkusativ, A2
   Dativ-Präpositionen, B1 Verben mit Präpositionen, B2 Präpositionen
   mit Genitiv).
3. **Single-answer rule, stricter than in Task 1:** if a wrong option is
   correct in *any* natural reading (another meaning, colloquial use,
   another number or gender the sentence allows), replace the option or
   the sentence. Do not keep it and flag it.
4. Wrong options must be real German forms. Typical learner errors
   ("zu die") are allowed only where a learner at that level really makes
   them.
5. `python3 check_spiel.py` passes for all 48 tests.
6. Report in `spiel/REPORT_TASK2.md`: per test, one line per question
   with the right answer and, in a few words, why each wrong option is
   wrong (as in Task 1, but shorter). Then a list of anything you were
   unsure of. Work level by level; if you run out of room, finish whole
   levels and say where you stopped.

Do not edit anything outside `spiel/` and `check_spiel.py`.
