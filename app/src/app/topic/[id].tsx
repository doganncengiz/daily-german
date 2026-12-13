import { useCallback, useEffect, useRef, useState } from 'react';
import { ActivityIndicator, Pressable, ScrollView, StyleSheet, Text, View, useWindowDimensions, type ScrollViewInstance } from 'react-native';
import { Stack, useFocusEffect, useLocalSearchParams } from 'expo-router';
import BottomSheet, { BottomSheetScrollView } from '@gorhom/bottom-sheet';
import * as Haptics from 'expo-haptics';
import { useSafeAreaInsets } from 'react-native-safe-area-context';
import { useFeed } from '../../feed/FeedProvider';
import { AudioBar } from '../../reader/AudioBar';
import { colors, serif, textSizes } from '../../reader/theme';
import { usePreferences } from '../../reader/preferences';
import { isRead, isSelected, markOpened, markRead, savedWord, readingMinutes, selectWord, type Segment, type Selection, type Topic } from '../../reader/model';

import { LevelPicker, SizePicker, languageNames } from '../../reader/Controls';
import { Icon } from '../../reader/Icon';

export default function TopicRoute() {
  const { id } = useLocalSearchParams<{ id: string }>();
  const { loadTopic } = useFeed();
  const [topic, setTopic] = useState<Topic | null | undefined>(undefined);
  useEffect(() => {
    let active = true;
    setTopic(undefined);
    loadTopic(id).then(t => { if (active) setTopic(t); });
    return () => { active = false; };
  }, [id, loadTopic]);
  const { ready } = usePreferences();
  if (!ready || topic === undefined) return <View style={styles.center}><ActivityIndicator color={colors.accent} /><Text maxFontSizeMultiplier={1.6}>Text wird geladen …</Text></View>;
  if (!topic) return <View style={styles.center}><Text maxFontSizeMultiplier={1.6} style={styles.body}>Dieser Text ist nicht verfügbar.</Text><Text maxFontSizeMultiplier={1.6}>Bitte gehe zurück und wähle ein Thema.</Text></View>;
  return <Reader key={topic.id} topic={topic} />;
}
function Reader({ topic }: { topic: Topic }) {
  const { value, update, error } = usePreferences();
  const { level, language, saved, textSize } = value;
  const reading = topic.levels[level];
  const [selection, setSelection] = useState<Selection | null>(null);
  const sheet = useRef<BottomSheet>(null);
  const scroll = useRef<ScrollViewInstance>(null);
  const insets = useSafeAreaInsets();
  const { height, fontScale } = useWindowDimensions();
  const panelHeight = Math.min(height * 0.68, 380 * Math.min(fontScale, 1.6) + insets.bottom);
  const feed = useFeed();
  const source = feed.audioSource(topic.id, level);
  const close = useCallback(() => { sheet.current?.close(); setSelection(null); }, []);
  useFocusEffect(useCallback(() => () => { close(); }, [close]));
  useEffect(() => {
    close(); scroll.current?.scrollTo({ y: 0, animated: false });
  }, [level, close]);
  useEffect(() => { if (selection) sheet.current?.snapToIndex(0); }, [selection]);
  useEffect(() => { update(p => markOpened(p, topic.id)); }, [topic.id]); // eslint-disable-line react-hooks/exhaustive-deps
  // "Read" = the end of the text was on screen, and the level was open for at least 10 seconds.
  const audioCover = source ? 96 + Math.max(insets.bottom, 16) : 0;
  const geometry = useRef({ y: 0, viewport: 0, textBottom: Number.POSITIVE_INFINITY, cover: 0, reached: false, openedAt: Date.now() });
  geometry.current.cover = audioCover;
  const done = isRead(value, topic.id, level);
  const latest = useRef({ update, id: topic.id, level, done });
  latest.current = { update, id: topic.id, level, done };
  const check = useCallback(() => {
    const g = geometry.current;
    if (g.y + g.viewport - g.cover >= g.textBottom) g.reached = true;
    if (g.reached && !latest.current.done && Date.now() - g.openedAt >= 10000) {
      const { update: save, id, level: l } = latest.current;
      latest.current.done = true;
      save(p => markRead(p, id, l));
    }
  }, []);
  useEffect(() => {
    Object.assign(geometry.current, { reached: false, openedAt: Date.now(), y: 0 });
    const timer = setTimeout(check, 10500);
    return () => clearTimeout(timer);
  }, [level, check]);
  const tap = (paragraph: number, index: number) => {
    const next = selectWord(topic, level, paragraph, index);
    if (!next) return;
    setSelection(next);
    void Haptics.selectionAsync().catch(() => {});
  };
  function paragraph(segments: Segment[], p: number, title = false) {
    return <Text key={p} allowFontScaling maxFontSizeMultiplier={1.6} style={title ? styles.title : [styles.body, textSizes[textSize]]} onPress={close}>
      {segments.map((segment, i) => typeof segment === 'string' ? segment :
        <Text maxFontSizeMultiplier={1.6} key={i} suppressHighlighting accessibilityRole="button" accessibilityLabel={segment.t}
          accessibilityHint="Übersetzung anzeigen" onPress={event => { event.stopPropagation(); tap(p, i); }}
          style={[segment.kw !== undefined && styles.keyword, isSelected(selection, p, i, segment) && styles.selected]}>{segment.t}</Text>)}
    </Text>;
  }
  const rtl = language === 'ar' || language === 'fa';
  const isSaved = selection ? saved.some(w => w.lemma === selection.entry.lemma) : false;
  return <View style={styles.screen}>
    <Stack.Screen options={{ title: '', headerBackTitle: 'Lesen', headerRight: () => <View style={{ flexDirection: 'row', alignItems: 'center', gap: 8 }}><LevelPicker outlined topicId={topic.id} /><SizePicker /></View> }} />
    <ScrollView ref={scroll} contentInsetAdjustmentBehavior="never" scrollEventThrottle={250}
      onScroll={e => { geometry.current.y = e.nativeEvent.contentOffset.y; geometry.current.viewport = e.nativeEvent.layoutMeasurement.height; check(); }}
      onLayout={e => { geometry.current.viewport = e.nativeEvent.layout.height; check(); }}>
      <Pressable accessible={false} onPress={close} style={[styles.text, { paddingBottom: panelHeight + 48 }]}>
      <Text maxFontSizeMultiplier={1.6} style={styles.eyebrow}>{topic.bereich}</Text>
      {error && <Text maxFontSizeMultiplier={1.6} accessibilityRole="alert" style={styles.error}>{error}</Text>}
      {paragraph(reading.titel, -1, true)}
      <Text maxFontSizeMultiplier={1.6} style={styles.subtitle}>{topic.untertitel}</Text>
      <Text maxFontSizeMultiplier={1.6} style={styles.meta}>{readingMinutes(reading)} Min. Lesezeit · Tippe auf ein Wort für die Bedeutung</Text>
      {reading.absaetze.length ? reading.absaetze.map((segments, p) => paragraph(segments, p)) : <Text maxFontSizeMultiplier={1.6}>Dieser Text ist noch leer.</Text>}
      {/* Marks where the text ends, for the "read" check. */}
      <View onLayout={e => { geometry.current.textBottom = e.nativeEvent.layout.y; check(); }} />
      </Pressable>
    </ScrollView>
    {source && <AudioBar key={`${topic.id}-${level}`} source={source} onFirstPlay={() => { if (source.remote) feed.cacheAudio(topic.id, level); }} bottom={insets.bottom} />}
    <BottomSheet ref={sheet} index={-1} snapPoints={[panelHeight]} enableDynamicSizing={false} enablePanDownToClose
      backgroundStyle={{ backgroundColor: colors.surface }} handleIndicatorStyle={{ backgroundColor: colors.softAccent }}
      onClose={() => setSelection(null)}>
      <BottomSheetScrollView contentContainerStyle={[styles.panel, { paddingBottom: Math.max(insets.bottom, 16) }]}>
        {selection && <>
          <View style={styles.panelHeading}><View style={{ flex: 1, gap: 4 }}>
            <Text maxFontSizeMultiplier={1.6} style={styles.form}>{selection.form}</Text>
            <Text maxFontSizeMultiplier={1.6} style={styles.lemma}>{selection.entry.lemma}</Text>
            {selection.word.sep !== undefined && <Text maxFontSizeMultiplier={1.6} style={styles.wordClass}>Verb · trennbar</Text>}
          </View><Pressable accessibilityRole="button" accessibilityLabel="Wort schließen" onPress={close} style={styles.close}><View style={styles.closeCircle}><Icon name="close" size={14} /></View></Pressable></View>
          <Text accessibilityLiveRegion="polite" maxFontSizeMultiplier={1.6} style={[styles.translation, { writingDirection: rtl ? 'rtl' : 'ltr', textAlign: rtl ? 'right' : 'left' }]}>{selection.entry[language]}</Text>
          <Text maxFontSizeMultiplier={1.6} style={styles.language}>{languageNames[language]} · Sprache in den Einstellungen ändern</Text>
          <View style={styles.context}><Text maxFontSizeMultiplier={1.6} style={styles.contextLabel}>IM TEXT</Text><Text maxFontSizeMultiplier={1.6} style={styles.sentence}>{selection.sentence}</Text></View>
          <Pressable accessibilityRole="button" accessibilityState={{ selected: isSaved }} onPress={() => update(p => {
            const previous = p.saved.find(w => w.lemma === selection.entry.lemma);
            // Legacy lemma-only saves gain a real sentence on the next save tap.
            const others = p.saved.filter(w => w.lemma !== selection.entry.lemma);
            return { ...p, saved: previous?.sentence ? others : [...others, savedWord(selection)] };
          })} style={styles.save}>
            <Icon name={isSaved ? 'saved' : 'words'} color="white" size={18} /><Text maxFontSizeMultiplier={1.6} style={styles.saveText}>{isSaved && saved.find(w => w.lemma === selection.entry.lemma)?.sentence ? 'Gespeichert' : 'Wort speichern'}</Text>
          </Pressable>
        </>}
      </BottomSheetScrollView>
    </BottomSheet>
  </View>;
}
const styles = StyleSheet.create({
  screen: { flex: 1, backgroundColor: colors.background }, center: { flex: 1, alignItems: 'center', justifyContent: 'center', padding: 24, gap: 12 },
  text: { paddingHorizontal: 24, paddingTop: 10 }, eyebrow: { fontSize: 11, letterSpacing: 0.6, textTransform: 'uppercase', fontWeight: '700', color: colors.accent, marginBottom: 10 },
  title: { color: colors.text, fontFamily: serif, fontSize: 33, lineHeight: 37, fontWeight: '400', letterSpacing: -0.5, marginBottom: 10 },
  subtitle: { fontSize: 16, lineHeight: 22, color: '#5c5c5c', marginBottom: 14 },
  meta: { fontSize: 12, color: colors.muted, paddingBottom: 18, borderBottomWidth: 1, borderColor: colors.border, marginBottom: 22, lineHeight: 19 },
  body: { color: colors.text, fontFamily: serif, marginBottom: 20 }, keyword: { textDecorationLine: 'underline', textDecorationStyle: 'dotted', textDecorationColor: colors.accent }, selected: { backgroundColor: colors.selected },
  panel: { paddingHorizontal: 24 }, panelHeading: { flexDirection: 'row', alignItems: 'flex-start', justifyContent: 'space-between', gap: 12 },
  form: { color: colors.muted, fontSize: 13 }, close: { width: 44, height: 44, justifyContent: 'center', alignItems: 'center', marginRight: -10 }, closeCircle: { backgroundColor: colors.fill, width: 30, height: 30, borderRadius: 15, alignItems: 'center', justifyContent: 'center' },
  lemma: { color: colors.text, fontFamily: serif, fontSize: 34, lineHeight: 40, fontWeight: '500' }, wordClass: { color: colors.accent, fontSize: 12, fontWeight: '600' },
  translation: { color: colors.text, fontSize: 24, lineHeight: 30, fontWeight: '600', marginTop: 18 }, language: { fontSize: 12, color: colors.muted, marginTop: 6 },
  context: { marginTop: 20, paddingHorizontal: 16, paddingVertical: 14, borderRadius: 12, backgroundColor: colors.context }, contextLabel: { fontSize: 11, fontWeight: '700', letterSpacing: 0.6, color: colors.muted, marginBottom: 4 }, sentence: { fontFamily: serif, fontSize: 18, lineHeight: 26, color: colors.text },
  save: { minHeight: 52, borderRadius: 26, backgroundColor: colors.accent, flexDirection: 'row', justifyContent: 'center', alignItems: 'center', gap: 10, marginTop: 20, paddingVertical: 12, paddingHorizontal: 16 }, saveText: { color: 'white', fontSize: 16, fontWeight: '600' }, error: { color: colors.error, marginBottom: 12 },
});
