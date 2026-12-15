#!/usr/bin/env python3
"""Build and validate the static v1 reader feed (Python standard library only)."""
import argparse
import datetime as dt
import gzip
import hashlib
import json
import os
from pathlib import Path
import re
import sys
import tempfile

from lesen_woerter import WORD, resolve
from check_trennbar import resolve_records
import lesen_audio
from lesen_timings import units_by_paragraph, valid_starts

ROOT = Path(__file__).resolve().parent
LEVELS = ('A1', 'A2', 'B1', 'B2', 'C1')
LANGS = ('en', 'tr', 'sq', 'uk', 'ar', 'fa')
AREAS = ('Ämter und Papiere', 'Unterwegs', 'Arbeit und Geld',
         'Feste und Bräuche', 'Freizeit und Sport', 'Natur und Wissen',
         'Wohnen', 'Gesundheit und Alltag', 'Familie und Lernen')
ID = re.compile(r'^[a-z0-9-]+$')


class FeedError(Exception):
    def __init__(self, errors):
        self.errors = errors
        super().__init__('\n'.join(errors))


def issue(file, level='-', paragraph='-', message=''):
    return f'{file} [level={level}, paragraph={paragraph}]: {message}'


def packed(value):
    return json.dumps(value, ensure_ascii=False, separators=(',', ':'), allow_nan=False).encode('utf-8')


def version(data):
    return hashlib.sha256(data).hexdigest()[:12]


def nonempty(value):
    return isinstance(value, str) and bool(value.strip())


def integer(value):
    return type(value) is int


def read_json(path, errors, default=None):
    try:
        return json.loads(path.read_text(encoding='utf-8'))
    except (OSError, ValueError, UnicodeError) as exc:
        errors.append(issue(path, message=f'invalid/unreadable JSON: {exc}'))
        return default


def entry_valid(entry, first='lemma'):
    return isinstance(entry, dict) and all(nonempty(entry.get(k)) for k in (first, *LANGS))


def dictionary_key(word, dictionary):
    # resolve is the shared source of truth; recover the key used by its exact-first lookup.
    if resolve(word, dictionary) is None:
        return None
    if dictionary.get(word):
        return word
    return word[0].lower() + word[1:]


def marked_text(raw):
    """Return unmarked text and half-open character ranges for marked spans."""
    chunks, ranges, length, start = [], [], 0, None
    for part in re.split(r'(\*)', raw):
        if part == '*':
            if start is None:
                start = length
            else:
                ranges.append((start, length))
                start = None
        else:
            chunks.append(part)
            length += len(part)
    return ''.join(chunks), ranges, start is not None


def validate_registry(registry, ids, errors):
    if not isinstance(registry, dict):
        errors.append(issue('lesen_ids.json', message='expected id → live/retired object'))
        registry = {}
    for key, status in registry.items():
        if not ID.fullmatch(key) or status not in ('live', 'retired'):
            errors.append(issue('lesen_ids.json', message=f'invalid registry record {key!r}: {status!r}'))
        elif status == 'live' and key not in ids:
            errors.append(issue('lesen_ids.json', message=f'live id {key!r} has no source file; explicitly retire it'))
        elif status == 'retired' and key in ids:
            errors.append(issue('lesen_ids.json', message=f'retired id {key!r} has returned'))
    return {key: registry.get(key, 'live') for key in sorted(set(registry) | ids)}


def validate_sources(root, strict=False):
    """Rules 1–7 and global registry checks, without creating or changing files."""
    errors, warnings, topics = [], [], {}
    dictionary = read_json(root / 'lesen_woerterbuch.json', errors, {})
    if not isinstance(dictionary, dict):
        errors.append(issue('lesen_woerterbuch.json', message='expected dictionary object'))
        dictionary = {}
    paths = sorted((root / 'lesen').glob('*.json'))
    if not paths:
        errors.append(issue(root / 'lesen', message='no topic sources'))
    for path in paths:
        file = f'lesen/{path.name}'
        topic = read_json(path, errors)
        if not isinstance(topic, dict):
            errors.append(issue(file, message='topic must be an object'))
            continue
        tid = topic.get('id')
        if not isinstance(tid, str) or not ID.fullmatch(tid):
            errors.append(issue(file, message='id must match ^[a-z0-9-]+$'))
        else:
            if not path.stem.endswith('_' + tid) and path.stem != tid:
                errors.append(issue(file, message=f'filename must end in id {tid!r}'))
            if tid in topics:
                errors.append(issue(file, message=f'duplicate id {tid!r}'))
            else:
                topics[tid] = (file, topic)
        for field in ('kurz', 'untertitel', 'bereich'):
            if not nonempty(topic.get(field)):
                errors.append(issue(file, message=f'{field} must be a non-empty string'))
        if topic.get('bereich') not in AREAS:
            errors.append(issue(file, message=f'unknown bereich {topic.get("bereich")!r}'))
        dates = [k for k in ('stand', 'datum') if k in topic]
        if len(dates) != 1:
            errors.append(issue(file, message='exactly one of stand or datum required'))
        else:
            key = dates[0]
            value = topic[key]
            pattern = r'\d{4}-\d{2}' if key == 'stand' else r'\d{4}-\d{2}-\d{2}'
            try:
                if not isinstance(value, str) or not re.fullmatch(pattern, value):
                    raise ValueError()
                dt.date.fromisoformat(value + '-01' if key == 'stand' else value)
            except ValueError:
                errors.append(issue(file, message=f'invalid {key}: {value!r}'))
        texts = topic.get('texte')
        if not isinstance(texts, dict):
            errors.append(issue(file, message='texte must contain exactly A1 A2 B1 B2 C1'))
            continue
        if set(texts) != set(LEVELS):
            errors.append(issue(file, message='levels must be exactly A1 A2 B1 B2 C1'))
        for level in LEVELS:
            text = texts.get(level)
            if not isinstance(text, dict):
                errors.append(issue(file, level, message='missing/invalid level object'))
                continue
            fields = []
            if not nonempty(text.get('titel')):
                errors.append(issue(file, level, 'title', 'titel must be non-empty'))
            else:
                fields.append(('title', text['titel'], False))
            paragraphs = text.get('absaetze')
            if not isinstance(paragraphs, list) or not paragraphs:
                errors.append(issue(file, level, message='absaetze must be a non-empty array'))
                paragraphs = []
            marks = 0
            for p, para in enumerate(paragraphs):
                if not nonempty(para):
                    errors.append(issue(file, level, p, 'paragraph must be non-empty'))
                    continue
                plain, spans, unbalanced = marked_text(para)
                if unbalanced:
                    errors.append(issue(file, level, p, 'unbalanced * marker'))
                for start, end in spans:
                    tokens = list(WORD.finditer(plain))
                    inside = [m for m in tokens if start <= m.start() and m.end() <= end]
                    if not inside or any(m.start() < start < m.end() or m.start() < end < m.end() for m in tokens):
                        errors.append(issue(file, level, p, 'marked span must contain complete words'))
                marks += len(spans)
                fields.append((p, para, True))
            if marks != 5:
                errors.append(issue(file, level, message=f'exactly 5 marked spans required; found {marks}'))
            words = text.get('woerter')
            if not isinstance(words, list) or len(words) != 5:
                errors.append(issue(file, level, message='woerter must contain exactly 5 entries'))
            if isinstance(words, list):
                for i, word in enumerate(words):
                    if not entry_valid(word, 'de'):
                        errors.append(issue(file, level, message=f'woerter[{i}] requires non-empty de and six translations'))
            questions = text.get('fragen')
            if not isinstance(questions, list) or len(questions) != 3:
                errors.append(issue(file, level, message='fragen must contain exactly 3 questions'))
            if isinstance(questions, list):
                for qn, q in enumerate(questions):
                    loc = f'question {qn}'
                    if not isinstance(q, dict):
                        errors.append(issue(file, level, loc, 'question must be an object'))
                        continue
                    if not nonempty(q.get('q')):
                        errors.append(issue(file, level, loc, 'question text must be non-empty'))
                    else:
                        fields.append((loc, q['q'], False))
                    opts = q.get('o')
                    if not isinstance(opts, list) or len(opts) != 3 or not all(nonempty(o) for o in opts) or len(set(o.strip() for o in opts)) != 3:
                        errors.append(issue(file, level, loc, '3 distinct non-empty options required'))
                    if isinstance(opts, list):
                        fields.extend((f'{loc} option {i}', o, False) for i, o in enumerate(opts) if nonempty(o))
                    if not integer(q.get('c')) or q['c'] not in range(3):
                        errors.append(issue(file, level, loc, 'c must be an integer in 0–2'))
            for loc, raw, required in fields:
                missing = []
                for word in WORD.findall(raw.replace('*', '')):
                    key = dictionary_key(word, dictionary)
                    if key is None:
                        missing.append(word)
                    elif not entry_valid(dictionary[key]):
                        errors.append(issue(file, level, loc, f'dictionary entry {key!r} requires lemma and six translations'))
                if missing:
                    msg = issue(file, level, loc, f'unresolved words ({len(missing)}): {", ".join(missing)}')
                    if required or strict:
                        errors.append(msg)
                    else:
                        warnings.append((tid, len(missing), msg, missing))
    registry_path = root / 'lesen_ids.json'
    registry = read_json(registry_path, errors, {}) if registry_path.exists() else {}
    registry = validate_registry(registry, set(topics), errors)
    if errors:
        raise FeedError(errors)
    return topics, dictionary, registry, warnings


def tokenise(raw, dictionary, used, kw_start=None):
    plain, spans, _ = marked_text(raw)
    segments, end = [], 0
    for match in WORD.finditer(plain):
        if end < match.start():
            segments.append(plain[end:match.start()])
        form = match.group()
        key = dictionary_key(form, dictionary)
        if key is None:
            segments.append(form)
        else:
            item = {'t': form, 'd': key}
            if kw_start is not None:
                for i, (a, b) in enumerate(spans):
                    if a <= match.start() and match.end() <= b:
                        item['kw'] = kw_start + i
            used[key] = {field: dictionary[key][field] for field in ('lemma', *LANGS)}
            segments.append(item)
        end = match.end()
    if end < len(plain):
        segments.append(plain[end:])
    return segments


def join_segments(segments):
    return ''.join(seg if isinstance(seg, str) else seg['t'] for seg in segments)


def apply_separable(topic, levels, overlay, used, errors, file):
    """Validate overlay references, attach paragraph-local pair ids and combined entries."""
    if not isinstance(overlay, dict):
        errors.append(issue(file, message='separable overlay topic must be an object'))
        return
    for level, records in overlay.items():
        if level not in LEVELS or not isinstance(records, list):
            errors.append(issue(file, level, message='invalid separable level or record array'))
            continue
        pairs = {}
        resolved, failures = resolve_records(records, topic['texte'][level]['absaetze'])
        errors.extend(issue(file, level, message=failure) for failure in failures)
        for record, verb, particle in resolved:
            p = record['p']
            loc = issue(file, level, p, 'separable overlay: ')
            positions = [particle] if record.get('sharedVerb', False) else [verb, particle]
            word_map, cursor = {}, 0
            for seg in levels[level]['absaetze'][p]:
                if isinstance(seg, dict):
                    word_map[cursor] = seg
                cursor += len(seg if isinstance(seg, str) else seg['t'])
            if any(pos not in word_map for pos in positions):
                errors.append(loc + 'pair overlaps another pair or refers to unresolved word')
                continue
            key = 'sep:' + record['lemma']
            value = {field: record[field] for field in ('lemma', *LANGS)}
            if key in used and used[key] != value:
                errors.append(loc + f'conflicting translations for {key}')
                continue
            used[key] = value
            pair = pairs.get(p, 0)
            pairs[p] = pair + 1
            for pos in positions:
                word_map[pos]['d'] = key
                word_map[pos]['sep'] = pair
                if record.get('sharedVerb', False):
                    word_map[pos]['sharedVerb'] = True


def segment_lists(topic):
    for level in LEVELS:
        text = topic['levels'][level]
        yield level, 'title', text['titel']
        for p, para in enumerate(text['absaetze']):
            yield level, p, para
        for i, q in enumerate(text['fragen']):
            yield level, f'question {i}', q['q']
            for j, opt in enumerate(q['o']):
                yield level, f'question {i} option {j}', opt


def make_topic(source, dictionary, overlay, file, errors):
    used, levels = {}, {}
    for level in LEVELS:
        text = source['texte'][level]
        paragraphs, kw = [], 0
        for raw in text['absaetze']:
            paragraphs.append(tokenise(raw, dictionary, used, kw))
            kw += len(marked_text(raw)[1])
        levels[level] = {
            'titel': tokenise(text['titel'], dictionary, used),
            'absaetze': paragraphs,
            'woerter': [{field: w[field] for field in ('de', *LANGS)} for w in text['woerter']],
            'fragen': [{'q': tokenise(q['q'], dictionary, used),
                        'o': [tokenise(o, dictionary, used) for o in q['o']], 'c': q['c']}
                       for q in text['fragen']],
        }
    apply_separable(source, levels, overlay, used, errors, file)
    result = {'schema': 1, 'id': source['id'], 'kurz': source['kurz'],
              'untertitel': source['untertitel'], 'bereich': source['bereich'], 'levels': levels}
    referenced = {seg['d'] for _, _, segments in segment_lists(result) for seg in segments if isinstance(seg, dict)}
    result['dict'] = {key: used[key] for key in sorted(referenced)}
    return result


def audio_metadata(root, tid, manifest, errors, source=None, timings=None, warnings=None):
    """Reader MP3s are served from the separate audio site (lesen_audio.BASE),
    so the committed audio/manifest.json, not the git-ignored local files,
    says which levels have narration. A local copy must match the manifest."""
    audio = {}
    for level in LEVELS:
        name = f'lesen-{tid}-{level}.mp3'
        path = root / 'audio' / name
        record = manifest.get(name)
        if not isinstance(record, dict):
            if path.is_file():
                errors.append(issue('audio/manifest.json', level, message=f'missing/invalid fingerprint for {name}'))
            continue
        fingerprint, size = record.get('fingerprint'), record.get('bytes')
        if not isinstance(fingerprint, str) or not re.fullmatch(r'[0-9a-f]{64}', fingerprint):
            errors.append(issue('audio/manifest.json', level, message=f'missing/invalid fingerprint for {name}'))
        elif not isinstance(size, int) or isinstance(size, bool) or size <= 0:
            errors.append(issue('audio/manifest.json', level, message=f'missing/invalid bytes for {name}'))
        elif path.is_file() and path.stat().st_size != size:
            errors.append(issue('audio/manifest.json', level, message=f'local {name} differs from manifest bytes'))
        else:
            audio[level] = {'file': name, 'bytes': size, 'v': fingerprint[:12]}
            timing = (timings or {}).get(name)
            if isinstance(timing, dict) and timing.get('fingerprint') == fingerprint and source:
                count = sum(map(len, units_by_paragraph(source['texte'][level])))
                if valid_starts(timing.get('starts'), count):
                    audio[level]['marks'] = timing['starts']
                elif warnings is not None:
                    warnings.append(f'audio/timings.json: {name}: dropping invalid marks (expected {count} ascending starts from 0)')
    return audio


IMAGE_URL = re.compile(r'https://images\.unsplash\.com/[^\s"<>]+')
UNSPLASH_LINK = re.compile(r'https://unsplash\.com/[^\s"<>]+')
HEX_COLOR = re.compile(r'#[0-9a-fA-F]{6}')


def image_metadata(record, tid, warnings):
    """Optional hand-picked Unsplash photo (lesen_bilder.json) for an index row.

    The app hotlinks `url` (Unsplash API rule) and adds its own size parameters;
    the credit line links the photographer and photo page. Invalid records are
    dropped with a warning, so a bad photo never blocks a feed build."""
    if record is None:
        return None
    ok = (isinstance(record, dict) and isinstance(record.get('url'), str) and IMAGE_URL.fullmatch(record['url'])
          and nonempty(record.get('author')) and len(record['author']) <= 100
          and all(isinstance(record.get(k), str) and UNSPLASH_LINK.fullmatch(record[k]) for k in ('author_link', 'photo_link'))
          and isinstance(record.get('color'), str) and HEX_COLOR.fullmatch(record['color'])
          and isinstance(record.get('alt', ''), str))
    if not ok:
        warnings.append(f'lesen_bilder.json: {tid}: dropping invalid photo record')
        return None
    return {'url': record['url'], 'color': record['color'], 'alt': record.get('alt', '')[:200],
            'author': record['author'].strip(), 'authorLink': record['author_link'], 'photoLink': record['photo_link']}


def validate_output(directory, sources, registry, root, selected=None):
    """Rules 8–11 on files read back from disk, including all textual fields."""
    errors = []
    overlay_path = Path(root) / 'lesen_trennbar.json'
    overlay = read_json(overlay_path, errors, {}) if overlay_path.exists() else {}
    index = read_json(directory / 'index.json', errors, {})
    if not isinstance(index, dict) or not isinstance(index.get('topics'), list):
        raise FeedError(errors + [issue('index.json', message='invalid index object/topics array')])
    if index.get('schema') != 1:
        errors.append(issue('index.json', message='schema must be 1'))
    entries = index['topics']
    if any(not isinstance(row, dict) or not isinstance(row.get('id'), str) for row in entries):
        raise FeedError(errors + [issue('index.json', message='invalid topic index row')])
    expected = {key for key, status in registry.items() if status == 'live'}
    if selected is not None:
        expected &= set(selected)
    ids = [row['id'] for row in entries]
    if len(ids) != len(set(ids)) or set(ids) != expected:
        errors.append(issue('index.json', message='index must list every selected live id exactly once'))
    for row in entries:
        tid = row['id']
        if tid not in sources:
            errors.append(issue('index.json', message=f'unknown source id {tid!r}'))
            continue
        path = directory / 'topics' / f'{tid}.json'
        topic = read_json(path, errors)
        if topic is None:
            continue
        data = path.read_bytes()
        if row['bytes'] != len(data) or row['v'] != version(data):
            errors.append(issue(path, message='index bytes/hash mismatch'))
        source = sources[tid][1]
        if topic.get('schema') != 1 or any(topic.get(k) != source[k] for k in ('id', 'kurz', 'untertitel', 'bereich')):
            errors.append(issue(path, message='topic schema/metadata mismatch'))
        if not isinstance(topic.get('levels'), dict) or set(topic['levels']) != set(LEVELS):
            errors.append(issue(path, message='output levels must be exactly A1 A2 B1 B2 C1'))
            continue
        bad_shape = False
        for level in LEVELS:
            target, original = topic['levels'][level], source['texte'][level]
            if not isinstance(target, dict) or not isinstance(target.get('absaetze'), list) or len(target['absaetze']) != len(original['absaetze']) or not isinstance(target.get('fragen'), list) or len(target['fragen']) != 3:
                errors.append(issue(path, level, message='output paragraph/question count mismatch'))
                bad_shape = True
                continue
            if target.get('woerter') != [{k: w[k] for k in ('de', *LANGS)} for w in original['woerter']]:
                errors.append(issue(path, level, message='keyword translations differ from source'))
            for i, question in enumerate(target['fragen']):
                if not isinstance(question, dict) or not isinstance(question.get('o'), list) or len(question['o']) != 3 or question.get('c') != original['fragen'][i]['c']:
                    errors.append(issue(path, level, f'question {i}', 'output options/c mismatch'))
                    bad_shape = True
        if bad_shape:
            continue
        originals = {}
        for level in LEVELS:
            text = source['texte'][level]
            originals[level, 'title'] = text['titel']
            for p, raw in enumerate(text['absaetze']):
                originals[level, p] = raw
            for qn, q in enumerate(text['fragen']):
                originals[level, f'question {qn}'] = q['q']
                for on, option in enumerate(q['o']):
                    originals[level, f'question {qn} option {on}'] = option
        expected_sep = {}
        for level, records in overlay.get(tid, {}).items():
            resolved, failures = resolve_records(records, source['texte'][level]['absaetze'])
            errors.extend(issue(path, level, message=failure) for failure in failures)
            numbers = {}
            for record, verb, particle in resolved:
                p = record['p']
                number = numbers.get(p, 0)
                numbers[p] = number + 1
                shared = record.get('sharedVerb', False)
                for offset in ([particle] if shared else [verb, particle]):
                    expected_sep[level, p, offset] = (number, 'sep:' + record['lemma'], shared)
        keys, kw_next = set(), {level: 0 for level in LEVELS}
        for level, loc, segments in segment_lists(topic):
            raw = originals[level, loc]
            plain, spans, _ = marked_text(raw)
            if join_segments(segments) != plain:
                errors.append(issue(path, level, loc, 'segment round-trip mismatch'))
            pos, pairs = 0, {}
            for seg in segments:
                value = seg if isinstance(seg, str) else seg['t']
                if isinstance(seg, dict):
                    keys.add(seg['d'])
                    if seg['d'] not in topic['dict']:
                        errors.append(issue(path, level, loc, f'missing dictionary key {seg["d"]}'))
                    if not WORD.fullmatch(value):
                        errors.append(issue(path, level, loc, 'word segment does not match WORD'))
                    expected_kw = None
                    if integer(loc):
                        for n, (a, b) in enumerate(spans):
                            if a <= pos and pos + len(value) <= b:
                                expected_kw = kw_next[level] + n
                    if seg.get('kw') != expected_kw or ('kw' in seg and (not integer(seg['kw']) or seg['kw'] not in range(5))):
                        errors.append(issue(path, level, loc, 'kw does not match source marked span'))
                    annotation = (seg.get('sep'), seg['d'], seg.get('sharedVerb', False)) if 'sep' in seg else None
                    if annotation != expected_sep.get((level, loc, pos)):
                        errors.append(issue(path, level, loc, 'sep annotation differs from source overlay'))
                    if 'sep' in seg:
                        if not integer(loc) or not integer(seg['sep']) or seg['sep'] < 0 or not seg['d'].startswith('sep:'):
                            errors.append(issue(path, level, loc, 'invalid sep reference'))
                        pairs.setdefault(seg['sep'], []).append(seg)
                    if 'sharedVerb' in seg and (seg['sharedVerb'] is not True or 'sep' not in seg):
                        errors.append(issue(path, level, loc, 'invalid sharedVerb marker'))
                elif integer(loc) and WORD.search(seg):
                    errors.append(issue(path, level, loc, 'paragraph contains untappable word'))
                pos += len(value)
            if integer(loc):
                kw_next[level] += len(spans)
            for values in pairs.values():
                normal = len(values) == 2 and not any('sharedVerb' in v for v in values)
                shared = len(values) == 1 and values[0].get('sharedVerb') is True
                if not (normal or shared) or len({v['d'] for v in values}) != 1:
                    errors.append(issue(path, level, loc, 'sep requires two tokens or one sharedVerb particle, with one key'))
        if keys != set(topic['dict']):
            errors.append(issue(path, message='dict must contain exactly the referenced keys'))
        if any(not entry_valid(v) for v in topic['dict'].values()):
            errors.append(issue(path, message='invalid dictionary entry in output'))
    if errors:
        raise FeedError(errors)


def build(root=ROOT, out=None, only=None, strict=False, audio_base=lesen_audio.BASE):
    root = Path(root)
    out = Path(out) if out is not None else root / 'website' / 'feed'
    sources, dictionary, registry, warnings = validate_sources(root, strict)
    errors = []
    chosen = set(only) if only is not None else set(sources)
    for tid in sorted(chosen - set(sources)):
        errors.append(issue('--only', message=f'unknown topic {tid!r}'))
    overlay_path = root / 'lesen_trennbar.json'
    overlay = read_json(overlay_path, errors, {}) if overlay_path.exists() else {}
    if not isinstance(overlay, dict):
        errors.append(issue(overlay_path, message='overlay must be an object'))
        overlay = {}
    for tid in set(overlay) - set(sources):
        errors.append(issue(overlay_path, message=f'unknown topic {tid!r}'))
    manifest_path = root / 'audio' / 'manifest.json'
    manifest = read_json(manifest_path, errors, {}) if manifest_path.exists() else {}
    if not isinstance(manifest, dict) or not isinstance(manifest.get('files', {}), dict):
        errors.append(issue(manifest_path, message='manifest files must be an object'))
        manifest = {}
    timing_warnings = []
    timings_path = root / 'audio' / 'timings.json'
    timings = read_json(timings_path, timing_warnings, {}) if timings_path.exists() else {}
    if not isinstance(timings, dict):
        timing_warnings.append('audio/timings.json: expected object; ignoring timings')
        timings = {}
    images_path = root / 'lesen_bilder.json'
    images = read_json(images_path, timing_warnings, {}) if images_path.exists() else {}
    if not isinstance(images, dict):
        timing_warnings.append('lesen_bilder.json: expected object; ignoring photos')
        images = {}
    for tid in sorted(set(images) - set(sources)):
        timing_warnings.append(f'lesen_bilder.json: unknown topic {tid!r}')
    files, rows = {}, []
    # Validate optional overlays/audio globally, even for a sample build.
    for tid, (file, source) in sources.items():
        topic = make_topic(source, dictionary, overlay.get(tid, {}), file, errors)
        audio = audio_metadata(root, tid, manifest.get('files', {}), errors, source, timings, timing_warnings)
        if tid not in chosen:
            continue
        data = packed(topic)
        files[tid] = data
        rows.append({'id': tid, 'v': version(data), 'bytes': len(data),
                     'kurz': source['kurz'], 'untertitel': source['untertitel'],
                     'bereich': source['bereich'], 'kind': 'everyday' if 'stand' in source else 'lesson',
                     'stand': source.get('stand'), 'datum': source.get('datum'), 'audio': audio})
        image = image_metadata(images.get(tid), tid, timing_warnings)
        if image:
            rows[-1]['image'] = image
    if errors:
        raise FeedError(errors)
    rows.sort(key=lambda row: row['id'])
    rows.sort(key=lambda row: row['datum'] or row['stand'], reverse=True)
    index = {'schema': 1, 'generated': dt.datetime.now(dt.timezone.utc).isoformat(timespec='seconds').replace('+00:00', 'Z'),
             'audioBase': audio_base, 'areas': list(AREAS), 'topics': rows}
    # All source errors were collected before any filesystem mutation.
    out.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix='.feed-', dir=out) as tmp:
        stage = Path(tmp)
        (stage / 'topics').mkdir()
        for tid, data in files.items():
            (stage / 'topics' / f'{tid}.json').write_bytes(data)
        (stage / 'index.json').write_bytes(packed(index))
        validate_output(stage, sources, registry, root, chosen if only is not None else None)
        destination = out / 'v1'
        (destination / 'topics').mkdir(parents=True, exist_ok=True)
        for tid in files:
            os.replace(stage / 'topics' / f'{tid}.json', destination / 'topics' / f'{tid}.json')
        os.replace(stage / 'index.json', destination / 'index.json')
        if only is None:
            # A full build owns v1/topics: drop files of topics no longer built.
            for stale in (destination / 'topics').glob('*.json'):
                if stale.stem not in files:
                    stale.unlink()
    validate_output(out / 'v1', sources, registry, root, chosen if only is not None else None)
    registry_data = (json.dumps(registry, ensure_ascii=False, indent=2, sort_keys=True) + '\n').encode()
    registry_path = root / 'lesen_ids.json'
    if not registry_path.exists() or registry_path.read_bytes() != registry_data:
        with tempfile.NamedTemporaryFile(dir=root, prefix='.lesen-ids-', delete=False) as handle:
            handle.write(registry_data)
            temp_path = Path(handle.name)
        os.replace(temp_path, registry_path)
    selected_warnings = [w for w in warnings if w[0] in chosen]
    payloads = [*files.values(), packed(index)]
    return {'topics': len(files), 'bytes': sum(map(len, payloads)),
            'gzip_bytes': sum(len(gzip.compress(data, mtime=0)) for data in payloads),
            'warning_occurrences': sum(w[1] for w in selected_warnings),
            'warning_forms': len({form for w in selected_warnings for form in w[3]}),
            'warnings': [w[2] for w in selected_warnings] + timing_warnings}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--only', nargs='+', help='build a sample containing these topic ids')
    parser.add_argument('--out', type=Path, default=ROOT / 'website' / 'feed', help='parent of v1/')
    parser.add_argument('--strict', action='store_true', help='fail on unresolved title/question/option words too')
    parser.add_argument('--audio-base', default=lesen_audio.BASE, help='URL resolved relative to index.json')
    args = parser.parse_args()
    try:
        result = build(out=args.out, only=args.only, strict=args.strict, audio_base=args.audio_base)
    except FeedError as exc:
        print('\n'.join(exc.errors), file=sys.stderr)
        return 1
    except OSError as exc:
        print(issue('feed', message=str(exc)), file=sys.stderr)
        return 1
    for warning in result['warnings']:
        print('WARNING ' + warning, file=sys.stderr)
    print(f'{result["topics"]} topics; {result["bytes"]} bytes; {result["gzip_bytes"]} gzip bytes; '
          f'{result["warning_occurrences"]} unresolved title/question/option occurrences '
          f'({result["warning_forms"]} forms)')
    return 0


if __name__ == '__main__':
    sys.exit(main())
