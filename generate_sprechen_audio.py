#!/usr/bin/env python3
"""Narration for the Sprechen B2 model dialogues (Teil 2 and 3) with Azure.

Reads sprechen_teil23.json and writes one MP3 per dialogue to
audio/sprechen-t<teil>-<aufgabe>.mp3, e.g. audio/sprechen-t3-1.mp3 for the
model dialogue of Teil 3, task 1. Speaker A and speaker B get two different
voices (one female, one male); the pair is picked by a hash of the file name,
so adding dialogues never changes an existing pair.

    python3 generate_sprechen_audio.py              # new and changed dialogues
    python3 generate_sprechen_audio.py --dry-run

Shares the Azure plumbing of generate_lesen_audio.py and the monthly limit
of generate_audio.py; characters are logged as "other" in azure_usage.json.
Text between *asterisks* is read without the asterisks.
"""
import argparse
import datetime
import hashlib
import html
import json
import re
import sys
import time
from pathlib import Path

from generate_lesen_audio import (
    OUTPUT_FORMAT, SECONDS_BETWEEN_REQUESTS, VOICES, load_env, load_json, rate_for, save_json, synth,
)
from generate_audio import TOTAL_MONTHLY_LIMIT

GEN = Path(__file__).parent
DATA_FILE = GEN / "sprechen_teil23.json"
AUDIO_OUT = GEN / "audio"
MANIFEST_FILE = AUDIO_OUT / "manifest.json"
USAGE_FILE = GEN / "azure_usage.json"

PACE_LEVEL = "B1"   # a little slower than normal speech, so learners can follow
TURN_BREAK_MS = 450
# (A, B) pairs, each one female and one male voice. Only append, never
# reorder or shorten, or existing dialogues move to another pair.
PAIRS = [
    ("katja", "conrad"),
    ("christoph", "seraphina"),
    ("klarissa", "ralf"),
    ("kasper", "elke"),
    ("seraphina", "florian"),
    ("killian", "katja"),
]


def pair_for(name: str) -> tuple:
    digest = hashlib.sha256(name.encode("utf-8")).digest()
    return PAIRS[int.from_bytes(digest[:4], "big") % len(PAIRS)]


def turns_of(example: dict) -> list:
    return [(who, re.sub(r"\s+", " ", text.replace("*", "")).strip()) for who, text in example["dialog"]]


def ssml_for(turns: list, pair: tuple) -> str:
    parts = []
    for who, text in turns:
        key = pair[0] if who == "A" else pair[1]
        parts.append(
            f'<voice name="{VOICES[key][0]}"><prosody rate="{rate_for(key, PACE_LEVEL):+d}%">'
            f'{html.escape(text)}</prosody><break time="{TURN_BREAK_MS}ms"/></voice>'
        )
    return '<speak version="1.0" xml:lang="de-DE">' + "".join(parts) + "</speak>"


def fingerprint_of(turns: list, pair: tuple) -> str:
    payload = {"engine": "azure", "turns": turns, "voices": [VOICES[k][0] for k in pair],
               "rates": [rate_for(k, PACE_LEVEL) for k in pair], "format": OUTPUT_FORMAT,
               "break_ms": TURN_BREAK_MS}
    return hashlib.sha256(json.dumps(payload, ensure_ascii=False, sort_keys=True).encode("utf-8")).hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()

    data = json.loads(DATA_FILE.read_text(encoding="utf-8"))
    manifest = load_json(MANIFEST_FILE, {"version": 1, "files": {}})
    files = manifest["files"]
    usage = load_json(USAGE_FILE, {})
    month = datetime.date.today().strftime("%Y-%m")
    month_usage = usage.setdefault(month, {"reader": 0, "other": 0})

    jobs, wanted, unchanged = [], set(), 0
    for teil in ("teil2", "teil3"):
        for example in data[teil]["beispiele"]:
            name = f"sprechen-t{teil[-1]}-{example['aufgabe']}.mp3"
            if name in wanted:
                sys.exit(f"two dialogues for {name}; the file name needs another part")
            wanted.add(name)
            turns, pair = turns_of(example), pair_for(name)
            fingerprint = fingerprint_of(turns, pair)
            if (AUDIO_OUT / name).exists() and (files.get(name) or {}).get("fingerprint") == fingerprint:
                unchanged += 1
                continue
            jobs.append((name, ssml_for(turns, pair), fingerprint, pair))

    used = month_usage["reader"] + month_usage["other"]
    print(f"{len(jobs)} to generate ({sum(len(j[1]) for j in jobs)} characters), {unchanged} unchanged; "
          f"{month}: {used} of {TOTAL_MONTHLY_LIMIT} characters used")
    for name, _, _, pair in jobs:
        print(f"  {name}  A={pair[0]}  B={pair[1]}")
    if args.dry_run:
        return

    key, region = load_env() if jobs else (None, None)
    AUDIO_OUT.mkdir(exist_ok=True)
    done = 0
    for name, ssml, fingerprint, pair in jobs:
        if month_usage["reader"] + month_usage["other"] + len(ssml) > TOTAL_MONTHLY_LIMIT:
            print(f"monthly limit reached before {name}; {len(jobs) - done} dialogues left")
            break
        synth(ssml, AUDIO_OUT / name, key, region)
        month_usage["other"] += len(ssml)
        files[name] = {"fingerprint": fingerprint, "voice": "azure:" + "+".join(pair)}
        done += 1
        save_json(USAGE_FILE, usage)
        save_json(MANIFEST_FILE, {"version": manifest["version"], "files": dict(sorted(files.items()))})
        time.sleep(SECONDS_BETWEEN_REQUESTS)

    # Drop files of dialogues that no longer exist.
    for path in AUDIO_OUT.glob("sprechen-*.mp3"):
        if path.name not in wanted:
            path.unlink()
            files.pop(path.name, None)
    save_json(MANIFEST_FILE, {"version": manifest["version"], "files": dict(sorted(files.items()))})
    print(f"audio: {done} generated -> {AUDIO_OUT}; {month}: "
          f"{month_usage['reader'] + month_usage['other']} characters used")


if __name__ == "__main__":
    main()
