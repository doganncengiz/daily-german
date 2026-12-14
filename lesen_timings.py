#!/usr/bin/env python3
"""Pause-based reader sentence starts; standard library + macOS afconvert only.

These are acoustic heuristics, not forced alignment. `estimated` counts starts
without an observed pause (including missing paragraph boundaries).
"""
import argparse
from array import array
import json
import math
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import wave

ROOT = Path(__file__).resolve().parent
BOUNDARY = re.compile(r'(?<=[.!?:]) ')


def units_by_paragraph(entry):
    """One title unit, then literal feed sentence boundaries per paragraph."""
    return [[entry['titel'].rstrip('.!?') + '.']] + [
        BOUNDARY.split(p.replace('*', '')) for p in entry['absaetze']]


def valid_starts(starts, count):
    return (isinstance(starts, list) and len(starts) == count and bool(starts)
            and starts[0] == 0 and all(type(t) in (int, float) and math.isfinite(t) and t >= 0 for t in starts)
            and all(a < b for a, b in zip(starts, starts[1:])))


def boundaries(weights, pauses, start, end):
    """Longest pauses, in order; fill absent boundaries by character proportion.

    If some pauses are missing, assign observed pauses to the closest ordered
    character boundaries (dynamic programming), then interpolate between them.
    """
    n = len(weights)
    if n < 2:
        return [start], 0
    candidates = sorted(sorted((p for p in pauses if start < p[0] < p[1] < end),
                               key=lambda p: (-(p[1] - p[0]), p[0]))[:n - 1])
    total = sum(weights)
    targets, cumulative = [], 0
    for weight in weights[:-1]:
        cumulative += weight
        targets.append(start + (end - start) * cumulative / total)
    # Match each observed pause end to a distinct boundary slot, preserving order.
    states = {0: (0.0, [])}
    for pause in candidates:
        nxt = {}
        for previous, (cost, slots) in states.items():
            for slot in range(previous + 1, n):
                proposal = (cost + abs(pause[1] - targets[slot - 1]), slots + [slot])
                if slot not in nxt or proposal[0] < nxt[slot][0]:
                    nxt[slot] = proposal
        states = nxt
    slots = min(states.values(), key=lambda s: s[0])[1] if candidates else []
    anchors = {0: start, n: end, **{slot: p[1] for slot, p in zip(slots, candidates)}}
    result = [start] * n
    keys = sorted(anchors)
    for left, right in zip(keys, keys[1:]):
        mass = sum(weights[left:right])
        consumed = 0
        for i in range(left, right):
            result[i] = anchors[left] + (anchors[right] - anchors[left]) * consumed / mass
            consumed += weights[i]
    return result, n - 1 - len(candidates)


# A feed "sentence" end where a narrator does not pause: ordinal numbers and
# dates ("Am 19. November"), single letters/initials and common abbreviations,
# or a next unit that does not start like a sentence (lower case or a digit).
ABBREVIATIONS = {'dr', 'nr', 'ca', 'bzw', 'usw', 'str', 'st', 'jh', 'evtl', 'ggf', 'inkl', 'mio', 'mrd',
                 'prof', 'vgl', 'z', 'b', 'd', 'h', 'u', 'a', 'o', 'v', 'chr', 'abs', 'tel', 'min', 'max'}


def weak_boundary(unit, following):
    """True when the feed splits after `unit` but speech runs on into `following`."""
    last = unit.rstrip()
    if not last.endswith('.'):
        return False
    word = re.split(r'[\s(]', last[:-1])[-1].lower()
    if re.fullmatch(r'\d{1,4}', word) or len(word) == 1 or word.split('.')[-1] in ABBREVIATIONS:
        return True
    head = following.lstrip()[:1]
    return bool(head) and (head.islower() or head.isdigit())


def spoken_runs(units):
    """Group unit indexes into runs the narrator speaks without a sentence pause."""
    runs = [[0]]
    for i in range(1, len(units)):
        if weak_boundary(units[i - 1], units[i]):
            runs[-1].append(i)
        else:
            runs.append([i])
    return runs


def align_units(groups, pauses, duration):
    """Pure hierarchical alignment: paragraphs first, then spoken runs, then units.

    Units joined by a weak boundary are matched to pauses as one run and split
    inside it by character share; those inner starts are not counted as estimated."""
    if not groups or any(not g for g in groups) or not math.isfinite(duration) or duration <= 0:
        raise ValueError('Nonempty groups and positive duration required')
    weights = [[max(1, len(unit.strip())) for unit in g] for g in groups]
    # Exclude leading/trailing silence; neither separates spoken units.
    pauses = [(a, b) for a, b in pauses if 0.08 < a < b < duration - 0.08]
    group_starts, estimated = boundaries([sum(g) for g in weights], pauses, 0, duration)
    starts = []
    for i, group in enumerate(weights):
        end = group_starts[i + 1] if i + 1 < len(groups) else duration
        runs = spoken_runs(groups[i])
        run_starts, missing = boundaries([sum(group[j] for j in run) for run in runs], pauses, group_starts[i], end)
        for r, run in enumerate(runs):
            run_end = run_starts[r + 1] if r + 1 < len(runs) else end
            mass, consumed = sum(group[j] for j in run), 0
            for j in run:
                starts.append(run_starts[r] + (run_end - run_starts[r]) * consumed / mass)
                consumed += group[j]
        estimated += missing
    rounded = [round(t, 2) for t in starts]
    if not valid_starts(rounded, sum(map(len, groups))):
        raise ValueError('Units too close to represent at 0.01-second precision')
    return rounded, estimated


def detect_pauses(wav_path):
    """10 ms RMS frames, relative threshold; reject sub-180 ms phoneme gaps."""
    levels = []
    with wave.open(str(wav_path), 'rb') as wav:
        if (wav.getframerate(), wav.getnchannels(), wav.getsampwidth()) != (16000, 1, 2):
            raise ValueError('Expected 16 kHz mono PCM16')
        duration = wav.getnframes() / 16000
        while data := wav.readframes(160):
            samples = array('h', data)
            if sys.byteorder != 'little':
                samples.byteswap()
            levels.append(math.sqrt(sum(s * s for s in samples) / len(samples)))
    ordered = sorted(levels)
    reference = ordered[int((len(ordered) - 1) * .75)] if ordered else 0
    if reference <= 0:
        return [], duration
    threshold = max(1.0, reference * .025)
    pauses, run = [], None
    for i, quiet in enumerate([v <= threshold for v in levels] + [False]):
        if quiet and run is None:
            run = i
        elif not quiet and run is not None:
            if i - run >= 18:
                pauses.append((run / 100, min(i / 100, duration)))
            run = None
    return pauses, duration


def generate(root=ROOT, force=False):
    root = Path(root)
    manifest = json.loads((root / 'audio/manifest.json').read_text())['files']
    topics = {t['id']: t for p in (root / 'lesen').glob('*.json') for t in [json.loads(p.read_text())]}
    output = root / 'audio/timings.json'
    existing = json.loads(output.read_text()) if output.exists() else {}
    result, failures, computed, skipped = {}, [], 0, 0
    for name, record in sorted(manifest.items()):
        match = re.fullmatch(r'lesen-([a-z0-9-]+)-(A1|A2|B1|B2|C1)\.mp3', name)
        if not match or not record.get('bytes'):
            continue
        path = root / 'audio' / name
        if not path.is_file():
            continue
        try:
            if path.stat().st_size != record['bytes']:
                raise ValueError('Manifest byte length differs')
            groups = units_by_paragraph(topics[match[1]]['texte'][match[2]])
            previous = existing.get(name, {})
            if (not force and previous.get('fingerprint') == record['fingerprint']
                    and valid_starts(previous.get('starts'), sum(map(len, groups)))
                    and type(previous.get('estimated')) is int and previous['estimated'] >= 0):
                result[name] = previous
                skipped += 1
                continue
            with tempfile.TemporaryDirectory(prefix='lesen-timings-') as tmp:
                wav_path = Path(tmp) / 'decoded.wav'
                subprocess.run(['afconvert', '-f', 'WAVE', '-d', 'LEI16@16000', '-c', '1', str(path), str(wav_path)],
                               check=True, capture_output=True)
                pauses, duration = detect_pauses(wav_path)
            starts, estimated = align_units(groups, pauses, duration)
            result[name] = {'fingerprint': record['fingerprint'], 'starts': starts, 'estimated': estimated}
            computed += 1
            if computed % 25 == 0:
                print(f'Processed {computed} files …', flush=True)
        except (OSError, ValueError, KeyError, subprocess.CalledProcessError) as exc:
            failures.append(f'{name}: {exc}')
    if failures:
        raise RuntimeError('\n'.join(failures))  # never replace good timings with a partial run
    data = json.dumps(result, ensure_ascii=False, sort_keys=True, indent=1, allow_nan=False) + '\n'
    if not output.exists() or output.read_text() != data:
        temp = output.with_suffix('.json.tmp')
        temp.write_text(data, encoding='utf-8')
        temp.replace(output)
    estimated_files = sum(v['estimated'] > 0 for v in result.values())
    print(f'Files done: {len(result)}; computed: {computed}; unchanged: {skipped}; '
          f'pause-only: {len(result) - estimated_files}; estimated: {estimated_files}')
    print('Worst five (estimated starts / units):')
    for name, record in sorted(result.items(), key=lambda item: (-item[1]['estimated'], item[0]))[:5]:
        print(f"  {name}: {record['estimated']} / {len(record['starts'])}")
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--force', action='store_true', help='recompute even unchanged fingerprints after tuning')
    args = parser.parse_args()
    generate(force=args.force)


if __name__ == '__main__':
    main()
