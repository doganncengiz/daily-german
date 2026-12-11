# Plan: from text stock to the App Store

Written 2026-12-08. The user's checklist with the current state of every
item is `TAKIP.md` (Turkish, same folder). This is the order of work for the reader app described
in `AGENTS.md` (same folder). It says what gets done, who does it and what
has to be true before the next phase starts. It gives no dates: each phase
starts when the user says so.

Who does what:
- **User**: decides, pays for accounts, tests on the phone, pastes prompts
  into Codex, pushes with GitHub Desktop.
- **Claude**: writes texts and code, checks Codex's work, keeps the briefs
  current.
- **Codex**: fact-checks texts, writes extra topics, reviews code.

## Where we are

| Part | State on 2026-12-09 |
|---|---|
| Texts | 101 topics, 505 texts (A1–C1), all pass the build check. 62 everyday-life topics; the first 33 fact-checked afterwards, the other 29 written from official sources. Open: level-specific questions for the newest 15 (Codex, Task 7). |
| Vocabulary | 5 marked words per text with 6 translations. Every-word dictionary `lesen_woerterbuch.json` covers every word of all 101 topics, including titles and questions (10,846 forms, 2026-12-10). Used by `build_feed.py`. |
| Audio | Paused. Azure chosen, key not yet provided. Old Piper files no longer match the revised texts. |
| Content feed | Does not exist. Texts are only embedded in `website/lesen.html`. |
| App code | None. |
| Store | No Apple Developer account, no name, no privacy policy. |

## Version 1 (agreed 2026-12-08)

Reader with level switch, **tap any word** for its meaning, narration,
three questions per text, **saved words with flashcards**, progress on the
phone, topics sorted by area of life. Free, no ads, no accounts. Grammar
notes come in version 2.

## Phase 1: finish the content

1. **Word dictionary.** The texts contain about 67,600 words and 8,500
   distinct word forms (3,700 of them occur once). Build
   `lesen_woerterbuch.json`: each form points to its dictionary form (noun
   with article, verb in the infinitive) and that entry carries the six
   translations. Steps:
   a. Script lists all forms with one example sentence each.
   b. Claude writes the entries in batches; a script checks that every form
      in every text resolves.
   c. Codex spot-checks 300 random entries per language and all entries
      where one form has two meanings (`sein`, `Bank`, `Schloss`).
   d. The build fails when a text contains a form the dictionary lacks, so
      each new daily topic adds its missing words.
   Known limit: one meaning per form. The five marked words keep their
   text-specific meaning and take priority when tapped.
2. **Text stock.** Read and correct Codex's 14 new topics (Task 4). Keep
   adding one topic per daily lesson. Goal for launch: 100 topics.
3. **Human review.** Before release a German teacher reads a sample of each
   level, and one native speaker per translation language reads a sample of
   word entries. Open: who (see "Needed from the user").
4. **Audio.** The Azure key is in `.env` (resource in Sweden Central, free
   tier F0: 500,000 characters a month). Five voice samples of one A1 and
   one C1 text are in `stimmproben/`; the user picks. Decision 2026-12-09:
   stay on the free tier. The stock is about 674,000 characters, so it is
   generated over two or more months, at most 350,000 characters of reader
   text a month, leaving the rest for the daily lessons (which are to move
   from Piper to the same Azure voice). A1 and A2 are spoken more slowly.

Done when: every word in every text resolves in the dictionary, every text
has matching audio, the review samples are back and their corrections are
in.

## Phase 2: content feed

The website build also writes plain files the app can download:
`lesen/index.json` (id, title, area, levels, date checked, version number
per topic) and one JSON file per topic, next to the MP3s and the
dictionary. The app asks for the index, downloads what is new and keeps it
on the phone. New topics then appear without an app update.

Done when: the files are live on the website and a script confirms that
every file named in the index can be fetched.

## Phase 3: build the app

Stack (confirmed 2026-12-09): React Native with Expo, TypeScript. Built screen by
screen; the user sees each one in the iPhone simulator before the next
starts.

1. Project setup, navigation, colours and fonts.
2. Download and storage of the feed; offline behaviour.
3. Topic list by area of life, with finished marks.
4. Reader: level switch, text, tap any word, save a word.
5. Narration player: play/pause, back 10 seconds, speed.
6. Questions with instant feedback.
7. Saved words and flashcards.
8. Settings: translation language (right-to-left for Arabic and Persian),
   text size.
9. Loading, empty, offline and error states on every screen.

Codex reviews the code after steps 2, 4 and 7.

Done when: on the user's own iPhone, a new user can install, read a text at
each level, tap words, listen, answer, save words and practise them, with
the phone offline after the first download.

## Phase 4: test with real learners

1. Apple Developer account (99 USD a year); needed from here on.
2. Build with Expo's build service and upload to TestFlight.
3. Invite the user's German class and a few friends (10–20 people, at least
   one reader per translation language).
4. Collect what they could not do or did not understand; fix; second
   round if needed.

Done when: testers finish a text without help and no crash is open.

## Phase 5: App Store release

1. **Name** that sounds right in English and German; check it is free in
   the App Store and as a web address.
2. App icon and screenshots (6.9-inch and 6.5-inch iPhone sizes).
3. Store text in English and German: name, subtitle, description, keywords.
4. **Privacy policy page** on the website and the privacy answers in App
   Store Connect ("no data collected" as long as there are no ads,
   accounts or analytics).
5. Support address and a contact e-mail.
6. Age rating questionnaire, content rights statement (all texts are our
   own; no Readle material).
7. Submit for review. Typical points Apple rejects on: crashes, broken
   links, placeholder text, an app that is only a website wrapper. Ours is
   a native app with offline content.
8. Release manually after approval.

Done when: the app is live in the German, Austrian, Swiss and Turkish App
Stores (other countries can follow at no cost).

## Phase 6: after launch

- New topics arrive through the feed every day; app updates only for new
  features.
- Fix what reviews and testers report.
- Version 2 candidates: grammar notes per text, Android release, "watch an
  ad to unlock" or another way to earn money (needs Apple's tracking
  prompt, an EU consent dialog and a longer privacy policy), dark mode.

## Needed from the user

| What | Needed for |
|---|---|
| Azure key in `.env` (never in chat) | Phase 1, audio |
| Who can review German and each translation language | Phase 1, review |
| ~~Yes or no to Expo + TypeScript~~ yes, 2026-12-09 | Phase 3 |
| Apple Developer account (99 USD a year, needs an Apple ID with two-factor sign-in) | Phase 4 |
| The name | Phase 5 |
| A contact e-mail to show in the store | Phase 5 |

## Risks

- **Wrong facts in everyday-life topics.** People act on them. Kept down by
  the official-source check, the `stand` date shown in the app and a yearly
  re-check.
- **Translation quality** in six languages without native reviewers.
- **Dictionary without context**: a form with two meanings shows the more
  common one.
- **Synthetic voice** where Readle advertises human readers.
- **One person, no backend**: fine for version 1; accounts or sync would
  change that.
