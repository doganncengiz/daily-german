# Task 1 — pilot grammar-game bank

Completed 2026-12-11. Four tests, 40 questions, six-language rules and explanations, and `check_spiel.py`. Only `spiel/` and `check_spiel.py` were changed for this task. No app screens, feed integration, website rebuild, audio generation or Task 2 work.

## Validation

- `python3 check_spiel.py`: passes, 4 tests / 40 questions.
- Checked the validator with a valid fixture and 30 invalid fixtures: missing/unknown fields, incorrect types, id/level mismatch, question count, gaps, blank answers, invalid/duplicate options, right answer among distractors, missing/empty translations, missing required scripts, excessive answer repetition, malformed JSON, duplicate JSON keys and invalid UTF-8. All rejected as expected.
- Subprocess checks confirmed exit 0 for a valid bank and exit 1 for invalid and empty banks. Temporary fixtures were removed.
- All four JSON files have UTF-8 content, `indent=1`, `ensure_ascii=False` and a trailing newline.
- Compared all ten A2 sentences and ordered answer lists programmatically with `CODEX_SPIEL.md`: unchanged.
- Checked all ten B1 verb/preposition/case triples against `praepositionsverben.json`.
- The checker validates structure, not semantic uniqueness, translation quality, CEFR level or distractor plausibility. Script checks require actual Arabic/Cyrillic letters, not just punctuation in those Unicode blocks. Answer-frequency counts use the complete answer string (including a short phrase), with Unicode and whitespace normalization.

## Single-answer check: A1 Akkusativ

All gaps are direct objects, so the noun's gender and Akkusativ determine the article. Distractors below are in their JSON order.

1. **einen Apfel**: `ein` is masculine Nominativ here; `einem` is Dativ; `eine` is feminine and does not agree with masculine Apfel.
2. **den Schlüssel**: `der` is masculine Nominativ; `dem` is Dativ; `das` is neuter and does not agree with masculine Schlüssel.
3. **einen Tisch**: `ein` is masculine Nominativ here; `einem` is Dativ; `einer` cannot mark masculine Akkusativ.
4. **die Tür**: `der` would be feminine Dativ/Genitiv; `den` does not mark feminine singular Akkusativ; `das` is neuter, but Tür is feminine.
5. **das Buch**: `der` is not neuter Akkusativ; `dem` is Dativ; `den` is not neuter singular Akkusativ.
6. **einen Kaffee**: `ein` is masculine Nominativ here; `einem` is Dativ; `eine` is feminine, but Kaffee is masculine.
7. **den Bus**: `der` is masculine Nominativ; `dem` is Dativ; `die` is feminine/plural Akkusativ, but Bus is masculine singular (plural: Busse).
8. **eine Lampe**: `einen` is masculine Akkusativ; `einer` is feminine Dativ/Genitiv; `ein` cannot accompany feminine Lampe.
9. **ein Brot**: `einen` is masculine Akkusativ; `einem` is Dativ; `eine` is feminine, but Brot is neuter.
10. **den Hund**: `der` is masculine Nominativ; `dem` is Dativ; `das` is neuter, but Hund is masculine.

## Single-answer check: B1 Verben mit Präpositionen

Each line names the source entry and its source sheet/row, then checks the three distractors in order. Sentences are adapted or newly written using those entries.

1. **warten auf + Akkusativ**, sheet `an+ bei + mit + auf`, row 64: `an` cannot introduce the awaited object with warten; `über` cannot introduce it either; `aus` neither expresses that relationship nor permits den Bus (it requires Dativ).
2. **sich interessieren für + Akkusativ**, sheet `zu + für + gegen +um`, row 27: `an` belongs to constructions such as interessiert sein an, not sich interessieren an; `mit` is not the governed preposition and would require moderner Technik; `um` does not introduce the object of interest with this verb.
3. **teilnehmen an + Dativ**, sheet `an+ bei + mit + auf`, row 19: `zu` cannot introduce the course participated in with teilnehmen; `für` is not that complement and requires Akkusativ rather than einem Deutschkurs; `über` does not introduce the event participated in.
4. **sich bedanken bei + Dativ**, sheet `an+ bei + mit + auf`, row 24: `an` cannot introduce the person being thanked; `über` cannot introduce that recipient either; `zu` is not the recipient preposition for sich bedanken (the reason is already supplied by für ihre Hilfe).
5. **träumen von + Dativ**, sheet `aus+vor+ in +von + über`, row 34: `über` is not the standard complement for the dream's content; `an` is not the complement either; `für` is not the complement and requires Akkusativ rather than einer Reise.
6. **bitten um + Akkusativ**, sheet `zu + für + gegen +um`, row 47: `auf` cannot introduce the requested item; `an` cannot introduce it either; `mit` would mark an instrument rather than the requested item and requires einem Stift, not einen Stift.
7. **sich beschäftigen mit + Dativ**, sheet `an+ bei + mit + auf`, row 35: `für` does not introduce the subject being worked on and requires Akkusativ; `an` is used with arbeiten an, not sich beschäftigen an; `um` does not fit the verb and requires Akkusativ rather than dem neuen Programm.
8. **sich verlassen auf + Akkusativ**, sheet `an+ bei + mit + auf`, row 61: `an` cannot introduce the person relied on; `mit` is not the complement and would require mir; `zu` is not the complement and would also require mir.
9. **abhängen von + Dativ**, sheet `aus+vor+ in +von + über`, row 21: `an` confuses abhängen von with hängen an; `über` cannot introduce what this decision depends on; `für` does not fit abhängen and requires Akkusativ rather than dem Wetter.
10. **gehören zu + Dativ**, sheet `zu + für + gegen +um`, row 14: `an` does not express membership with gehören; `für` does not express membership and would require meine Sammlung; `über` does not express membership in this collection.

## Single-answer check: B2 Präpositionen mit Genitiv

The gaps test Genitiv noun phrases after ten different prepositions. Masculine/neuter nouns retain their visible Genitiv -s/-es endings, so the Dativ distractors do not become correct even where colloquial Dativ after a preposition is possible. Feminine/plural questions avoid distractors identical to valid Dativ forms.

1. **während des langen Winters**: `dem` is Dativ and conflicts with Winters; `den` is masculine Akkusativ (or plural Dativ), neither compatible with Winters; `der` does not mark masculine singular Genitiv.
2. **wegen des schönen Wetters**: `dem` is Dativ and conflicts with Wetters; `den` does not mark neuter singular Genitiv; `der` does not mark neuter singular Genitiv either.
3. **trotz der kurzen Pause**: `die` is feminine Nominativ/Akkusativ; `den` is not feminine singular Genitiv; `des` is masculine/neuter Genitiv, but Pause is feminine.
4. **innerhalb eines Monats**: `einem` is Dativ and conflicts with Monats; `einen` is masculine Akkusativ and conflicts with Monats; `einer` is not masculine singular Genitiv.
5. **außerhalb der regulären Öffnungszeiten**: `die regulären` is Nominativ/Akkusativ plural; `dem regulären` is Dativ singular and cannot agree with plural Öffnungszeiten; `des regulären` is masculine/neuter singular, but Öffnungszeiten is plural.
6. **statt eines neuen Fahrrads**: `einem` is Dativ and conflicts with Fahrrads; `einen` is masculine Akkusativ, incompatible with neuter Fahrrads; `einer` is not neuter singular Genitiv.
7. **aufgrund ihrer großen Erfahrung**: `ihre` is feminine Nominativ/Akkusativ; `ihren` is not feminine singular Genitiv; `ihres` is masculine/neuter Genitiv, but Erfahrung is feminine.
8. **angesichts dieser großen Auswahl**: `diese` is feminine Nominativ/Akkusativ; `diesen` is not feminine singular Genitiv; `dieses` is masculine/neuter Genitiv, but Auswahl is feminine.
9. **anlässlich seines zehnjährigen Jubiläums**: `seinem` is Dativ and conflicts with Jubiläums; `seinen` is masculine Akkusativ (or plural Dativ), incompatible with neuter singular Jubiläums; `seiner` is not neuter singular Genitiv.
10. **mithilfe meines Wörterbuchs**: `meinem` is Dativ and conflicts with Wörterbuchs; `meinen` is masculine Akkusativ (or plural Dativ), incompatible with neuter singular Wörterbuchs; `meiner` is not neuter singular Genitiv.

## Review flags and limitations

**The unchanged A2 pilot does not fully meet the strict single-answer requirement.** The instruction to keep its sentences and options takes precedence over silently repairing it. The explanations distinguish intended meaning from grammatical correctness.

- **A2 #5 — definite ambiguity:** “Kommst du heute Abend auch nach der Party von Lena?” is grammatical: “Are you also coming this evening after Lena's party?” The destination can be understood from context. `zur` is the intended destination answer, but `nach der` cannot be graded as categorically ungrammatical. Proposed review fix: replace `nach der` with `in der` while keeping the intended destination question.
- **A2 #10 — insufficient number constraint:** Having three children does not logically require playing with all three. “mit dem Kind” is grammatical if one child is meant. The explanation says that all three are intended, as requested, but that intention is not explicit in the sentence. Proposed review fix: replace the distractor `dem Kind` with `den Kinder`; this directly tests the Dativ plural noun ending without the singular ambiguity.
- **A2 #7 — usage rather than agreement:** `aus der Türkei` is the standard country-of-origin expression. `von der Türkei` is disfavored in this meaning, but von + Dativ itself is not a case error, and geographic starting-point readings can occur. Consider replacing it with `aus den` if categorical agreement errors are desired.
- The supplied pilot retains `zu die`, `aus die` and the sore-throat scene despite the general preference for real forms and no sensitive scenes; preserving the explicit pilot is intentional.
- The six-language text is machine-written and has not been checked by native speakers. Albanian wording and Arabic/Persian readability with embedded German forms especially merit language review. This task does not implement RTL display.
- B2 focuses on selecting Genitiv forms rather than selecting prepositions by meaning. The rule explicitly says formal standard German; it does not claim Dativ is impossible in every register.
- Do not treat a structural pass as approval to publish the ambiguous pilot unchanged. Claude's review is the next step; Task 2 was not started.
