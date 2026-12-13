# Task 6 — review and TestFlight polish (2026-12-13)

Part A findings recorded before implementation. Line numbers below refer to the reviewed working tree, which already contains uncommitted Claude/user changes; those changes will be preserved.

## Findings

1. **High — feed consistency / stored-copy loss.** `src/feed/storage.ts:49–59`, `FeedProvider.tsx:83–98`: each successful topic replaces the committed file before the remaining downloads succeed. A failed batch leaves the old index paired with new text/questions/audio metadata. `summarize` also runs *after* replacement, so a structurally invalid topic can destroy the readable copy before throwing. Likelihood: normal interrupted or malformed update. Fix before polish.
2. **High — replacement is not atomic.** `storage.ts:25–30`: `File.move(overwrite: true)` is described as atomic, but the installed iOS implementation (`FileSystemPath.swift:102–113`) deletes the destination before moving. A move failure/crash can lose index or topic. Likelihood: uncommon disk/OS interruption, high consequence. Preserve a recoverable index backup and immutable checked topic revisions; keep JSON and learner-data formats unchanged.
3. **High — learner data can be overwritten after load failure.** `reader/preferences.tsx:14–28`: a failed read/parse sets ready=true with empty defaults; the next settings tap writes them over saved words, answers and schedules. Likelihood: uncommon storage/read corruption. Disable writes unless hydration succeeds and keep the original bytes intact.
4. **Medium — startup/sync and rejected refresh.** `FeedProvider.tsx:105–129`: foreground sync can start before hydration finishes; hydration may overwrite the sync's refs. Rejections from summary/index I/O can escape `void refresh()` and leave first-install loading stuck. Likelihood: timing/disk dependent. Serialize hydration with refresh, catch failures, guard unmounted state updates.
5. **Medium — unvalidated local/network content and memory.** `sync.ts:20–44,65–76`, `storage.ts:33–43,66–69`: topic levels are checked only as objects, summaries are cast without validation, route ids become paths, payloads have no bounds, and audioBase can select a non-HTTP scheme. Likelihood: malformed feed/local data or crafted route. Validate consumed fields before commit, bound payload sizes and ids, resolve only HTTP(S) audio URLs, and rebuild small summaries from verified committed topics one at a time.
6. **Medium — audio cache races and truncation.** `storage.ts:77–98`, `FeedProvider.tsx:149–156`: downloads are deduplicated by id/level rather than revision; stale cleanup can race an old download that then recreates a retired file. Downloaded audio is not checked against indexed bytes. Likelihood: update while streaming / interrupted download. Deduplicate by revision and coordinate cleanup with in-flight downloads; check size before publishing cache file.
7. **Medium — read tracking has false positives.** `topic/[id].tsx:53–76`, `model.ts:105–108`: timer counts background/unfocused time; a new level reuses the previous end position; scrolling beyond the text also counts as seeing its end. Correct quiz answers bypass the specified read gate. Likelihood: normal background/level-switch/quiz use. Track foreground focused time, reset layout per level, check the end is actually within the viewport, and keep quiz completion independent of read.
8. **Medium — flashcard session lifecycle.** `practice.tsx:18–33`: queue can initialize before preference hydration, removed head words end the session prematurely, and rapid double ratings can advance two cards/update one schedule twice. Likelihood: deep-link cold start / quick taps; removal becomes relevant in Part B. Gate session creation on readiness, filter missing lemmas and guard a rating per reveal.
9. **Low — preference validation.** `model.ts:164–165,196`: syntactically valid but impossible due dates survive; answer values beyond 2 survive and lock a question permanently. Likelihood: corrupt stored data. Normalize invalid values and add pure regression tests.
10. **Medium — saved-word toggle silently removes a word and schedule.** `topic/[id].tsx:161–167`: the button labelled “Gespeichert” deletes an already-saved word without confirmation; enriching a legacy save replaces its schedule. Likelihood: normal repeated tap. Make save idempotent and preserve schedule; removal uses Part B's explicit confirmation.

## Review dimensions / positive observations

- Correctness: fixes needed above. Existing bounded four-worker topic pool, one-try answer reducer and sticky `done` on retry are useful foundations.
- Security: ids in remote indexes already reject path traversal; extend the check to local/route paths and URL schemes.
- Performance: index + summaries avoids retaining all texts; preserve that design. Add explicit maximum file sizes.
- Maintainability: pure feed/model modules and fixture scripts are well separated; extend them rather than add packages.

## For Claude to decide / limits

- A content update can change questions while stored answers remain keyed by topic/level. The agreed format deliberately has no question version, so this review will not reset answers or change the format. A future product decision is needed if old answers should be treated differently.
- Inline tappable words are nested Text spans and cannot each be made 44 pt without changing the agreed reading layout/interaction. All standalone controls will meet 44 pt; word target layout remains for design review.
- Native file-system interruption behavior, VoiceOver and lock-screen playback require phone testing. Expo Go must not call unsupported lock-screen APIs.

## Implementation / checks

Implemented after recording the findings above. Findings **1–10 are fixed**, with native behavior still requiring the phone checks below.

### Part A implementation

- `src/feed/storage.ts`: `downloadTopic` checks and summarizes before publishing an immutable revision; `saveIndex` keeps a recoverable backup; `readLocal` falls back to it and rebuilds summaries sequentially from checked topic files. `deleteStaleTopics` preserves both committed and backup revisions. Downloaded index/topic files are size-checked on disk before loading text into JavaScript.
- `src/feed/FeedProvider.tsx`: `sync` builds candidate summaries separately and publishes them only after a successful index commit. Hydration gates refresh; refresh remains single-flight and catches I/O failures. Async work checks provider lifetime before updating the UI. Audio downloads use revision-specific keys and the player's initial source metadata; both sync and download completion clean stale audio.
- `src/feed/sync.ts`: validates consumed topic fields, dictionary references, all five levels, questions/options and translations; limits index/topic sizes and ids; rejects unsafe URL schemes/paths. Still has no Expo imports.
- `src/reader/preferences.tsx`: stable `update` callback, no-op updates skip writes, writes remain serialized, and hydration failure leaves writes disabled. The original stored value is not replaced with defaults. Settings, words and reader expose storage errors.
- `src/reader/model.ts`: impossible dates/invalid answers normalize safely; `saveSelection` enriches legacy words without losing their schedule and makes repeated saves harmless. Quiz completion preserves `done` independently of reading time.
- `src/app/topic/[id].tsx`: each level has fresh layout/timing state; only focused foreground time counts; text-end visibility checks both viewport edges and the measured audio bar/open word panel. Timer and AppState listener are cleaned up on blur.
- `src/app/practice.tsx`: session initializes after hydration, filters deleted words, and accepts only one rating per revealed card.

**Storage compatibility:** no feed JSON or preference JSON schema/key changes. Recovery adds internal `topics/<id>-<v>.json` files and `index.json.bak`; existing `topics/<id>.json` files remain supported and checked. Index and summary JSON retain their existing formats. This internal filename extension prevents partially successful updates from overwriting the committed text. Existing learner data is never tied to these filenames.

### Part B implementation

1. `src/app/(tabs)/words.tsx`, `Words`: long press opens `„<lemma>“ entfernen?`; Abbrechen cancels, Entfernen calls `removeSavedWord`. The row exposes the same confirmation through its VoiceOver **Entfernen** action. The whole saved entry, including `box` and `due`, is removed.
2. `model.ts`, `translationStyle`: shared by the reader word panel, words list and flashcard back. Arabic/Persian translation text is RTL/right aligned. German fallback text remains LTR; existing LTR flashcard centering stays intact.
3. `app.json`: this task changes only `enableBackgroundPlayback: false → true`; other pre-existing configuration edits were preserved. `AudioBar` receives title/level, sets silent-mode playback, background playback and `doNotMix` for native builds, registers lock-screen metadata and disables it on reader blur/unmount. Pending play actions cannot restart a player after navigation. Expo Go skips lock-screen APIs and keeps foreground-only playback without an unsupported-feature warning.
4. Controls retain their design and have visible text or accessibility labels. Standalone targets have minimum 44 pt dimensions (larger existing targets retained), including tabs, quiz actions, settings, word rows and flashcards. The nested inline-word exception is listed above. Audio error copy uses the same short German du tone.

### Checks

- **PASS:** TypeScript (`./node_modules/.bin/tsc --noEmit`, the installed binary used by `npx tsc --noEmit`).
- **PASS:** `node scripts/check-reader.mjs`: 3 topics, 54 paragraphs, 2,904/2,904 words resolved; 33 separable groups, 74 marked tokens, 294 question words; existing migration/quiz/scheduling checks and new save/remove, RTL, impossible-date, invalid-answer, reading-clock and visibility regressions.
- **PASS:** `node scripts/check-feed.mjs`: fixture validation, paths/URLs, bounds and malformed content. It also runs `check-storage.mjs`, testing the real storage module with a fake filesystem that reproduces the installed SDK's delete-before-rename semantics. Cases include legacy-file loading, corrupt summaries, a partial batch, failed index commit and recovery, malformed topics, backup-aware cleanup, truncated audio and completion-time stale cleanup. This is not a native filesystem test.
- **PASS:** `EXPO_OFFLINE=1 CI=1 npm_config_offline=true npx --no-install expo export --platform ios --output-dir .task6-export`; the final sources bundle successfully. Generated export output removed after verification.
- **NOT RUN successfully:** `EXPO_OFFLINE=1 CI=1 npm_config_offline=true npx --no-install expo-doctor` exits with `ENOTCACHED`: expo-doctor is not installed/cached. Task 6 disallows network/new packages, so no installation was attempted. Claude must run `npx expo-doctor` with network access before TestFlight.
- **PASS:** `git diff --check -- app`.
- Node prints the existing typeless-package warning for direct `.ts` imports; Expo prints a NO_COLOR/FORCE_COLOR warning. Neither fails validation. No dependencies or lockfile changes were made by this task; those files already had local edits.

### Phone checklist

1. **Expo Go:** upgrade an existing installation without clearing data; confirm topics, saved sentences, progress and due dates remain. Open downloaded content in airplane mode, then return online and refresh. Interrupt an update and restart: the previous complete content should remain usable.
2. Save a word twice: it stays saved. Long press its row, cancel, then confirm removal. Restart and confirm it is gone from both the list and practice. Repeat removal using VoiceOver's action menu.
3. Select Arabic, then Persian. Check the word panel, list and flashcard back for RTL/right alignment while German sentences and controls stay LTR. Try large system text and landscape; verify button and inline-word usability.
4. Read a fresh level for less than 10 seconds, background it, then return. Background time must not mark it read. Switch levels near the text end, scroll beyond the text, answer questions, and retry: read requires the viewport/time gate; `done` stays after a retry.
5. Practice multiple cards; rapidly double-tap Gewusst/Nochmal. Only one card should be rated per reveal. Verify Nochmal cycles the word and schedules survive restart.
6. **TestFlight/native build only:** play with the silent switch on, lock the screen, check title and `Daily German · <level>`, pause/resume from lock-screen controls, and keep playing in the background. Return, switch level or leave the reader: old audio and lock-screen registration must stop. Test calls/other audio interruptions and Android background playback separately.
7. **Expo Go:** ordinary foreground audio still plays; no unsupported lock-screen warning appears. Lock-screen playback itself cannot be validated there.

No native build, simulator, real phone or VoiceOver testing was performed in this task. TestFlight readiness remains conditional on expo-doctor, Claude's review and these device checks. `TAKIP.md` records that status. No commit or push was made.
