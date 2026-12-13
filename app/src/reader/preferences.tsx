import AsyncStorage from '@react-native-async-storage/async-storage';
import { createContext, useCallback, useContext, useEffect, useRef, useState, type ReactNode } from 'react';
import { defaults, parsePreferences, type Preferences } from './model';
const KEY = 'reader-prototype.preferences.v1';
type State = { value: Preferences; ready: boolean; error: string | null; update: (fn: (p: Preferences) => Preferences) => void };
const Context = createContext<State | null>(null);
export function PreferencesProvider({ children }: { children: ReactNode }) {
  const [value, setValue] = useState(defaults);
  const current = useRef(defaults);
  const [ready, setReady] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const writable = useRef(false);
  const writes = useRef(Promise.resolve());
  useEffect(() => {
    let active = true;
    AsyncStorage.getItem(KEY).then(raw => {
      const restored = parsePreferences(raw);
      if (active) { writable.current = true; current.current = restored; setValue(restored); }
    }).catch(() => { if (active) setError('Deine gespeicherten Daten konnten nicht geladen werden. Starte die App erneut. Bis dahin wird nichts gespeichert.'); })
      .finally(() => { if (active) setReady(true); });
    return () => { active = false; };
  }, []);
  const update = useCallback((fn: (p: Preferences) => Preferences) => {
    if (!writable.current) return;
    const next = fn(current.current);
    if (next === current.current) return;
    current.current = next;
    setValue(next);
    // Serial writes prevent quick taps from persisting an older snapshot last.
    writes.current = writes.current.then(() => AsyncStorage.setItem(KEY, JSON.stringify(next)))
      .then(() => setError(null)).catch(() => setError('Speichern nicht möglich. Die Auswahl gilt bis zum Schließen der App.'));
  }, []);
  return <Context.Provider value={{ value, ready, error, update }}>{children}</Context.Provider>;
}
export function usePreferences() {
  const state = useContext(Context);
  if (!state) throw new Error('PreferencesProvider missing');
  return state;
}
