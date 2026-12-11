#!/usr/bin/env python3
"""Narration for each lesson's Lesetext cards with Azure neural voices.

Writes one MP3 per card in each lesson's `lese` panel to
audio/<date>-<card-index>.mp3, e.g. audio/2026-09-24-0.mp3 for a weekday
lesson (one card) or audio/2026-09-19-0.mp3 / -1.mp3 / -2.mp3 for a
weekend one (three articles). Plain Python, no venv:

    python3 generate_audio.py              # new and changed cards
    python3 generate_audio.py --dry-run    # what would be done, no requests

History: until 2026-12-10 the lessons were narrated with Piper (local,
voice "Thorsten"). The user switched the lessons to Azure on 2026-12-10,
"from now on": a Piper MP3 whose card text is unchanged is kept, so old
lessons keep their Piper audio until someone decides to convert them
(about 330,000 characters for all 186 cards, more than one month's free
budget). A card that is new, or whose text changed, gets Azure audio.

Azure plumbing (key from .env, curl, voices, usage log) is shared with
generate_lesen_audio.py. Budget: the free tier allows 500,000 characters a
month. The reader may spend up to 350,000 of them; this script, the
Sprechen dialogues and anything else count as "other" in azure_usage.json
and stop before reader + other would pass TOTAL_MONTHLY_LIMIT.

Voice: LESSON_VOICE for every lesson; voice_overrides.json (`{}` by
default) can map a lesson date to another key of VOICES in
generate_lesen_audio.py, e.g. `{"2026-12-24": "conrad"}`.

audio/manifest.json records a fingerprint per file. Entries of other
generators (lesen-*, sprechen-*) are kept untouched.
"""
import argparse
import datetime
import hashlib
import html
import json
import re
import sys
import time
from html import unescape
from pathlib import Path

from generate_lesen_audio import (
    OUTPUT_FORMAT, SECONDS_BETWEEN_REQUESTS, VOICES, load_env, load_json, save_json, synth,
)

GEN = Path(__file__).parent
LEKTIONEN = GEN / "lektionen"
AUDIO_OUT = GEN / "audio"
OVERRIDES_FILE = GEN / "voice_overrides.json"
MANIFEST_FILE = AUDIO_OUT / "manifest.json"
USAGE_FILE = GEN / "azure_usage.json"
MANIFEST_VERSION = 1

TOTAL_MONTHLY_LIMIT = 490_000  # free tier is 500,000; small safety margin
LESSON_VOICE = "seraphina"     # chosen by Claude 2026-12-10; the user may change it
LESSON_RATE = 0                # Seraphina at her normal pace (the reader's B2 pace)
SENTENCE_BREAK_MS = 350        # matches the pause Piper used between sentences
OTHER_PREFIXES = ("lesen-", "sprechen-")

# Inputs of the old Piper narration, kept only to recognise an unchanged
# Piper MP3 from its manifest fingerprint. Piper itself is no longer needed.
PIPER_VOICES = {
    "thorsten-high": ("9df1c43c61149ef9b39e618e2b861fbe41e1fcea9390b2dac62e8761573ea4f1", None, 22050),
    "thorsten-emotional-medium": ("c1764e652266cd6dcebf1b95c61973df5970a5f5272e94b655ff1ddf9a99d1ff", 0, 22050),
}


def piper_fingerprint(text: str, voice_key: str) -> str:
    sha, speaker, rate = PIPER_VOICES[voice_key]
    payload = {
        "text": text, "voice": voice_key, "model_sha256": sha, "speaker": speaker,
        "sample_rate": rate, "sentence_silence": 0.35, "mp3_bit_rate": 48, "mp3_quality": 2,
    }
    return hashlib.sha256(json.dumps(payload, ensure_ascii=False, sort_keys=True).encode("utf-8")).hexdigest()


def extract_card_texts(page: str) -> list[str]:
    m = re.search(r'<section id="lese"[^>]*>(.*?)</section>', page, re.S)
    if not m:
        return []
    texts = []
    for card in re.split(r'<div class="card">', m.group(1))[1:]:
        joined = " ".join(re.findall(r"<p>(.*?)</p>", card, re.S))
        joined = unescape(re.sub(r"<[^>]+>", " ", joined))
        texts.append(re.sub(r"\s+", " ", joined).strip())
    return texts


def ssml_for(text: str, voice_key: str) -> str:
    # One <s> per sentence so the pause between sentences is explicit.
    sentences = [s for s in re.split(r"(?<=[.!?])\s+", text) if s]
    body = f'<break time="{SENTENCE_BREAK_MS}ms"/>'.join(html.escape(s) for s in sentences)
    return (
        '<speak version="1.0" xml:lang="de-DE">'
        f'<voice name="{VOICES[voice_key][0]}"><prosody rate="{LESSON_RATE:+d}%">{body}</prosody></voice>'
        "</speak>"
    )


def azure_fingerprint(text: str, voice_key: str) -> str:
    payload = {"engine": "azure", "text": text, "voice": VOICES[voice_key][0], "rate": LESSON_RATE,
               "format": OUTPUT_FORMAT, "break_ms": SENTENCE_BREAK_MS}
    return hashlib.sha256(json.dumps(payload, ensure_ascii=False, sort_keys=True).encode("utf-8")).hexdigest()


def is_unchanged(entry: dict, text: str) -> bool:
    voice = str(entry.get("voice", ""))
    if voice.startswith("azure:"):
        key = voice[6:]
        return key in VOICES and entry.get("fingerprint") == azure_fingerprint(text, key)
    return voice in PIPER_VOICES and entry.get("fingerprint") == piper_fingerprint(text, voice)


def load_overrides() -> dict:
    overrides = load_json(OVERRIDES_FILE, {})
    unknown = set(overrides.values()) - set(VOICES)
    if unknown:
        sys.exit(f"voice_overrides.json names unknown voice(s): {unknown}. Known: {list(VOICES)}")
    return overrides


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()

    overrides = load_overrides()
    manifest = load_json(MANIFEST_FILE, {"version": MANIFEST_VERSION, "files": {}})
    files = manifest["files"]
    usage = load_json(USAGE_FILE, {})
    month = datetime.date.today().strftime("%Y-%m")
    month_usage = usage.setdefault(month, {"reader": 0, "other": 0})

    jobs, current, unchanged = [], set(), 0
    for f in sorted(LEKTIONEN.glob("German_Lesson_*.html")):
        m = re.match(r"German_Lesson_(\d{4}-\d{2}-\d{2})", f.stem)
        if not m:
            continue
        date_str = m.group(1)
        voice_key = overrides.get(date_str, LESSON_VOICE)
        for i, text in enumerate(extract_card_texts(f.read_text(encoding="utf-8"))):
            if not text:
                continue
            name = f"{date_str}-{i}.mp3"
            current.add(name)
            if (AUDIO_OUT / name).exists() and is_unchanged(files.get(name) or {}, text):
                unchanged += 1
                continue
            jobs.append((name, ssml_for(text, voice_key), azure_fingerprint(text, voice_key), voice_key))

    used = month_usage["reader"] + month_usage["other"]
    need = sum(len(j[1]) for j in jobs)
    print(f"{len(jobs)} to generate ({need} characters), {unchanged} unchanged; "
          f"{month}: {used} of {TOTAL_MONTHLY_LIMIT} characters used")
    for name, *_ in jobs:
        print("  " + name)
    if args.dry_run:
        return

    key, region = load_env() if jobs else (None, None)
    AUDIO_OUT.mkdir(exist_ok=True)
    done = 0
    for name, ssml, fingerprint, voice_key in jobs:
        if month_usage["reader"] + month_usage["other"] + len(ssml) > TOTAL_MONTHLY_LIMIT:
            print(f"monthly limit reached before {name}; {len(jobs) - done} cards left")
            break
        synth(ssml, AUDIO_OUT / name, key, region)
        month_usage["other"] += len(ssml)
        files[name] = {"fingerprint": fingerprint, "voice": "azure:" + voice_key}
        done += 1
        save_json(USAGE_FILE, usage)
        save_json(MANIFEST_FILE, {"version": MANIFEST_VERSION, "files": dict(sorted(files.items()))})
        time.sleep(SECONDS_BETWEEN_REQUESTS)

    # Drop entries of lesson cards that no longer exist; keep other generators' entries.
    files = {n: e for n, e in files.items() if n in current or n.startswith(OTHER_PREFIXES)}
    save_json(MANIFEST_FILE, {"version": MANIFEST_VERSION, "files": dict(sorted(files.items()))})
    print(f"audio: {done} generated -> {AUDIO_OUT}; {month}: "
          f"{month_usage['reader'] + month_usage['other']} characters used")


if __name__ == "__main__":
    main()
