#!/usr/bin/env python3
"""Narration for the graded reader (lesen/*.json) with Azure neural voices.

Writes audio/lesen-<topic id>-<level>.mp3 and records each file in
audio/manifest.json (shared with generate_audio.py, which only handles the
daily lessons and leaves the lesen-* entries alone).

Usage:
  python3 generate_lesen_audio.py --levels A1 A2 B1        # this month's share
  python3 generate_lesen_audio.py --dry-run                # what would be done
  python3 generate_lesen_audio.py --prune-stale            # also delete old
                                                           # non-Azure reader MP3s

Key and region come from .env (AZURE_SPEECH_KEY, AZURE_SPEECH_REGION); the
file is git-ignored. The API is called with curl because Python's urllib
fails on this machine's TLS chain.

Budget: the Azure free tier allows 500,000 characters a month. The user
decided (2026-12-09) to stay inside it and keep room for the daily lessons,
so this script spends at most READER_MONTHLY_LIMIT characters per calendar
month. Every request is logged in azure_usage.json; the script stops before
a request that would pass the limit. A text whose fingerprint (text, voice,
rate, format) is unchanged is skipped, so a rerun costs nothing.

Voices: each level has a pool (LEVEL_VOICES): naturally slow voices for A1
and A2, fast ones for B2 and C1. A text's voice is chosen from its level's
pool by a hash of topic id and level, so adding topics never changes an
existing assignment. Each voice has a measured pace relative to Seraphina
(same A1 text, same rate); the rate sent to Azure is corrected by that
factor so all voices of a level speak at the same pace.
"""
import argparse
import datetime
import hashlib
import html
import json
import os
import re
import subprocess
import sys
import tempfile
import time
from pathlib import Path

GEN = Path(__file__).parent
READER_DIR = GEN / "lesen"
AUDIO_OUT = GEN / "audio"
MANIFEST_FILE = AUDIO_OUT / "manifest.json"
USAGE_FILE = GEN / "azure_usage.json"
ENV_FILE = GEN / ".env"

LEVELS = ["A1", "A2", "B1", "B2", "C1"]
READER_MONTHLY_LIMIT = 350_000
OUTPUT_FORMAT = "audio-24khz-48kbitrate-mono-mp3"  # 96 kbit made the full stock about 500 MB
PARAGRAPH_BREAK_MS = 600
SECONDS_BETWEEN_REQUESTS = 3.2  # the free tier allows about 20 requests a minute

# Pace of the reference voice (Seraphina) per level: 1.0 is her normal speed.
LEVEL_PACE = {"A1": 0.88, "A2": 0.92, "B1": 0.96, "B2": 1.0, "C1": 1.0}
MIN_RATE, MAX_RATE = 0.70, 1.15

# key -> (Azure voice name, duration relative to Seraphina on the same text).
# A factor above 1 means the voice is slower and gets sped up accordingly.
# Measured 2026-12-09 from stimmproben/A1-*.mp3. Not used: Gisela (child's
# voice; user said no), the HD voices (unclear whether the free tier covers
# them) and the Austrian and Swiss voices (user: not now).
VOICES = {
    "seraphina": ("de-DE-SeraphinaMultilingualNeural", 1.000),
    "florian": ("de-DE-FlorianMultilingualNeural", 0.866),
    "katja": ("de-DE-KatjaNeural", 1.092),
    "conrad": ("de-DE-ConradNeural", 1.037),
    "amala": ("de-DE-AmalaNeural", 1.162),
    "kasper": ("de-DE-KasperNeural", 1.039),
    "elke": ("de-DE-ElkeNeural", 1.158),
    "christoph": ("de-DE-ChristophNeural", 1.042),
    "klarissa": ("de-DE-KlarissaNeural", 1.144),
    "ralf": ("de-DE-RalfNeural", 1.045),
    "louisa": ("de-DE-LouisaNeural", 1.162),
    "killian": ("de-DE-KillianNeural", 1.058),
    "maja": ("de-DE-MajaNeural", 1.166),
    "klaus": ("de-DE-KlausNeural", 1.061),
    "tanja": ("de-DE-TanjaNeural", 1.164),
    "bernd": ("de-DE-BerndNeural", 1.077),
}
# Voices per level (user, 2026-12-09): naturally slow voices read A1 and A2,
# naturally fast ones B2 and C1, so the rate correction stays small. Side
# effect: the slow voices are all female and the fast ones mostly male, so
# a few slower male voices and Katja are in several pools. Bernd is not
# used (user). The hash picks from these lists: only append to a list,
# never reorder or shorten it, or existing texts move to another voice.
LEVEL_VOICES = {
    "A1": ["maja", "tanja", "louisa", "amala", "elke", "klarissa", "katja", "klaus", "killian", "ralf"],
    "A2": ["maja", "tanja", "louisa", "amala", "elke", "klarissa", "katja", "klaus", "killian", "ralf"],
    "B1": ["katja", "klarissa", "elke", "conrad", "kasper", "christoph", "ralf", "killian", "klaus", "seraphina"],
    "B2": ["seraphina", "florian", "conrad", "kasper", "christoph", "ralf", "killian", "klaus", "katja"],
    "C1": ["seraphina", "florian", "conrad", "kasper", "christoph", "ralf", "killian", "klaus", "katja"],
}
# A file made earlier with another voice is kept while its text is unchanged
# and its rate correction is at most this many percent.
KEEP_EXISTING_UP_TO = 15


def load_env():
    if not ENV_FILE.exists():
        sys.exit(".env is missing (AZURE_SPEECH_KEY, AZURE_SPEECH_REGION).")
    values = {}
    for line in ENV_FILE.read_text(encoding="utf-8").splitlines():
        if "=" in line and not line.lstrip().startswith("#"):
            name, value = line.split("=", 1)
            values[name.strip()] = value.strip()
    key, region = values.get("AZURE_SPEECH_KEY"), values.get("AZURE_SPEECH_REGION")
    if not key or not region:
        sys.exit(".env must set AZURE_SPEECH_KEY and AZURE_SPEECH_REGION.")
    return key, region


def voice_for(topic_id: str, level: str) -> str:
    pool = LEVEL_VOICES[level]
    digest = hashlib.sha256(f"{topic_id}|{level}".encode("utf-8")).digest()
    return pool[int.from_bytes(digest[:4], "big") % len(pool)]


def rate_for(voice_key: str, level: str) -> int:
    """Azure prosody rate in percent relative to the voice's default."""
    rate = LEVEL_PACE[level] * VOICES[voice_key][1]
    rate = max(MIN_RATE, min(MAX_RATE, rate))
    return round((rate - 1) * 100)


def paragraphs_of(text_entry: dict) -> list:
    parts = [text_entry["titel"].rstrip(".!?") + "."]
    parts += [a.replace("*", "") for a in text_entry["absaetze"]]
    return [re.sub(r"\s+", " ", p).strip() for p in parts]


def ssml_for(paragraphs: list, voice_key: str, rate: int) -> str:
    body = f'<break time="{PARAGRAPH_BREAK_MS}ms"/>'.join(html.escape(p) for p in paragraphs)
    return (
        '<speak version="1.0" xml:lang="de-DE">'
        f'<voice name="{VOICES[voice_key][0]}"><prosody rate="{rate:+d}%">{body}</prosody></voice>'
        "</speak>"
    )


def fingerprint_of(paragraphs: list, voice_key: str, rate: int) -> str:
    payload = {
        "engine": "azure",
        "text": paragraphs,
        "voice": VOICES[voice_key][0],
        "rate": rate,
        "format": OUTPUT_FORMAT,
        "break_ms": PARAGRAPH_BREAK_MS,
    }
    encoded = json.dumps(payload, ensure_ascii=False, sort_keys=True).encode("utf-8")
    return hashlib.sha256(encoded).hexdigest()


def load_json(path: Path, default):
    return json.loads(path.read_text(encoding="utf-8")) if path.exists() else default


def save_json(path: Path, data):
    temp = path.with_name(path.name + ".tmp")
    temp.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    temp.replace(path)


def synth(ssml: str, out: Path, key: str, region: str):
    url = f"https://{region}.tts.speech.microsoft.com/cognitiveservices/v1"
    with tempfile.NamedTemporaryFile("w", suffix=".xml", delete=False, encoding="utf-8") as f:
        f.write(ssml)
    temp_out = out.with_name(out.name + ".tmp")
    try:
        for attempt in range(5):
            result = subprocess.run(
                ["curl", "-s", "-o", str(temp_out), "-w", "%{http_code}", "-X", "POST", url,
                 "-H", "Ocp-Apim-Subscription-Key: " + key,
                 "-H", "Content-Type: application/ssml+xml",
                 "-H", "X-Microsoft-OutputFormat: " + OUTPUT_FORMAT,
                 "-H", "User-Agent: reader-tts",
                 "--data-binary", "@" + f.name],
                capture_output=True, text=True,
            )
            status = result.stdout.strip()
            if status == "200" and temp_out.stat().st_size > 2000:
                temp_out.replace(out)
                return
            if status in ("429", "500", "502", "503"):
                time.sleep(20 * (attempt + 1))
                continue
            detail = temp_out.read_bytes()[:300] if temp_out.exists() else b""
            sys.exit(f"Azure answered {status} for {out.name}: {detail!r}")
        sys.exit(f"Azure kept answering {status} for {out.name}; stopped.")
    finally:
        os.unlink(f.name)
        temp_out.unlink(missing_ok=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--levels", nargs="+", choices=LEVELS, default=LEVELS)
    parser.add_argument("--max-chars", type=int, default=READER_MONTHLY_LIMIT,
                        help="reader characters allowed per calendar month")
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--prune-stale", action="store_true",
                        help="delete reader MP3s that were not made by this script")
    args = parser.parse_args()

    manifest = load_json(MANIFEST_FILE, {"version": 1, "files": {}})
    files = manifest["files"]
    usage = load_json(USAGE_FILE, {})
    month = datetime.date.today().strftime("%Y-%m")
    month_usage = usage.setdefault(month, {"reader": 0, "other": 0})

    jobs, unchanged = [], 0
    wanted = set()
    for reader_file in sorted(READER_DIR.glob("*.json")):
        topic = json.loads(reader_file.read_text(encoding="utf-8"))
        for level in LEVELS:
            name = f"lesen-{topic['id']}-{level}.mp3"
            wanted.add(name)
            if level not in args.levels:
                continue
            paragraphs = paragraphs_of(topic["texte"][level])
            entry = files.get(name) or {}
            if (AUDIO_OUT / name).exists() and str(entry.get("voice", "")).startswith("azure:"):
                old_voice, old_rate = entry["voice"][6:], entry.get("rate", 0)
                if (old_voice in VOICES and abs(old_rate) <= KEEP_EXISTING_UP_TO
                        and entry.get("fingerprint") == fingerprint_of(paragraphs, old_voice, old_rate)):
                    unchanged += 1
                    continue
            voice_key = voice_for(topic["id"], level)
            rate = rate_for(voice_key, level)
            fingerprint = fingerprint_of(paragraphs, voice_key, rate)
            jobs.append((name, ssml_for(paragraphs, voice_key, rate), fingerprint, voice_key, rate))

    stale = sorted(
        p.name for p in AUDIO_OUT.glob("lesen-*.mp3")
        if p.name not in wanted or not str(files.get(p.name, {}).get("voice", "")).startswith("azure:")
    )
    stale = [n for n in stale if n not in {j[0] for j in jobs}]

    need = sum(len(j[1]) for j in jobs)
    print(f"{len(jobs)} to generate ({need} characters), {unchanged} unchanged; "
          f"{month}: {month_usage['reader']} of {args.max_chars} reader characters used; "
          f"{len(stale)} stale non-Azure files")
    if args.dry_run:
        return

    if args.prune_stale:
        for name in stale:
            (AUDIO_OUT / name).unlink()
            files.pop(name, None)
        save_json(MANIFEST_FILE, {"version": manifest["version"], "files": dict(sorted(files.items()))})
        print(f"deleted {len(stale)} stale files")

    key, region = load_env()
    AUDIO_OUT.mkdir(exist_ok=True)
    done = 0
    for name, ssml, fingerprint, voice_key, rate in jobs:
        if month_usage["reader"] + len(ssml) > args.max_chars:
            print(f"monthly limit reached before {name}; {len(jobs) - done} texts left for next month")
            break
        synth(ssml, AUDIO_OUT / name, key, region)
        month_usage["reader"] += len(ssml)
        files[name] = {"fingerprint": fingerprint, "voice": "azure:" + voice_key, "rate": rate,
                       "bytes": (AUDIO_OUT / name).stat().st_size}
        done += 1
        save_json(USAGE_FILE, usage)
        save_json(MANIFEST_FILE, {"version": manifest["version"], "files": dict(sorted(files.items()))})
        if done % 20 == 0:
            print(f"  {done}/{len(jobs)} done, {month_usage['reader']} characters this month", flush=True)
        time.sleep(SECONDS_BETWEEN_REQUESTS)
    print(f"audio: {done} generated -> {AUDIO_OUT}; {month}: {month_usage['reader']} reader characters used")


if __name__ == "__main__":
    main()
