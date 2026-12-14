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
  fragen: Question[];
};
export type Question = { q: Segment[]; o: Segment[][]; c: number };
// Where a segment list sits in a level: -1 title, n paragraph n, "q<i>" question i.
export type Place = number | `q${number}`;
export function segmentsAt(reading: Reading, place: Place): Segment[] | undefined {
  if (typeof place === 'string') return reading.fragen?.[Number(place.slice(1))]?.q;
  return place === -1 ? reading.titel : reading.absaetze[place];
}
export type Topic = {
  schema: number; id: string; kurz: string; untertitel: string; bereich: string;
  levels: Record<Level, Reading>; dict: Record<string, Entry>;
};
export type Selection = { paragraph: Place; index: number; word: Word; entry: Entry; form: string; sentence: string };
export const join = (segments: Segment[]) => segments.map(s => typeof s === 'string' ? s : s.t).join('');

// A combined separable verb takes precedence over a marked span's translation.
export function selectWord(topic: Topic, level: Level, paragraph: Place, index: number): Selection | null {
  const reading = topic.levels[level];
  const segments = segmentsAt(reading, paragraph);
  const word = segments?.[index];
  if (!word || typeof word === 'string' || !topic.dict[word.d]) return null;
  const keyword = word.kw === undefined ? undefined : reading.woerter[word.kw];
  const entry = word.sep === undefined && keyword ? { ...keyword, lemma: keyword.de } : topic.dict[word.d];
  const group = word.sep === undefined ? [word] : segments.filter((s): s is Word => typeof s !== 'string' && s.sep === word.sep);
  return { paragraph, index, word, entry, form: group.map(w => w.t).join(' … '), sentence: sentenceFor(segments, index) };
}
export function isSelected(selection: Selection | null, paragraph: Place, index: number, word: Word) {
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
// `box`/`due` drive the flashcards (step 7); a word without `due` is due now.
export type SavedWord = { lemma: string; translations: Translations | null; sentence: string; box?: number; due?: string; rewarded?: string };
// Days until a known word comes back, by box after the answer (1 → 1 day … 5+ → 30 days).
export const intervals = [1, 3, 7, 14, 30];
const pad = (n: number) => String(n).padStart(2, '0');
export const localDay = (d = new Date()) => `${d.getFullYear()}-${pad(d.getMonth() + 1)}-${pad(d.getDate())}`;
export function addDays(day: string, days: number) {
  const [y, m, d] = day.split('-').map(Number);
  return localDay(new Date(y, m - 1, d + days));
}
export const isDue = (word: SavedWord, today: string) => !word.due || word.due <= today;
export const dueWords = (saved: SavedWord[], today: string) => saved.filter(w => isDue(w, today));
// "Gewusst" moves a word up one box and schedules it; "Nochmal" starts it over (due today).
export function review(word: SavedWord, known: boolean, today: string): SavedWord {
  if (!known) return { ...word, box: 0, due: today };
  const box = Math.min((word.box ?? 0) + 1, intervals.length);
  return { ...word, box, due: addDays(today, intervals[box - 1]) };
}
// Learner progress, keyed "<topic id>:<level>" (app/FEED.md, "Learner data").
// `answers`: the option chosen per question (one try each); `done`: all three were right once.
export type Progress = { read: boolean; answers: (number | null)[]; updated: string; done?: boolean; earned?: boolean[]; bonus?: true };
export type Preferences = {
  level: Level; language: Language; saved: SavedWord[]; textSize: TextSize; followedAreas: string[];
  progress: Record<string, Progress>; opened: string[]; points: number; streak: { count: number; last: string };
};
export const defaults: Preferences = { level: 'A1', language: 'tr', saved: [], textSize: 'medium', followedAreas: [], progress: {}, opened: [], points: 0, streak: { count: 0, last: '' } };
export const progressKey = (id: string, level: Level) => `${id}:${level}`;
export const isRead = (p: Preferences, id: string, level: Level) => !!p.progress[progressKey(id, level)]?.read;
export const isDone = (p: Preferences, id: string, level: Level) => !!p.progress[progressKey(id, level)]?.done;
export const answersFor = (p: Preferences, id: string, level: Level) => p.progress[progressKey(id, level)]?.answers ?? [null, null, null];
// One try per question; when all are answered and right, the level is done; reading time is tracked separately.
export function answer(p: Preferences, id: string, level: Level, question: number, choice: number, questions: Question[], now = new Date()): Preferences {
  if (!Number.isInteger(question) || !questions[question] || !Number.isInteger(choice) || choice < 0 || choice >= questions[question].o.length) return p;
  const key = progressKey(id, level);
  const old = p.progress[key];
  const answers = [...(old?.answers ?? [null, null, null])];
  if (answers[question] !== null && answers[question] !== undefined) return p;
  answers[question] = choice;
  const allRight = questions.length > 0 && questions.every((q, i) => answers[i] === q.c);
  const done = !!old?.done || allRight;
  const next = { ...p, progress: { ...p.progress, [key]: { ...old, read: !!old?.read, answers, updated: now.toISOString(), ...(done ? { done: true } : {}) } } };
  return touchStreak(awardAnswer(next, key, question, choice === questions[question].c, allRight && !old?.done), localDay(now));
}
export function resetAnswers(p: Preferences, id: string, level: Level): Preferences {
  const key = progressKey(id, level);
  const old = p.progress[key];
  return old ? { ...p, progress: { ...p.progress, [key]: { ...old, answers: [null, null, null] } } } : p;
}
export function markRead(p: Preferences, id: string, level: Level, now = new Date()): Preferences {
  const key = progressKey(id, level);
  if (p.progress[key]?.read) return touchStreak(p, localDay(now));
  const old = p.progress[key];
  return touchStreak({ ...p, progress: { ...p.progress, [key]: { ...old, read: true, answers: old?.answers ?? [null, null, null], updated: now.toISOString() } } }, localDay(now));
}
export const markOpened = (p: Preferences, id: string): Preferences => p.opened.includes(id) ? p : { ...p, opened: [...p.opened, id] };
// "Neu": a dated topic from the last 7 days (today included) that was never opened.
export function isNew(datum: string | null, id: string, opened: string[], today = new Date()): boolean {
  if (!datum || !/^\d{4}-\d{2}-\d{2}$/.test(datum) || opened.includes(id)) return false;
  const local = new Date(today.getFullYear(), today.getMonth(), today.getDate());
  const [y, m, d] = datum.split('-').map(Number);
  const days = Math.round((local.getTime() - new Date(y, m - 1, d).getTime()) / 86400000);
  return days >= 0 && days < 7;
}
export function savedWord(selection: Selection): SavedWord {
  const { lemma, en, tr, sq, uk, ar, fa } = selection.entry;
  return { lemma, translations: { en, tr, sq, uk, ar, fa }, sentence: selection.sentence };
}
export function parsePreferences(raw: string | null, topics: Topic[] = []): Preferences {
  if (!raw) return { ...defaults, saved: [], followedAreas: [], progress: {}, opened: [], points: 0, streak: { count: 0, last: '' } };
  const value: unknown = JSON.parse(raw);
  if (!value || typeof value !== 'object' || Array.isArray(value)) throw new Error('Invalid preferences');
  const v = value as Record<string, unknown>;
  if ((v.saved !== undefined && !Array.isArray(v.saved)) || (v.progress !== undefined && (!v.progress || typeof v.progress !== 'object' || Array.isArray(v.progress)))) throw new Error('Invalid learner data');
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
      const box = Number.isInteger(item.box) && item.box >= 0 && item.box <= intervals.length ? item.box as number : undefined;
      const due = typeof item.due === 'string' && validDay(item.due) ? item.due : undefined;
      saved.set(item.lemma, { lemma: item.lemma, translations: valid ? Object.fromEntries(languages.map(l => [l, item.translations[l]])) as Translations : null, sentence: typeof item.sentence === 'string' ? item.sentence : '', ...(box !== undefined ? { box } : {}), ...(due ? { due } : {}), ...(typeof item.rewarded === 'string' && validDay(item.rewarded) ? { rewarded: item.rewarded } : {}) });
    }
  }
  return {
    level: levels.includes(v.level as Level) ? v.level as Level : 'A1',
    language: languages.includes(v.language as Language) ? v.language as Language : 'tr',
    textSize: sizeNames.includes(v.textSize as TextSize) ? v.textSize as TextSize : 'medium',
    followedAreas: Array.isArray(v.followedAreas) ? [...new Set(v.followedAreas.filter((s): s is string => typeof s === 'string'))] : [],
    points: nonnegativeInteger(v.points) ? v.points as number : 0,
    streak: parseStreak(v.streak),
    saved: [...saved.values()],
    progress: parseProgress(v.progress),
    opened: Array.isArray(v.opened) ? [...new Set(v.opened.filter((s): s is string => typeof s === 'string'))] : [],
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

function parseProgress(raw: unknown): Record<string, Progress> {
  const out: Record<string, Progress> = {};
  if (!raw || typeof raw !== 'object' || Array.isArray(raw)) return out;
  for (const [key, item] of Object.entries(raw as Record<string, unknown>)) {
    if (!/^[a-z0-9][a-z0-9-]*:(A1|A2|B1|B2|C1)$/.test(key) || !item || typeof item !== 'object') continue;
    const i = item as Record<string, unknown>;
    const answers = Array.isArray(i.answers) ? i.answers.slice(0, 3).map(a => typeof a === 'number' && Number.isInteger(a) && a >= 0 && a < 3 ? a : null) : [];
    while (answers.length < 3) answers.push(null);
    out[key] = { read: i.read === true, answers, updated: typeof i.updated === 'string' ? i.updated : '', ...(i.done === true ? { done: true } : {}), ...(Array.isArray(i.earned) && i.earned.length === 3 && i.earned.every(e => typeof e === 'boolean') ? { earned: i.earned as boolean[] } : {}), ...(i.bonus === true ? { bonus: true as const } : {}) };
  }
  return out;
}

// Shared UI logic stays pure for the fixture checks.
export function translationStyle(language: Language, ltrAlign: 'left' | 'center' = 'left') {
  const rtl = language === 'ar' || language === 'fa';
  return { writingDirection: rtl ? 'rtl' as const : 'ltr' as const, textAlign: rtl ? 'right' as const : ltrAlign };
}
export function saveSelection(p: Preferences, selection: Selection): Preferences {
  const next = savedWord(selection);
  const previous = p.saved.find(w => w.lemma === next.lemma);
  if (previous?.sentence && previous.translations) return p;
  return { ...p, saved: previous ? p.saved.map(w => w.lemma === next.lemma ? { ...w, translations: w.translations ?? next.translations, sentence: w.sentence || next.sentence } : w) : [...p.saved, next] };
}
export const removeSavedWord = (p: Preferences, lemma: string): Preferences => ({ ...p, saved: p.saved.filter(w => w.lemma !== lemma) });
export const remainingQueue = (queue: string[], saved: SavedWord[]) => queue.filter(lemma => saved.some(w => w.lemma === lemma));
export function validDay(day: string) {
  if (!/^\d{4}-\d{2}-\d{2}$/.test(day)) return false;
  const [y, m, d] = day.split('-').map(Number);
  return localDay(new Date(y, m - 1, d)) === day;
}
export const endVisible = (y: number, viewport: number, cover: number, bottom: number) => Number.isFinite(bottom) && bottom >= y && bottom <= y + viewport - cover;
export type ReadingClock = { elapsed: number; since: number | null };
export function readingClock(clock: ReadingClock, active: boolean, now: number): ReadingClock {
  return { elapsed: clock.elapsed + (clock.since === null ? 0 : Math.max(0, now - clock.since)), since: active ? now : null };
}

export const hasQuestionsStarted = (p: Preferences, id: string, level: Level) => isDone(p, id, level) || answersFor(p, id, level).some(a => a !== null);

const nonnegativeInteger = (v: unknown) => typeof v === 'number' && Number.isSafeInteger(v) && v >= 0;
function parseStreak(raw: unknown): Preferences['streak'] {
  const s = raw as Preferences['streak'] | null;
  return s && nonnegativeInteger(s.count) && s.count > 0 && typeof s.last === 'string' && validDay(s.last)
    ? { count: s.count, last: s.last } : { count: 0, last: '' };
}
export function touchStreak(p: Preferences, today = localDay()): Preferences {
  if (!validDay(today) || p.streak.last === today) return p;
  return { ...p, streak: { count: p.streak.last === addDays(today, -1) ? p.streak.count + 1 : 1, last: today } };
}
export const displayedStreak = (p: Preferences, today = localDay()) => p.streak.last === today || p.streak.last === addDays(today, -1) ? p.streak.count : 0;
export function awardAnswer(p: Preferences, key: string, question: number, correct: boolean, firstDone: boolean): Preferences {
  const progress = p.progress[key];
  if (!progress || !correct) return p;
  const earned = [...(progress.earned ?? [false, false, false])];
  const reward = earned[question] ? 0 : 10;
  earned[question] = true;
  const bonus = firstDone && !progress.bonus ? 20 : 0;
  return { ...p, points: p.points + reward + bonus, progress: { ...p.progress, [key]: { ...progress, earned, ...(bonus ? { bonus: true } : {}) } } };
}
export function awardFlashcard(p: Preferences, lemma: string, known: boolean, today = localDay()): Preferences {
  const word = p.saved.find(w => w.lemma === lemma);
  if (!word) return p;
  const reward = known && word.rewarded !== today ? 2 : 0;
  return { ...p, points: p.points + reward, saved: p.saved.map(w => w.lemma === lemma ? { ...review(w, known, today), ...(reward ? { rewarded: today } : {}) } : w) };
}

export type NarrationUnit = { place: number; start: number; end: number };
// UTF-16 offsets match JavaScript strings and native text line contents. Titles
// are one unit even when they contain punctuation; questions are never narrated.
export function narrationUnits(reading: Reading): NarrationUnit[] {
  const units: NarrationUnit[] = [{ place: -1, start: 0, end: join(reading.titel).length }];
  reading.absaetze.forEach((segments, place) => {
    const text = join(segments);
    const starts = [0, ...Array.from(text.matchAll(/(?<=[.!?:]) /g), m => m.index + 1)];
    starts.forEach((start, i) => units.push({ place, start, end: i + 1 < starts.length ? starts[i + 1] - 1 : text.length }));
  });
  return units;
}
export function unitPieces(segments: Segment[], start: number, end: number): { segment: Segment; index: number }[] {
  let offset = 0;
  return segments.flatMap((segment, index) => {
    const text = typeof segment === 'string' ? segment : segment.t;
    const left = Math.max(start, offset), right = Math.min(end, offset + text.length);
    offset += text.length;
    return left < right ? [{ segment: typeof segment === 'string' ? text.slice(left - offset + text.length, right - offset + text.length) : segment, index }] : [];
  });
}
export function currentNarrationUnit(marks: number[] | undefined, units: NarrationUnit[], seconds: number): number {
  if (!marks || marks.length !== units.length || !Number.isFinite(seconds) || seconds < 0) return -1;
  let low = 0, high = marks.length;
  while (low < high) { const mid = (low + high) >>> 1; if (marks[mid] <= seconds) low = mid + 1; else high = mid; }
  return low - 1;
}
// onTextLayout gives actual wrapped line text; never guess a line if native text
// cannot be matched. In that case highlighting works without automatic scrolling.
export function textLineOffsets(text: string, lines: { text: string; y: number; height: number }[]) {
  let cursor = 0;
  return lines.flatMap(line => {
    const start = text.indexOf(line.text, cursor);
    if (start < 0 || !line.text) return [];
    cursor = start + line.text.length;
    return [{ start, end: cursor, y: line.y, height: line.height }];
  });
}
