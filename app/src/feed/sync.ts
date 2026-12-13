// Pure feed logic: no Expo imports, so scripts/check-feed.mjs can test it in Node.
import type { Level, Topic } from '../reader/model';

export type AudioRow = { file: string; bytes: number; v: string };
export type IndexRow = {
  id: string; v: string; bytes: number; kurz: string; untertitel: string; bereich: string;
  kind: string; stand: string | null; datum: string | null; audio: Partial<Record<Level, AudioRow>>;
};
export type FeedIndex = { schema: number; generated: string; audioBase: string; areas: string[]; topics: IndexRow[] };
export type TopicSummary = { v: string; titel: Partial<Record<Level, string>>; minutes: Partial<Record<Level, number>> };
export type Summaries = Record<string, TopicSummary>;
export type ParsedIndex = { ok: true; index: FeedIndex } | { ok: false; reason: 'schema' | 'invalid' };

const LEVELS: Level[] = ['A1', 'A2', 'B1', 'B2', 'C1'];
const isObject = (v: unknown): v is Record<string, unknown> => !!v && typeof v === 'object' && !Array.isArray(v);
const isVersion = (v: unknown): v is string => typeof v === 'string' && /^[0-9a-f]{12}$/.test(v);
const isSize = (v: unknown): v is number => typeof v === 'number' && Number.isInteger(v) && v > 0;
// Ids end up in file names: allow only the feed's own id alphabet.
const isId = (v: unknown): v is string => typeof v === 'string' && /^[a-z0-9][a-z0-9-]*$/.test(v);

// Unknown fields are ignored (FEED.md: additive changes stay in v1).
export function parseIndex(text: string, schema: number): ParsedIndex {
  let raw: unknown;
  try { raw = JSON.parse(text); } catch { return { ok: false, reason: 'invalid' }; }
  if (!isObject(raw)) return { ok: false, reason: 'invalid' };
  if (raw.schema !== schema) return { ok: false, reason: 'schema' };
  if (typeof raw.audioBase !== 'string' || !Array.isArray(raw.areas) || !Array.isArray(raw.topics)) return { ok: false, reason: 'invalid' };
  const topics: IndexRow[] = [];
  const seen = new Set<string>();
  for (const row of raw.topics) {
    if (!isObject(row) || !isId(row.id) || seen.has(row.id) || !isVersion(row.v) || !isSize(row.bytes)
      || typeof row.kurz !== 'string' || typeof row.untertitel !== 'string' || typeof row.bereich !== 'string') return { ok: false, reason: 'invalid' };
    seen.add(row.id);
    const audio: Partial<Record<Level, AudioRow>> = {};
    for (const level of LEVELS) {
      const a = isObject(row.audio) ? row.audio[level] : undefined;
      if (isObject(a) && typeof a.file === 'string' && /^[\w.-]+\.mp3$/.test(a.file) && isSize(a.bytes) && isVersion(a.v)) {
        audio[level] = { file: a.file, bytes: a.bytes, v: a.v };
      }
    }
    topics.push({
      id: row.id, v: row.v, bytes: row.bytes, kurz: row.kurz, untertitel: row.untertitel, bereich: row.bereich,
      kind: typeof row.kind === 'string' ? row.kind : 'lesson', stand: typeof row.stand === 'string' ? row.stand : null,
      datum: typeof row.datum === 'string' ? row.datum : null, audio,
    });
  }
  return {
    ok: true,
    index: { schema, generated: typeof raw.generated === 'string' ? raw.generated : '', audioBase: raw.audioBase,
      areas: raw.areas.filter((a): a is string => typeof a === 'string'), topics },
  };
}

// Topics whose stored copy is missing or older than the index says.
export function topicsToFetch(summaries: Summaries, index: FeedIndex): IndexRow[] {
  return index.topics.filter(row => summaries[row.id]?.v !== row.v);
}

// The list the app shows: the new index first, then topics only the phone still
// has (removed from the feed, still readable; FEED.md "Learner data").
export function mergeRows(previous: IndexRow[], next: IndexRow[], summaries: Summaries): IndexRow[] {
  const ids = new Set(next.map(r => r.id));
  return [...next, ...previous.filter(r => !ids.has(r.id) && summaries[r.id])];
}

// Checks a downloaded topic file before it may replace the stored one.
// `digest` is the lowercase hex SHA-256 of the file's bytes.
export function checkTopic(text: string, size: number, digest: string, row: IndexRow, schema: number): Topic {
  if (size !== row.bytes) throw new Error(`${row.id}: ${size} bytes, index says ${row.bytes}`);
  if (!digest.toLowerCase().startsWith(row.v)) throw new Error(`${row.id}: hash does not match ${row.v}`);
  const topic: unknown = JSON.parse(text);
  if (!isObject(topic) || topic.schema !== schema || topic.id !== row.id || !isObject(topic.levels) || !isObject(topic.dict)) {
    throw new Error(`${row.id}: not a schema ${schema} topic`);
  }
  for (const level of LEVELS) if (!isObject(topic.levels[level])) throw new Error(`${row.id}: level ${level} missing`);
  return topic as unknown as Topic;
}

export const audioName = (id: string, level: Level, v: string) => `lesen-${id}-${level}-${v}.mp3`;

// Cached audio files that no row points at any more (re-narrated or removed).
export function staleAudio(names: string[], rows: IndexRow[]): string[] {
  const wanted = new Set(rows.flatMap(row => LEVELS.flatMap(level => {
    const a = row.audio[level];
    return a ? [audioName(row.id, level, a.v)] : [];
  })));
  return names.filter(name => name.endsWith('.mp3') && !wanted.has(name));
}

// Minimal URL resolution (React Native's URL cannot resolve relative references).
export function resolveUrl(ref: string, base: string): string {
  if (/^[a-z][a-z0-9+.-]*:/i.test(ref)) return ref;
  const match = /^([a-z][a-z0-9+.-]*:\/\/[^/]+)(\/[^?#]*)?/i.exec(base);
  if (!match) throw new Error(`Cannot resolve against ${base}`);
  const origin = match[1];
  if (ref.startsWith('/')) return origin + ref;
  const parts = (match[2] ?? '/').split('/').slice(0, -1);
  for (const part of ref.split('/')) {
    if (part === '..') { if (parts.length > 1) parts.pop(); } else if (part !== '.') parts.push(part);
  }
  if (ref.endsWith('/') && parts[parts.length - 1] !== '') parts.push('');
  return origin + parts.join('/');
}

export function audioUrl(index: Pick<FeedIndex, 'audioBase'>, indexUrl: string, file: string): string {
  return resolveUrl(file, resolveUrl(index.audioBase, indexUrl));
}
