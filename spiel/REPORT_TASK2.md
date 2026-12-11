# Task 2 — complete grammar-game bank

Completed 2026-12-11. Added 44 tests and applied the three approved A2 pilot fixes, including their six-language explanations. The bank now contains **48 tests / 480 questions: 12 tests and 120 questions at each of A1, A2, B1 and B2**. The other three approved Task 1 tests are unchanged.

## Checks and scope

- `python3 check_spiel.py` passes for all 48 files.
- Checked the topic table against the filenames/titles: all 48 cells represented once; no C1 or extra topic.
- Verified UTF-8, one-space indentation, literal non-ASCII text and trailing newlines; six languages in every rule/explanation; 10 questions per test; answer uniqueness and frequency limits.
- Reviewed the completed sentences and each distractor. Checks below list every option in its stored order. They cover all 480 questions, including the approved Task 1 material for a complete handoff.
- A2 #5 replaces `nach der` with `in der`; #7 replaces `von der` with `aus den`; #10 replaces `dem Kind` with `den Kinder`. The last explanation now teaches Dativ plural -n, without claiming that three children logically exclude one child.
- Avoided alternate valid readings in new questions: location/destination prompts are explicit, wrong possessive stems do not create different owners, Konjunktiv distractors do not offer otherwise valid Indicativ statements, and Futur distractors do not accidentally produce a valid Passiv.
- Work stayed inside `spiel/`. `check_spiel.py` needed no changes. No website/app/build/audio work, no Task 3, no publication. The temporary authoring script was removed after validation.

## Review notes / uncertainties

- No known unresolved single-answer alternative is retained in the 44 new tests. The three A2 changes follow Claude's explicit approved replacements; the rest of the approved pilot is retained.
- Six-language wording is machine-written, not native-speaker certified. Albanian and mixed-direction Arabic/Persian grammar explanations merit particular attention in Claude's review; no UI rendering was added here.
- Some tests deliberately assess inflection or word order within the named topic rather than ask learners to choose freely between meanings: for example Konjunktiv I, Modalverben and Konnektoren. This avoids marking another natural meaning wrong; difficulty balance across topics remains a pedagogical review point.
- Wrong options use real inflected forms or plausible learner combinations of them (for example `zu einkaufen`, `zu lernt`, `geliefert wird` after a modal). These are intentionally ungrammatical in the shown frame, not invented vocabulary.
- Final ambiguity review also replaced potentially plural `sie` subjects in indirect speech with explicit singular nouns and avoided ordinary verb-second distractors after `weil`/`obwohl`, which can be natural in conversation.
- Structural checks cannot establish CEFR suitability or linguistic correctness. Claude's requested content review is still the next step.

## Question-by-question single-answer checks

## a1_akkusativ — Akkusativ (den/einen) (approved Task 1)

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

## a1_artikel-im-nominativ — Artikel im Nominativ

1. **Der** — `Die`: wrong gender; `Das`: wrong gender; `Den`: Akkusativ.
2. **Die** — `Der`: wrong gender; `Das`: wrong gender; `Den`: wrong gender/case.
3. **Das** — `Der`: wrong gender; `Die`: wrong gender; `Dem`: Dativ.
4. **Der** — `Den`: Akkusativ; `Die`: wrong gender; `Das`: wrong gender.
5. **Die** — `Der`: wrong gender; `Das`: wrong gender; `Dem`: Dativ.
6. **Das** — `Der`: wrong gender; `Die`: wrong gender; `Den`: wrong gender/case.
7. **Der** — `Den`: Akkusativ; `Das`: wrong gender; `Die`: wrong gender.
8. **Die** — `Der`: wrong gender; `Das`: wrong gender; `Dem`: Dativ.
9. **Das** — `Der`: wrong gender; `Die`: wrong gender; `Den`: wrong gender/case.
10. **Die** — `Das`: singular; `Der`: wrong number/case; `Den`: Dativ Plural.

## a1_ein-kein — ein / kein

1. **ein** — `eine`: feminine; `einen`: Akkusativ; `einem`: Dativ.
2. **eine** — `ein`: wrong gender; `einen`: masculine Akkusativ; `einer`: Dativ/Genitiv.
3. **ein** — `eine`: feminine; `einen`: masculine Akkusativ; `einem`: Dativ.
4. **kein** — `keine`: feminine/plural; `keinen`: Akkusativ; `keinem`: Dativ.
5. **keine** — `kein`: wrong gender; `keinen`: wrong gender/case; `keiner`: Dativ/Genitiv.
6. **kein** — `keine`: feminine/plural; `keinen`: masculine Akkusativ; `keinem`: Dativ.
7. **eine** — `ein`: wrong gender; `einer`: Dativ/Genitiv; `einem`: Dativ.
8. **ein** — `einen`: Akkusativ; `eine`: feminine; `einem`: Dativ.
9. **keine** — `kein`: singular; `keinen`: Dativ Plural; `keiner`: wrong case.
10. **keine** — `kein`: wrong gender; `keinen`: wrong gender/case; `keinem`: Dativ.

## a1_imperativ — Imperativ

1. **öffne** — `öffnet`: ihr form; `öffnen`: Infinitiv; `öffnest`: du Präsens.
2. **seid** — `sei`: singular command; `sein`: Infinitiv; `bist`: du Präsens.
3. **nehmen** — `nimm`: du command; `nehmt`: ihr command; `nimmt`: er Präsens.
4. **lies** — `lest`: ihr command; `lesen`: Infinitiv; `liest`: Präsens.
5. **kommt** — `komm`: singular command; `kommen`: Infinitiv; `kommst`: du Präsens.
6. **warten** — `warte`: du command; `wartet`: ihr command; `wartest`: du Präsens.
7. **sei** — `seid`: plural command; `sein`: Infinitiv; `bist`: du Präsens.
8. **nimm** — `nehmt`: ihr command; `nehmen`: Infinitiv; `nimmt`: er Präsens.
9. **macht** — `mach`: singular command; `machen`: Infinitiv; `machst`: du Präsens.
10. **sprechen** — `sprich`: du command; `sprecht`: ihr command; `spricht`: er Präsens.

## a1_modalverben — Modalverben

1. **kann** — `kannst`: du form; `können`: plural form; `könnt`: ihr form.
2. **musst** — `muss`: ich/er form; `müssen`: plural form; `müsst`: ihr form.
3. **darf** — `darfst`: du form; `dürfen`: plural form; `dürft`: ihr form.
4. **wollen** — `will`: singular form; `willst`: du form; `wollt`: ihr form.
5. **sollt** — `soll`: singular form; `sollst`: du form; `sollen`: wir/sie form.
6. **möchte** — `möchtest`: du form; `möchten`: plural form; `möchtet`: ihr form.
7. **kannst** — `kann`: ich/er form; `können`: plural form; `könnt`: ihr form.
8. **müssen** — `muss`: singular form; `musst`: du form; `müsst`: ihr form.
9. **dürft** — `darf`: singular form; `darfst`: du form; `dürfen`: wir/sie form.
10. **will** — `willst`: du form; `wollen`: plural form; `wollt`: ihr form.

## a1_nicht-oder-kein — nicht oder kein

1. **nicht** — `kein`: cannot negate adjective; `keine`: cannot negate adjective; `keinen`: cannot negate adjective.
2. **keinen** — `kein`: Nominativ ending; `keinem`: Dativ; `keine`: wrong gender.
3. **keine** — `kein`: wrong gender; `keinen`: wrong gender/case; `keiner`: Dativ/Genitiv.
4. **nicht** — `kein`: no following noun; `keine`: no following noun; `keinen`: no following noun.
5. **kein** — `keinen`: masculine Akkusativ; `keine`: feminine/plural; `keinem`: Dativ.
6. **keinen** — `kein`: Nominativ ending; `keinem`: Dativ; `keiner`: wrong gender/case.
7. **nicht** — `kein`: cannot negate adjective; `keine`: cannot negate adjective; `keinen`: cannot negate adjective.
8. **kein** — `keinen`: Akkusativ; `keine`: feminine/plural; `keinem`: Dativ.
9. **keine** — `kein`: singular; `keinen`: Dativ Plural; `keiner`: wrong case.
10. **keine** — `kein`: wrong gender; `keinen`: wrong gender/case; `keinem`: Dativ.

## a1_possessivartikel — Possessivartikel

1. **meine** — `mein`: wrong gender ending; `meinen`: wrong case; `meinem`: Dativ.
2. **dein** — `deine`: feminine/plural ending; `deinen`: masculine Akkusativ; `deinem`: Dativ.
3. **sein** — `seine`: feminine/plural ending; `seinen`: masculine Akkusativ; `seinem`: Dativ.
4. **Ihre** — `Ihr`: wrong gender ending; `Ihren`: wrong case; `Ihrem`: Dativ.
5. **Unsere** — `Unser`: wrong gender ending; `Unseren`: wrong case; `Unserem`: Dativ.
6. **euer** — `eure`: feminine/plural ending; `euren`: Akkusativ; `eurem`: Dativ.
7. **meinen** — `mein`: Nominativ; `meinem`: Dativ; `meiner`: wrong gender/case.
8. **deinen** — `dein`: Nominativ; `deinem`: Dativ; `deiner`: wrong gender/case.
9. **Seine** — `Sein`: singular ending; `Seinen`: Dativ Plural; `Seinem`: Dativ singular.
10. **unsere** — `unser`: wrong gender ending; `unseren`: wrong gender/case; `unserem`: Dativ.

## a1_sein-und-haben — sein und haben

1. **bin** — `bist`: du form; `ist`: er form; `sind`: plural form.
2. **bist** — `bin`: ich form; `ist`: er form; `seid`: ihr form.
3. **ist** — `sind`: plural form; `bin`: ich form; `seid`: ihr form.
4. **sind** — `seid`: ihr form; `ist`: singular form; `bist`: du form.
5. **seid** — `sind`: wir/sie form; `ist`: singular form; `bin`: ich form.
6. **habe** — `hat`: er form; `hast`: du form; `habt`: ihr form.
7. **hast** — `hat`: er form; `habe`: ich form; `haben`: plural form.
8. **hat** — `hast`: du form; `haben`: plural form; `habt`: ihr form.
9. **haben** — `habt`: ihr form; `hat`: singular form; `hast`: du form.
10. **habt** — `haben`: wir/sie form; `hat`: singular form; `habe`: ich form.

## a1_trennbare-verben — Trennbare Verben

1. **stehe** — `aufstehe`: duplicates prefix; `stehen`: wrong person; `stehst`: du form.
2. **kaufst** — `einkaufst`: duplicates prefix; `kaufen`: wrong person; `kaufe`: ich form.
3. **ruft** — `anruft`: duplicates prefix; `rufen`: wrong person; `rufst`: du form.
4. **kommen** — `mitkommen`: duplicates prefix; `kommt`: wrong person; `kommst`: du form.
5. **macht** — `zumacht`: duplicates prefix; `machen`: wrong person; `mache`: ich form.
6. **fängt** — `anfängt`: duplicates prefix; `fangen`: plural form; `fängst`: du form.
7. **ziehe** — `anziehe`: duplicates prefix; `zieht`: wrong person; `ziehst`: du form.
8. **machst** — `aufmachst`: duplicates prefix; `machen`: wrong person; `mache`: ich form.
9. **räumen** — `aufräumen`: duplicates prefix; `räumt`: wrong person; `räume`: ich form.
10. **bringt** — `mitbringt`: duplicates prefix; `bringen`: wrong person; `bringe`: ich form.

## a1_verbkonjugation-praesens — Verbkonjugation Präsens

1. **wohne** — `wohnt`: er/ihr form; `wohnst`: du form; `wohnen`: plural/Infinitiv.
2. **lernst** — `lernt`: er/ihr form; `lerne`: ich form; `lernen`: plural/Infinitiv.
3. **arbeitet** — `arbeiten`: plural/Infinitiv; `arbeite`: ich form; `arbeitest`: du form.
4. **kochen** — `kocht`: er/ihr form; `koche`: ich form; `kochst`: du form.
5. **kauft** — `kaufen`: plural/Infinitiv; `kaufe`: ich form; `kaufst`: du form.
6. **spielen** — `spielt`: singular/ihr form; `spiele`: ich form; `spielst`: du form.
7. **sprichst** — `spricht`: er form; `spreche`: ich form; `sprechen`: plural/Infinitiv.
8. **liest** — `lese`: ich form; `lesen`: plural/Infinitiv; `lest`: ihr form.
9. **nehmt** — `nimmt`: er form; `nehmen`: plural/Infinitiv; `nimmst`: du form.
10. **trage** — `trägt`: er form; `tragen`: plural/Infinitiv; `trägst`: du form.

## a1_w-fragen-und-satzstellung — W-Fragen und Satzstellung

1. **Wo** — `Wer`: asks for person; `Was`: asks for thing; `Wen`: asks for object person.
2. **Wann** — `Wer`: person not time; `Wen`: object person; `Was`: thing not time.
3. **Wie** — `Wo`: location not name; `Wann`: time not name; `Wen`: wrong object.
4. **Wer** — `Wen`: Akkusativ not subject; `Was`: thing not person; `Wann`: time not person.
5. **Was** — `Wer`: Nominativ person; `Wen`: object person; `Wann`: time not object.
6. **Woher** — `Wohin`: destination not origin; `Wer`: person not origin; `Was`: thing not origin.
7. **Wohin** — `Woher`: origin not destination; `Wer`: person not destination; `Wen`: object person.
8. **heißt du** — `du heißen`: wrong order/agreement; `heißen du`: wrong conjugation; `heißt ich`: wrong conjugation.
9. **wohnt ihr** — `ihr wohnen`: wrong order/agreement; `wohnen ihr`: wrong conjugation; `wohnt wir`: wrong conjugation.
10. **kommt der Bus** — `der Bus kommen`: wrong order/agreement; `kommen der Bus`: plural verb; `kommst der Bus`: du verb.

## a1_zeitangaben — Zeitangaben (am, um, im)

1. **am** — `im`: not a month/season; `um`: not clock time; `ins`: direction contraction.
2. **um** — `am`: not weekday; `im`: not month/season; `ins`: direction contraction.
3. **im** — `am`: not weekday; `um`: not clock time; `ins`: direction contraction.
4. **Im** — `Am`: not weekday; `Um`: not clock time; `Ins`: direction contraction.
5. **Am** — `Im`: wrong time preposition; `Um`: not clock time; `Ins`: direction contraction.
6. **um** — `am`: not weekday; `im`: not month/season; `ins`: direction contraction.
7. **Am** — `Im`: not month/season; `Um`: not clock time; `Ins`: direction contraction.
8. **Im** — `Am`: not weekday; `Um`: not clock time; `Ins`: direction contraction.
9. **um** — `am`: not weekday; `im`: not month/season; `ins`: direction contraction.
10. **Am** — `Im`: wrong time preposition; `Um`: not clock time; `Ins`: direction contraction.

## a2_adjektivdeklination-bestimmter-artikel — Adjektivdeklination mit der/die/das

1. **heiße** — `heißen`: wrong weak ending; `heißer`: strong ending; `heißes`: wrong gender ending.
2. **rote** — `roten`: wrong weak ending; `roter`: strong/wrong case ending; `rotes`: wrong gender ending.
3. **helle** — `hellen`: wrong weak ending; `helles`: strong ending; `heller`: wrong gender ending.
4. **nächsten** — `nächste`: wrong ending; `nächster`: Nominativ ending; `nächstes`: wrong gender ending.
5. **alten** — `alte`: strong plural ending; `alter`: wrong case; `altes`: singular ending.
6. **neuen** — `neue`: wrong weak ending; `neuem`: strong ending; `neuer`: wrong gender ending.
7. **kleinen** — `kleine`: wrong weak ending; `kleiner`: strong ending; `kleines`: wrong gender ending.
8. **jungen** — `junge`: wrong ending; `junger`: wrong case; `junges`: singular ending.
9. **blaue** — `blauen`: wrong weak ending; `blaues`: strong ending; `blauer`: wrong gender ending.
10. **schwere** — `schweren`: wrong weak ending; `schwerer`: wrong case; `schweres`: wrong gender ending.

## a2_akkusativ-praepositionen — Akkusativ-Präpositionen

1. **den** — `dem`: Dativ; `der`: Nominativ; `des`: Genitiv.
2. **meinen** — `meinem`: Dativ; `mein`: Nominativ; `meiner`: wrong gender/case.
3. **einen** — `einem`: Dativ; `ein`: Nominativ; `einer`: wrong gender/case.
4. **die** — `der`: Dativ; `den`: wrong gender; `dem`: Dativ.
5. **den** — `dem`: Dativ; `der`: Nominativ; `des`: Genitiv.
6. **meine** — `meiner`: Dativ; `meinem`: wrong gender/case; `meinen`: wrong gender/case.
7. **unsere** — `unserer`: Dativ; `unserem`: wrong gender/case; `unseren`: wrong gender/case.
8. **einen** — `einem`: Dativ; `ein`: Nominativ; `einer`: wrong gender/case.
9. **den** — `dem`: Dativ; `der`: Nominativ; `des`: Genitiv.
10. **das** — `dem`: Dativ; `der`: wrong gender; `den`: wrong gender/case.

## a2_artikel-im-dativ — Artikel im Dativ

1. **dem** — `den`: Akkusativ; `der`: Nominativ; `des`: Genitiv.
2. **der** — `die`: Nominativ/Akkusativ; `den`: wrong gender; `des`: wrong gender.
3. **dem** — `das`: Nominativ/Akkusativ; `den`: wrong gender; `des`: Genitiv.
4. **einem** — `einen`: Akkusativ; `ein`: Nominativ; `einer`: feminine.
5. **einer** — `eine`: Akkusativ; `einem`: masculine/neuter; `einen`: wrong gender/case.
6. **den** — `die`: Nominativ/Akkusativ; `der`: Genitiv; `das`: singular.
7. **seinem** — `seinen`: Akkusativ; `sein`: Nominativ; `seiner`: feminine.
8. **meiner** — `meine`: Akkusativ; `meinen`: wrong gender/case; `meinem`: masculine/neuter.
9. **dem** — `das`: Akkusativ; `den`: wrong gender; `des`: Genitiv.
10. **unseren** — `unsere`: Akkusativ; `unserer`: Genitiv; `unserem`: singular.

## a2_dativ-praepositionen — Dativ-Präpositionen (pilot corrected)

1. **dem** — `den`: plural/Akkusativ; `das`: Nominativ/Akkusativ; `der`: wrong gender; mit requires Dativ neuter Fahrrad.
2. **dem** — `der`: Nominativ masculine; `den`: Akkusativ; `des`: Genitiv; nach requires Dativ masculine Unterricht.
3. **einer** — `einem`: masculine/neuter; `eine`: Akkusativ; `einen`: masculine Akkusativ; seit requires Dativ feminine Woche.
4. **meinen** — `meine`: Akkusativ plural; `meinem`: singular; `meiner`: Genitiv plural; bei requires Dativ plural Eltern.
5. **zur** — `zum`: wrong gender; `in der`: location rather than destination with kommen here; `zu die`: missing Dativ; Party is feminine, zu der → zur.
6. **meiner** — `meine`: Akkusativ; `meinem`: masculine/neuter; `meinen`: wrong gender/number; von requires Dativ feminine Oma.
7. **aus der** — `aus dem`: wrong gender; `aus den`: plural, but Türkei is singular; `aus die`: missing Dativ.
8. **zum** — `zur`: wrong gender; `beim`: location, not the destination of this visit; `nach dem`: temporal/following relation, not the doctor visit expressed here.
9. **dem** — `den`: Akkusativ; `der`: wrong gender/case; `des`: Genitiv; gegenüber requires Dativ masculine Bahnhof.
10. **den Kindern** — `die Kinder`: Akkusativ; `den Kinder`: missing Dativ plural -n; `der Kinder`: Genitiv.

## a2_komparativ-und-superlativ — Komparativ und Superlativ

1. **größer** — `groß`: positive degree; `größte`: inflected Superlativ; `großen`: inflected positive.
2. **schneller** — `schnell`: positive degree; `schnellste`: inflected Superlativ; `schnellen`: inflected positive.
3. **wärmer** — `warm`: positive degree; `wärmste`: inflected Superlativ; `warmen`: inflected positive.
4. **besser** — `gut`: positive degree; `beste`: inflected Superlativ; `guten`: inflected positive.
5. **lieber** — `gern`: positive degree; `liebste`: adjective form; `lieben`: adjective/verb form.
6. **kleinsten** — `kleiner`: Komparativ; `klein`: positive degree; `kleine`: wrong ending.
7. **kürzesten** — `kürzer`: Komparativ; `kurz`: positive degree; `kurze`: wrong ending.
8. **besten** — `besser`: Komparativ; `gut`: positive degree; `gute`: wrong ending.
9. **teurer** — `teuer`: positive degree; `teuerste`: inflected Superlativ; `teuren`: inflected positive.
10. **höchsten** — `höher`: Komparativ; `hoch`: positive degree; `hohe`: wrong ending.

## a2_nebensaetze-weil-dass-wenn — Nebensätze mit weil, dass, wenn

1. **ich müde bin** — `ich müde sein`: Infinitiv instead of finite verb; `bin ich müde`: question order; `ich müde bist`: wrong conjugation.
2. **Ali heute arbeitet** — `Ali arbeitet heute`: verb not last; `arbeitet Ali heute`: question order; `Ali heute arbeiten`: wrong conjugation.
3. **das Wetter schön ist** — `das Wetter ist schön`: verb not last; `ist das Wetter schön`: question order; `das Wetter schön sind`: wrong conjugation.
4. **wir Hunger haben** — `wir Hunger hast`: wrong conjugation; `haben wir Hunger`: question order; `wir Hunger habt`: wrong conjugation.
5. **du morgen kommst** — `du kommst morgen`: verb not last; `kommst du morgen`: question order; `du morgen kommt`: wrong conjugation.
6. **ich Zeit habe** — `ich habe Zeit`: verb not last; `habe ich Zeit`: question order; `ich Zeit hast`: wrong conjugation.
7. **sein Fahrrad kaputt ist** — `sein Fahrrad kaputt bist`: wrong conjugation; `ist sein Fahrrad kaputt`: question order; `sein Fahrrad kaputt sind`: wrong conjugation.
8. **ihr in Bonn wohnt** — `ihr wohnt in Bonn`: verb not last; `wohnt ihr in Bonn`: question order; `ihr in Bonn wohnen`: wrong conjugation.
9. **es draußen kalt ist** — `es ist draußen kalt`: verb not last; `ist es draußen kalt`: question order; `es draußen kalt sind`: wrong conjugation.
10. **der Kurs Spaß macht** — `der Kurs Spaß machst`: wrong conjugation; `macht der Kurs Spaß`: question order; `der Kurs Spaß machen`: wrong conjugation.

## a2_partizip-ii — Partizip II

1. **gearbeitet** — `arbeiten`: Infinitiv; `arbeitete`: Präteritum; `arbeitet`: Präsens.
2. **gekauft** — `kaufen`: Infinitiv; `kaufte`: Präteritum; `kauft`: Präsens.
3. **gelesen** — `lesen`: Infinitiv; `las`: Präteritum; `liest`: Präsens.
4. **gefunden** — `finden`: Infinitiv; `fand`: Präteritum; `findest`: Präsens.
5. **besucht** — `besuchen`: Infinitiv; `besuchte`: Präteritum; `besuchst`: du Präsens.
6. **eingekauft** — `einkaufen`: Infinitiv; `einkaufte`: finite verb; `einkaufst`: finite verb.
7. **geantwortet** — `antworten`: Infinitiv; `antwortete`: Präteritum; `antwortest`: Präsens.
8. **verstanden** — `verstehen`: Infinitiv; `verstand`: Präteritum; `versteht`: Präsens.
9. **studiert** — `studieren`: Infinitiv; `studierte`: Präteritum; `studierst`: Präsens.
10. **gegangen** — `gehen`: Infinitiv; `ging`: Präteritum; `geht`: Präsens.

## a2_perfekt-haben-oder-sein — Perfekt mit haben oder sein

1. **habe** — `bin`: wrong auxiliary; `hat`: wrong person; `bist`: wrong auxiliary/person.
2. **bist** — `hast`: wrong auxiliary; `ist`: wrong person; `seid`: wrong person.
3. **ist** — `hat`: wrong auxiliary; `sind`: plural; `bist`: du form.
4. **haben** — `sind`: wrong auxiliary; `hat`: singular; `seid`: wrong auxiliary/person.
5. **seid** — `habt`: wrong auxiliary; `sind`: wrong person; `bist`: wrong person.
6. **haben** — `sind`: wrong auxiliary; `hat`: singular; `habt`: ihr form.
7. **bin** — `habe`: wrong auxiliary; `ist`: wrong person; `bist`: wrong person.
8. **hast** — `bist`: wrong auxiliary; `hat`: wrong person; `haben`: plural.
9. **ist** — `hat`: wrong auxiliary; `sind`: plural; `seid`: plural.
10. **habt** — `seid`: wrong auxiliary; `hat`: singular; `haben`: wrong person.

## a2_personalpronomen-im-dativ — Personalpronomen im Dativ

1. **mir** — `mich`: Akkusativ; `ich`: Nominativ; `mein`: possessive stem.
2. **dir** — `dich`: Akkusativ; `du`: Nominativ; `dein`: possessive stem.
3. **ihm** — `ihn`: Akkusativ; `er`: Nominativ; `sein`: possessive stem.
4. **ihr** — `sie`: Nominativ/Akkusativ; `ihre`: possessive form; `ihren`: possessive form.
5. **uns** — `wir`: Nominativ; `unser`: possessive stem; `unsere`: possessive form.
6. **euch** — `du`: Nominativ; `euer`: possessive stem; `eure`: possessive form.
7. **ihnen** — `sie`: Akkusativ; `ihre`: possessive form; `ihren`: possessive form.
8. **Ihnen** — `Sie`: Nominativ/Akkusativ; `Ihre`: possessive form; `Ihren`: possessive form.
9. **mir** — `mich`: Akkusativ; `ich`: Nominativ; `mein`: possessive stem.
10. **dir** — `dich`: Akkusativ; `du`: Nominativ; `dein`: possessive stem.

## a2_praeteritum — Präteritum (war, hatte, Modalverben)

1. **war** — `warst`: du form; `waren`: plural; `wart`: ihr form.
2. **hattest** — `hatte`: ich/er form; `hatten`: plural; `hattet`: ihr form.
3. **waren** — `war`: singular; `warst`: du form; `wart`: ihr form.
4. **hattet** — `hatten`: wir/sie form; `hatte`: singular; `hattest`: du form.
5. **konnte** — `konntest`: du form; `konnten`: plural; `konntet`: ihr form.
6. **musstest** — `musste`: singular other person; `mussten`: plural; `musstet`: ihr form.
7. **durften** — `durfte`: singular; `durftest`: du form; `durftet`: ihr form.
8. **wolltet** — `wollte`: singular; `wollten`: wir/sie form; `wolltest`: du form.
9. **sollte** — `solltest`: du form; `sollten`: plural; `solltet`: ihr form.
10. **mochten** — `mochte`: singular; `mochtest`: du form; `mochtet`: ihr form.

## a2_reflexive-verben — Reflexive Verben

1. **mich** — `mir`: Dativ; `dich`: wrong person; `sich`: wrong person.
2. **dich** — `dir`: Dativ; `mich`: wrong person; `sich`: wrong person.
3. **sich** — `ihr`: Dativ; `mich`: wrong person; `dich`: wrong person.
4. **uns** — `euch`: wrong person; `sich`: wrong person; `mich`: wrong person.
5. **euch** — `uns`: wrong person; `sich`: wrong person; `dich`: wrong person.
6. **sich** — `ihnen`: Dativ; `uns`: wrong person; `euch`: wrong person.
7. **mir** — `mich`: Akkusativ; `dich`: Akkusativ/wrong person; `sich`: wrong person.
8. **dir** — `dich`: Akkusativ; `mich`: Akkusativ/wrong person; `sich`: wrong person.
9. **mich** — `mir`: Dativ; `dich`: wrong person; `sich`: wrong person.
10. **euch** — `uns`: wrong person; `sich`: wrong person; `dich`: wrong person.

## a2_wechselpraepositionen — Wechselpräpositionen

1. **dem** — `den`: Akkusativ; `der`: Nominativ; `des`: Genitiv.
2. **die** — `der`: Dativ; `den`: wrong gender; `dem`: Dativ.
3. **der** — `die`: Akkusativ; `den`: wrong gender; `das`: wrong gender.
4. **meine** — `meiner`: Dativ; `meinem`: wrong gender/case; `meinen`: wrong gender/case.
5. **ihrem** — `ihren`: Akkusativ; `ihr`: Nominativ; `ihrer`: wrong gender.
6. **dem** — `den`: Akkusativ; `der`: Nominativ; `des`: Genitiv.
7. **das** — `dem`: Dativ; `der`: wrong gender; `den`: wrong gender.
8. **die** — `der`: Dativ; `den`: wrong gender; `dem`: Dativ.
9. **den** — `die`: Akkusativ; `der`: Genitiv; `das`: singular.
10. **einer** — `eine`: Akkusativ; `einen`: wrong gender/case; `einem`: wrong gender.

## b1_adjektivdeklination — Adjektivdeklination (alle Artikel)

1. **heißer** — `heiße`: weak ending; `heißen`: wrong case; `heißes`: neuter ending.
2. **frisches** — `frische`: weak ending; `frischen`: wrong case; `frischer`: masculine ending.
3. **blaue** — `blauen`: wrong case; `blauer`: wrong case; `blaues`: neuter ending.
4. **grünen** — `grüne`: wrong gender/number; `grüner`: Nominativ; `grünem`: Dativ.
5. **warmem** — `warmen`: weak ending without article; `warmes`: Nominativ/Akkusativ; `warmer`: wrong gender.
6. **nächste** — `nächsten`: wrong weak ending; `nächster`: strong ending; `nächstes`: neuter ending.
7. **netten** — `nette`: wrong case; `netter`: strong ending after article; `nettes`: neuter ending.
8. **Rote** — `Roten`: weak ending without article; `Roter`: Genitiv ending; `Rotes`: singular ending.
9. **neuen** — `neue`: wrong case; `neues`: wrong ending; `neuem`: Dativ.
10. **alten** — `alte`: wrong case; `altem`: strong ending after article; `altes`: Nominativ/Akkusativ.

## b1_als-oder-wenn — als oder wenn

1. **als** — `wenn`: not repeated/conditional; `ob`: indirect question does not fit; `dass`: content clause does not fit.
2. **wenn** — `als`: past-only temporal connector; `ob`: indirect question does not fit; `dass`: content clause does not fit.
3. **als** — `wenn`: not repeated/conditional; `ob`: indirect question does not fit; `dass`: content clause does not fit.
4. **wenn** — `als`: past-only connector; `ob`: indirect question does not fit; `dass`: content clause does not fit.
5. **als** — `wenn`: not repeated/conditional; `ob`: indirect question does not fit; `dass`: content clause does not fit.
6. **wenn** — `als`: past-only connector; `ob`: indirect question does not fit; `dass`: content clause does not fit.
7. **als** — `wenn`: not a repeated childhood; `ob`: indirect question does not fit; `dass`: content clause does not fit.
8. **wenn** — `als`: past-only connector; `ob`: indirect question does not fit; `dass`: content clause does not fit.
9. **als wir** — `wenn wir`: not repeated/conditional; `als uns`: uns is not Nominativ; `wenn uns`: wrong pronoun and connector.
10. **wenn wir** — `als wir`: past-only connector; `wenn uns`: uns is not Nominativ; `als uns`: wrong pronoun and connector.

## b1_da-und-wo-woerter — da- und wo-Wörter

1. **Worauf** — `Woran`: wrong preposition; `Wofür`: wrong preposition; `Woraus`: wrong preposition.
2. **Wofür** — `Woran`: wrong preposition; `Womit`: wrong preposition; `Worum`: wrong preposition.
3. **Wovon** — `Woran`: wrong preposition; `Wofür`: wrong preposition; `Woraus`: wrong preposition.
4. **Womit** — `Wofür`: wrong preposition; `Woran`: wrong preposition; `Worum`: wrong preposition.
5. **Wovon** — `Woran`: wrong preposition; `Wofür`: wrong preposition; `Worüber`: wrong preposition.
6. **darauf** — `daran`: wrong preposition; `daraus`: wrong preposition; `dafür`: wrong preposition.
7. **dafür** — `daran`: wrong preposition; `damit`: wrong preposition; `darum`: wrong preposition.
8. **davon** — `daran`: wrong preposition; `dafür`: wrong preposition; `daraus`: wrong preposition.
9. **damit** — `daran`: wrong preposition; `dafür`: wrong preposition; `darum`: wrong preposition.
10. **davon** — `daran`: wrong preposition; `dafür`: wrong preposition; `darüber`: wrong preposition.

## b1_genitiv — Genitiv

1. **des** — `dem`: Dativ; `den`: wrong gender/case; `der`: wrong gender.
2. **der** — `die`: Akkusativ; `den`: wrong gender/case; `des`: wrong gender.
3. **des** — `dem`: Dativ; `das`: Nominativ/Akkusativ; `den`: wrong gender/case.
4. **der** — `die`: Akkusativ; `den`: Dativ needs Kindern; `des`: singular.
5. **eines** — `einem`: Dativ; `einen`: masculine Akkusativ; `einer`: wrong gender.
6. **meines** — `meinem`: Dativ; `meinen`: Akkusativ; `meiner`: wrong gender.
7. **unserer** — `unsere`: Akkusativ; `unseren`: wrong gender/case; `unseres`: wrong gender.
8. **deines** — `deinem`: Dativ; `deinen`: Akkusativ; `deiner`: wrong gender.
9. **der** — `die`: Akkusativ; `den`: wrong gender/case; `des`: wrong gender.
10. **dieses** — `diesem`: Dativ; `diesen`: wrong gender/case; `dieser`: wrong gender.

## b1_infinitiv-mit-zu — Infinitiv mit zu

1. **zu lernen** — `zu lerne`: finite ich form; `zu lernt`: finite er/ihr form; `zu lernst`: finite du form.
2. **zu finden** — `zu findet`: finite er form; `zu finde`: finite ich form; `zu findest`: finite du form.
3. **zu treffen** — `zu trifft`: finite er form; `zu treffe`: finite ich form; `zu triffst`: finite du form.
4. **einzukaufen** — `zu einkaufen`: zu outside separable prefix; `einkauft`: finite ending; `einkaufst`: finite ending.
5. **zuzumachen** — `zu zumachen`: zu outside separable prefix; `zumacht`: finite verb; `zugemacht`: Partizip II.
6. **aufzustehen** — `zu aufstehen`: zu outside separable prefix; `aufsteht`: finite verb; `aufgestanden`: Partizip II.
7. **zu sehen** — `zu sieht`: finite er form; `zu sehe`: finite ich form; `zu siehst`: finite du form.
8. **zu sein** — `zu ist`: finite er form; `zu bist`: finite du form; `zu seid`: finite ihr form.
9. **anzurufen** — `zu anrufen`: zu outside separable prefix; `anruft`: finite verb; `angerufen`: Partizip II.
10. **zu backen** — `zu backt`: finite er/ihr form; `zu backe`: finite ich form; `zu backst`: finite du form.

## b1_konjunktiv-ii — Konjunktiv II (würde, hätte, wäre)

1. **hätte** — `hättest`: du form; `hätten`: plural; `hättet`: ihr form.
2. **wärst** — `wäre`: ich/er form; `wären`: plural; `wärt`: ihr form.
3. **würden** — `würde`: singular; `würdest`: du form; `würdet`: ihr form.
4. **wärt** — `wäre`: singular; `wärst`: du form; `wären`: wir/sie form.
5. **hätte** — `hättest`: du form; `hätten`: plural; `hättet`: ihr form.
6. **Würdest** — `Würde`: ich/er form; `Würden`: plural; `Würdet`: ihr form.
7. **würde** — `würdest`: du form; `würden`: plural; `würdet`: ihr form.
8. **wären** — `wäre`: singular; `wärst`: du form; `wärt`: ihr form.
9. **hättet** — `hätte`: singular; `hättest`: du form; `hätten`: wir/sie form.
10. **würden** — `würde`: singular; `würdest`: du form; `würdet`: ihr form.

## b1_n-deklination — n-Deklination

1. **Studenten** — `Student`: missing -en; `Studentin`: wrong gender; `Studentinnen`: wrong number/article.
2. **Kollegen** — `Kollege`: missing -n; `Kollegin`: wrong gender; `Kolleginnen`: wrong number/article.
3. **Jungen** — `Junge`: missing -n; `Junges`: wrong ending; `Junger`: wrong ending.
4. **Polizisten** — `Polizist`: missing -en; `Polizistin`: wrong gender; `Polizistinnen`: wrong number/article.
5. **Fotografen** — `Fotograf`: missing -en; `Fotografin`: wrong gender; `Fotografinnen`: wrong number/article.
6. **Praktikanten** — `Praktikant`: missing -en; `Praktikantin`: wrong gender; `Praktikantinnen`: wrong number/article.
7. **Touristen** — `Tourist`: missing -en; `Touristin`: wrong gender; `Touristinnen`: wrong number/article.
8. **Herrn** — `Herr`: missing -n; `Herren`: plural needs die; `Herrin`: wrong gender.
9. **Architekt** — `Architekten`: oblique/plural form; `Architektin`: wrong gender; `Architektinnen`: plural verb mismatch.
10. **Elefanten** — `Elefant`: missing -en; `Elefantin`: wrong gender; `Elefantinnen`: wrong number/article.

## b1_obwohl-damit-um-zu — obwohl, damit, um … zu

1. **es regnet** — `regnet es`: question order; `es regnen`: wrong conjugation; `es regnest`: wrong conjugation.
2. **es kalt ist** — `es kalt sein`: Infinitiv instead of finite verb; `ist es kalt`: question order; `es kalt sind`: wrong conjugation.
3. **wir ein Auto haben** — `wir ein Auto hast`: wrong conjugation; `haben wir ein Auto`: question order; `wir ein Auto hat`: wrong conjugation.
4. **du mich verstehst** — `du verstehst mich`: verb not last; `verstehst du mich`: question order; `du mich versteht`: wrong conjugation.
5. **frische Luft hereinkommt** — `frische Luft kommt herein`: main-clause prefix placement; `kommt frische Luft herein`: question order; `frische Luft hereinkommen`: wrong conjugation.
6. **ihr sie findet** — `ihr findet sie`: verb not last; `findet ihr sie`: question order; `ihr sie finden`: wrong conjugation.
7. **zu kochen** — `kocht`: finite verb; `koche`: finite verb; `kochen zu`: zu after Infinitiv.
8. **zu kaufen** — `kauft`: finite verb; `kaufe`: finite verb; `kaufen zu`: zu after Infinitiv.
9. **zu erreichen** — `erreicht`: finite verb; `erreiche`: finite verb; `erreichen zu`: zu after Infinitiv.
10. **zu sprechen** — `spricht`: finite verb; `spreche`: finite verb; `sprechen zu`: zu after Infinitiv.

## b1_passiv-praesens-praeteritum — Passiv Präsens und Präteritum

1. **wird** — `werden`: plural form; `wirst`: du form; `werdet`: ihr form.
2. **werden** — `wird`: singular form; `wirst`: du form; `werdet`: ihr form.
3. **werde** — `wird`: er form; `wirst`: du form; `werden`: plural form.
4. **wirst** — `wird`: er form; `werdet`: ihr form; `werden`: plural form.
5. **werdet** — `werden`: wir/sie form; `wird`: singular form; `wirst`: du form.
6. **wurde** — `wurden`: plural form; `wurdest`: du form; `wurdet`: ihr form.
7. **wurden** — `wurde`: singular form; `wurdest`: du form; `wurdet`: ihr form.
8. **wurde** — `wurden`: plural form; `wurdest`: du form; `wurdet`: ihr form.
9. **wurdest** — `wurde`: ich/er form; `wurden`: plural form; `wurdet`: ihr form.
10. **wurdet** — `wurden`: wir/sie form; `wurde`: singular form; `wurdest`: du form.

## b1_plusquamperfekt — Plusquamperfekt

1. **hatte** — `war`: wrong auxiliary; `hattest`: du form; `hattet`: ihr form.
2. **war** — `hatte`: wrong auxiliary; `warst`: du form; `wart`: ihr form.
3. **hattest** — `warst`: wrong auxiliary; `hatten`: plural; `hattet`: ihr form.
4. **waren** — `hatten`: wrong auxiliary; `war`: singular; `wart`: ihr form.
5. **hattet** — `wart`: wrong auxiliary; `hatte`: singular; `hattest`: du form.
6. **waren** — `hatten`: wrong auxiliary; `war`: singular; `warst`: du form.
7. **hatte** — `war`: wrong auxiliary; `hatten`: plural; `hattet`: ihr form.
8. **warst** — `hattest`: wrong auxiliary; `waren`: plural; `wart`: ihr form.
9. **hatten** — `waren`: wrong auxiliary; `hatte`: singular; `hattet`: ihr form.
10. **wart** — `hattet`: wrong auxiliary; `war`: singular; `warst`: du form.

## b1_relativsaetze — Relativsätze

1. **der** — `den`: Akkusativ; `dem`: Dativ; `dessen`: possessive Genitiv without noun.
2. **der** — `die`: Akkusativ; `den`: wrong gender; `deren`: possessive Genitiv without noun.
3. **das** — `dem`: Dativ; `der`: wrong gender; `dessen`: possessive Genitiv without noun.
4. **den** — `der`: Nominativ; `dem`: Dativ; `dessen`: possessive Genitiv without noun.
5. **die** — `denen`: Dativ; `der`: singular/Genitiv; `deren`: possessive Genitiv without noun.
6. **denen** — `die`: Nominativ/Akkusativ; `den`: not relative Dativ form; `deren`: possessive Genitiv without noun.
7. **dessen** — `deren`: feminine/plural possessor; `dem`: Dativ cannot modify Brot; `den`: Akkusativ cannot modify Brot.
8. **deren** — `dessen`: masculine/neuter possessor; `der`: Dativ cannot modify Fahrrad; `die`: article duplicates noun phrase.
9. **dem** — `das`: Akkusativ; `den`: wrong gender; `dessen`: possessive Genitiv without noun.
10. **die** — `der`: Dativ; `denen`: plural Dativ; `deren`: possessive Genitiv without noun.

## b1_verben-mit-praepositionen — Verben mit Präpositionen (approved Task 1)

1. **warten auf + Akkusativ**: `an` cannot introduce the awaited object with warten; `über` cannot introduce it either; `aus` neither expresses that relationship nor permits den Bus (it requires Dativ).
2. **sich interessieren für + Akkusativ**: `an` belongs to constructions such as interessiert sein an, not sich interessieren an; `mit` is not the governed preposition and would require moderner Technik; `um` does not introduce the object of interest with this verb.
3. **teilnehmen an + Dativ**: `zu` cannot introduce the course participated in with teilnehmen; `für` is not that complement and requires Akkusativ rather than einem Deutschkurs; `über` does not introduce the event participated in.
4. **sich bedanken bei + Dativ**: `an` cannot introduce the person being thanked; `über` cannot introduce that recipient either; `zu` is not the recipient preposition for sich bedanken (the reason is already supplied by für ihre Hilfe).
5. **träumen von + Dativ**: `über` is not the standard complement for the dream's content; `an` is not the complement either; `für` is not the complement and requires Akkusativ rather than einer Reise.
6. **bitten um + Akkusativ**: `auf` cannot introduce the requested item; `an` cannot introduce it either; `mit` would mark an instrument rather than the requested item and requires einem Stift, not einen Stift.
7. **sich beschäftigen mit + Dativ**: `für` does not introduce the subject being worked on and requires Akkusativ; `an` is used with arbeiten an, not sich beschäftigen an; `um` does not fit the verb and requires Akkusativ rather than dem neuen Programm.
8. **sich verlassen auf + Akkusativ**: `an` cannot introduce the person relied on; `mit` is not the complement and would require mir; `zu` is not the complement and would also require mir.
9. **abhängen von + Dativ**: `an` confuses abhängen von with hängen an; `über` cannot introduce what this decision depends on; `für` does not fit abhängen and requires Akkusativ rather than dem Wetter.
10. **gehören zu + Dativ**: `an` does not express membership with gehören; `für` does not express membership and would require meine Sammlung; `über` does not express membership in this collection.

## b2_adjektive-nomen-mit-praepositionen — Adjektive und Nomen mit Präpositionen

1. **mit** — `für`: wrong preposition/case; `an`: wrong preposition; `um`: wrong preposition/case.
2. **auf** — `an`: wrong preposition; `mit`: wrong preposition/case; `von`: wrong preposition/case.
3. **für** — `an`: wrong preposition; `mit`: wrong preposition/case; `von`: wrong preposition/case.
4. **an** — `für`: requires Akkusativ and not this construction; `über`: wrong preposition; `um`: wrong preposition/case.
5. **für** — `an`: wrong preposition; `mit`: wrong preposition/case; `von`: wrong preposition/case.
6. **an** — `für`: wrong preposition/case; `über`: wrong preposition; `um`: wrong preposition/case.
7. **auf** — `an`: wrong preposition; `mit`: wrong preposition/case; `von`: wrong preposition/case.
8. **nach** — `für`: wrong preposition/case; `um`: wrong preposition/case; `durch`: wrong preposition/case.
9. **an** — `für`: wrong preposition/case; `über`: wrong preposition; `um`: wrong preposition/case.
10. **für** — `an`: wrong preposition; `mit`: wrong preposition/case; `von`: wrong preposition/case.

## b2_futur-i-und-ii — Futur I und II

1. **einkaufen** — `einkaufe`: finite verb; `einkauft`: finite verb; `einkaufst`: finite verb.
2. **ziehen** — `zogen`: finite Präteritum; `zieht`: finite verb; `ziehst`: finite verb.
3. **besuchen** — `besucht`: Partizip II not Infinitiv; `besuchte`: finite verb; `besuchst`: finite verb.
4. **finden** — `gefunden`: Partizip II not Infinitiv; `findet`: finite verb; `findest`: finite verb.
5. **kennenlernen** — `kennengelernt`: Partizip II not Infinitiv; `kennenlernt`: finite verb; `kennenlernst`: finite verb.
6. **gelesen haben** — `lesen haben`: Infinitiv instead of Partizip II; `gelesen sein`: wrong auxiliary; `gelesen hat`: finite auxiliary.
7. **angekommen sein** — `ankommen sein`: Infinitiv instead of Partizip II; `angekommen haben`: wrong auxiliary; `angekommen ist`: finite auxiliary.
8. **vorbereitet haben** — `vorbereiten haben`: Infinitiv instead of Partizip II; `vorbereitet sein`: wrong auxiliary for object alles; `vorbereitet hat`: finite auxiliary.
9. **zurückgekehrt sein** — `zurückkehren sein`: Infinitiv instead of Partizip II; `zurückgekehrt haben`: wrong auxiliary; `zurückgekehrt bist`: finite auxiliary.
10. **gesehen haben** — `sehen haben`: Infinitiv instead of Partizip II; `gesehen sein`: wrong auxiliary; `gesehen habt`: finite auxiliary.

## b2_konjunktiv-i — Konjunktiv I (indirekte Rede)

1. **sei** — `seist`: du form; `seien`: plural; `seiet`: ihr form.
2. **habe** — `habest`: du form; `haben`: plural; `habet`: ihr form.
3. **komme** — `kommest`: du form; `kommen`: plural; `kommet`: ihr form.
4. **könne** — `könnest`: du form; `können`: plural; `könnet`: ihr form.
5. **müsse** — `müssest`: du form; `müssen`: plural; `müsset`: ihr form.
6. **fahre** — `fahrest`: du form; `fahren`: plural; `fahret`: ihr form.
7. **wohne** — `wohnest`: du form; `wohnen`: plural; `wohnet`: ihr form.
8. **habe** — `sei`: wrong auxiliary; `habest`: du form; `habet`: ihr form.
9. **sei** — `habe`: wrong auxiliary; `seist`: du form; `seiet`: ihr form.
10. **werde** — `werdest`: du form; `werden`: plural; `werdet`: ihr form.

## b2_konjunktiv-ii-vergangenheit — Konjunktiv II Vergangenheit

1. **hätte** — `wäre`: wrong auxiliary; `hättest`: du form; `hättet`: ihr form.
2. **wärst** — `hättest`: wrong auxiliary; `wären`: plural; `wärt`: ihr form.
3. **wären** — `hätten`: wrong auxiliary; `wäre`: singular; `wärst`: du form.
4. **hättet** — `wärt`: wrong auxiliary; `hätte`: singular; `hättest`: du form.
5. **hätte** — `wäre`: wrong auxiliary; `hätten`: plural; `hättet`: ihr form.
6. **wäre** — `hätte`: wrong auxiliary; `wärst`: du form; `wärt`: ihr form.
7. **gelesen hätte** — `hätte gelesen`: auxiliary not last; `gelesen wäre`: wrong auxiliary; `lesen hätte`: Infinitiv not Partizip II.
8. **geblieben wärt** — `wärt geblieben`: auxiliary not last; `geblieben hättet`: wrong auxiliary; `bleiben wärt`: Infinitiv not Partizip II.
9. **mitgenommen hättest** — `hättest mitgenommen`: auxiliary not last; `mitgenommen wärst`: wrong auxiliary; `mitnehmen hättest`: Infinitiv not Partizip II.
10. **losgefahren wären** — `wären losgefahren`: auxiliary not last; `losgefahren hätten`: wrong auxiliary; `losfahren wären`: Infinitiv not Partizip II.

## b2_konnektoren — Konnektoren (dennoch, folglich …)

1. **gehen wir** — `wir gehen`: subject before verb; `wir geht`: wrong order/agreement; `geht wir`: wrong agreement.
2. **können wir** — `wir können`: subject before verb; `wir kann`: wrong order/agreement; `kann wir`: wrong agreement.
3. **hat die Wohnung** — `die Wohnung hat`: subject before verb; `die Wohnung haben`: wrong order/agreement; `haben die Wohnung`: plural verb with singular Wohnung.
4. **gehe ich** — `ich gehe`: subject before verb; `ich geht`: wrong order/agreement; `geht ich`: wrong agreement.
5. **fährt Ali** — `Ali fährt`: subject before verb; `Ali fahren`: wrong order/agreement; `fahren Ali`: wrong agreement.
6. **kannst du** — `du kannst`: subject before verb; `du kann`: wrong order/agreement; `kann du`: wrong agreement.
7. **haben wir** — `wir haben`: subject before verb; `wir hat`: wrong order/agreement; `hat wir`: wrong agreement.
8. **räumen wir** — `wir räumen`: subject before verb; `wir räumt`: wrong order/agreement; `räumt wir`: wrong agreement.
9. **muss ich** — `ich muss`: subject before verb; `ich musst`: wrong order/agreement; `musst ich`: wrong agreement.
10. **haben wir** — `wir haben`: subject before verb; `wir hat`: wrong order/agreement; `hat wir`: wrong agreement.

## b2_nomen-verb-verbindungen — Nomen-Verb-Verbindungen

1. **treffen** — `nehmen`: not this collocation; `gehen`: cannot take this object; `stehen`: cannot take this object.
2. **steht** — `stellt`: stellen needs an agent and object; `nimmt`: not this collocation; `macht`: not this collocation.
3. **stellen** — `nehmen`: not this collocation; `gehen`: cannot take this object; `stehen`: cannot take this object.
4. **ziehen** — `geben`: not this collocation; `stehen`: cannot take this object; `gehen`: cannot take this object.
5. **kommt** — `stellt`: stellen requires a different construction; `nimmt`: not this collocation; `macht`: not this collocation.
6. **nehmen** — `machen`: not this collocation; `gehen`: cannot take this object; `stehen`: cannot take this object.
7. **machen** — `nehmen`: not this collocation; `gehen`: cannot take this object; `stehen`: cannot take this object.
8. **gibt** — `macht`: not this collocation; `geht`: cannot take this object; `steht`: cannot take this object.
9. **aufnehmen** — `gehen`: not this collocation; `stehen`: would require in Kontakt; `kommen`: would require in Kontakt.
10. **tritt** — `nimmt`: not this collocation; `macht`: not this collocation; `stellt`: not this collocation.

## b2_nominalisierung — Nominalisierung

1. **Telefonieren** — `Telefoniert`: finite form not noun; `Telefoniere`: finite form not noun; `Telefonierst`: finite form not noun.
2. **Kochen** — `Kocht`: finite form; `Koche`: finite form; `Kochst`: finite form.
3. **Spülen** — `Spült`: finite form; `Spüle`: wrong gender/form for dem; `Spülst`: finite form.
4. **Lernen** — `Lernt`: finite form; `Lerne`: finite form; `Lernst`: finite form.
5. **Gute** — `Guten`: wrong ending; `Guter`: wrong ending; `Gutes`: strong ending after alles.
6. **Neues** — `Neue`: missing strong ending; `Neuen`: wrong case; `Neuer`: masculine ending.
7. **Angestellte** — `Angestellten`: plural conflicts with hilft; `Angestellter`: masculine; `Angestelltes`: neuter.
8. **Einheimischer** — `Einheimische`: wrong gender/ending; `Einheimischen`: wrong case; `Einheimischem`: Dativ.
9. **Reisenden** — `Reisende`: wrong case; `Reisender`: Nominativ; `Reisendes`: wrong case.
10. **Aufstehen** — `Aufsteht`: finite form; `Aufstehe`: finite form; `Aufstehst`: finite form.

## b2_partizip-als-adjektiv — Partizip als Adjektiv

1. **lachende** — `lachenden`: wrong weak ending; `lachendes`: strong ending after article; `lachender`: wrong gender.
2. **ankommenden** — `ankommende`: wrong ending; `ankommender`: Nominativ ending; `ankommendes`: neuter ending.
3. **wartende** — `wartenden`: wrong case; `wartender`: wrong gender; `wartendes`: wrong gender.
4. **reisenden** — `reisende`: wrong ending; `reisender`: Genitiv ending; `reisendes`: singular ending.
5. **Fließendes** — `Fließende`: wrong gender/number; `Fließenden`: wrong case; `Fließender`: masculine ending.
6. **geöffnete** — `geöffneten`: wrong weak ending; `geöffneter`: wrong gender/case; `geöffnetes`: neuter ending.
7. **gebügelte** — `gebügelten`: wrong weak ending; `gebügeltes`: strong ending after article; `gebügelter`: wrong gender.
8. **geliehenen** — `geliehene`: wrong case; `geliehenem`: strong ending after article; `geliehenes`: Nominativ/Akkusativ.
9. **geschriebene** — `geschriebenen`: wrong case; `geschriebener`: wrong case; `geschriebenes`: neuter ending.
10. **gebackenen** — `gebackene`: wrong case; `gebackenem`: Dativ; `gebackener`: wrong gender.

## b2_passiv-mit-modalverben — Passiv mit Modalverben

1. **ausgefüllt werden** — `ausgefüllt wird`: finite werden after modal; `ausfüllen werden`: Infinitiv instead of Partizip II; `ausgefüllt worden`: worden needs sein.
2. **geputzt werden** — `geputzt wird`: finite werden after modal; `putzen werden`: Infinitiv instead of Partizip II; `geputzt worden`: worden needs sein.
3. **repariert werden** — `repariert wird`: finite werden after modal; `reparieren werden`: Infinitiv instead of Partizip II; `repariert worden`: worden needs sein.
4. **blockiert werden** — `blockiert wird`: finite werden after modal; `blockieren werden`: Infinitiv instead of Partizip II; `blockiert worden`: worden needs sein.
5. **gebacken werden** — `gebacken wird`: finite werden after modal; `backen werden`: Infinitiv instead of Partizip II; `gebacken worden`: worden needs sein.
6. **geliefert werden** — `geliefert wurde`: finite werden after modal; `liefern werden`: Infinitiv instead of Partizip II; `geliefert worden`: worden needs sein.
7. **bestellt werden** — `bestellt wurden`: finite werden after modal; `bestellen werden`: Infinitiv instead of Partizip II; `bestellt worden`: worden needs sein.
8. **abgegeben werden** — `abgegeben wurde`: finite werden after modal; `abgeben werden`: Infinitiv instead of Partizip II; `abgegeben worden`: worden needs sein.
9. **aufgeräumt werden** — `aufgeräumt wurde`: finite werden after modal; `aufräumen werden`: Infinitiv instead of Partizip II; `aufgeräumt worden`: worden needs sein.
10. **bezahlt werden** — `bezahlt wird`: finite werden after modal; `bezahlen werden`: Infinitiv instead of Partizip II; `bezahlt worden`: worden needs sein.

## b2_praepositionen-mit-genitiv — Präpositionen mit Genitiv (approved Task 1)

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

## b2_relativsaetze-mit-praeposition — Relativsätze mit Präposition

1. **mit der** — `mit die`: Akkusativ after mit; `mit dem`: wrong gender; `mit denen`: plural.
2. **mit denen** — `mit den`: article instead of relative pronoun; `mit die`: Akkusativ; `mit der`: singular.
3. **für das** — `für dem`: Dativ; `für der`: wrong gender/case; `für denen`: plural Dativ.
4. **auf den** — `auf der`: wrong gender; `auf das`: wrong gender; `auf denen`: plural.
5. **von der** — `von die`: Akkusativ; `von dem`: wrong gender; `von denen`: plural.
6. **mit dem** — `mit das`: Akkusativ; `mit der`: wrong gender; `mit denen`: plural.
7. **an dem** — `an das`: wrong gender/case; `an der`: wrong gender; `an denen`: plural.
8. **bei der** — `bei die`: Akkusativ; `bei dem`: wrong gender; `bei denen`: plural.
9. **ohne das** — `ohne dem`: Dativ; `ohne der`: wrong gender/case; `ohne denen`: plural Dativ.
10. **über die** — `über das`: singular; `über der`: wrong case/number; `über dem`: singular Dativ.

## b2_zweiteilige-konnektoren — Zweiteilige Konnektoren

1. **oder** — `noch`: belongs to weder; `als auch`: belongs to sowohl; `sondern`: requires negated first term.
2. **noch** — `oder`: wrong pair; `als auch`: wrong pair; `sondern`: wrong pair.
3. **als auch** — `oder`: wrong pair; `noch`: wrong pair; `sondern`: wrong pair.
4. **sondern** — `oder`: does not complete pair; `noch`: does not complete pair; `als`: does not complete pair.
5. **desto** — `weil`: requires verb-final clause; `obwohl`: requires verb-final clause; `damit`: requires verb-final clause.
6. **oder** — `noch`: belongs to weder; `als auch`: belongs to sowohl; `sondern`: requires negated first term.
7. **noch** — `oder`: wrong pair; `als auch`: wrong pair; `sondern`: wrong pair.
8. **als auch** — `oder`: wrong pair; `noch`: wrong pair; `sondern`: wrong pair.
9. **sondern** — `oder`: does not complete pair; `noch`: does not complete pair; `als`: does not complete pair.
10. **aber** — `sondern`: requires negation; `als auch`: requires sowohl; `noch`: does not complete zwar pair or fit word order.
