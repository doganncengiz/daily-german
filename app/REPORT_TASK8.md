# Task 8 — topic photos

Implemented 2026-12-15. Only files inside `app/` were changed. No packages installed, feed/source-photo data edited, photos downloaded by tooling, commits or publishing.

## Changes

- **`src/feed/sync.ts`:** `IndexRow.image?: TopicImage` retains the six specified fields. Validation allows only the requested HTTPS Unsplash prefixes, six-digit hex colours and nonempty author names of at most 100 characters. Missing alt defaults to an empty string; invalid optional images are silently omitted while the row stays valid. Images survive persisted-index round trips.
- **`imageUrl`:** accepts device pixels supplied by the UI (`layout × PixelRatio`), rounds dimensions and caps width at 1600. Height scales proportionally when the width cap applies. Original URL/tracking parameters are preserved; only `w`, `h`, `fit=crop`, `auto=format`, `q=70` are appended. URLs without an existing query are handled too. This module remains free of Expo imports.
- **`src/reader/TopicPhoto.tsx`:** shared `expo-image` rendering over a fixed-size View using the feed colour. Uses disk caching, cover fit, topic-id recycling keys and 200 ms transitions (0 under Reduce Motion). Failed requests leave the colour block and accessible label, without error text or an icon. Source changes reset the native image via its URL key. Image labels use alt or `Foto zum Thema <kurz>`.
- **Lesen list:** `TopicCard` receives `topic.image`. The first card has a full-width 220 pt hero; other cards use 104×78 thumbnails with radius 6. Rows without photos reserve the same thumbnail space, preserving the text column width. There are no list credits.
- **Reader:** photo and credit appear at the top of the scroll content, before the title. Photo height is `min(width × 2/3, 280)`; it fills the available width. Keeping the photo within the existing content container means text-line and read-marker layout coordinates still share the same origin for read tracking/audio-follow scrolling.
- **`PhotoCredit`:** always accompanies a reader photo, including its offline placeholder. Shows `Foto: <author> / Unsplash`. Separate link-role Pressables open the validated authorLink and `https://unsplash.com/?utm_source=lexicon_atlas&utm_medium=referral`. Links have at least 44 pt targets and wrapping text. Explicit theme background/muted text keep credits readable with a dark system appearance; the app's existing forced-light configuration is unchanged.
- **`FeedProvider`:** after a successful sync/commit, prefetches the first index card's hero size and every photo's thumbnail size using `Image.prefetch(urls, 'disk')`. A module-level set records original photo URLs before requesting them, so repeated syncs, duplicates and failed attempts do not trigger another prefetch in the same app run. Failures are silent and do not block content. Only expo-image owns image caching; no manual image-file storage was added.
- **Reduced motion:** one shared hook serves list photos and the reader. Reader audio-follow scrolling retains its reduced-motion behavior.

## Checks

All required checks passed:

- Installed TypeScript compiler: `./node_modules/.bin/tsc --noEmit` (same compiler used by `npx tsc --noEmit`).
- `node scripts/check-reader.mjs`: existing reader, vocabulary, migration, rewards and narration-mapping checks passed; 2,904/2,904 fixture paragraph words resolved.
- `node scripts/check-feed.mjs`: existing feed/storage checks plus photo validation (valid/missing metadata, HTTP, wrong/deceptive hosts, invalid colours, invalid author/alt), offline metadata round trip, pixel rounding/cap, tracking preservation, missing-query URLs, duplicate-photo prefetch planning and once-per-run planning.
- `EXPO_OFFLINE=1 CI=1 npm_config_offline=true npx --no-install expo export --platform ios --output-dir .task8-export`: iOS export passed, 1,813 modules. Temporary export output removed.
- `git diff --check -- app`: clean.

Existing Node typeless-package and Expo NO_COLOR/FORCE_COLOR warnings remain non-fatal. No real-device/simulator visual, networking, VoiceOver or link-opening tests were performed. Unrelated existing lesson/vocabulary edits were preserved.

## Phone checklist

1. **First online launch / refresh:** let feed sync and image prefetch finish. Check the first card's full-width hero, thumbnail cropping/radius and smooth list scrolling. Change area filters; featured cards should use the hero layout.
2. **Reader:** confirm full-width photo above the title, 3:2 proportions until the 280 pt height cap, and credit under every photo. Tap the photographer and Unsplash independently; verify their destinations. With VoiceOver, check alt/fallback labels and link roles.
3. **Airplane mode:** after one online launch, restart offline and inspect the first hero and prefetched thumbnails. Also open a reader online before checking that reader offline: its crop URL differs from the list crop. Uncached or OS-evicted sizes should show the fixed colour placeholder and credit, without layout jumps or errors.
4. **No photo / failure:** test a fixture topic with image omitted and a valid-host URL whose image fails. A missing thumbnail must not widen the text column; a missing reader photo adds no credit/empty photo block. A failed photo retains its colour block and reader credit.
5. **Appearance:** enable dark system appearance and confirm credit readability (the app remains intentionally light). Increase text size: author names and links must wrap without clipping. Test a narrow screen and a wide device for the height cap.
6. **Reduce Motion:** enable it before launch and toggle it while open. Photos should not fade when enabled; normal transitions should be 200 ms. Reader audio-follow scrolling should retain its reduced-motion behavior.
7. **Reader regression:** play audio after opening a photo topic. Check sentence following, manual-scroll suppression, the word panel, end-visible/10-second read tracking, and the questions button. The added photo must not offset these checks incorrectly.

Claude review and phone checks remain pending. No commit or push was made.
