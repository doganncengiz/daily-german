// Tests the pure feed logic (src/feed/sync.ts) with fixtures from feed-sample/.
import { readFileSync } from 'node:fs';
import { createHash } from 'node:crypto';
import assert from 'node:assert/strict';
import { parseIndex, topicsToFetch, mergeRows, checkTopic, staleAudio, audioName, resolveUrl, audioUrl } from '../src/feed/sync.ts';
import { summarize } from '../src/reader/model.ts';

const root = new URL('../feed-sample/v1/', import.meta.url);
const indexText = readFileSync(new URL('index.json', root), 'utf8');
const parsed = parseIndex(indexText, 1);
assert.ok(parsed.ok, 'sample index parses');
const index = parsed.index;
const ids = index.topics.map(r => r.id);
const fileOf = id => readFileSync(new URL(`topics/${id}.json`, root));
const sha = bytes => createHash('sha256').update(bytes).digest('hex');
const INDEX_URL = 'https://example.org/daily-german/feed/v1/index.json';

// First install: everything to fetch.
assert.deepEqual(topicsToFetch({}, index).map(r => r.id), ids);

// Each sample file passes the check and gives a summary for every level.
const summaries = {};
for (const row of index.topics) {
  const bytes = fileOf(row.id);
  const topic = checkTopic(bytes.toString('utf8'), bytes.length, sha(bytes), row, 1);
  summaries[row.id] = summarize(topic, row.v);
  for (const level of ['A1', 'A2', 'B1', 'B2', 'C1']) {
    assert.ok(summaries[row.id].titel[level], `${row.id} ${level} title`);
    assert.ok(summaries[row.id].minutes[level] >= 1, `${row.id} ${level} minutes`);
  }
}
assert.deepEqual(topicsToFetch(summaries, index), [], 'nothing to fetch when all stored');

// One topic changed: only that one is fetched.
const changed = structuredClone(index);
changed.topics[1].v = 'ffffffffffff';
assert.deepEqual(topicsToFetch(summaries, changed).map(r => r.id), [ids[1]]);

// A topic removed from the index stays in the list while the phone has it.
const removed = structuredClone(index);
const gone = removed.topics.pop();
const merged = mergeRows(index.topics, removed.topics, summaries);
assert.deepEqual(merged.map(r => r.id), [...removed.topics.map(r => r.id), gone.id]);
const { [gone.id]: _, ...withoutGone } = summaries;
assert.ok(!mergeRows(index.topics, removed.topics, withoutGone).some(r => r.id === gone.id), 'not kept without a stored copy');

// Wrong length or hash is rejected.
const row = index.topics[0];
const bytes = fileOf(row.id);
assert.throws(() => checkTopic(bytes.toString('utf8'), bytes.length - 1, sha(bytes), row, 1), /bytes/);
assert.throws(() => checkTopic(bytes.toString('utf8'), bytes.length, '0'.repeat(64), row, 1), /hash/);
assert.throws(() => checkTopic(bytes.toString('utf8'), bytes.length, sha(bytes), { ...row, id: 'other' }, 1), /schema 1 topic/);

// Unknown schema: no update; broken index: invalid.
const v2 = JSON.parse(indexText); v2.schema = 2;
assert.deepEqual(parseIndex(JSON.stringify(v2), 1), { ok: false, reason: 'schema' });
assert.deepEqual(parseIndex('{not json', 1), { ok: false, reason: 'invalid' });
const badId = JSON.parse(indexText); badId.topics[0].id = '../evil';
assert.deepEqual(parseIndex(JSON.stringify(badId), 1), { ok: false, reason: 'invalid' }, 'ids must be safe file names');
const extra = JSON.parse(indexText); extra.future = 1; extra.topics[0].future = { x: 1 };
assert.ok(parseIndex(JSON.stringify(extra), 1).ok, 'unknown fields are ignored');

// Audio: a changed v makes the old cache file stale.
const withAudio = structuredClone(index.topics);
withAudio[0].audio = { A1: { file: `lesen-${withAudio[0].id}-A1.mp3`, bytes: 10, v: 'aaaaaaaaaaaa' } };
const oldName = audioName(withAudio[0].id, 'A1', 'aaaaaaaaaaaa');
assert.deepEqual(staleAudio([oldName, 'notes.txt'], withAudio), []);
withAudio[0].audio.A1.v = 'bbbbbbbbbbbb';
assert.deepEqual(staleAudio([oldName, audioName(withAudio[0].id, 'A1', 'bbbbbbbbbbbb')], withAudio), [oldName]);

// audioBase: relative and absolute.
assert.equal(audioUrl({ audioBase: '../../audio/' }, INDEX_URL, 'lesen-bahn-A1.mp3'), 'https://example.org/daily-german/audio/lesen-bahn-A1.mp3');
assert.equal(audioUrl({ audioBase: 'https://cdn.example.net/a/' }, INDEX_URL, 'lesen-bahn-A1.mp3'), 'https://cdn.example.net/a/lesen-bahn-A1.mp3');
assert.equal(audioUrl({ audioBase: '/audio/' }, INDEX_URL, 'x.mp3'), 'https://example.org/audio/x.mp3');
assert.equal(resolveUrl('topics/bahn.json', INDEX_URL), 'https://example.org/daily-german/feed/v1/topics/bahn.json');

console.log(`check-feed: ok (${ids.length} sample topics)`);
