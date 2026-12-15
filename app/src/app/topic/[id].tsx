import { useCallback, useEffect, useMemo, useRef, useState } from 'react';
import { ActivityIndicator, AppState, Pressable, ScrollView, StyleSheet, Text, View, useWindowDimensions, type ScrollViewInstance } from 'react-native';
import { Stack, useFocusEffect, useLocalSearchParams } from 'expo-router';
import BottomSheet, { BottomSheetScrollView } from '@gorhom/bottom-sheet';
import * as Haptics from 'expo-haptics';
import { useSafeAreaInsets } from 'react-native-safe-area-context';
import { useFeed } from '../../feed/FeedProvider';
import { TopicPhoto, PhotoCredit, useReducedMotion } from '../../reader/TopicPhoto';
import { AudioBar } from '../../reader/AudioBar';
import { colors, serif, textSizes } from '../../reader/theme';
import { usePreferences } from '../../reader/preferences';
import { answer, answersFor, hasQuestionsStarted, narrationUnits, unitPieces, currentNarrationUnit, textLineOffsets, isRead, isSelected, join, markOpened, markRead, resetAnswers, type Place, saveSelection, translationStyle, endVisible, readingClock, type ReadingClock, readingMinutes, selectWord, type Segment, type Selection, type Topic } from '../../reader/model';

import { LevelPicker, SizePicker, languageNames } from '../../reader/Controls';
import { Reward } from '../../reader/Reward';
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
  const { ready, value: preferences } = usePreferences();
  if (!ready || topic === undefined) return <View style={styles.center}><ActivityIndicator color={colors.accent} /><Text maxFontSizeMultiplier={1.6}>Text wird geladen …</Text></View>;
  if (!topic) return <View style={styles.center}><Text maxFontSizeMultiplier={1.6} style={styles.body}>Dieser Text ist nicht verfügbar.</Text><Text maxFontSizeMultiplier={1.6}>Bitte gehe zurück und wähle ein Thema.</Text></View>;
  return <Reader key={`${topic.id}:${preferences.level}`} topic={topic} />;
}
function Reader({ topic }: { topic: Topic }) {
  const { value, update, error } = usePreferences();
  const { level, language, saved, textSize } = value;
  const reading = topic.levels[level];
  const units = useMemo(() => narrationUnits(reading), [reading]);
  const [activeUnit, setActiveUnit] = useState(-1);
  const reduceMotion = useReducedMotion();
  const reducedMotion = useRef(reduceMotion);
  reducedMotion.current = reduceMotion;
  const layouts = useRef(new Map<number, { y?: number; lines?: ReturnType<typeof textLineOffsets> }>());
  const manualScroll = useRef({ dragging: false, momentum: false, until: 0 });
  const autoScroll = useRef({ unit: -1, at: 0 });
  const [questionsOpen, setQuestionsOpen] = useState(() => hasQuestionsStarted(value, topic.id, level));
  const [selection, setSelection] = useState<Selection | null>(null);
  const sheet = useRef<BottomSheet>(null);
  const scroll = useRef<ScrollViewInstance>(null);
  const insets = useSafeAreaInsets();
  const { width, height, fontScale } = useWindowDimensions();
  const [contentWidth, setContentWidth] = useState(width);
  const panelHeight = Math.min(height * 0.68, 380 * Math.min(fontScale, 1.6) + insets.bottom);
  const feed = useFeed();
  const image = feed.rows.find(row => row.id === topic.id)?.image;
  const source = feed.audioSource(topic.id, level);
  const close = useCallback(() => { sheet.current?.close(); setSelection(null); }, []);
  useFocusEffect(useCallback(() => () => { close(); }, [close]));
  useEffect(() => {
    close(); scroll.current?.scrollTo({ y: 0, animated: false });
  }, [level, close]);
  useEffect(() => { if (selection) sheet.current?.snapToIndex(0); }, [selection]);
  useEffect(() => { update(p => markOpened(p, topic.id)); }, [topic.id, update]);
  // "Read" = the end of the text was on screen, and the level was open for at least 10 seconds.
  const [audioHeight, setAudioHeight] = useState(96);
  const audioCover = source ? audioHeight + Math.max(insets.bottom, 16) : 0;
  const geometry = useRef({ y: 0, viewport: 0, textBottom: Number.POSITIVE_INFINITY, cover: 0, reached: false, clock: { elapsed: 0, since: null } as ReadingClock });
  geometry.current.cover = selection ? panelHeight : audioCover;
  const focused = useRef(false);
  const latest = useRef({ update, id: topic.id, level, done: false });
  latest.current = { ...latest.current, update, id: topic.id, level };
  const check = useCallback(() => {
    const g = geometry.current;
    if (!focused.current || AppState.currentState !== 'active') return;
    g.clock = readingClock(g.clock, true, Date.now());
    if (endVisible(g.y, g.viewport, g.cover, g.textBottom)) g.reached = true;
    if (g.reached && !latest.current.done && g.clock.elapsed >= 10000) {
      const { update: save, id, level: l } = latest.current;
      latest.current.done = true;
      save(p => markRead(p, id, l));
    }
  }, []);
  useFocusEffect(useCallback(() => {
    focused.current = true;
    geometry.current.clock = readingClock(geometry.current.clock, AppState.currentState === 'active', Date.now());
    const subscription = AppState.addEventListener('change', state => {
      geometry.current.clock = readingClock(geometry.current.clock, state === 'active', Date.now());
      if (state === 'active') check();
    });
    const timer = setInterval(check, 500);
    check();
    return () => {
      focused.current = false;
      geometry.current.clock = readingClock(geometry.current.clock, false, Date.now());
      clearInterval(timer); subscription.remove();
    };
  }, [check]));
  const playbackView = useRef({ selection, units });
  playbackView.current = { selection, units };
  const onProgress = useCallback((seconds: number, playing: boolean, marks?: number[]) => {
    const view = playbackView.current;
    const index = playing ? currentNarrationUnit(marks, view.units, seconds) : -1;
    setActiveUnit(previous => previous === index ? previous : index);
    const unit = view.units[index];
    const manual = manualScroll.current;
    if (!unit || !focused.current || AppState.currentState !== 'active' || view.selection || manual.dragging || manual.momentum || Date.now() < manual.until) return;
    const layout = layouts.current.get(unit.place);
    const line = layout?.lines?.find(l => l.start <= unit.start && l.end > unit.start);
    if (layout?.y === undefined || !line) return;
    const top = layout.y + line.y;
    const g = geometry.current;
    if (top >= g.y && top + line.height <= g.y + g.viewport - g.cover) return;
    if (autoScroll.current.unit === index && Date.now() - autoScroll.current.at < 1000) return;
    autoScroll.current = { unit: index, at: Date.now() };
    scroll.current?.scrollTo({ y: Math.max(0, top - 32), animated: !reducedMotion.current });
  }, []);
  const tap = (paragraph: Place, index: number) => {
    const next = selectWord(topic, level, paragraph, index);
    if (!next) return;
    setSelection(next);
    void Haptics.selectionAsync().catch(() => {});
  };
  function paragraph(segments: Segment[], p: Place, title = false, style?: object) {
    const renderPiece = ({ segment, index }: { segment: Segment; index: number }) => typeof segment === 'string' ? segment :
      <Text maxFontSizeMultiplier={1.6} key={index} suppressHighlighting accessibilityRole="button" accessibilityLabel={segment.t}
        accessibilityHint="Übersetzung anzeigen" onPress={event => { event.stopPropagation(); tap(p, index); }}
        style={[segment.kw !== undefined && styles.keyword, isSelected(selection, p, index, segment) && styles.selected]}>{segment.t}</Text>;
    const ranges = typeof p === 'number' ? units.map((unit, index) => ({ ...unit, index })).filter(u => u.place === p) : [];
    return <Text key={String(p)} allowFontScaling maxFontSizeMultiplier={1.6} style={style ?? (title ? styles.title : [styles.body, textSizes[textSize]])} onPress={close}
      onLayout={e => { if (typeof p === 'number') layouts.current.set(p, { ...layouts.current.get(p), y: e.nativeEvent.layout.y }); }}
      onTextLayout={e => { if (typeof p === 'number') layouts.current.set(p, { ...layouts.current.get(p), lines: textLineOffsets(join(segments), e.nativeEvent.lines) }); }}>
      {ranges.length ? ranges.map((unit, i) => <Text key={unit.index} style={unit.index === activeUnit ? { backgroundColor: colors.narration } : undefined}>
        {unitPieces(segments, unit.start, i + 1 < ranges.length ? ranges[i + 1].start : unit.end).map(renderPiece)}
      </Text>) : segments.map((segment, index) => renderPiece({ segment, index }))}
    </Text>;
  }
  // Questions (step 6): one try each; the result and "Nochmal" appear when all are answered.
  const questions = reading.fragen ?? [];
  const answers = answersFor(value, topic.id, level);
  const answered = questions.filter((_, i) => answers[i] !== null && answers[i] !== undefined).length;
  const rightCount = questions.filter((q, i) => answers[i] === q.c).length;
  const [reward, setReward] = useState<{ question: number; text: string; serial: number } | null>(null);
  const choose = (question: number, option: number) => {
    const next = answer(value, topic.id, level, question, option, questions);
    const delta = next.points - value.points;
    if (delta) setReward({ question, text: delta === 30 ? '+10 · +20' : `+${delta}`, serial: Date.now() });
    update(p => answer(p, topic.id, level, question, option, questions));
    void Haptics.notificationAsync(option === questions[question].c ? Haptics.NotificationFeedbackType.Success : Haptics.NotificationFeedbackType.Error).catch(() => {});
  };
  const resultText = rightCount === questions.length ? 'Alles richtig – dieses Niveau ist geschafft.'
    : rightCount === 0 ? 'Lies den Text noch einmal in Ruhe und versuch es dann erneut.'
    : 'Fast! Schau dir die grünen Antworten an und lies die Stelle im Text nach.';
  const isSaved = selection ? saved.some(w => w.lemma === selection.entry.lemma) : false;
  return <View style={styles.screen}>
    <Stack.Screen options={{ title: '', headerBackTitle: 'Lesen', headerRight: () => <View style={{ flexDirection: 'row', alignItems: 'center', gap: 8 }}><LevelPicker outlined topicId={topic.id} /><SizePicker /></View> }} />
    <ScrollView ref={scroll} contentInsetAdjustmentBehavior="never" scrollEventThrottle={100}
      onScrollBeginDrag={() => { manualScroll.current.dragging = true; }}
      onScrollEndDrag={() => { manualScroll.current.dragging = false; manualScroll.current.until = Date.now() + 3000; }}
      onMomentumScrollBegin={() => { manualScroll.current.momentum = true; }}
      onMomentumScrollEnd={() => { manualScroll.current.momentum = false; manualScroll.current.until = Date.now() + 3000; }}
      onScroll={e => { geometry.current.y = e.nativeEvent.contentOffset.y; geometry.current.viewport = e.nativeEvent.layoutMeasurement.height; check(); }}
      onLayout={e => { geometry.current.viewport = e.nativeEvent.layout.height; setContentWidth(e.nativeEvent.layout.width); check(); }}>
      <Pressable accessible={false} onPress={close} style={[styles.text, { paddingBottom: panelHeight + 48 }]}>
      {image && <View style={{ marginHorizontal: -24, marginTop: -10, marginBottom: 10 }}>
        <TopicPhoto image={image} id={topic.id} kurz={topic.kurz} width={contentWidth} height={Math.min(contentWidth * 2 / 3, 280)} reducedMotion={reduceMotion} />
        <PhotoCredit image={image} />
      </View>}
      <Text maxFontSizeMultiplier={1.6} style={styles.eyebrow}>{topic.bereich}</Text>
      {error && <Text maxFontSizeMultiplier={1.6} accessibilityRole="alert" style={styles.error}>{error}</Text>}
      {paragraph(reading.titel, -1, true)}
      <Text maxFontSizeMultiplier={1.6} style={styles.subtitle}>{topic.untertitel}</Text>
      <Text maxFontSizeMultiplier={1.6} style={styles.meta}>{readingMinutes(reading)} Min. Lesezeit · Tippe auf ein Wort für die Bedeutung</Text>
      {reading.absaetze.length ? reading.absaetze.map((segments, p) => paragraph(segments, p)) : <Text maxFontSizeMultiplier={1.6}>Dieser Text ist noch leer.</Text>}
      {/* Marks where the text ends, for the "read" check. */}
      <View onLayout={e => { geometry.current.textBottom = e.nativeEvent.layout.y; check(); }} />
      {questions.length > 0 && !questionsOpen && <Pressable accessibilityRole="button" onPress={() => setQuestionsOpen(true)} style={styles.retry}><Text maxFontSizeMultiplier={1.6} style={styles.retryText}>Fragen beantworten</Text></Pressable>}
      {questions.length > 0 && questionsOpen && <View style={styles.quiz}>
        <Text maxFontSizeMultiplier={1.6} accessibilityRole="header" style={styles.quizTitle}>Hast du alles verstanden?</Text>
        <Text maxFontSizeMultiplier={1.6} style={styles.quizHint}>Drei Fragen zum Text. Du hast pro Frage einen Versuch und siehst sofort, ob die Antwort stimmt.</Text>
        {questions.map((question, qi) => {
          const chosen = answers[qi];
          const locked = chosen !== null && chosen !== undefined;
          return <View key={qi} style={styles.question}>
            {paragraph(question.q, `q${qi}`, false, styles.questionText)}
            {question.o.map((option, oi) => {
              const right = locked && oi === question.c;
              const wrong = locked && oi === chosen && oi !== question.c;
              return <Pressable key={oi} disabled={locked} onPress={() => choose(qi, oi)} accessibilityRole="button"
                accessibilityState={{ disabled: locked, selected: oi === chosen }}
                accessibilityLabel={`${join(option)}${right ? ', richtige Antwort' : ''}${wrong ? ', falsch' : ''}`}
                style={({ pressed }) => [styles.option, right && styles.optionRight, wrong && styles.optionWrong, pressed && { opacity: 0.7 }]}>
                <Text maxFontSizeMultiplier={1.6} style={[styles.optionText, right && { color: colors.right }, wrong && { color: colors.news }]}>{join(option)}</Text>
                {oi === chosen && reward?.question === qi && <Reward key={reward.serial} text={reward.text} />}
                {right && <Icon name="check" color={colors.right} size={16} />}
                {wrong && <Icon name="close" color={colors.news} size={14} />}
              </Pressable>;
            })}
          </View>;
        })}
        {answered === questions.length && <View accessibilityLiveRegion="polite" style={styles.result}>
          <Text maxFontSizeMultiplier={1.6} style={styles.resultText}><Text style={{ fontWeight: '700' }}>{rightCount} von {questions.length} richtig.</Text> {resultText}</Text>
          {rightCount < questions.length && <Pressable accessibilityRole="button" onPress={() => update(p => resetAnswers(p, topic.id, level))} style={({ pressed }) => [styles.retry, pressed && { opacity: 0.7 }]}>
            <Text maxFontSizeMultiplier={1.6} style={styles.retryText}>Nochmal</Text></Pressable>}
        </View>}
      </View>}
      </Pressable>
    </ScrollView>
    {source && <AudioBar key={`${topic.id}-${level}`} source={source} onProgress={onProgress} onHeight={setAudioHeight} title={join(reading.titel)} level={level} onFirstPlay={() => { if (source.remote) feed.cacheAudio(source); }} bottom={insets.bottom} />}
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
          <Text accessibilityLiveRegion="polite" maxFontSizeMultiplier={1.6} style={[styles.translation, translationStyle(language)]}>{selection.entry[language]}</Text>
          <Text maxFontSizeMultiplier={1.6} style={styles.language}>{languageNames[language]} · Sprache in den Einstellungen ändern</Text>
          <View style={styles.context}><Text maxFontSizeMultiplier={1.6} style={styles.contextLabel}>IM TEXT</Text><Text maxFontSizeMultiplier={1.6} style={styles.sentence}>{selection.sentence}</Text></View>
          <Pressable accessibilityRole="button" accessibilityState={{ selected: isSaved }} onPress={() => update(p => saveSelection(p, selection))} style={styles.save}>
            <Icon name={isSaved ? 'saved' : 'words'} color="white" size={18} /><Text maxFontSizeMultiplier={1.6} style={styles.saveText}>{isSaved && saved.find(w => w.lemma === selection.entry.lemma)?.sentence ? 'Gespeichert' : 'Wort speichern'}</Text>
          </Pressable>
        </>}
      </BottomSheetScrollView>
    </BottomSheet>
  </View>;
}
const styles = StyleSheet.create({
  quiz: { marginTop: 8, paddingTop: 24, borderTopWidth: 1, borderColor: colors.border, gap: 6 },
  quizTitle: { fontFamily: serif, fontSize: 24, fontWeight: '700', color: colors.text }, quizHint: { fontSize: 14, lineHeight: 20, color: colors.muted, marginBottom: 10 },
  question: { marginTop: 14, gap: 8 }, questionText: { fontFamily: serif, fontSize: 19, lineHeight: 27, color: colors.text, marginBottom: 2 },
  option: { minWidth: 44, minHeight: 48, borderWidth: 1, borderColor: colors.border, borderRadius: 12, paddingHorizontal: 16, paddingVertical: 12, flexDirection: 'row', alignItems: 'center', gap: 10 },
  optionRight: { borderColor: colors.right, backgroundColor: colors.rightFill }, optionWrong: { borderColor: colors.news, backgroundColor: colors.wrongFill },
  optionText: { flex: 1, fontSize: 16, lineHeight: 22, color: colors.text },
  result: { marginTop: 18, padding: 16, borderRadius: 12, backgroundColor: colors.context, gap: 12 }, resultText: { fontSize: 15, lineHeight: 22, color: colors.text },
  retry: { alignSelf: 'flex-start', minWidth: 44, minHeight: 44, paddingHorizontal: 20, borderRadius: 22, backgroundColor: colors.accent, justifyContent: 'center' }, retryText: { color: 'white', fontSize: 15, fontWeight: '600' },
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
  save: { minWidth: 44, minHeight: 52, borderRadius: 26, backgroundColor: colors.accent, flexDirection: 'row', justifyContent: 'center', alignItems: 'center', gap: 10, marginTop: 20, paddingVertical: 12, paddingHorizontal: 16 }, saveText: { color: 'white', fontSize: 16, fontWeight: '600' }, error: { color: colors.error, marginBottom: 12 },
});
