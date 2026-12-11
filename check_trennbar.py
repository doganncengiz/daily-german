#!/usr/bin/env python3
"""Validate detached verb-prefix annotations against the reader source texts.

Usage: python3 check_trennbar.py [--data FILE] [--topics DIRECTORY]
Sentence splitting and word tokenization match lesen_woerter.py. This checks
references and schema, not whether a proposed pair is linguistically correct.
"""
import argparse
from collections import Counter
import json
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parent
LEVELS = ('A1', 'A2', 'B1', 'B2', 'C1')
LANGS = ('en', 'tr', 'sq', 'uk', 'ar', 'fa')
from lesen_woerter import WORD
REQUIRED = {'p', 's', 'verb', 'particle', 'lemma', *LANGS}


def resolve_records(records, paragraphs):
    """Resolve one level in file order to (record, verb offset, particle offset).

    Offsets are characters within the asterisk-free paragraph. Both consumers
    use this function so ambiguity, overlap and sharing rules stay identical.
    """
    resolved, errors = [], []
    taken, verbs = set(), set()
    for n, record in enumerate(records):
        p = record.get('p') if isinstance(record, dict) else None
        loc = f'paragraph={p}, record={n}: '
        try:
            if not isinstance(record, dict):
                raise ValueError('record must be an object')
            if missing := REQUIRED - record.keys():
                raise ValueError(f'missing fields {sorted(missing)}')
            if extra := record.keys() - REQUIRED - {'verbIndex', 'particleIndex', 'particleS', 'sharedVerb'}:
                raise ValueError(f'unknown fields {sorted(extra)}')
            if any(not isinstance(record[k], str) or not record[k].strip()
                   for k in ('verb', 'particle', 'lemma', *LANGS)):
                raise ValueError('word, lemma and translation fields must be nonempty strings')
            if not WORD.fullmatch(record['verb']) or not WORD.fullmatch(record['particle']):
                raise ValueError('verb and particle must each be one exact word')
            if 'sharedVerb' in record and type(record['sharedVerb']) is not bool:
                raise ValueError('sharedVerb must be a boolean')
            if type(p) is not int or not 0 <= p < len(paragraphs):
                raise ValueError('invalid paragraph index')
            sentences = re.split(r'(?<=[.!?:]) ', paragraphs[p].replace('*', ''))

            def position(field, sentence_index, index_field):
                if type(sentence_index) is not int or not 0 <= sentence_index < len(sentences):
                    raise ValueError(f'{field} sentence index out of range')
                matches = [m for m in WORD.finditer(sentences[sentence_index])
                           if m.group() == record[field]]
                occurrence = record.get(index_field, 0)
                if len(matches) > 1 and index_field not in record:
                    raise ValueError(f'{field} ambiguous; use {index_field} for repeated forms')
                if type(occurrence) is not int or not 0 <= occurrence < len(matches):
                    raise ValueError(f'{field} missing or {index_field} out of range')
                return sum(len(x) + 1 for x in sentences[:sentence_index]) + matches[occurrence].start()

            verb = position('verb', record['s'], 'verbIndex')
            particle = position('particle', record.get('particleS', record['s']), 'particleIndex')
            vkey, pkey = (p, verb), (p, particle)
            shared = record.get('sharedVerb', False)
            if verb == particle:
                raise ValueError('verb and particle must be distinct tokens')
            if shared and vkey not in verbs:
                raise ValueError('sharedVerb requires an earlier record owning this verb token')
            if pkey in taken or (not shared and vkey in taken):
                raise ValueError('pair overlaps another pair; shared verbs require sharedVerb')
            taken.add(pkey)
            if not shared:
                taken.add(vkey)
                verbs.add(vkey)
            resolved.append((record, verb, particle))
        except ValueError as error:
            errors.append(loc + str(error))
    return resolved, errors


def validate(data, topics):
    """Return (errors, counts); topics maps topic IDs to source JSON objects."""
    errors, counts = [], Counter()
    if not isinstance(data, dict):
        return ['Root must be an object keyed by topic ID.'], counts
    for topic_id, levels in data.items():
        if topic_id not in topics:
            errors.append(f'{topic_id}: unknown topic')
            continue
        if not isinstance(levels, dict):
            errors.append(f'{topic_id}: levels must be an object')
            continue
        translations = {}
        for level, records in levels.items():
            loc = f'{topic_id}/{level}: '
            if level not in LEVELS or not isinstance(records, list):
                errors.append(loc + 'invalid level or record array')
                continue
            paragraphs = topics[topic_id].get('texte', {}).get(level, {}).get('absaetze')
            if not isinstance(paragraphs, list):
                errors.append(loc + 'source paragraphs missing')
                continue
            resolved, failures = resolve_records(records, paragraphs)
            errors.extend(loc + failure for failure in failures)
            for record, _, _ in resolved:
                lemma = record['lemma']
                glosses = tuple(record[k] for k in LANGS)
                if lemma in translations and translations[lemma] != glosses:
                    errors.append(loc + f'inconsistent translations for {lemma!r} within topic')
                translations[lemma] = glosses
                counts[level] += 1
    return errors, counts


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--data', type=Path, default=ROOT / 'lesen_trennbar.json')
    parser.add_argument('--topics', type=Path, default=ROOT / 'lesen')
    args = parser.parse_args()
    try:
        topics = {}
        paths = sorted(args.topics.glob('*.json'))
        if not paths:
            raise ValueError(f'No topic JSON files in {args.topics}')
        for path in paths:
            topic = json.loads(path.read_text(encoding='utf-8'))
            topic_id = topic['id']
            if topic_id in topics:
                raise ValueError(f'Duplicate source topic ID: {topic_id}')
            topics[topic_id] = topic
        data = json.loads(args.data.read_text(encoding='utf-8'))
        errors, counts = validate(data, topics)
    except (OSError, ValueError, KeyError, TypeError) as error:
        print(f'ERROR: {error}', file=sys.stderr)
        return 1
    if errors:
        for error in errors:
            print(f'ERROR: {error}', file=sys.stderr)
        return 1
    print(f'OK: {sum(counts.values())} records in {len(data)} topics; '
          + ', '.join(f'{level}={counts[level]}' for level in LEVELS))
    return 0


if __name__ == '__main__':
    sys.exit(main())
