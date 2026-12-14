// Flashcards (step 7): German on the front; translation and the saved sentence on the back.
// "Nochmal" sends the card to the end of this session; "Gewusst" schedules it (model.review).
import { useRef, useState } from 'react';
import { router } from 'expo-router';
import { Pressable, ScrollView, StyleSheet, Text, View } from 'react-native';
import * as Haptics from 'expo-haptics';
import { useSafeAreaInsets } from 'react-native-safe-area-context';
import { dueWords, localDay, awardFlashcard, remainingQueue, translationStyle } from '../reader/model';
import { usePreferences } from '../reader/preferences';
import { languageNames } from '../reader/Controls';
import { Reward } from '../reader/Reward';
import { colors, serif } from '../reader/theme';

export default function Practice() {
  const { ready } = usePreferences();
  if (!ready) return <View style={styles.center}><Text>Wörter werden geladen …</Text></View>;
  return <Session />;
}
function Session() {
  const { value, update, error } = usePreferences();
  const insets = useSafeAreaInsets();
  // The session is fixed when the screen opens; ratings change the schedule, not the queue's members.
  const [queue, setQueue] = useState(() => dueWords(value.saved, localDay()).map(w => w.lemma));
  const [total] = useState(queue.length);
  const [reward, setReward] = useState(0);
  const [known, setKnown] = useState(0);
  const [flipped, setFlipped] = useState(false);
  const available = remainingQueue(queue, value.saved);
  const word = value.saved.find(w => w.lemma === available[0]);
  const revealed = useRef<string | null>(null);
  const previous = useRef(word?.lemma);
  if (previous.current !== word?.lemma) {
    previous.current = word?.lemma; revealed.current = null;
    if (flipped) setFlipped(false);
  }

  function rate(gotIt: boolean) {
    if (!word || !flipped || revealed.current !== word.lemma) return;
    revealed.current = null;
    const today = localDay();
    if (gotIt && word.rewarded !== today) setReward(n => n + 1);
    update(p => awardFlashcard(p, word.lemma, gotIt, today));
    void Haptics.selectionAsync().catch(() => {});
    setFlipped(false);
    setQueue(gotIt ? available.slice(1) : [...available.slice(1), available[0]]);
    if (gotIt) setKnown(k => k + 1);
  }

  if (!word) {
    return <View style={[styles.center, { paddingBottom: insets.bottom + 24 }]}>
      {reward > 0 && <Reward key={reward} text="+2" />}
      <Text maxFontSizeMultiplier={1.6} accessibilityRole="header" style={styles.doneTitle}>{total ? 'Fertig für heute!' : 'Heute ist nichts fällig.'}</Text>
      <Text maxFontSizeMultiplier={1.6} style={styles.doneText}>{total ? `Du hast ${known} ${known === 1 ? 'Wort' : 'Wörter'} wiederholt. Gewusste Wörter kommen in ein paar Tagen wieder.` : 'Speichere beim Lesen neue Wörter oder komm morgen wieder.'}</Text>
      <Pressable accessibilityRole="button" onPress={() => router.back()} style={({ pressed }) => [styles.primary, pressed && { opacity: 0.7 }]}>
        <Text maxFontSizeMultiplier={1.6} style={styles.primaryText}>Zurück zu den Wörtern</Text></Pressable>
    </View>;
  }

  return <View style={[styles.screen, { paddingBottom: insets.bottom + 16 }]}>
    {reward > 0 && <Reward key={reward} text="+2" />}
    {error && <Text maxFontSizeMultiplier={1.6} accessibilityRole="alert" style={styles.error}>{error}</Text>}
    <Text maxFontSizeMultiplier={1.6} style={styles.count}>{known + 1 > total ? total : known + 1} / {total}</Text>
    <Pressable accessibilityRole="button" accessibilityLabel={flipped ? `${word.lemma}: ${word.translations?.[value.language] ?? ''}` : `${word.lemma}. Tippen zum Umdrehen`}
      onPress={() => { revealed.current = flipped ? null : word.lemma; setFlipped(f => !f); }} style={styles.card}>
      <ScrollView contentContainerStyle={styles.cardInner}>
        <Text maxFontSizeMultiplier={1.6} style={styles.lemma}>{word.lemma}</Text>
        {!flipped ? <Text maxFontSizeMultiplier={1.6} style={styles.hint}>Tippen zum Umdrehen</Text> : <>
          <Text maxFontSizeMultiplier={1.6} style={[styles.translation, translationStyle(word.translations ? value.language : 'en', 'center')]}>
            {word.translations?.[value.language] ?? 'Übersetzung noch nicht gespeichert.'}</Text>
          <Text maxFontSizeMultiplier={1.6} style={styles.language}>{languageNames[value.language]}</Text>
          {!!word.sentence && <View style={styles.context}>
            <Text maxFontSizeMultiplier={1.6} style={styles.contextLabel}>IM TEXT</Text>
            <Text maxFontSizeMultiplier={1.6} style={styles.sentence}>{word.sentence}</Text>
          </View>}
        </>}
      </ScrollView>
    </Pressable>
    {flipped ? <View style={styles.buttons}>
      <Pressable accessibilityRole="button" onPress={() => rate(false)} style={({ pressed }) => [styles.secondary, pressed && { opacity: 0.7 }]}>
        <Text maxFontSizeMultiplier={1.6} style={styles.secondaryText}>Nochmal</Text></Pressable>
      <Pressable accessibilityRole="button" onPress={() => rate(true)} style={({ pressed }) => [styles.primary, { flex: 1 }, pressed && { opacity: 0.7 }]}>
        <Text maxFontSizeMultiplier={1.6} style={styles.primaryText}>Gewusst</Text></Pressable>
    </View> : <Text maxFontSizeMultiplier={1.6} style={styles.ask}>Weißt du, was das Wort bedeutet?</Text>}
  </View>;
}

const styles = StyleSheet.create({
  screen: { flex: 1, backgroundColor: colors.background, paddingHorizontal: 20, paddingTop: 12, gap: 16 },
  center: { flex: 1, backgroundColor: colors.background, alignItems: 'center', justifyContent: 'center', paddingHorizontal: 32, gap: 16 },
  error: { color: colors.error, fontSize: 14, textAlign: 'center' },
  count: { textAlign: 'center', color: colors.muted, fontSize: 14, fontVariant: ['tabular-nums'] },
  card: { flex: 1, minHeight: 44, minWidth: 44, borderRadius: 20, borderWidth: 1, borderColor: colors.border, backgroundColor: colors.surface, shadowColor: '#000', shadowOpacity: 0.06, shadowRadius: 12, shadowOffset: { width: 0, height: 4 }, elevation: 2 },
  cardInner: { flexGrow: 1, alignItems: 'center', justifyContent: 'center', padding: 24, gap: 14 },
  lemma: { fontFamily: serif, fontSize: 40, lineHeight: 48, color: colors.text, textAlign: 'center' },
  hint: { color: colors.muted, fontSize: 14 },
  translation: { fontSize: 26, lineHeight: 32, fontWeight: '600', color: colors.text, alignSelf: 'stretch' },
  language: { fontSize: 12, color: colors.muted },
  context: { alignSelf: 'stretch', marginTop: 8, padding: 16, borderRadius: 12, backgroundColor: colors.context, gap: 4 },
  contextLabel: { fontSize: 11, fontWeight: '700', letterSpacing: 0.6, color: colors.muted },
  sentence: { fontFamily: serif, fontSize: 18, lineHeight: 26, color: colors.text },
  ask: { textAlign: 'center', color: colors.muted, fontSize: 15, minHeight: 52, textAlignVertical: 'center', paddingTop: 14 },
  buttons: { flexDirection: 'row', gap: 12 },
  primary: { minWidth: 44, minHeight: 52, borderRadius: 26, backgroundColor: colors.accent, alignItems: 'center', justifyContent: 'center', paddingHorizontal: 24 },
  primaryText: { color: 'white', fontSize: 17, fontWeight: '600' },
  secondary: { flex: 1, minWidth: 44, minHeight: 52, borderRadius: 26, borderWidth: 1, borderColor: colors.accent, alignItems: 'center', justifyContent: 'center' },
  secondaryText: { color: colors.accent, fontSize: 17, fontWeight: '600' },
  doneTitle: { fontFamily: serif, fontSize: 28, fontWeight: '700', color: colors.text, textAlign: 'center' },
  doneText: { fontSize: 16, lineHeight: 23, color: colors.muted, textAlign: 'center' },
});
