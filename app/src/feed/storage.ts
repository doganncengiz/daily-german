// Only this module touches expo-file-system. JSON schemas stay unchanged.
// Immutable topic revisions let index.json commit an entire batch together.
// Legacy topics/<id>.json remains readable; index.json.bak is crash recovery.
import { Directory, File, Paths } from 'expo-file-system';
import type { Level, Topic } from '../reader/model';
import { summarize } from '../reader/model';
import { audioName, checkTopic, parseIndex, staleAudio, topicName, MAX_TOPIC_BYTES, MAX_INDEX_BYTES, type FeedIndex, type IndexRow, type Summaries } from './sync';
import { SCHEMA } from './config';

const root = new Directory(Paths.document, 'feed');
const topicsDir = new Directory(root, 'topics');
const audioDir = new Directory(Paths.cache, 'audio');
const indexFile = new File(root, 'index.json');
const backupFile = new File(root, 'index.json.bak');
const summaryFile = new File(root, 'summary.json');
export function ensureDirs() {
  for (const dir of [root, topicsDir, audioDir]) dir.create({ intermediates: true, idempotent: true });
  for (const dir of [root, topicsDir, audioDir]) {
    for (const f of dir.list()) if (f instanceof File && f.name.endsWith('.tmp')) f.delete();
  }
}
// SDK overwrite deletes its destination first. The committed index has a backup;
// summaries are disposable, and topics never overwrite a committed revision.
async function writeReplacement(target: File, text: string) {
  const tmp = new File(target.parentDirectory, `${target.name}.tmp`);
  if (tmp.exists) tmp.delete();
  await tmp.write(text);
  await tmp.move(target, { overwrite: true });
}
async function indexAt(file: File) {
  if (!file.exists || file.size > MAX_INDEX_BYTES) return null;
  try { const parsed = parseIndex(await file.text(), SCHEMA); return parsed.ok ? parsed.index : null; }
  catch { return null; }
}
// Download to disk before reading: a missing/false Content-Length cannot allocate
// an unbounded JavaScript string. Native transfer files are removed on failure.
export async function downloadIndex(url: string) {
  const tmp = new File(root, 'index-download.tmp');
  try {
    await File.downloadFileAsync(url, tmp, { idempotent: true, headers: { 'Cache-Control': 'no-cache' } });
    if (tmp.size > MAX_INDEX_BYTES) throw new Error('Index too large');
    return parseIndex(await tmp.text(), SCHEMA);
  } finally { if (tmp.exists) tmp.delete(); }
}
async function cachedSummaries(): Promise<Summaries> {
  try {
    if (!summaryFile.exists || summaryFile.size > MAX_INDEX_BYTES) return {};
    const raw: unknown = JSON.parse(await summaryFile.text());
    return raw && typeof raw === 'object' && !Array.isArray(raw) ? raw as Summaries : {};
  } catch { return {}; }
}
const storedFile = (row: IndexRow) => {
  const revision = new File(topicsDir, topicName(row.id, row.v));
  return revision.exists ? revision : new File(topicsDir, `${row.id}.json`);
};
// Start fast: a cached summary is used when its version matches the index and a
// topic file of exactly the indexed size exists (cheap checks). Anything else is
// rebuilt from the checked file. The full hash check still runs when a topic opens.
export async function readLocal(): Promise<{ index: FeedIndex | null; summaries: Summaries }> {
  const index = await indexAt(indexFile) ?? await indexAt(backupFile);
  const cache = await cachedSummaries();
  const summaries: Summaries = {};
  let rebuilt = false;
  for (const row of index?.topics ?? []) {
    const cached = cache[row.id];
    const file = storedFile(row);
    if (cached && cached.v === row.v && cached.titel && typeof cached.titel === 'object' && cached.minutes && typeof cached.minutes === 'object'
      && file.exists && file.size === row.bytes) { summaries[row.id] = cached; continue; }
    rebuilt = true;
    try { const topic = await readTopic(row); if (topic) summaries[row.id] = summarize(topic, row.v); } catch { /* retry damaged topic */ }
  }
  if (rebuilt) await saveSummaries(summaries).catch(() => undefined);
  return { index, summaries };
}
export async function saveIndex(index: FeedIndex) {
  const previous = await indexAt(indexFile);
  if (previous) await writeReplacement(backupFile, JSON.stringify(previous));
  await writeReplacement(indexFile, JSON.stringify(index));
}
export const saveSummaries = (summaries: Summaries) => writeReplacement(summaryFile, JSON.stringify(summaries));
export async function downloadTopic(url: string, row: IndexRow) {
  const target = new File(topicsDir, topicName(row.id, row.v));
  // A prior interrupted batch may already have this checked revision.
  try { const topic = await readTopic(row); if (topic) return summarize(topic, row.v); } catch { /* redownload */ }
  const tmp = new File(topicsDir, `${target.name}.tmp`);
  if (tmp.exists) tmp.delete();
  try {
    await File.downloadFileAsync(url, tmp, { idempotent: true });
    if (tmp.size > MAX_TOPIC_BYTES) throw new Error('Topic too large');
    const topic = checkTopic(await tmp.text(), tmp.size, await tmp.digest('SHA-256'), row, SCHEMA);
    const summary = summarize(topic, row.v);
    await tmp.move(target, { overwrite: true });
    return summary;
  } catch (error) { if (tmp.exists) tmp.delete(); throw error; }
}
export async function readTopic(row: IndexRow): Promise<Topic | null> {
  const revision = new File(topicsDir, topicName(row.id, row.v));
  const file = revision.exists ? revision : new File(topicsDir, `${row.id}.json`);
  if (!file.exists) return null;
  if (file.size > MAX_TOPIC_BYTES) throw new Error('Topic too large');
  return checkTopic(await file.text(), file.size, await file.digest('SHA-256'), row, SCHEMA);
}
// Keep revisions referenced by either recovery index; remove only after commit.
export async function deleteStaleTopics() {
  const wanted = new Set<string>();
  for (const file of [indexFile, backupFile]) {
    const index = await indexAt(file);
    for (const row of index?.topics ?? []) { wanted.add(topicName(row.id, row.v)); wanted.add(`${row.id}.json`); }
  }
  if (!wanted.size) return;
  for (const file of topicsDir.list()) if (file instanceof File && file.name.endsWith('.json') && !wanted.has(file.name)) file.delete();
}
export function cachedAudio(id: string, level: Level, v: string, bytes: number): string | null {
  const file = new File(audioDir, audioName(id, level, v));
  return file.exists && file.size === bytes ? file.uri : null;
}
export async function downloadAudio(url: string, id: string, level: Level, v: string, bytes: number) {
  const target = new File(audioDir, audioName(id, level, v));
  if (cachedAudio(id, level, v, bytes)) return;
  const tmp = new File(audioDir, `${target.name}.tmp`);
  if (tmp.exists) tmp.delete();
  try {
    await File.downloadFileAsync(url, tmp, { idempotent: true });
    if (tmp.size !== bytes) throw new Error('Incomplete audio');
    await tmp.move(target, { overwrite: true });
  } catch (error) { if (tmp.exists) tmp.delete(); throw error; }
}
export function deleteStaleAudio(rows: IndexRow[]) {
  const names = audioDir.list().filter((f): f is File => f instanceof File).map(f => f.name);
  for (const name of staleAudio(names, rows)) new File(audioDir, name).delete();
}
