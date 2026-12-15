// Tests the pure feed logic (src/feed/sync.ts) with fixtures from feed-sample/.
import { readFileSync } from 'node:fs';
import { createHash } from 'node:crypto';
import assert from 'node:assert/strict';
import { parseIndex, topicsToFetch, mergeRows, checkTopic, staleAudio, audioName, resolveUrl, audioUrl, topicName, MAX_TOPIC_BYTES, MAX_INDEX_BYTES } from '../src/feed/sync.ts';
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

// Task 6: fail before publishing malformed content, even with a matching hash.
for (const mutate of [
  t => { t.levels.A1.titel = null; },
  t => { t.levels.B2.absaetze = [null]; },
  t => { t.levels.C1.fragen[0].c = 3; },
  t => { t.levels.A2.fragen[1].o = []; },
  t => { t.levels.B1.woerter[0].ar = null; },
  t => { t.dict[Object.keys(t.dict)[0]].lemma = null; },
]) {
  const t = JSON.parse(bytes.toString()); mutate(t);
  const altered = Buffer.from(JSON.stringify(t));
  assert.throws(() => checkTopic(altered.toString(), altered.length, sha(altered), { ...row, bytes: altered.length, v: sha(altered).slice(0, 12) }, 1));
}
for (const audioBase of ['file:///private/', 'javascript:alert(1)', '//evil.org/', 'https://user@evil.org/']) {
  assert.equal(parseIndex(JSON.stringify({ ...index, audioBase }), 1).ok, false);
}
assert.equal(parseIndex(' '.repeat(MAX_INDEX_BYTES + 1), 1).ok, false);
const oversized = structuredClone(index); oversized.topics[0].bytes = MAX_TOPIC_BYTES + 1;
assert.equal(parseIndex(JSON.stringify(oversized), 1).ok, false);
assert.throws(() => topicName('../bad', row.v));
assert.throws(() => audioName(row.id, 'A1', '../bad'));
assert.notEqual(topicName(row.id, row.v), topicName(row.id, 'ffffffffffff'), 'revisions cannot overwrite the committed topic');
await import('./check-storage.mjs');
console.log('Task 6 feed validation and recovery regressions passed.');

// Optional marks survive both index parsing and local-index round trips.
{
 const timed=structuredClone(index);
 timed.topics[0].audio.A1={file:'test.mp3',bytes:100,v:'aaaaaaaaaaaa',marks:[0,1.25,4]};
 const loaded=parseIndex(JSON.stringify(timed),1);
 assert.deepEqual(loaded.index.topics[0].audio.A1.marks,[0,1.25,4]);
 assert.deepEqual(parseIndex(JSON.stringify(loaded.index),1).index.topics[0].audio.A1.marks,[0,1.25,4]);
 for(const marks of [[],[0,0],[1,2],[0,-1],[0,null],[0,'1']]) {
  timed.topics[0].audio.A1.marks=marks;
  const parsed=parseIndex(JSON.stringify(timed),1);
  assert.ok(parsed.ok);
  assert.equal(parsed.index.topics[0].audio.A1.marks,undefined,'bad timings never remove playable audio');
 }
}
console.log('Task 7 C: optional audio marks validation passed.');

// Task 8: untrusted optional photo metadata never invalidates a topic row.
{
 const { imageUrl, imagePrefetchPlan } = await import('../src/feed/sync.ts');
 const image = { url: 'https://images.unsplash.com/photo-example?ixid=keep-me', color: '#A0b1c2', alt: 'Ein Zug', author: 'A Photographer', authorLink: 'https://unsplash.com/@photographer?utm_source=lexicon_atlas', photoLink: 'https://unsplash.com/photos/example' };
 const withImage = value => {
   const data=structuredClone(index); data.topics[0].image=value;
   const parsed=parseIndex(JSON.stringify(data),1);
   assert.ok(parsed.ok,'invalid photo never rejects the index');
   assert.equal(parsed.index.topics.length,index.topics.length);
   return parsed.index;
 };
 assert.deepEqual(withImage(image).topics[0].image,image);
 assert.deepEqual(parseIndex(JSON.stringify(withImage(image)),1).index.topics[0].image,image,'offline index retains credit metadata');
 const {alt,...withoutAlt}=image;
 assert.equal(withImage(withoutAlt).topics[0].image.alt,'');
 for (const invalid of [undefined,null,{}, {...image,url:'http://images.unsplash.com/photo-a'},
   {...image,url:'https://example.org/photo'}, {...image,url:'https://images.unsplash.com.evil.org/photo'},
   {...image,authorLink:'https://unsplash.com.evil.org/@x'}, {...image,photoLink:'http://unsplash.com/photos/x'},
   {...image,color:'#abc'}, {...image,color:'red'}, {...image,color:'#12345g'},
   {...image,author:''}, {...image,author:'   '}, {...image,author:'a'.repeat(101)}, {...image,alt:123}]) {
   assert.equal(withImage(invalid).topics[0].image,undefined);
 }
 assert.equal(imageUrl(image,104*3,78*3),image.url+'&w=312&h=234&fit=crop&auto=format&q=70');
 assert.equal(imageUrl(image,390*3,220*3),image.url+'&w=1170&h=660&fit=crop&auto=format&q=70');
 assert.equal(imageUrl(image,2000,1000),image.url+'&w=1600&h=800&fit=crop&auto=format&q=70');
 assert.equal(imageUrl(image,103.6,77.7),image.url+'&w=104&h=78&fit=crop&auto=format&q=70');
 assert.equal(imageUrl({...image,url:'https://images.unsplash.com/photo-a'},20,10),'https://images.unsplash.com/photo-a?w=20&h=10&fit=crop&auto=format&q=70');
 assert.equal(imageUrl(image,NaN,-1),image.url+'&w=1&h=1&fit=crop&auto=format&q=70');
 const rows=withImage(image).topics;
 rows[1].image=image;
 const plan=imagePrefetchPlan(rows,390,3,new Set());
 assert.deepEqual(plan.originals,[image.url]);
 assert.deepEqual(new Set(plan.urls),new Set([imageUrl(image,312,234),imageUrl(image,1170,660)]));
 assert.deepEqual(imagePrefetchPlan(rows,800,3,new Set(plan.originals)),{originals:[],urls:[]},'refresh/rotation cannot prefetch a source twice');
 const noHero=structuredClone(rows);delete noHero[0].image;
 assert.deepEqual(imagePrefetchPlan(noHero,390,3,new Set()).urls,[imageUrl(image,312,234)],'a missing first photo does not promote another row to hero');
}
console.log('Task 8: photo validation, sizing, offline metadata and prefetch deduplication passed.');
