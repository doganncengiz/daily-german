"""Copy the reader narration into the local clone of the audio repository.

    python3 publish_lesen_audio.py [path-to-daily-german-audio]

Copies every audio/lesen-*.mp3 listed in audio/manifest.json whose copy in
the clone is missing or a different size, deletes reader MP3s there that the
manifest no longer lists, and keeps a .nojekyll file. Then commit and push
the audio repository (GitHub Desktop) together with this one's manifest.
"""
import shutil
import sys
from pathlib import Path

import lesen_audio

ROOT = Path(__file__).resolve().parent
target = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT.parent / "daily-german-audio"
if not (target / ".git").is_dir():
    sys.exit(f"{target} is not a git repository; create or clone daily-german-audio first")

wanted = lesen_audio.published(ROOT)
missing = [n for n in wanted if not (ROOT / "audio" / n).is_file()]
if missing:
    sys.exit(f"{len(missing)} manifest files missing locally, e.g. {missing[0]}")
copied = removed = 0
for name, size in sorted(wanted.items()):
    dest = target / name
    if not dest.is_file() or dest.stat().st_size != size:
        shutil.copy2(ROOT / "audio" / name, dest)
        copied += 1
for old in target.glob("lesen-*.mp3"):
    if old.name not in wanted:
        old.unlink()
        removed += 1
(target / ".nojekyll").touch()
print(f"{copied} copied, {removed} removed, {len(wanted)} files in {target}")
