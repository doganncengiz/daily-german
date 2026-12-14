# Task 7 — questions, rewards and sentence tracking

Implemented 2026-12-14. Parts A and B were checked before proceeding to the next part. No packages installed, no MP3/manifest/source-text changes, no commits or publishing.

## Part A — questions after reading

`topic/[id].tsx` shows **Fragen beantworten** after the text marker. Questions retain their existing layout and feedback. `model.hasQuestionsStarted` opens them immediately when saved answers or `done` exist. Reader remounting per topic/level resets this local choice on level changes. Tests cover new, partially answered, completed and different levels.

## Part B — points and local-day streak

`model.ts` adds validated preferences `points` and `streak`, progress `earned`/`bonus`, and saved-word `rewarded`, preserving existing fields. Existing installations start at zero points; no migration back-pay occurs. Previously completed levels do not receive a completion bonus on retry.

- `answer` uses `awardAnswer`: +10 per question once, including a first correct retry; +20 when a level first becomes done. Resetting answers preserves reward flags and `done`.
- `awardFlashcard` updates the existing schedule and awards +2 for Gewusst at most once per saved word/local day. Nochmal does not award points or clear the reward date.
- `touchStreak` is used by accepted answers (right or wrong) and the read gate. It handles same day, next day, gaps and year changes using local calendar dates. Reading a previously read level can count again after the normal end-visible/10-second gate. Flashcards alone do not count as streak activity.
- `displayedStreak` shows an expired stored streak as zero without erasing history. `PointsChip` refreshes its local date on focus, foreground and midnight; it uses `star.fill`/`flame.fill` and Android/web equivalents, with a combined VoiceOver label.
- `Reward` shows brief +10/+20 feedback in the selected option and +2 in practice, including the last card. Feedback is static rather than animated, so Reduce Motion requires no moving/fading effect.

New check-reader regressions cover reward caps, retries, bonus persistence, migration, flashcard dates, streak dates/year boundaries and invalid stored values.

## Part C — pause timings and highlighting

`lesen_timings.py` uses only the standard library and built-in macOS `afconvert`. It decodes temporary 16 kHz mono PCM16 WAVs, computes 10 ms RMS frames, and finds silent runs of at least 180 ms below 2.5% of the file's 75th-percentile RMS. Leading/trailing silence is excluded. It chooses the longest pauses for paragraph boundaries, then for sentence boundaries within each paragraph. Where pauses are missing, observed pauses are matched to ordered character boundaries and the remaining starts are interpolated by character count between anchors.

The title is one unit; paragraphs split on the feed's literal `(?<=[.!?:]) ` rule, including abbreviations and dates. Starts are rounded to two decimals. `estimated` counts boundaries without an observed pause. Output is sorted, UTF-8, indent 1; valid unchanged fingerprints are reused. The script replaces output only after a fully successful run. `--force` supports retuning.

The sandbox blocked Core Audio conversion (`ExtAudioFileSetProperty … fmt?`). An approved run outside the sandbox succeeded with the exact requested afconvert format. Temporary WAVs were cleaned automatically. No network or audio generation service was used.

### Timing results

| Result | Count |
|---|---:|
| Reader MP3 files processed | 303 |
| “Exact” / pause-only files (no proportional fallback) | 253 |
| Files with estimated starts | 50 |
| Total units / starts | 5,464 |
| Estimated starts | 70 |
| Unchanged files skipped on immediate rerun | 303 |

“Exact” here means every boundary was assigned a detected pause, **not** that alignment was verified by listening or speech recognition. Long pauses and abbreviations can still cause misalignment; the phone listening check remains necessary.

Worst five, sorted by estimated-start count then filename:

| File | Estimated starts | Total units |
|---|---:|---:|
| `lesen-deutschtest-A1.mp3` | 4 | 24 |
| `lesen-herbstfeste-B1.mp3` | 4 | 19 |
| `lesen-herbstferien-A2.mp3` | 3 | 19 |
| `lesen-herbstfeste-A2.mp3` | 3 | 21 |
| `lesen-urlaub-A2.mp3` | 3 | 21 |

### Feed and app changes

- `build_feed.py` includes optional schema-1 `audio[level].marks` only for matching full manifest fingerprints. Wrong counts, non-finite values, nonzero first marks or nonascending marks are omitted with warnings, including in strict mode. Stale fingerprints are ignored. `FEED.md` documents the optional field and reward data.
- `sync.ts` validates and preserves optional marks without Expo imports. Bad marks leave audio playable. `FeedProvider` forwards marks for both cached and remote playback.
- `model.narrationUnits` maps units to UTF-16 text ranges; `unitPieces` preserves original segment indexes for vocabulary/separable-verb taps and preserves the exact rendered text. `currentNarrationUnit` supports seeking/backtracking. Tests cover title punctuation, abbreviations, boundaries, spaces, absent/mismatched marks and original word indexes.
- `AudioBar` forwards currentTime/playing/its initial source marks from its existing status updates. No highlighting timer is added. Pause/end clears the highlight.
- Reader highlighting uses the new soft `colors.narration` token. Native wrapped-line measurements locate a sentence's start for scrolling. Scrolling is suppressed during dragging/momentum, for three seconds afterward, while the word panel is open, and while the reader is unfocused/backgrounded. Reduce Motion turns off animated scrolling. If line text cannot be matched, highlighting continues without guessing a scroll position.
- Root `AGENTS.md` changes are limited to the requested file-list additions. `TAKIP.md` and the Task 7 status record implementation and pending phone/review work.

## Checks

All required runnable checks passed:

1. Installed TypeScript compiler (`./node_modules/.bin/tsc --noEmit`, equivalent to `npx tsc --noEmit`).
2. `node scripts/check-reader.mjs` — existing 2,904/2,904 word coverage and reader regressions plus all Task 7 A/B/C cases.
3. `node scripts/check-feed.mjs` — existing feed/storage recovery checks plus optional-marks validation and local-index round trips.
4. `python3 -m unittest discover -s tests` — **31 tests passed**, including six synthetic timing tests and feed timing inclusion/staleness/warning cases.
5. `python3 build_feed.py --strict --out /tmp/feedcheck` — **103 topics**, zero unresolved title/question/option occurrences; inspected index contains **303 audio rows with 303 marks arrays**. Published website/feed files were not regenerated.
6. `EXPO_OFFLINE=1 CI=1 npm_config_offline=true npx --no-install expo export --platform ios --output-dir .task7-export` — iOS bundle successful (1,800 modules). Export directory removed afterward.
7. Immediate `python3 lesen_timings.py` rerun — computed 0, skipped all 303 unchanged files.
8. `git diff --check` — clean.

Existing Node typeless-package and Expo NO_COLOR/FORCE_COLOR warnings remain non-fatal. No real-device or simulator testing was performed. Unrelated lesson/vocabulary edits appearing during this task were left untouched.

## Phone checklist / handoff

Claude can review and regenerate the published feed when ready. The user should then check:

1. New level: questions remain hidden until Fragen beantworten. Return to a partially answered/completed level and switch between levels; existing answers/results remain visible.
2. Correct/wrong answers, Nochmal, and completing a level: points increase only on newly earned rewards. Confirm +10/+20 feedback, restart persistence, and no retroactive points for old progress.
3. Gewusst/Nochmal and the last flashcard: +2 appears only for the day's first rewarded Gewusst on that saved word. Verify schedules remain intact. Check the header chip and VoiceOver label.
4. Local-day streak behavior across midnight, reopening after a gap, and reading/answering versus flashcard-only activity.
5. Listen to a pause-only sample such as Anmeldung A1 and the five estimated worst cases above. Check title → first paragraph, sentence and paragraph boundaries, numbers/dates/abbreviations, and the final sentence. These heuristic timings may need tuning by ear.
6. Pause/resume, back 10 seconds, both speeds, cached offline playback, switching level, and levels without audio/marks. Highlighting must follow audio time and keep word translations/separable verbs tappable.
7. Drag away while audio plays and open the word panel: no forced scrolling while interacting. Check automatic following afterward, large text/landscape, and Reduce Motion. Verify line matching/scroll placement on iPhone and later Android.

No commit, push or live feed publication was made.
