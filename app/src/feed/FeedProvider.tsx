// Feed state for the screens: first download, background updates, topic and audio access.
import { createContext, useCallback, useContext, useEffect, useRef, useState, type ReactNode } from 'react';
import { AppState } from 'react-native';
import type { Level, Topic } from '../reader/model';
import { CONCURRENCY, INDEX_URL, REFRESH_MS, SCHEMA } from './config';
import { audioUrl, mergeRows, parseIndex, resolveUrl, topicsToFetch, type FeedIndex, type IndexRow, type Summaries } from './sync';
import * as storage from './storage';

export type FeedStatus =
  | { kind: 'starting' }
  | { kind: 'loading'; done: number; total: number }
  | { kind: 'ready' }
  | { kind: 'offline-empty' }
  | { kind: 'error-empty' };
export type AudioSource = { uri: string; remote: boolean };
type State = {
  status: FeedStatus; rows: IndexRow[]; areas: string[]; summaries: Summaries; refreshing: boolean;
  refresh: () => Promise<void>; loadTopic: (id: string) => Promise<Topic | null>;
  audioSource: (id: string, level: Level) => AudioSource | null; cacheAudio: (id: string, level: Level) => void;
};
const Context = createContext<State | null>(null);

// Runs `work` over `items`, at most `limit` at a time; returns how many failed.
async function pool<T>(items: T[], limit: number, work: (item: T) => Promise<void>) {
  let next = 0, failed = 0;
  await Promise.all(Array.from({ length: Math.min(limit, items.length) }, async () => {
    while (next < items.length) {
      const item = items[next++];
      try { await work(item); } catch { failed++; }
    }
  }));
  return failed;
}

export function FeedProvider({ children }: { children: ReactNode }) {
  const [status, setStatus] = useState<FeedStatus>({ kind: 'starting' });
  const [rows, setRows] = useState<IndexRow[]>([]);
  const [areas, setAreas] = useState<string[]>([]);
  const [summaries, setSummaries] = useState<Summaries>({});
  const [refreshing, setRefreshing] = useState(false);
  const local = useRef<FeedIndex | null>(null);
  const shown = useRef<IndexRow[]>([]);
  const stored = useRef<Summaries>({});
  const running = useRef<Promise<void> | null>(null);
  const lastCheck = useRef(0);
  const audioDownloads = useRef(new Set<string>());

  const show = useCallback((list: IndexRow[], areaList: string[]) => {
    shown.current = list;
    setRows(list); setAreas(areaList); setSummaries({ ...stored.current });
  }, []);

  const sync = useCallback(async () => {
    lastCheck.current = Date.now();
    const hasContent = () => Object.keys(stored.current).length > 0 && shown.current.length > 0;
    let index: FeedIndex;
    try {
      const response = await fetch(INDEX_URL, { cache: 'no-store' });
      if (!response.ok) throw new Error(`HTTP ${response.status}`);
      const parsed = parseIndex(await response.text(), SCHEMA);
      if (!parsed.ok) {
        // Unknown schema or broken index: keep what the phone has.
        if (!hasContent()) setStatus({ kind: 'error-empty' });
        return;
      }
      index = parsed.index;
    } catch {
      if (!hasContent()) setStatus({ kind: 'offline-empty' });
      return;
    }
    const fetchRows = topicsToFetch(stored.current, index);
    const firstInstall = !hasContent();
    let done = 0;
    if (firstInstall) setStatus({ kind: 'loading', done, total: fetchRows.length });
    const failed = await pool(fetchRows, CONCURRENCY, async row => {
      const summary = await storage.downloadTopic(resolveUrl(`topics/${row.id}.json`, INDEX_URL), row);
      stored.current = { ...stored.current, [row.id]: summary };
      done++;
      if (firstInstall) setStatus({ kind: 'loading', done, total: fetchRows.length });
    });
    if (fetchRows.length) await storage.saveSummaries(stored.current).catch(() => undefined);
    if (failed) {
      // Keep the previous index until every topic of the new one is stored.
      if (firstInstall) setStatus({ kind: 'error-empty' });
      else setSummaries({ ...stored.current });
      return;
    }
    const merged = mergeRows(local.current?.topics ?? shown.current, index.topics, stored.current);
    const saved: FeedIndex = { ...index, topics: merged };
    await storage.saveIndex(saved);
    local.current = saved;
    show(merged, index.areas);
    setStatus({ kind: 'ready' });
    try { storage.deleteStaleAudio(merged); } catch { /* cache cleanup is best effort */ }
  }, [show]);

  const refresh = useCallback(() => {
    if (!running.current) running.current = sync().finally(() => { running.current = null; });
    return running.current;
  }, [sync]);

  useEffect(() => {
    let active = true;
    (async () => {
      try {
        storage.ensureDirs();
        const { index, summaries: s } = await storage.readLocal();
        if (!active) return;
        stored.current = s;
        if (index) {
          local.current = index;
          show(index.topics.filter(r => s[r.id]), index.areas);
          setStatus({ kind: 'ready' });
        }
      } catch { /* start as a first install */ }
      if (active) void refresh();
    })();
    const subscription = AppState.addEventListener('change', state => {
      if (state === 'active' && Date.now() - lastCheck.current > REFRESH_MS) void refresh();
    });
    return () => { active = false; subscription.remove(); };
  }, [refresh, show]);

  const pull = useCallback(async () => {
    setRefreshing(true);
    try { await refresh(); } finally { setRefreshing(false); }
  }, [refresh]);

  const loadTopic = useCallback((id: string) => storage.readTopic(id).catch(() => null), []);

  const audioSource = useCallback((id: string, level: Level): AudioSource | null => {
    const row = shown.current.find(r => r.id === id);
    const audio = row?.audio[level];
    if (!row || !audio || !local.current) return null;
    const cached = storage.cachedAudio(id, level, audio.v);
    return cached ? { uri: cached, remote: false } : { uri: audioUrl(local.current, INDEX_URL, audio.file), remote: true };
  }, []);

  // Called when remote audio starts playing: keep a copy for offline use.
  const cacheAudio = useCallback((id: string, level: Level) => {
    const row = shown.current.find(r => r.id === id);
    const audio = row?.audio[level];
    const key = `${id}-${level}`;
    if (!audio || !local.current || audioDownloads.current.has(key)) return;
    audioDownloads.current.add(key);
    storage.downloadAudio(audioUrl(local.current, INDEX_URL, audio.file), id, level, audio.v)
      .catch(() => undefined).finally(() => audioDownloads.current.delete(key));
  }, []);

  return <Context.Provider value={{ status, rows, areas, summaries, refreshing, refresh: pull, loadTopic, audioSource, cacheAudio }}>
    {children}
  </Context.Provider>;
}

export function useFeed() {
  const value = useContext(Context);
  if (!value) throw new Error('useFeed outside FeedProvider');
  return value;
}
