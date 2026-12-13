// Files on the phone. The only module that touches expo-file-system.
//   document/feed/index.json     last complete index
//   document/feed/summary.json   per-topic title, minutes and stored version
//   document/feed/topics/<id>.json
//   cache/audio/lesen-<id>-<level>-<v>.mp3   (the system may clear it)
import { Directory, File, Paths } from 'expo-file-system';
import type { Level, Topic } from '../reader/model';
import { summarize } from '../reader/model';
import { audioName, checkTopic, parseIndex, staleAudio, type FeedIndex, type IndexRow, type Summaries } from './sync';
import { SCHEMA } from './config';

const root = new Directory(Paths.document, 'feed');
const topicsDir = new Directory(root, 'topics');
const audioDir = new Directory(Paths.cache, 'audio');
const indexFile = new File(root, 'index.json');
const summaryFile = new File(root, 'summary.json');

export function ensureDirs() {
  for (const dir of [root, topicsDir, audioDir]) dir.create({ intermediates: true, idempotent: true });
  // Partial downloads left by a crash; called once at start, before any download.
  for (const dir of [root, topicsDir, audioDir]) {
    for (const f of dir.list()) if (f instanceof File && f.name.endsWith('.tmp')) f.delete();
  }
}

// Write next to the target, then move over it, so a crash never leaves half a file.
async function writeAtomic(target: File, text: string) {
  const tmp = new File(target.parentDirectory, `${target.name}.tmp`);
  if (tmp.exists) tmp.delete();
  await tmp.write(text);
  await tmp.move(target, { overwrite: true });
}

export async function readLocal(): Promise<{ index: FeedIndex | null; summaries: Summaries }> {
  let index: FeedIndex | null = null, summaries: Summaries = {};
  try {
    if (indexFile.exists) {
      const parsed = parseIndex(await indexFile.text(), SCHEMA);
      if (parsed.ok) index = parsed.index;
    }
  } catch { index = null; }
  try {
    if (summaryFile.exists) summaries = JSON.parse(await summaryFile.text()) as Summaries;
  } catch { summaries = {}; }
  // A summary without its topic file (deleted, or a crash) means "not stored".
  for (const id of Object.keys(summaries)) if (!new File(topicsDir, `${id}.json`).exists) delete summaries[id];
  return { index, summaries };
}

export const saveIndex = (index: FeedIndex) => writeAtomic(indexFile, JSON.stringify(index));
export const saveSummaries = (summaries: Summaries) => writeAtomic(summaryFile, JSON.stringify(summaries));

// Download, check, then replace. A failing file is deleted; the old copy stays.
export async function downloadTopic(url: string, row: IndexRow) {
  const tmp = new File(topicsDir, `${row.id}.json.tmp`);
  if (tmp.exists) tmp.delete();
  try {
    await File.downloadFileAsync(url, tmp, { idempotent: true });
    const topic = checkTopic(await tmp.text(), tmp.size, await tmp.digest('SHA-256'), row, SCHEMA);
    await tmp.move(new File(topicsDir, `${row.id}.json`), { overwrite: true });
    return summarize(topic, row.v);
  } catch (error) {
    if (tmp.exists) tmp.delete();
    throw error;
  }
}

export async function readTopic(id: string): Promise<Topic | null> {
  const file = new File(topicsDir, `${id}.json`);
  if (!file.exists) return null;
  return JSON.parse(await file.text()) as Topic;
}

export function cachedAudio(id: string, level: Level, v: string): string | null {
  const file = new File(audioDir, audioName(id, level, v));
  return file.exists ? file.uri : null;
}

export async function downloadAudio(url: string, id: string, level: Level, v: string) {
  const target = new File(audioDir, audioName(id, level, v));
  if (target.exists) return;
  const tmp = new File(audioDir, `${target.name}.tmp`);
  if (tmp.exists) tmp.delete();
  try {
    await File.downloadFileAsync(url, tmp, { idempotent: true });
    await tmp.move(target, { overwrite: true });
  } catch (error) {
    if (tmp.exists) tmp.delete();
    throw error;
  }
}

export function deleteStaleAudio(rows: IndexRow[]) {
  const names = audioDir.list().filter((f): f is File => f instanceof File).map(f => f.name);
  for (const name of staleAudio(names, rows)) new File(audioDir, name).delete();
}
