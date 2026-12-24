# W1 exercise backfill

Added 53 files under `uebungen/`, one `uebung_YYYY-MM-DD.json` for each existing lesson from 2026-07-09 through 2026-09-09. No lesson HTML, patch scripts or existing exercise files were edited. The generated site now has exercises and solutions for all 158 lessons.

Each new file contains three multiple-choice questions with explanations, three writing models with the requested language highlighted, and three speaking prompts plus a model response. The speaking responses use illustrative first-person examples. Comprehension answers follow each dated text, including where reports differ between dates.

## Checks

- `python3 build_site.py` completed and reported 158 lessons with Übung and Lösungen.
- Compared all 159 questions with the original wording and order after removing HTML formatting. Verified three distinct options, valid answer indices, both copies of each explanation in the output, writing task counts and highlighting, speaking phrase gaps, and model lengths of 81–87 words. Correct answers occur 54 times at a, 53 at b and 52 at c.
- Opened all 53 generated lessons in headless Chrome at 1280 × 844 and 390 × 844 with external resources blocked. All 106 checks passed. Each opened Übung, checked a/b/c labels, selected two correct answers and one incorrect answer, checked feedback and answer markings, then opened Lösungen and compared explanations. Writing and speaking models were present. Neither tab had horizontal page overflow.
- `python3 -m unittest discover -s tests` passed all 35 tests.

## Handoff

W1 is ready for content review. No known implementation issues remain. The exercises and this report are uncommitted as requested.
