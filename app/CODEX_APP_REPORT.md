# Task 4 — editorial prototype design

Implemented 2026-12-11. Ready for Claude review and an iPhone check.
Only files under `app/` were changed. No package installation, external
network requests or commits. The four protected planning/task files are unchanged.

Rechecked on 2026-12-11 after the repeated Task 4 request: the implementation
and this report were already present in the workspace. Compared the screens,
preferences and sentence extraction with the task and all three HTML mockups;
no additional source changes were needed. TypeScript and reader checks passed
again, and an offline iOS export bundled 1,787 modules with all nine audio
assets. The temporary `dist-task4-check/` output was removed. This verification
did not include a new browser, simulator or physical-device interaction test.

## What changed

- White ground, ink text, navy accent, pale blue selection and warm-grey dividers
  replace the purple palette. Shared colours and font sizes live in
  `src/reader/theme.ts`.
- Expo Router now has Lesen, Wörter and Einstellungen tabs, with the reader pushed
  above them in the native stack. The floating rounded bar is a **custom tabBar
  on Expo Router's JS Tabs**, rather than a system-native tab bar. This keeps the
  mockup's shape, selected pill and spacing, with native stack back gestures.
  The installed SDK's `emitter` / `navigateToTab` API is used.
- Home: heavy serif “Lesen”, stored level pill, ten horizontal area circles,
  featured first story and compact subsequent rows. Search is **hidden** because
  it has no action. Optional image props/slots exist on TopicCard, but no images
  or empty image placeholders are rendered.
- “Bearbeiten” opens a small selection sheet for following areas. These choices
  persist. “Für dich” shows those areas, or all topics when nothing is followed.
  Individual area circles filter independently of follows. Areas without one of
  the three sample topics have an explicit empty state.
- Reader: native back navigation, outlined level pill and Aa control in its header;
  area eyebrow, serif 33/37 headline, subtitle, reading-time meta line and serif
  20/32 default body. Small/medium/large body sizes are 18/29, 20/32 and 23/37,
  also available in Settings and saved across restarts. Marked words use a dotted
  underline, not accent-coloured bold text. Inline selection and separable-group
  lookup remain intact.
- The audio bar floats above the bottom inset in dark ink with a white play
  button, progress, time, rewind and speed. Playback behavior is preserved;
  it still disappears for levels without a local MP3.
- The word panel now has the surface form, serif lemma, `Verb · trennbar` only
  for sep groups, translation, language hint, “Im Text” and “Wort speichern”.
  Language chips have been removed. The sheet stays non-modal and scrollable.
- Settings offers the six languages in their own scripts, level and text size.
  Only Arabic/Persian translation text has RTL alignment/direction.
- Wörter lists saved lemmas, the chosen translation and their source sentences.
  New saves copy all six translations plus the sentence into local storage, so
  later feed changes cannot alter the saved content. The key remains the lemma.

## Fonts and icons

`node_modules/react-native/ReactCommon/react/renderer/textlayoutmanager/platform/ios/react/renderer/textlayoutmanager/RCTFontUtils.mm`
contains the `ui-serif` → `UIFontDescriptorSystemDesignSerif` mapping (line 380).
The app therefore uses the requested iOS system serif/New York, Android's system
`serif`, and Georgia for web. No font package was added. This differs from the
mockup HTML's Newsreader/Inter web fonts, as Task 4 explicitly requests.

Icons use the **already installed** `expo-symbols` package: SF Symbols on iOS and
its bundled Material symbols on Android/web. No font is fetched from the network.
These are platform equivalents, not the mockup's exact SVG paths.

## Sentence boundaries and migration

`sentenceFor` follows FEED.md's literal `(?<=[.!?:]) ` boundary rule. For a sep
group, it finds both tokens' character spans and includes every fragment between
them. Thus `Sie ruft Dr. Klein an.` and `Er reist am 10. Dezember ab.` stay intact
when either verb part is tapped. For an ordinary token after `Dr.`, the boundary
remains exactly as specified by the feed; it does not guess linguistic sentences.
Titles use the same extraction, with the whole title when it has no boundary.

Existing Task 1 lemma-only saves are preserved and deduplicated; available
translations are recovered from the bundled dictionary. Their original tapped
sentence is unknowable and is **not invented**. The Wörter list explains missing
context. Tapping the save button on such a legacy entry fills in the current
sentence/translations. Fully populated saved entries retain the normal toggle
behavior (tap again to remove). Existing language and level preferences survive.
New preference fields default to medium text size and no followed areas.

## Files

- `src/app/_layout.tsx`: outer native stack.
- `src/app/(tabs)/_layout.tsx`, `index.tsx`, `words.tsx`, `settings.tsx`:
  floating tabs and screens; former root `src/app/index.tsx` moved into tabs.
- `src/app/topic/[id].tsx`: editorial reader and word panel.
- `src/reader/theme.ts`, `Controls.tsx`, `Icon.tsx`: palette, system font,
  shared level/size menus and local platform symbols.
- `src/reader/AudioBar.tsx`: redesigned player with existing playback logic.
- `src/reader/model.ts`, `preferences.tsx`: sentence extraction, saved-word
  records/migration, size and follows, area filtering.
- `scripts/check-reader.mjs`: expanded regression checks.

## Verification

- `npx tsc --noEmit`: **passed**.
- `node scripts/check-reader.mjs`: **passed**. Still 3 topics, 15 level texts,
  54 paragraphs, **2,904/2,904 words resolved**, 33 separable groups and 74 marked
  tokens checked. All paragraphs round-trip to source text.
- New tests cover ordinary sentence cuts; a pair across `Dr.`; a pair across a
  date; taps on both parts; a particle before its verb; title/no-boundary and
  question/exclamation boundaries; saved-word persistence with all six languages;
  old lemma-only migration with/without dictionary entries; malformed translations;
  text-size defaults; followed-area deduplication and all filter modes.
- `npx expo export --platform ios`: **passed** with all nine audio assets.
  Generated `dist/` removed after verification.
- No phone/simulator interaction test was performed. An attempted local browser
  preview could not be inspected: computer-use reported “The browser access host
  is unavailable”. The temporary preview server was stopped. This is not a
  screenshot-verified or device-verified design handoff.
- Existing harmless Node typeless-package and NO_COLOR warnings remain.

## Differences from the mockup / phone review

The layout follows the supplied inline sizes and spacing, but actual content,
system fonts and safe-area insets change line breaks and vertical positions.
There are no photos or thumbnails, as requested, so the first story starts
immediately below the area selector. A small filter-title/Bearbeiten row was
added to make follows discoverable. Reading time is estimated at 120 words/minute,
rounded up, rather than the static mockup's 3/4-minute labels.

The native header is retained for back gestures. Platform icon shapes and the
rewind glyph differ from the mockup. The audio bar has no gradient fade behind
it; sufficient content padding keeps the final line reachable. “Im Text” displays
the complete extracted sentence without the mockup's bold emphasis on verb parts.
The bottom sheet can grow with Dynamic Type and scroll for longer translations
or sentences rather than imposing the mockup's fixed 404-point height. Controls
remain at least 44 points and text scaling is capped at 1.6.

On the phone, please check:

1. The visual balance of serif titles/body, dotted underlines, white space and
   floating bar against Start/Lesen/Wort at normal text size.
2. All three tabs, back-swipe, area filters, empty areas and followed-area
   persistence. The level selected on Home must be used on opening any story.
3. Aa and level changes in the reader, including large system text and long C1
   paragraphs. Ensure sheet content and the final text lines remain reachable.
4. Repeated word taps while the panel stays open, group highlighting, sentence
   cuts, save/unsave, and the same translation/sentence in Wörter after restart.
5. Settings language changes, especially Arabic/Persian, without reversing the
   rest of the interface. Check that old bookmarks survive the update.
6. Audio play, rewind, speed, silent-switch playback, and stopping on back/level
   change. Check safe-area spacing and long time labels on a narrow phone.
7. Screen-reader labels/focus and Android icon/serif/underline rendering. Native
   gesture, accessibility and performance quality still need device verification.

Run: `cd app && npx expo start`, then scan the QR code with the iPhone camera.
