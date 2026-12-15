// Pure feed logic: no Expo imports, so scripts/check-feed.mjs can test it in Node.
import type { Level, Topic } from '../reader/model';

export type AudioRow = { file: string; bytes: number; v: string; marks?: number[] };
export type TopicImage = { url: string; color: string; alt: string; author: string; authorLink: string; photoLink: string };
export type IndexRow = {
  id: string; v: string; bytes: number; kurz: string; untertitel: string; bereich: string;
  image?: TopicImage; kind: string; stand: string | null; datum: string | null; audio: Partial<Record<Level, AudioRow>>;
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
export const isId = (v: unknown): v is string => typeof v === 'string' && v.length <= 128 && /^[a-z0-9][a-z0-9-]*$/.test(v);

export const MAX_TOPIC_BYTES = 2 * 1024 * 1024;
export const MAX_INDEX_BYTES = 2 * 1024 * 1024;

// Unknown fields are ignored (FEED.md: additive changes stay in v1).
export function parseIndex(text: string, schema: number): ParsedIndex {
  if (text.length > MAX_INDEX_BYTES) return { ok: false, reason: 'invalid' };
  let raw: unknown;
  try { raw = JSON.parse(text); } catch { return { ok: false, reason: 'invalid' }; }
  if (!isObject(raw)) return { ok: false, reason: 'invalid' };
  if (raw.schema !== schema) return { ok: false, reason: 'schema' };
  if (typeof raw.audioBase !== 'string' || !Array.isArray(raw.areas) || !Array.isArray(raw.topics)) return { ok: false, reason: 'invalid' };
  try { resolveUrl(raw.audioBase, 'https://example.org/index.json'); } catch { return { ok: false, reason: 'invalid' }; }
  if (raw.topics.length > 10000) return { ok: false, reason: 'invalid' };
  const topics: IndexRow[] = [];
  const seen = new Set<string>();
  for (const row of raw.topics) {
    if (!isObject(row) || !isId(row.id) || seen.has(row.id) || !isVersion(row.v) || !isSize(row.bytes) || row.bytes > MAX_TOPIC_BYTES
      || typeof row.kurz !== 'string' || typeof row.untertitel !== 'string' || typeof row.bereich !== 'string') return { ok: false, reason: 'invalid' };
    seen.add(row.id);
    const audio: Partial<Record<Level, AudioRow>> = {};
    for (const level of LEVELS) {
      const a = isObject(row.audio) ? row.audio[level] : undefined;
      if (isObject(a) && typeof a.file === 'string' && /^[\w.-]+\.mp3$/.test(a.file) && isSize(a.bytes) && a.bytes <= 50 * 1024 * 1024 && isVersion(a.v)) {
        audio[level] = { file: a.file, bytes: a.bytes, v: a.v, ...(validMarks(a.marks) ? { marks: a.marks as number[] } : {}) };
      }
    }
    const image = parseImage(row.image);
    topics.push({
      id: row.id, v: row.v, bytes: row.bytes, kurz: row.kurz, untertitel: row.untertitel, bereich: row.bereich,
      kind: typeof row.kind === 'string' ? row.kind : 'lesson', stand: typeof row.stand === 'string' ? row.stand : null,
      ...(image ? { image } : {}),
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
  if (text.length > MAX_TOPIC_BYTES || size > MAX_TOPIC_BYTES) throw new Error("Topic too large");
  if (size !== row.bytes) throw new Error(`${row.id}: ${size} bytes, index says ${row.bytes}`);
  if (!digest.toLowerCase().startsWith(row.v)) throw new Error(`${row.id}: hash does not match ${row.v}`);
  const topic: unknown = JSON.parse(text);
  if (!isObject(topic) || topic.schema !== schema || topic.id !== row.id || !isObject(topic.levels) || !isObject(topic.dict)) {
    throw new Error(`${row.id}: not a schema ${schema} topic`);
  }
  const translations = (v: unknown) => isObject(v) && ['en', 'tr', 'sq', 'uk', 'ar', 'fa'].every(l => typeof v[l] === 'string');
  const dict = topic.dict;
  if (!['kurz', 'untertitel', 'bereich'].every(k => typeof topic[k] === 'string') ||
      !Object.values(dict).every(e => isObject(e) && typeof e.lemma === 'string' && translations(e))) throw new Error('Invalid topic dictionary');
  const segments = (v: unknown): boolean => Array.isArray(v) && v.every(s => typeof s === 'string' ||
    (isObject(s) && typeof s.t === 'string' && typeof s.d === 'string' && Object.hasOwn(dict, s.d) &&
      (s.kw === undefined || (Number.isInteger(s.kw) && Number(s.kw) >= 0 && Number(s.kw) < 5)) &&
      (s.sep === undefined || (Number.isInteger(s.sep) && Number(s.sep) >= 0))));
  for (const level of LEVELS) {
    const r = topic.levels[level];
    if (!isObject(r) || !segments(r.titel) || !Array.isArray(r.absaetze) || !r.absaetze.every(segments) ||
        !Array.isArray(r.woerter) || r.woerter.length !== 5 || !r.woerter.every(w => isObject(w) && typeof w.de === 'string' && translations(w)) ||
        !Array.isArray(r.fragen) || r.fragen.length !== 3 || !r.fragen.every(q => isObject(q) && segments(q.q) &&
          Array.isArray(q.o) && q.o.length === 3 && q.o.every(segments) && Number.isInteger(q.c) && Number(q.c) >= 0 && Number(q.c) < 3)) {
      throw new Error(`${row.id}: invalid level ${level}`);
    }
  }
  return topic as unknown as Topic;
}

export function topicName(id: string, v: string) {
  if (!isId(id) || !isVersion(v)) throw new Error('Invalid topic path');
  return `${id}-${v}.json`;
}
export function audioName(id: string, level: Level, v: string) {
  if (!isId(id) || !LEVELS.includes(level) || !isVersion(v)) throw new Error('Invalid audio path');
  return `lesen-${id}-${level}-${v}.mp3`;
}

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
  if (/[\\\s?#]/.test(ref) || ref.startsWith('//')) throw new Error('Invalid feed URL');
  if (/^[a-z][a-z0-9+.-]*:/i.test(ref)) {
    if (!/^https?:\/\/[^/@]+(?:\/|$)/i.test(ref)) throw new Error('Only HTTP(S) feed URLs are allowed');
    return ref;
  }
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

export function validMarks(value: unknown): value is number[] {
  return Array.isArray(value) && value.length > 0 && value.length <= 10000 && value[0] === 0 &&
    value.every((t, i) => typeof t === 'number' && Number.isFinite(t) && t >= 0 && (i === 0 || t > value[i - 1]));
}

function parseImage(value: unknown): TopicImage | undefined {
  if (!isObject(value) || typeof value.url !== 'string' || !value.url.startsWith('https://images.unsplash.com/') ||
      typeof value.authorLink !== 'string' || !value.authorLink.startsWith('https://unsplash.com/') ||
      typeof value.photoLink !== 'string' || !value.photoLink.startsWith('https://unsplash.com/') ||
      typeof value.color !== 'string' || !/^#[0-9a-f]{6}$/i.test(value.color) ||
      typeof value.author !== 'string' || !value.author.trim() || value.author.length > 100 ||
      (value.alt !== undefined && typeof value.alt !== 'string')) return undefined;
  return { url: value.url, color: value.color, alt: value.alt ?? '', author: value.author,
    authorLink: value.authorLink, photoLink: value.photoLink };
}
// Inputs are device pixels (layout points × PixelRatio at the caller). Preserve
// the crop aspect ratio if the width cap reduces the requested resolution.
export function imageUrl(image: TopicImage, width: number, height: number): string {
  const w = Number.isFinite(width) && width > 0 ? width : 1;
  const h = Number.isFinite(height) && height > 0 ? height : 1;
  const scale = Math.min(1, 1600 / w);
  const pixelsW = Math.max(1, Math.min(1600, Math.round(w * scale)));
  const pixelsH = Math.max(1, Math.round(h * scale));
  // Keep the original URL (including Unsplash tracking); add only transforms.
  const [base, fragment] = image.url.split('#', 2);
  const separator = base.includes('?') ? (/[?&]$/.test(base) ? '' : '&') : '?';
  return `${base}${separator}w=${pixelsW}&h=${pixelsH}&fit=crop&auto=format&q=70${fragment === undefined ? '' : `#${fragment}`}`;
}
export function imagePrefetchPlan(rows: IndexRow[], width: number, ratio: number, seen: ReadonlySet<string>) {
  const originals = new Set<string>();
  const urls = new Set<string>();
  rows.forEach((row, i) => {
    const image = row.image;
    if (!image || seen.has(image.url)) return;
    originals.add(image.url);
    urls.add(imageUrl(image, 104 * ratio, 78 * ratio));
    if (i === 0) urls.add(imageUrl(image, width * ratio, 220 * ratio));
  });
  return { originals: [...originals], urls: [...urls] };
}
