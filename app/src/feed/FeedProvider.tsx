// Feed state for the screens: first download, background updates, topic and audio access.
import { createContext, useCallback, useContext, useEffect, useRef, useState, type ReactNode } from 'react';
import { Image } from 'expo-image';
import { AppState, Dimensions, PixelRatio } from 'react-native';
import type { Level, Topic } from '../reader/model';
import { CONCURRENCY, INDEX_URL, REFRESH_MS } from './config';
import { imagePrefetchPlan, audioName, audioUrl, mergeRows, resolveUrl, topicsToFetch, type FeedIndex, type IndexRow, type Summaries } from './sync';
import * as storage from './storage';

export type FeedStatus =
  | { kind: 'starting' }
  | { kind: 'loading'; done: number; total: number }
  | { kind: 'ready' }
  | { kind: 'offline-empty' }
  | { kind: 'error-empty' };
export type AudioSource = { uri: string; remote: boolean; marks?: number[]; cache?: { id: string; level: Level; v: string; bytes: number } };
// Shown above the list when texts exist but the last check could not update them.
export type FeedNotice = 'offline' | 'update' | null;
type State = {
  status: FeedStatus; notice: FeedNotice; rows: IndexRow[]; areas: string[]; summaries: Summaries; refreshing: boolean;
  refresh: () => Promise<void>; loadTopic: (id: string) => Promise<Topic | null>;
  audioSource: (id: string, level: Level) => AudioSource | null; cacheAudio: (source: AudioSource) => void;
};
const Context = createContext<State | null>(null);
// Once per original feed URL per app run, including failed attempts. Expo owns
// the disk cache; this module never stores image bytes itself.
const prefetchedImages = new Set<string>();
function prefetchImages(rows: IndexRow[]) {
  const plan = imagePrefetchPlan(rows, Dimensions.get('window').width, PixelRatio.get(), prefetchedImages);
  plan.originals.forEach(url => prefetchedImages.add(url));
  if (plan.urls.length) void Image.prefetch(plan.urls, 'disk').catch(() => undefined);
}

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
  const [notice, setNotice] = useState<FeedNotice>(null);
  const noticeRef = useRef<FeedNotice>(null);
  const note = useCallback((n: FeedNotice) => { noticeRef.current = n; setNotice(n); }, []);
  const local = useRef<FeedIndex | null>(null);
  const shown = useRef<IndexRow[]>([]);
  const stored = useRef<Summaries>({});
  const running = useRef<Promise<void> | null>(null);
  const hydrated = useRef(false);
  const mounted = useRef(true);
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
      const parsed = await storage.downloadIndex(INDEX_URL);
      if (!mounted.current) return;
      if (!parsed.ok) {
        // Unknown schema or broken index: keep what the phone has.
        if (!hasContent()) setStatus({ kind: 'error-empty' });
        else note(parsed.reason === 'schema' ? 'update' : null);
        return;
      }
      index = parsed.index;
    } catch {
      if (!mounted.current) return;
      if (!hasContent()) setStatus({ kind: 'offline-empty' });
      else note('offline');
      return;
    }
    note(null);
    const fetchRows = topicsToFetch(stored.current, index);
    const firstInstall = !hasContent();
    let done = 0;
    if (firstInstall) setStatus({ kind: 'loading', done, total: fetchRows.length });
    const candidate = { ...stored.current };
    const failed = await pool(fetchRows, CONCURRENCY, async row => {
      const summary = await storage.downloadTopic(resolveUrl(`topics/${row.id}.json`, INDEX_URL), row);
      candidate[row.id] = summary;
      done++;
      if (mounted.current && firstInstall) setStatus({ kind: 'loading', done, total: fetchRows.length });
    });
    if (!mounted.current) return;
    if (failed) {
      // Keep the previous index until every topic of the new one is stored.
      if (firstInstall) setStatus({ kind: 'error-empty' });
      return;
    }
    const merged = mergeRows(local.current?.topics ?? shown.current, index.topics, candidate);
    const saved: FeedIndex = { ...index, topics: merged };
    await storage.saveIndex(saved);
    stored.current = candidate;
    local.current = saved;
    await storage.saveSummaries(candidate).catch(() => undefined);
    if (!mounted.current) return;
    show(merged, index.areas);
    setStatus({ kind: 'ready' });
    try { prefetchImages(merged); } catch { /* photos are best effort */ }
    await storage.deleteStaleTopics().catch(() => undefined);
    try { storage.deleteStaleAudio(merged); } catch { /* cache cleanup is best effort */ }
  }, [show, note]);

  const refresh = useCallback(() => {
    if (!hydrated.current || !mounted.current) return Promise.resolve();
    if (!running.current) running.current = sync().catch(() => {
      if (mounted.current && !shown.current.length) setStatus({ kind: 'error-empty' });
    }).finally(() => { running.current = null; });
    return running.current;
  }, [sync]);

  useEffect(() => {
    let active = true;
    mounted.current = true;
    (async () => {
      try {
        storage.ensureDirs();
        const { index, summaries: s } = await storage.readLocal();
        if (!active) return;
        stored.current = s;
        if (index) {
          local.current = index;
          show(index.topics.filter(r => s[r.id]), index.areas);
          if (Object.keys(s).length) setStatus({ kind: 'ready' });
        }
      } catch { /* start as a first install */ }
      if (active) { hydrated.current = true; void refresh(); }
    })();
    const subscription = AppState.addEventListener('change', state => {
      // While offline, retry on every return to the app instead of waiting 30 minutes.
      if (state === 'active' && (noticeRef.current === 'offline' || Date.now() - lastCheck.current > REFRESH_MS)) void refresh();
    });
    return () => { active = false; mounted.current = false; subscription.remove(); };
  }, [refresh, show]);

  const pull = useCallback(async () => {
    setRefreshing(true);
    try { await refresh(); } finally { if (mounted.current) setRefreshing(false); }
  }, [refresh]);

  const loadTopic = useCallback(async (id: string) => {
    const row = shown.current.find(r => r.id === id);
    return row ? storage.readTopic(row).catch(() => null) : null;
  }, []);

  const audioSource = useCallback((id: string, level: Level): AudioSource | null => {
    const row = shown.current.find(r => r.id === id);
    const audio = row?.audio[level];
    if (!row || !audio || !local.current) return null;
    const cached = storage.cachedAudio(id, level, audio.v, audio.bytes);
    return cached ? { uri: cached, remote: false, marks: audio.marks } : { uri: audioUrl(local.current, INDEX_URL, audio.file), remote: true, marks: audio.marks, cache: { id, level, v: audio.v, bytes: audio.bytes } };
  }, []);

  // Called when remote audio starts playing: keep a copy for offline use.
  const cacheAudio = useCallback((source: AudioSource) => {
    if (!source.remote || !source.cache) return;
    const { id, level, v, bytes } = source.cache;
    const key = audioName(id, level, v);
    if (audioDownloads.current.has(key)) return;
    audioDownloads.current.add(key);
    storage.downloadAudio(source.uri, id, level, v, bytes)
      .catch(() => undefined).finally(() => {
        audioDownloads.current.delete(key);
        try { storage.deleteStaleAudio(shown.current); } catch { /* best effort */ }
      });
  }, []);

  return <Context.Provider value={{ status, notice, rows, areas, summaries, refreshing, refresh: pull, loadTopic, audioSource, cacheAudio }}>
    {children}
  </Context.Provider>;
}

export function useFeed() {
  const value = useContext(Context);
  if (!value) throw new Error('useFeed outside FeedProvider');
  return value;
}
