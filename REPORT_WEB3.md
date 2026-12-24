# W3 archive search and filters

The archive now searches lesson titles, German vocabulary and grammar headings as students type. It supports capitalization, German umlauts, spellings such as “rueckstand” and “ruckstand”, mixed spellings such as “Büropraesenz”, and “ss” for “ß”. Matches appear newest first with a count and matching words or grammar headings where applicable.

The format chips use the lesson layout. The 130 single-article lessons include early weekend dates, while 28 lessons use the weekend edition layout. “Mit Übung” can be combined with either format and a grammar heading. All 158 lessons currently have exercises, so that chip alone returns the full archive. The dropdown lists seven distinct headings used by at least two lessons after trimming trailing colons.

“Alle” clears filters and keeps the current query. The empty-state reset clears both. Clearing the search and filters restores the original month list. Only filter choices are saved in `dg-index-filter`.

## Files

- `build_site.py` embeds the JSON, controls, styles and script into the static index.
- `lesson_index.py` extracts lesson metadata and safely serializes JSON for inline use.
- `patch_vocab_lang.py` uses the same German headword cleanup, moved unchanged into `lesson_index.py`.
- `archive.js` handles matching, filtering, result rendering and optional storage. The build inlines it, so the browser needs no additional script file.
- `tests/test_lesson_index.py` covers weekday and weekend sources, media and exercise flags, and escaping of less-than signs.

## Verification

- `python3 build_site.py` succeeded. Checked all 158 JSON records against generated pages for vocabulary and grammar counts, exercises and players. The archive includes 1,562 vocabulary entries and 317 grammar headings.
- Headless Chrome at 1280 × 844 and 390 × 844 passed title, vocabulary, grammar, spelling, literal punctuation, combined filter, ordering, count, reset and reload checks. Verified malformed and blocked storage, the full month view with JavaScript disabled, and no horizontal overflow. Inspected both layouts with a combined query and grammar filter.
- `python3 -m unittest discover -s tests` passed all 38 tests.

No known W3 issues remain. Changes are uncommitted for review.
