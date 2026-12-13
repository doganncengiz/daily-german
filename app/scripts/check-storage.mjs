// Exercise the real storage module with deterministic file failures. No native
// runtime is available in Node; the fake models SDK move's delete-before-rename.
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { createHash } from 'node:crypto';
import ts from 'typescript';
import { topicName, audioName } from '../src/feed/sync.ts';
const files = new Map(), downloads = new Map();
const path = parts => parts.map(p => typeof p === 'string' ? p : p.uri).join('/');
let failMoveTo = null, digests = 0;
class Directory {
  constructor(...parts) { this.uri = path(parts); }
  create() {}
  list() { return [...files.keys()].filter(p => p.startsWith(this.uri + '/') && !p.slice(this.uri.length + 1).includes('/')).map(p => new File(p)); }
}
class File {
  constructor(...parts) { this.uri = path(parts); }
  get name() { return this.uri.split('/').at(-1); }
  get parentDirectory() { return new Directory(this.uri.slice(0, this.uri.lastIndexOf('/'))); }
  get exists() { return files.has(this.uri); }
  get size() { return files.get(this.uri)?.length ?? 0; }
  async text() { return files.get(this.uri).toString(); }
  async digest() { digests++; return hash(files.get(this.uri)); }
  async write(text) { files.set(this.uri, Buffer.from(text)); }
  delete() { files.delete(this.uri); }
  async move(target, options) {
    if (target.exists && options?.overwrite) target.delete();
    if (target.uri === failMoveTo) { failMoveTo = null; throw new Error('injected move failure'); }
    files.set(target.uri, files.get(this.uri)); files.delete(this.uri); this.uri = target.uri;
  }
  static async downloadFileAsync(url, target) {
    const bytes = downloads.get(url);
    if (!bytes) throw new Error('offline');
    files.set(target.uri, bytes);
    return target;
  }
}
const hash = b => createHash('sha256').update(b).digest('hex');
globalThis.__task6FileSystem = { Directory, File, Paths: { document: 'document', cache: 'cache' } };
let source = ts.transpileModule(readFileSync(new URL('../src/feed/storage.ts', import.meta.url), 'utf8'), {
  compilerOptions: { module: ts.ModuleKind.ESNext, target: ts.ScriptTarget.ES2022 },
}).outputText;
source = source.replace(/import \{ Directory, File, Paths \} from 'expo-file-system';/, 'const { Directory, File, Paths } = globalThis.__task6FileSystem;');
for (const specifier of ['../reader/model', './sync', './config']) {
  const target = specifier === '../reader/model' ? '../src/reader/model.ts' : `../src/feed/${specifier.slice(2)}.ts`;
  source = source.replaceAll(`'${specifier}'`, JSON.stringify(new URL(target, import.meta.url).href));
}
const storage = await import(`data:text/javascript;base64,${Buffer.from(source).toString('base64')}`);
delete globalThis.__task6FileSystem;
const fixture = new URL('../feed-sample/v1/', import.meta.url);
const index = JSON.parse(readFileSync(new URL('index.json', fixture)));
const row = index.topics[0];
const original = readFileSync(new URL(`topics/${row.id}.json`, fixture));
const baseline = { ...index, topics: [row] };
// Existing Task 5 install: old file names + stale/corrupt summary cache.
files.set(`document/feed/topics/${row.id}.json`, original);
files.set('document/feed/index.json', Buffer.from(JSON.stringify(baseline)));
files.set('document/feed/summary.json', Buffer.from('{broken'));
storage.ensureDirs();
let restored = await storage.readLocal();
assert.equal(restored.summaries[row.id].v, row.v, 'legacy file remains usable; summaries rebuilt');
// The rebuilt summaries are cached: the next start trusts them without hashing files.
digests = 0;
restored = await storage.readLocal();
assert.equal(restored.summaries[row.id].v, row.v);
assert.equal(digests, 0, 'a normal start does not re-hash every topic file');
// A cached summary whose file has the wrong size is rebuilt from the file.
const cachedSummary = JSON.parse(files.get('document/feed/summary.json').toString());
cachedSummary[row.id].v = 'ffffffffffff';
files.set('document/feed/summary.json', Buffer.from(JSON.stringify(cachedSummary)));
digests = 0;
assert.equal((await storage.readLocal()).summaries[row.id].v, row.v, 'mismatched cache entry is rebuilt');
assert.equal(digests, 1);
const updated = JSON.parse(original); updated.levels.A1.titel = ['Changed title'];
const bytes = Buffer.from(JSON.stringify(updated));
const nextRow = { ...row, bytes: bytes.length, v: hash(bytes).slice(0, 12) };
const nextIndex = { ...baseline, topics: [nextRow] };
downloads.set('topic', bytes);
await storage.downloadTopic('topic', nextRow);
assert.equal((await storage.readLocal()).index.topics[0].v, row.v, 'partial batch does not change committed index');
assert.deepEqual(await storage.readTopic(row), JSON.parse(original), 'old text stays readable after new download');
// Index rename removes destination, then fails: recover through backup.
failMoveTo = 'document/feed/index.json';
await assert.rejects(storage.saveIndex(nextIndex), /injected/);
restored = await storage.readLocal();
assert.equal(restored.index.topics[0].v, row.v);
assert.equal(restored.summaries[row.id].v, row.v);
assert.equal(files.has('document/feed/index.json'), false, 'fake models native destination removal');
await storage.saveIndex(nextIndex);
restored = await storage.readLocal();
assert.equal(restored.summaries[row.id].v, nextRow.v, 'successful commit selects new revision');
assert.equal((await storage.readTopic(nextRow)).levels.A1.titel[0], 'Changed title');
// Corrupt the index to model interruption: backup still recovers old content.
files.set('document/feed/index.json', Buffer.from('{partial'));
assert.equal((await storage.readLocal()).index.topics[0].v, row.v);
await storage.saveIndex(nextIndex);
files.set('document/feed/topics/orphan-aaaaaaaaaaaa.json', Buffer.from('{}'));
await storage.deleteStaleTopics();
assert.ok(files.has(`document/feed/topics/${row.id}.json`), 'backup topic survives cleanup');
assert.ok(files.has(`document/feed/topics/${topicName(row.id, nextRow.v)}`));
assert.ok(!files.has('document/feed/topics/orphan-aaaaaaaaaaaa.json'));
// Structurally broken or truncated downloads cannot replace a readable copy.
const broken = JSON.parse(bytes); broken.levels.A1.titel = null;
const brokenBytes = Buffer.from(JSON.stringify(broken));
downloads.set('bad', brokenBytes);
await assert.rejects(storage.downloadTopic('bad', { ...row, v: hash(brokenBytes).slice(0, 12), bytes: brokenBytes.length }));
assert.equal((await storage.readTopic(nextRow)).levels.A1.titel[0], 'Changed title');
const audioV = 'aaaaaaaaaaaa';
downloads.set('audio', Buffer.from('short'));
await assert.rejects(storage.downloadAudio('audio', row.id, 'A1', audioV, 10), /Incomplete/);
assert.equal(storage.cachedAudio(row.id, 'A1', audioV, 10), null);
downloads.set('audio', Buffer.from('0123456789'));
await storage.downloadAudio('audio', row.id, 'A1', audioV, 10);
assert.ok(storage.cachedAudio(row.id, 'A1', audioV, 10));
assert.equal(storage.cachedAudio(row.id, 'A1', audioV, 11), null);
// An old in-flight download completing after cleanup is removed by completion cleanup.
storage.deleteStaleAudio([]);
await storage.downloadAudio('audio', row.id, 'A1', audioV, 10);
storage.deleteStaleAudio([]);
assert.ok(!files.has(`cache/audio/${audioName(row.id, 'A1', audioV)}`));
assert.ok(![...files.keys()].some(p => p.endsWith('.tmp')), 'no partial downloads left');
console.log('Storage: legacy recovery, partial batches, failed commit, malformed topics, audio length/cleanup passed (mock filesystem).');
