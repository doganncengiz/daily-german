# Report: Task 5, download and store the feed (2026-12-13)

Written by Claude (Codex had no credit). Spec: `CODEX_APP.md`, Task 5.

## What changed

- New `src/feed/`:
  - `config.ts`: index URL, schema 1, 30-minute refresh, 4 parallel downloads.
  - `sync.ts`: pure logic, tested in Node. `parseIndex` (schema and shape;
    ids must be safe file names; unknown fields ignored), `topicsToFetch`,
    `mergeRows` (topics dropped from the feed stay while stored),
    `checkTopic` (bytes, SHA-256 prefix, schema, id, five levels),
    `staleAudio`, `audioName`, `resolveUrl`/`audioUrl` (own resolver;
    React Native's URL cannot resolve relative references).
  - `storage.ts`: the only expo-file-system user. Atomic writes (temp file,
    then move), `downloadTopic` (download, `File.digest`, check, replace),
    audio cache in `Paths.cache/audio`, startup cleanup of `.tmp` files.
  - `FeedProvider.tsx`: status `starting | loading(done/total) | ready |
    offline-empty | error-empty`; sync on start, on return to foreground
    after 30 minutes, and on pull-to-refresh; the local index is replaced
    only when every topic of the new index is stored.
- `model.ts`: `summarize` (title and minutes per level, stored in
  `summary.json` so the list never loads all topic files); `filterTopics`
  is generic.
- Home: list from the feed rows, pull-to-refresh, full-screen loading /
  offline / error states with retry.
- Reader: loads one topic file when opened.
- Audio: cached file if present, otherwise the remote URL; the first play of
  a remote file starts a background download (cache name carries the audio
  `v`; files for old versions are deleted after a sync). Offline without a
  cached file the player says audio needs internet; the text still works.
- Removed: `src/data/`, `assets/audio/` (9 MP3s), `scripts/copy-sample-audio.mjs`.
  `feed-sample/` stays for the tests. Learner data untouched.
- Packages: `expo-file-system` added; `expo-router` and `@expo/ui` updated to
  the SDK's expected versions (`expo install --fix`).

## Checks

- `npx tsc --noEmit`: passes.
- `node scripts/check-reader.mjs`: passes.
- `node scripts/check-feed.mjs` (new): first install, unchanged, one topic
  changed, topic removed (kept / not kept without copy), wrong length, wrong
  hash, wrong id, schema 2, broken JSON, unsafe id, unknown fields, audio
  `v` change, relative/absolute/root audioBase: passes.
- The same logic against the live feed: all 103 topics (12.4 MB) pass the
  byte and hash check; the resolved audio URL answers 200 with the indexed size.
- `npx expo export --platform ios`: bundles. `expo-doctor`: 20/20.

## Needs the phone

1. First launch online: progress "… / 103", then the list. Open a topic.
2. Flight mode, close and reopen the app: list and texts still there.
3. Online, play audio on one level; then flight mode and play it again:
   it plays from the cache. Another level never played: the player says
   audio needs internet.
4. Delete the app, flight mode, install/open: "Keine Verbindung" with retry;
   turn flight mode off, tap retry: download starts.
5. Pull down on the list: refreshes without blocking.

## Unsure

- First play of a remote file streams and downloads at the same time
  (about 0.5 MB twice, once). Simple and acceptable for now.
- The audio cache is in the system cache folder, so iOS may clear it under
  storage pressure; the audio then downloads again on the next play.
