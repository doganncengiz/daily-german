#!/usr/bin/env python3
"""Unsplash photos for reader topics (one hand-picked photo per topic).

  python3 lesen_bilder.py search          # candidates for topics without any (resumable)
  python3 lesen_bilder.py apply FILE      # FILE = {"topic-id": "photo-id" | null, ...}

`search` keeps 4 landscape candidates per topic in bilder_kandidaten.json
(git-ignored). A topic is searched again when its term in
lesen_bilder_suche.json changes. `apply` records the chosen photo in
lesen_bilder.json (committed, read by build_feed.py) and sends Unsplash's
required download event once per chosen photo.

The key comes from UNSPLASH_ACCESS_KEY in .env and is handed to curl on stdin,
so it never appears in the process list or in output. Both commands stop
cleanly before the hourly rate limit runs out; just run them again later.
"""
import json
from pathlib import Path
import subprocess
import sys
import time
import urllib.parse

ROOT = Path(__file__).resolve().parent
TERMS = ROOT / 'lesen_bilder_suche.json'
CANDIDATES = ROOT / 'bilder_kandidaten.json'
CHOSEN = ROOT / 'lesen_bilder.json'
API = 'https://api.unsplash.com'
UTM = 'utm_source=lexicon_atlas&utm_medium=referral'
RESERVE = 2  # leave a few requests of the hourly quota unused


class RateLimited(Exception):
    pass


def key():
    for line in (ROOT / '.env').read_text().splitlines():
        if line.startswith('UNSPLASH_ACCESS_KEY='):
            return line.split('=', 1)[1].strip()
    sys.exit('UNSPLASH_ACCESS_KEY missing in .env')


def get(url, secret):
    """GET via system curl (macOS trust store); returns (json, remaining)."""
    config = f'header = "Authorization: Client-ID {secret}"\nheader = "Accept-Version: v1"\n'
    for attempt in range(3):  # retry transient network failures (no HTTP response at all)
        run = subprocess.run(['curl', '-sS', '--max-time', '30', '-D', '/dev/stderr', '-K', '-', url],
                             input=config, capture_output=True, text=True)
        if run.returncode == 0:
            break
        time.sleep(5)
    if run.returncode:
        raise RuntimeError(f'Network error: {run.stderr.strip().splitlines()[-1:]}')
    status, remaining = None, None
    for line in run.stderr.splitlines():
        if line.startswith('HTTP/'):
            status = int(line.split()[1])
        elif line.lower().startswith('x-ratelimit-remaining:'):
            remaining = int(line.split(':', 1)[1])
    if status == 403 and remaining == 0:
        raise RateLimited()
    if run.returncode or status != 200:
        raise RuntimeError(f'HTTP {status} for {url.split("?")[0]}')
    return json.loads(run.stdout), remaining


def with_utm(link):
    return link + ('&' if '?' in link else '?') + UTM


def candidate(photo):
    return {'id': photo['id'], 'url': photo['urls']['raw'], 'color': photo.get('color') or '#cccccc',
            'alt': photo.get('alt_description') or '', 'author': photo['user']['name'],
            'author_link': with_utm(photo['user']['links']['html']), 'photo_link': with_utm(photo['links']['html']),
            'download_location': photo['links']['download_location'], 'width': photo['width'], 'height': photo['height']}


def load(path):
    return json.loads(path.read_text()) if path.exists() else {}


def save(path, data):
    temp = path.with_suffix('.tmp')
    temp.write_text(json.dumps(data, ensure_ascii=False, indent=1, sort_keys=True) + '\n', encoding='utf-8')
    temp.replace(path)


def search():
    terms, found, secret = json.loads(TERMS.read_text()), load(CANDIDATES), key()
    todo = [t for t, q in sorted(terms.items()) if found.get(t, {}).get('query') != q]
    done = 0
    for topic in todo:
        query = terms[topic]
        url = f'{API}/search/photos?' + urllib.parse.urlencode(
            {'query': query, 'per_page': 4, 'orientation': 'landscape', 'content_filter': 'high'})
        try:
            data, remaining = get(url, secret)
        except RateLimited:
            break
        found[topic] = {'query': query, 'photos': [candidate(p) for p in data['results']]}
        save(CANDIDATES, found)
        done += 1
        if remaining is not None and remaining <= RESERVE:
            break
    left = len(todo) - done
    print(f'Searched {done} topics; {left} still to search' + (' (rate limit: run again in an hour)' if left else ''))
    empty = sorted(t for t, v in found.items() if not v['photos'])
    if empty:
        print('No results:', ', '.join(empty))


def apply(choices_file):
    choices, found, chosen, secret = json.loads(Path(choices_file).read_text()), load(CANDIDATES), load(CHOSEN), key()
    todo = [(t, p) for t, p in sorted(choices.items()) if p and chosen.get(t, {}).get('id') != p]
    for topic, photo_id in [(t, p) for t, p in choices.items() if not p]:
        chosen.pop(topic, None)
    done = 0
    for topic, photo_id in todo:
        match = next((c for c in found.get(topic, {}).get('photos', []) if c['id'] == photo_id), None)
        if not match:
            print(f'{topic}: photo {photo_id} is not among its candidates, skipped')
            continue
        try:
            _, remaining = get(match['download_location'], secret)
        except RateLimited:
            break
        chosen[topic] = {k: match[k] for k in ('id', 'url', 'color', 'alt', 'author', 'author_link', 'photo_link')}
        save(CHOSEN, chosen)
        done += 1
        if remaining is not None and remaining <= RESERVE:
            break
    save(CHOSEN, chosen)
    left = len(todo) - done
    print(f'Recorded {done} photos ({len(chosen)} topics have one); {left} still to record'
          + (' (rate limit: run again in an hour)' if left else ''))


if __name__ == '__main__':
    if sys.argv[1:2] == ['search']:
        search()
    elif sys.argv[1:2] == ['apply'] and len(sys.argv) == 3:
        apply(sys.argv[2])
    else:
        sys.exit(__doc__)
