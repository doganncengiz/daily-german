# Codex task: content for Sprechen Teil 2 and Teil 3 (DTB B2)

Read `AGENTS.md` first, then `sprechen_themen.json` (the Teil 1 phrase bank)
to see the style, the `PHRASE` object and how `…` gaps and `*asterisks*`
work. This task writes **one file only: `sprechen_teil23.json`**. Claude is
building the page section that renders it (in `build_sprechen.py`); do not
touch that file, `website/`, or `sprechen_themen.json`.

## Background

The class sits the **Deutsch-Test für den Beruf B2** in January 2027. The
Sprechen page covers Teil 1 so far. Now Teil 2 and 3. The official format
(telc, Übungstest 1, 2022, pp. 26–29 and 44–45), summarised:

- **Teil 2 – Mit Kolleginnen und Kollegen sprechen (ca. 3 Min. for both).**
  An informal break-time chat at work. Candidate B gets a card with
  question 1, reads it out or says it in own words, and both talk about
  it. Then candidate A gets question 2 and opens the second round.
  Questions are in du-form; candidates may also use Sie. Typical topics:
  Arbeitszeiten, Arbeitswege, Freizeitgestaltung, Sportaktivitäten,
  Kinderbetreuung, other informal topics with a work setting. No
  preparation time.
- **Teil 3 – Lösungswege diskutieren (ca. 4–5 Min. for both).** A concrete
  problem at work. Candidates discuss immediate solutions and long-term
  improvements, bring in ideas, respond to the partner's proposals, and
  agree **what to do and who does which task**. Bullet points on the sheet
  help. Typical problems: Kundenbeschwerden, falsche Lieferungen,
  Einarbeitung neuer Kollegen.
- Assessment: criterion I (task fulfilment, appropriate register, fluency)
  is scored per part; pronunciation, accuracy and range across the whole
  exam. Examiners penalise memorised texts.

The official task of each part is already in the file with
`"offiziell": true`. **Do not change those two entries.** Everything you add
gets `"offiziell": false`.

## Schema (fill the empty arrays)

`PHRASE` = `{"de","en","tr","sq","uk","ar","fa"}`, exactly as in
`sprechen_themen.json`; every translation keeps the same number of `…` as
`de`; no directional control characters in ar/fa.

```json
{
  "teil2": {
    "redemittel": [ { "titel": "...", "hinweis": "one German sentence", "phrasen": [PHRASE] } ],
    "aufgaben":   [ { "nr": 2, "thema": "...", "offiziell": false, "frage1": "...", "frage2": "..." } ],
    "beispiele":  [ { "titel": "Beispiel · <thema>", "aufgabe": 1, "dialog": [["A", "..."], ["B", "..."]] } ],
    "fehler":     [ ["falsch", "richtig", "short German reason"] ]
  },
  "teil3": {
    "redemittel": [ same as teil2 ],
    "aufgaben":   [ { "nr": 2, "kurz": "...", "offiziell": false, "situation": "...", "aufgabe": "...",
                      "stichpunkte": ["...", "…?"], "wortschatz": [PHRASE] } ],
    "beispiele":  [ same as teil2 ],
    "fehler":     [ same as teil2 ]
  }
}
```

## What to write

### Teil 2
1. **redemittel**: 7–8 groups, 4–6 phrases each. Suggested groups:
   Gespräch eröffnen (die Karte vorlesen oder umformulieren) · Von sich
   erzählen · Nachfragen und Interesse zeigen · Auf den Partner eingehen
   (zustimmen, Gemeinsamkeit, Unterschied) · Eine eigene Meinung oder
   einen Wunsch äußern · Gespräch am Laufen halten / Gegenfrage ·
   Zeit gewinnen, wenn man nicht weiterweiß · Zur zweiten Frage überleiten
   / abschließen. Spoken, friendly, colleague-to-colleague, du-form
   (one or two Sie variants where natural). B2, not C1 essay style.
2. **aufgaben**: add 11 tasks (nr 2–12), each with two du-form questions
   in the official style: a short personal statement or situation plus a
   question, 8–16 words per card. Spread across the official topic list:
   Arbeitszeiten, Arbeitsweg, Pause/Kantine, Urlaub, Wochenende/Freizeit,
   Sport, Kinderbetreuung, Homeoffice, Weiterbildung, Betriebsfeier,
   Kollegium/Teamausflug, Wohnen in der Stadt. Frage 1 and Frage 2 of one
   card are on different subtopics (like the official card).
3. **beispiele**: 3 model dialogues: one for the official task 1 and two
   for your tasks. A and B alternate, 10–16 turns, 260–330 words (about
   3 minutes). Both rounds must appear (B opens with question 1, A later
   opens with question 2). Mark every phrase taken from teil2.redemittel
   with `*asterisks*` (balanced; the marked text must exist in the bank,
   gaps filled in). Natural: short turns, reactions like „Ach echt?“,
   real follow-up questions; both speakers talk about equally much.
4. **fehler**: 6–8 typical learner mistakes for this part (e.g. register
   switches, word order after „weil/obwohl“ in speech, „Ich bin
   einverstanden mit dir“ style calques, answering only yes/no).

### Teil 3
1. **redemittel**: 8–9 groups, 4–6 phrases each. Suggested: Problem
   zusammenfassen und Einstieg · Vorschlag machen · Zustimmen · Bedenken
   äußern / höflich widersprechen · Alternative vorschlagen · Nachfragen
   und klären · Aufgaben verteilen (wer macht was, bis wann) · Langfristig
   verbessern · Ergebnis zusammenfassen. Register: colleagues at work,
   polite but direct.
2. **aufgaben**: add 9 tasks (nr 2–10) in the official style: `situation`
   2 sentences (Sie-form, "Sie arbeiten in/bei …"), the same `aufgabe`
   sentence as the official one or a close variant, 4 `stichpunkte` in the
   official telegram style plus a final "…?". Different workplaces
   (Pflegeheim, Lager/Logistik, Restaurant, Büro, Kita, Handwerksbetrieb,
   Supermarkt, Hotel, IT/Kundenservice) and problems (Kundenbeschwerde,
   falsche Lieferung, neue Kollegin einarbeiten, Personalausfall,
   defekte Maschine/IT-Ausfall, Terminüberschneidung, Lärm/Konflikt im
   Team, Hygienemangel, Online-Bewertung). Stichpunkte should cover:
   sofort / Betroffene / Verantwortliche / langfristig.
   `wortschatz`: 5–7 PHRASE entries per task (nouns with article,
   verbs with typical object), including the official task 1 (the only
   field you may fill in an official entry).
3. **beispiele**: 3 model dialogues (official task 1 + two of yours),
   14–20 turns, 380–480 words (about 4–5 minutes). They must go through
   the Stichpunkte, include at least one disagreement that is resolved,
   end with a clear agreement on who does what, and mark bank phrases with
   `*asterisks*` as in Teil 2.
4. **fehler**: 6–8 typical mistakes for this part (e.g. „Ich schlage vor,
   dass wir … machen sollen“, „Ich habe eine Idee: Wir können …“ without
   reacting to the partner, „Das ist keine gute Idee“ too blunt,
   verb position after „deshalb“).

## Quality rules

- German correctness first: case, endings, verb position, separable
  verbs, commas. Students memorise these.
- Translations: meaning of `de`, natural in each language, consistent
  terminology; Ukrainian without Russianisms; Turkish suffixes after a
  gap read naturally.
- No real company names, no real persons.

## When you are done

1. Check with a short script: JSON loads; both official entries unchanged;
   every PHRASE has 7 non-empty values with the same `…` count as `de`;
   asterisks balanced; every `*marked*` text in a dialogue occurs (with
   gaps filled) in that part's redemittel; word counts of the dialogues.
2. Do not commit, do not edit any other file.
3. Report: counts per section, dialogue word counts, and anything you were
   unsure about.
