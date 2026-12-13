export const levels = ['A1', 'A2', 'B1', 'B2', 'C1'] as const;
export const languages = ['en', 'tr', 'sq', 'uk', 'ar', 'fa'] as const;
export type Level = typeof levels[number];
export type Language = typeof languages[number];
export type Translations = Record<Language, string>;
export type Entry = Translations & { lemma: string };
export type Word = { t: string; d: string; kw?: number; sep?: number; sharedVerb?: boolean };
export type Segment = string | Word;
export type Reading = {
  titel: Segment[];
  absaetze: Segment[][];
  woerter: (Translations & { de: string })[];
};
export type Topic = {
  schema: number; id: string; kurz: string; untertitel: string; bereich: string;
  levels: Record<Level, Reading>; dict: Record<string, Entry>;
};
export type Selection = { paragraph: number; index: number; word: Word; entry: Entry; form: string; sentence: string };
export const join = (segments: Segment[]) => segments.map(s => typeof s === 'string' ? s : s.t).join('');

// A combined separable verb takes precedence over a marked span's translation.
export function selectWord(topic: Topic, level: Level, paragraph: number, index: number): Selection | null {
  const reading = topic.levels[level];
  const segments = paragraph === -1 ? reading.titel : reading.absaetze[paragraph];
  const word = segments?.[index];
  if (!word || typeof word === 'string' || !topic.dict[word.d]) return null;
  const keyword = word.kw === undefined ? undefined : reading.woerter[word.kw];
  const entry = word.sep === undefined && keyword ? { ...keyword, lemma: keyword.de } : topic.dict[word.d];
  const group = word.sep === undefined ? [word] : segments.filter((s): s is Word => typeof s !== 'string' && s.sep === word.sep);
  return { paragraph, index, word, entry, form: group.map(w => w.t).join(' … '), sentence: sentenceFor(segments, index) };
}
export function isSelected(selection: Selection | null, paragraph: number, index: number, word: Word) {
  return !!selection && selection.paragraph === paragraph && (selection.word.sep === undefined
    ? selection.index === index : selection.word.sep === word.sep);
}

// Use the feed's literal (?<=[.!?:]) space boundary rule, including Dr. and dates.
// A separable group can span fragments: include the entire range of both parts.
export function sentenceFor(segments: Segment[], index: number): string {
  const tapped = segments[index];
  if (!tapped || typeof tapped === 'string') return '';
  let offset = 0;
  const spans = segments.map((segment, i) => {
    const start = offset;
    offset += typeof segment === 'string' ? segment.length : segment.t.length;
    const selected = typeof segment !== 'string' && (tapped.sep === undefined ? i === index : segment.sep === tapped.sep);
    return { start, end: offset, selected };
  }).filter(span => span.selected);
  const first = Math.min(...spans.map(s => s.start));
  const last = Math.max(...spans.map(s => s.end));
  const text = join(segments);
  const boundaries = [0, ...Array.from(text.matchAll(/(?<=[.!?:]) /g), m => m.index + 1), text.length];
  const start = boundaries.filter(b => b <= first).at(-1) ?? 0;
  const end = boundaries.find(b => b >= last) ?? text.length;
  return text.slice(start, end).trim();
}
export const sizeNames = ['small', 'medium', 'large'] as const;
export type TextSize = typeof sizeNames[number];
export type SavedWord = { lemma: string; translations: Translations | null; sentence: string };
export type Preferences = { level: Level; language: Language; saved: SavedWord[]; textSize: TextSize; followedAreas: string[] };
export const defaults: Preferences = { level: 'A1', language: 'tr', saved: [], textSize: 'medium', followedAreas: [] };
export function savedWord(selection: Selection): SavedWord {
  const { lemma, en, tr, sq, uk, ar, fa } = selection.entry;
  return { lemma, translations: { en, tr, sq, uk, ar, fa }, sentence: selection.sentence };
}
export function parsePreferences(raw: string | null, topics: Topic[] = []): Preferences {
  if (!raw) return { ...defaults, saved: [], followedAreas: [] };
  const value: unknown = JSON.parse(raw);
  if (!value || typeof value !== 'object' || Array.isArray(value)) throw new Error('Invalid preferences');
  const v = value as Record<string, unknown>;
  const saved = new Map<string, SavedWord>();
  for (const item of Array.isArray(v.saved) ? v.saved : []) {
    // Preserve old lemma-only saves; recover translations where available, but
    // do not invent the sentence the user originally saved.
    if (typeof item === 'string' && item.trim()) {
      const entry = topics.flatMap(t => Object.values(t.dict)).find(e => e.lemma === item);
      const translations = entry ? Object.fromEntries(languages.map(l => [l, entry[l]])) as Translations : null;
      if (!saved.has(item)) saved.set(item, { lemma: item, translations, sentence: '' });
    } else if (item && typeof item === 'object' && typeof item.lemma === 'string' && item.lemma.trim()) {
      const valid = item.translations && languages.every(l => typeof item.translations[l] === 'string');
      saved.set(item.lemma, { lemma: item.lemma, translations: valid ? Object.fromEntries(languages.map(l => [l, item.translations[l]])) as Translations : null, sentence: typeof item.sentence === 'string' ? item.sentence : '' });
    }
  }
  return {
    level: levels.includes(v.level as Level) ? v.level as Level : 'A1',
    language: languages.includes(v.language as Language) ? v.language as Language : 'tr',
    textSize: sizeNames.includes(v.textSize as TextSize) ? v.textSize as TextSize : 'medium',
    followedAreas: Array.isArray(v.followedAreas) ? [...new Set(v.followedAreas.filter((s): s is string => typeof s === 'string'))] : [],
    saved: [...saved.values()],
  };
}
export function filterTopics<T extends { bereich: string }>(topics: T[], area: string | null, followed: string[]): T[] {
  return topics.filter(t => area ? t.bereich === area : !followed.length || followed.includes(t.bereich));
}
export function readingMinutes(reading: Reading) {
  return Math.max(1, Math.ceil(reading.absaetze.map(join).join(' ').split(/\s+/).length / 120));
}
// What the topic list needs from a topic file, kept so the list never loads all files.
export function summarize(topic: Topic, v: string) {
  const titel: Partial<Record<Level, string>> = {}, minutes: Partial<Record<Level, number>> = {};
  for (const level of levels) {
    titel[level] = join(topic.levels[level].titel);
    minutes[level] = readingMinutes(topic.levels[level]);
  }
  return { v, titel, minutes };
}
