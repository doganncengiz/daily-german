#!/usr/bin/env python3
"""Validate the grammar-game bank (structure, not linguistic correctness)."""
import json
from collections import Counter
from pathlib import Path
import re
import sys
import unicodedata

LANGUAGES = ('en', 'tr', 'sq', 'uk', 'ar', 'fa')
ROOT = Path(__file__).resolve().parent


def nonempty(value):
    return isinstance(value, str) and bool(value.strip())


def normalized(value):
    return ' '.join(unicodedata.normalize('NFC', value).split())


def unique_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f'duplicate JSON key: {key}')
        result[key] = value
    return result


def check_file(path):
    errors = []

    def fail(where, message):
        errors.append(f'{path.name}: {where}: {message}')

    def fields(value, expected, where):
        if not isinstance(value, dict):
            fail(where, 'must be an object')
            return False
        for key in sorted(set(expected) - value.keys()):
            fail(where, f'missing field {key}')
        for key in sorted(value.keys() - set(expected)):
            fail(where, f'unknown field {key}')
        return True

    def translations(value, where):
        if not fields(value, LANGUAGES, where):
            return
        for lang in LANGUAGES:
            text = value.get(lang)
            if not nonempty(text):
                fail(f'{where}.{lang}', 'must be a non-empty string')
            elif lang in ('ar', 'fa', 'uk'):
                script = 'CYRILLIC' if lang == 'uk' else 'ARABIC'
                if not any(unicodedata.category(c).startswith('L') and
                           script in unicodedata.name(c, '') for c in text):
                    fail(f'{where}.{lang}', f'must contain {script} letters')

    try:
        data = json.loads(path.read_text(encoding='utf-8'), object_pairs_hook=unique_object)
    except (OSError, UnicodeError, ValueError) as exc:
        fail('JSON', str(exc))
        return errors
    if not fields(data, ('id', 'level', 'titel', 'regel', 'fragen'), 'test'):
        return errors
    if not re.fullmatch(r'(a1|a2|b1|b2)_[a-z0-9]+(?:-[a-z0-9]+)*', path.stem):
        fail('filename', 'expected <level>_<lowercase-ascii-slug>.json')
    if data.get('id') != path.stem.replace('_', '-'):
        fail('id', 'must match filename with underscore replaced by hyphen')
    level = data.get('level')
    if not isinstance(level, str) or level not in ('A1', 'A2', 'B1', 'B2'):
        fail('level', 'must be A1, A2, B1 or B2')
    elif level.lower() != path.stem.split('_')[0]:
        fail('level', 'must match filename level')
    if not nonempty(data.get('titel')):
        fail('titel', 'must be a non-empty string')
    translations(data.get('regel'), 'regel')
    questions = data.get('fragen')
    if not isinstance(questions, list):
        fail('fragen', 'must be an array')
        return errors
    if len(questions) != 10:
        fail('fragen', f'expected 10 questions, got {len(questions)}')
    answers = Counter()
    for index, question in enumerate(questions, 1):
        where = f'fragen[{index}]'
        if not fields(question, ('satz', 'richtig', 'falsch', 'erklaerung'), where):
            continue
        sentence = question.get('satz')
        if not nonempty(sentence) or re.findall(r'_+', sentence) != ['___']:
            fail(where + '.satz', 'must contain exactly one ___ gap and no other underscores')
        right = question.get('richtig')
        if not nonempty(right):
            fail(where + '.richtig', 'must be a non-empty string')
        else:
            answers[normalized(right)] += 1
        wrong = question.get('falsch')
        if not isinstance(wrong, list) or len(wrong) != 3:
            fail(where + '.falsch', 'must be an array of three wrong answers')
        if isinstance(wrong, list):
            if not all(nonempty(option) for option in wrong):
                fail(where + '.falsch', 'every option must be a non-empty string')
            else:
                options = [normalized(option) for option in wrong]
                if len(set(options)) != len(options):
                    fail(where + '.falsch', 'wrong answers must be distinct')
                if nonempty(right) and normalized(right) in options:
                    fail(where + '.falsch', 'contains the right answer')
        translations(question.get('erklaerung'), where + '.erklaerung')
    for answer, count in answers.items():
        if count > 4:
            fail('richtig', f'{answer!r} occurs {count} times (maximum 4)')
    return errors


def main():
    paths = sorted((ROOT / 'spiel').glob('*.json'))
    errors = [error for path in paths for error in check_file(path)]
    if not paths:
        errors.append('spiel/: no JSON tests found')
    if errors:
        print('\n'.join(errors), file=sys.stderr)
        print(f'FAILED: {len(errors)} error(s).', file=sys.stderr)
        return 1
    print(f'OK: {len(paths)} tests, {len(paths) * 10} questions; structural checks passed.')
    return 0


if __name__ == '__main__':
    sys.exit(main())
