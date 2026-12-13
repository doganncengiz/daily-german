"""Where the reader narration (audio/lesen-*.mp3) is published.

The MP3s are too many for this repository, so they live in a separate
GitHub Pages repository (daily-german-audio) and are git-ignored here.
audio/manifest.json stays committed: an entry with "bytes" means the file
was generated and is (or is about to be) on the audio site. Order of work:
generate_lesen_audio.py -> publish_lesen_audio.py -> push both repositories.
"""
import json
from pathlib import Path

BASE = "https://doganncengiz.github.io/daily-german-audio/"


def published(root):
    """Reader MP3 names in the manifest that have a byte size."""
    path = Path(root) / "audio" / "manifest.json"
    if not path.exists():
        return {}
    files = json.loads(path.read_text(encoding="utf-8")).get("files", {})
    return {name: rec["bytes"] for name, rec in files.items()
            if name.startswith("lesen-") and isinstance(rec, dict) and isinstance(rec.get("bytes"), int)}
