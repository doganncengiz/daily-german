import { useCallback, useEffect, useRef, useState } from 'react';
import { Pressable, StyleSheet, Text, View, useWindowDimensions } from 'react-native';
import { useFocusEffect } from 'expo-router';
import { setAudioModeAsync, useAudioPlayer, useAudioPlayerStatus } from 'expo-audio';
import Constants, { ExecutionEnvironment } from 'expo-constants';
import type { Level } from './model';
import { colors } from './theme';
import type { AudioSource } from '../feed/FeedProvider';
const time = (value: number) => `${Math.floor((value || 0) / 60)}:${String(Math.floor((value || 0) % 60)).padStart(2, '0')}`;
export function AudioBar({ source, bottom, onFirstPlay, title, level, onHeight, onProgress }: { source: AudioSource; bottom: number; onFirstPlay: () => void; title: string; level: Level; onHeight: (height: number) => void; onProgress: (seconds: number, playing: boolean, marks?: number[]) => void }) {
  // Keep the first source for this player: a copy cached while playing is used next time.
  const [initial] = useState(source);
  const player = useAudioPlayer({ uri: initial.uri }, { updateInterval: 250 });
  const played = useRef(false);
  const firstPlay = useRef(onFirstPlay);
  const focused = useRef(false);
  const generation = useRef(0);
  const busy = useRef(false);
  const nativePlayback = Constants.executionEnvironment !== ExecutionEnvironment.StoreClient;
  const status = useAudioPlayerStatus(player);
  useEffect(() => { onProgress(status.currentTime, status.playing && !status.didJustFinish, initial.marks); }, [status.currentTime, status.playing, status.didJustFinish, initial.marks, onProgress]);
  const [speed, setSpeed] = useState(1);
  const [error, setError] = useState<string | null>(null);
  const { fontScale } = useWindowDimensions();
  useFocusEffect(useCallback(() => {
    focused.current = true;
    return () => {
      focused.current = false;
      generation.current++;
      try { player.pause(); } catch { /* player may already be released */ }
      if (nativePlayback) {
        try { player.setActiveForLockScreen(false); } catch { /* player may already be released */ }
      }
    };
  }, [player, nativePlayback]));
  async function act(action: (isCurrent: () => boolean) => void | Promise<void>) {
    if (busy.current || !focused.current) return;
    busy.current = true;
    const epoch = generation.current;
    const isCurrent = () => focused.current && epoch === generation.current;
    try { await action(isCurrent); if (focused.current) setError(null); } catch { if (focused.current) setError('Audio konnte nicht abgespielt werden. Bitte versuch es erneut.'); }
    finally { busy.current = false; }
  }
  return <View onLayout={event => onHeight(event.nativeEvent.layout.height)} style={[styles.bar, { bottom: Math.max(bottom, 16) }]}>
    <View style={styles.controls}>
      <Pressable disabled={!status.isLoaded} accessibilityRole="button" accessibilityLabel={status.playing ? 'Pause' : 'Abspielen'} onPress={() => void act(async isCurrent => {
        if (status.playing) { player.pause(); return; }
        // Expo Go has no background entitlement; native builds get lock-screen controls.
        await setAudioModeAsync({ playsInSilentMode: true, shouldPlayInBackground: nativePlayback, interruptionMode: 'doNotMix' });
        if (!isCurrent()) return;
        if (status.didJustFinish || (status.duration > 0 && status.currentTime >= status.duration)) await player.seekTo(0);
        if (!isCurrent()) return;
        if (nativePlayback) player.setActiveForLockScreen(true, { title, artist: `Lexicon Atlas · ${level}` });
        player.play();
        if (!played.current) { played.current = true; firstPlay.current(); }
      })} style={[styles.button, styles.play]}><Text maxFontSizeMultiplier={1.6} style={styles.playLabel}>{status.playing ? 'Ⅱ' : '▶'}</Text></Pressable>
      <View style={styles.progress}>
        <View style={[styles.times, fontScale > 1.15 && { flexDirection: 'column', alignItems: 'flex-start' }]}><Text maxFontSizeMultiplier={1.6} style={styles.label}>Vorlesen</Text><Text maxFontSizeMultiplier={1.6} style={styles.time}>{time(status.currentTime)} / {time(status.duration)}</Text></View>
        <View accessible accessibilityRole="progressbar" accessibilityLabel="Audiofortschritt" accessibilityValue={{ min: 0, max: status.duration || 1, now: status.currentTime || 0 }} style={styles.track}><View style={[styles.fill, { width: `${Math.min(100, status.duration ? status.currentTime / status.duration * 100 : 0)}%` }]} /></View>
      </View>
      <Pressable disabled={!status.isLoaded} accessibilityRole="button" accessibilityLabel="Zehn Sekunden zurück" onPress={() => void act(() => player.seekTo(Math.max(0, status.currentTime - 10)))} style={styles.button}><Text maxFontSizeMultiplier={1.6} style={styles.rewind}>↶<Text maxFontSizeMultiplier={1.6} style={{ fontSize: 11 }}>10</Text></Text></Pressable>
      <Pressable accessibilityRole="button" accessibilityLabel={`Tempo ${speed}. Ändern`} onPress={() => void act(() => { const next = speed === 1 ? 0.75 : 1; player.setPlaybackRate(next); setSpeed(next); })} style={styles.button}><Text maxFontSizeMultiplier={1.6} style={styles.label}>{speed === 1 ? '1×' : '0,75×'}</Text></Pressable>
    </View>
    {(!status.isLoaded || status.isBuffering) && !status.error && !error && <Text maxFontSizeMultiplier={1.6} style={styles.message}>Audio wird geladen …</Text>}
    {(error || status.error) && <Text maxFontSizeMultiplier={1.6} accessibilityRole="alert" style={styles.message}>{error || (initial.remote ? 'Zum Hören brauchst du Internet. Der Text funktioniert auch offline.' : 'Audio ist nicht verfügbar.')}</Text>}
  </View>;
}
const styles = StyleSheet.create({
  bar: { position: 'absolute', left: 16, right: 16, borderRadius: 34, backgroundColor: colors.text, padding: 10, shadowColor: '#000', shadowOpacity: 0.18, shadowRadius: 12, shadowOffset: { width: 0, height: 8 }, elevation: 8 },
  controls: { flexDirection: 'row', alignItems: 'center', gap: 8, minHeight: 48 },
  button: { minWidth: 44, minHeight: 44, justifyContent: 'center', alignItems: 'center' }, play: { backgroundColor: 'white', borderRadius: 24, width: 48, height: 48 }, playLabel: { color: colors.text, fontSize: 22 }, rewind: { color: 'white', fontSize: 24 },
  progress: { flex: 1, gap: 7 }, times: { flexDirection: 'row', justifyContent: 'space-between', alignItems: 'center', flexWrap: 'wrap', gap: 3 }, track: { height: 3, backgroundColor: '#4a4a4a', borderRadius: 2, overflow: 'hidden' }, fill: { height: 3, backgroundColor: 'white' },
  label: { fontSize: 13, color: 'white', fontWeight: '600' }, time: { fontSize: 12, color: '#c9c9c9', fontVariant: ['tabular-nums'] }, message: { color: 'white', fontSize: 13, paddingTop: 8, paddingHorizontal: 10 },
});
