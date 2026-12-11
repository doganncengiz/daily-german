# App brief: graded German reader (working title "Lesen A1–C1")

This is the shared brief for every agent or LLM that plans, writes or reviews
code in `app/`. The website has its own brief in `../AGENTS.md`; read that one
only for the content format (`lesen/*.json` under "Data schemas").

**Status (2026-12-09): planning. No code yet.** Order agreed with the user
on 2026-12-09: (1) architecture principles, this file; (2) design the feed
schema; (3) build a sample feed package; (4) independent Codex review;
(5) generate the feed for all topics; (6) MVP; (7) iPhone tests and
TestFlight; (8) Android tests and release. The reading-screen prototype
(`CODEX_APP.md`, Task 1) waits until after step 4. The order of work from
content to the App Store is in `PLAN.md`; the user's checklist with the
current state is `TAKIP.md` (Turkish, update it whenever an item changes). The user wants to discuss
each step before it is built. Do not scaffold, install or generate anything
that is not listed under "Next step".

## What it does

A mobile reading app for learners of German, modelled on the app Readle. Each
topic is one short story told five times, once per level: A1, A2, B1, B2, C1.
The learner reads the level that feels easy, then the next one up; the content
is already familiar, so only the language gets harder. Per text: tap a marked
word to see its translation, listen to narration, answer three questions.

## Who it is for

Adult learners of German, A1 to C1, many of them immigrants in Germany.
Translation languages: English, Turkish, Albanian, Ukrainian, Arabic, Persian
(Arabic and Persian are right-to-left). The app is meant for the **public App
Store**, iPhone first, Android later.

## Version 1

In:
- Topic list, grouped by area of life (`bereich`), with a mark for finished
  texts.
- Reader: level switch (A1–C1), every word tappable (dictionary), the five
  marked words with their text-specific meaning.
- Saved words with flashcard practice.
- Narration player: play/pause, back 10 seconds, speed 0.75 / 1 / 1.25.
- Three multiple-choice questions per text with instant feedback.
- Progress saved on the phone.
- Settings: translation language.
- Works offline for texts already opened.

Not in version 1 (do not build, do not prepare hooks for):
- Accounts, login, cloud sync, any backend of our own.
- Payments or subscriptions.
- AI features inside the app (generated texts, chat, speech scoring).
- Push notifications, streaks, social features.
- The daily lessons, vocabulary trainer and speaking pages of the website.

## Tech stack (confirmed by the user on 2026-12-09)

- React Native + Expo, TypeScript. One codebase, so Android is a later
  release, not a rewrite.
- Expo Router for navigation.
- Local storage on the device for progress and settings.
- Expo's audio module for narration.
- No backend. Content is downloaded as static files (see next section).

Why: the likely audience (newcomers in Germany) is mostly on Android, so
one codebase for both platforms matters more than the last bit of
iPhone-only polish. Reading, lists, navigation, audio and haptics use the
platforms' own components, so the user-visible difference to a Swift app is
small. Swift would win on brand-new iOS design features and widgets, which
version 1 does not need. If the word-tap reader does not feel native on a
real iPhone, only that screen may be reconsidered.

## Architecture principles (agreed 2026-12-09)

1. **Offline first.** After a topic is downloaded, it works without a
   connection: text, dictionary, questions and its audio once played or
   downloaded. Every screen has an offline state.
2. **Content is separate from code.** The app ships no texts. It downloads
   the feed built from `../lesen/` by the website build. New topics and text
   fixes reach users without an app release.
3. **Content versioning never touches learner data.**
   - Progress is keyed by `topic id + level`; saved words by lemma. Nothing
     the learner owns points at text content, paragraph positions or file
     names.
   - A topic id never changes or gets reused once published.
   - The feed index carries a version (content hash) per topic; the app
     re-downloads only changed topics and keeps the old copy until the new
     one is complete.
   - The feed has a `schema` number. The app ignores fields it does not
     know; a breaking change gets a new schema number and the build keeps
     serving the old one until the apps in use have moved on.
4. **Cross-platform from day one.** iPhone first, but no iOS-only library
   without an Android equivalent; check Android in the simulator at each
   step, release it in step 8.
5. **Simple modules, no speculative structure.** Code is split by feature
   (feed, reader, audio, words, settings) with plain functions and hooks.
   Future AI, speech or personalisation features are not prepared for: no
   plugin layers, no abstractions with one implementation. A clean split
   is enough to add them later.
6. **Expo Go for prototypes only.** Day-to-day work moves to a development
   build when the first native-only need appears (lock-screen audio
   controls) and at the latest in step 7. Release builds come from Expo's
   build service; nothing in production depends on Expo Go.
7. **Checks that let Claude and Codex review each other.**
   - `npx tsc --noEmit` and the tests pass before any hand-over.
   - Unit tests for the logic that can silently break: tokenising and word
     lookup, feed parsing and versioning, storage migrations. No snapshot
     tests of screens.
   - The feed has a validator script; the build fails when it fails.
   - Every task ends with a short report (what changed, how it was checked,
     what needs a real phone). The other agent reviews against this file.
8. **No paid services or own backend in the MVP.** Static files, the Azure
   free tier for narration, local storage on the phone. Anything that costs
   money or needs a server is a user decision.

## Content and data

- The texts are produced in the parent project: one JSON file per topic in
  `../lesen/`, narration as `../audio/lesen-<id>-<level>.mp3`. Schema: see
  `../AGENTS.md`, "Data schemas", `lesen/*.json`.
- **The app only reads content. Nothing in `app/` may edit `../lesen/`,
  `../audio/` or the website build scripts** without the user agreeing first.
- Planned delivery: the website build publishes a topic index and the topic
  files as plain JSON next to the MP3s, and the app downloads them. New
  topics then appear without an app update. This feed does not exist yet;
  today the data is only embedded in `website/lesen.html`.
- A new reader topic is written every day together with the daily lesson. On
  2026-12-09 there are 101 topics (505 texts); 62 are everyday-life topics
  checked against official sources (field `stand`).
- Content rules that the app must not undermine: no politics; texts are
  retellings of our own lessons.

## Design

- Calm, text-first reading screen; generous line height; large tap targets.
- Reader colours used on the website: background `#f1ecf6`, accent `#5a4578`,
  soft accent `#8a78a6`. Treat as the starting point.
- Interface language German (short labels a beginner can read), translations
  in the learner's language.
- Right-to-left layout for Arabic and Persian translations.
- Dark mode: undecided.

## Rules

- TypeScript everywhere; functional components with hooks.
- Every screen handles loading, empty, offline and error states.
- No secrets or API keys in the app.
- No tracking or analytics in version 1; the app collects no personal data.
- Keep dependencies few; say why when you add one.
- Do not copy Readle's name, texts, artwork or screen designs. It is a
  benchmark for the idea only.
- Record every decision in "Decisions" with the date and the reason, and
  move answered items out of "Open questions".
- Commit only when the user asks. The user pushes with GitHub Desktop.

## Commands

None yet. When the project is scaffolded, list here how to install, run on
the iPhone simulator, type-check and test.

## Decisions

- 2026-12-07: Public App Store app, not a private class tool (user).
- 2026-12-07: iPhone first, Android later (user).
- 2026-12-07: The app lives in `app/` inside the Daily German repository,
  with this file as its brief (user).
- 2026-12-07: Every step is discussed with the user before it is built
  (user).

- 2026-12-07: The name is decided later; keep the working title. It should
  sound good to both English and German speakers (user).
- 2026-12-07: Product direction: match what Readle offers, then add
  something of our own on top (user). The feature list is not agreed yet.

- 2026-12-07: **Positioning: topics from real life in Germany** (user likes
  this most). The reader is for people who live in Germany or plan to:
  offices and paperwork, transport, work, money, customs and holidays. This
  is what sets it apart from Readle's general stories and news.

- 2026-12-07: Narration will use Microsoft Azure neural voices instead of
  the local Piper voice (user). Waiting for the user's Azure key.

- 2026-12-08: Version 1 features: reader, tap any word, narration, quiz,
  saved words with flashcards; grammar notes in version 2 (user agreed to
  Claude's proposal). Free and without ads at launch.
- 2026-12-08: The work follows `PLAN.md` (user asked for a deployment plan).
- 2026-12-09: Stack is React Native + Expo + TypeScript (user). Reason: the
  likely audience (newcomers in Germany learning German) is mostly on
  Android, so one codebase for both platforms matters. The user worries
  about UX quality: build native-feeling screens (platform gestures, haptics,
  system fonts and text sizes, smooth lists), and let the user judge each
  screen on a real iPhone, not only the simulator.
- 2026-12-11: Prototype tested on the user's iPhone (Expo Go). Word
  meanings work well; no complaint about feel, so React Native stays. The
  user dislikes the colours, the layout and how the text is set; a design
  pass comes next (Claude proposes directions, the user picks, Codex
  builds).
- 2026-12-11: Level is chosen on the topic list, before opening a topic,
  and remembered; topics open at that level. The reader keeps a small level
  switch in the header ("A2 ▾") for comparing levels, not the big segmented
  bar (user agreed to Claude's proposal).
- 2026-12-11: Translation language is set in Settings, not with chips in
  the word panel; tapping a word shows its meaning in that language (user).
- 2026-12-11: Example sentences per dictionary entry: not in version 1
  (user: "maybe later"). Cheap alternative proposed: saved words keep the
  sentence from the text where they were tapped.
- 2026-12-11: Design direction: editorial look like The Athletic (user's
  reference): white ground, serif headlines (iOS system serif "New York";
  no proprietary fonts), area circles on top, "Für dich" feed from the
  areas the user follows, floating tab bar. Mockup:
  https://claude.ai/artifact/KHr3RzRBynHEByNZMXUUEc
- 2026-12-11: Stock photos per topic (Unsplash/Pexels, credits kept in a
  list, no identifiable people on sensitive topics): wanted, but later
  (user: "ileride").
- 2026-12-11: A "Spiel" tab with games (Kahoot-like) is wanted later, not in
  version 1. Single-player games from existing data (der/die/das, word
  matching, timed quiz) work offline; live multiplayer like Kahoot needs a
  server, which version 1 does not have.

## Open questions

- Readle benchmark, for reference: 1,000+ stories and news A1–C1,
  human-read audio, instant dictionary for every word, grammar
  explanations, reading quizzes, saved vocabulary with flashcards; about
  10 USD a month or 70 USD a year.
- Name: later. Must be free in the App Store.
- Content delivery: confirm download from the website versus bundling the
  texts into the app.
- Business model. The user prefers free with Google ads over a
  subscription (2026-12-07). Not decided: ads from version 1 or later, and
  which kind (banner, or "watch an ad to unlock a text"). Ads would replace
  the rule "no tracking, no personal data": they need Apple's tracking
  prompt, an EU consent dialog and a longer privacy policy.
- Who reviews the texts and the six translations before public release;
  nothing has been checked by a teacher or native speakers yet.
- Which Azure voices (one or two, male and female), and a slower pace for
  A1 and A2.
- Apple Developer account (99 USD per year) and a privacy policy page are
  needed before submission.
- Dark mode in version 1 or later.

## Next step

2026-12-09: the user chose to start with a reading-screen prototype on local
sample data, built by Codex (`app/CODEX_APP.md`, Task 1) to save Claude
tokens. Claude reviews the code; the user judges the feel on an iPhone with
Expo Go. Then Phase 2 (content feed).
