import { router } from 'expo-router';
import { Alert, FlatList, Pressable, StyleSheet, Text, View } from 'react-native';
import { dueWords, localDay, removeSavedWord, translationStyle } from '../../reader/model';
import { useSafeAreaInsets } from 'react-native-safe-area-context';
import { usePreferences } from '../../reader/preferences';
import { colors, serif } from '../../reader/theme';
export default function Words() {
  const { value, update, ready, error } = usePreferences();
  const insets = useSafeAreaInsets();
  const remove = (lemma: string) => Alert.alert(`„${lemma}“ entfernen?`, undefined, [
    { text: 'Abbrechen', style: 'cancel' },
    { text: 'Entfernen', style: 'destructive', onPress: () => update(p => removeSavedWord(p, lemma)) },
  ]);
  if (!ready) return <View style={{ padding: 24 }}><Text>Wörter werden geladen …</Text></View>;
  const due = dueWords(value.saved, localDay()).length;
  return <FlatList data={value.saved} keyExtractor={word => word.lemma} contentContainerStyle={{ paddingTop: insets.top + 16, paddingBottom: insets.bottom + 140, paddingHorizontal: 24 }}
    ListHeaderComponent={<>
      <Text maxFontSizeMultiplier={1.6} style={styles.title}>Wörter</Text>
      {error && <Text accessibilityRole="alert" style={{ color: colors.error }}>{error}</Text>}
      {value.saved.length > 0 && <View style={styles.practice}>
        <Text maxFontSizeMultiplier={1.6} style={styles.practiceTitle}>{due ? `${due} ${due === 1 ? 'Wort' : 'Wörter'} heute fällig` : 'Alles wiederholt'}</Text>
        <Text maxFontSizeMultiplier={1.6} style={styles.practiceText}>{due ? 'Wiederhole sie mit Karteikarten.' : 'Morgen kommen Wörter wieder. Neue Wörter speicherst du beim Lesen.'}</Text>
        {due > 0 && <Pressable accessibilityRole="button" onPress={() => router.push('/practice')} style={({ pressed }) => [styles.practiceButton, pressed && { opacity: 0.7 }]}>
          <Text maxFontSizeMultiplier={1.6} style={styles.practiceButtonText}>Üben</Text></Pressable>}
      </View>}
    </>}
    ListEmptyComponent={<Text maxFontSizeMultiplier={1.6} style={styles.empty}>Deine Wörter warten hier auf dich. Tippe beim Lesen auf ein Wort und wähle „Wort speichern“.</Text>}
    renderItem={({ item }) => <Pressable style={styles.row} onLongPress={() => remove(item.lemma)}
      accessible accessibilityRole="button" accessibilityLabel={`${item.lemma}. ${item.translations?.[value.language] ?? ''}. ${item.sentence}`}
      accessibilityHint="Zum Entfernen gedrückt halten oder die Aktion Entfernen wählen."
      accessibilityActions={[{ name: 'remove', label: 'Entfernen' }]}
      onAccessibilityAction={event => { if (event.nativeEvent.actionName === 'remove') remove(item.lemma); }}>
      <Text maxFontSizeMultiplier={1.6} style={styles.lemma}>{item.lemma}</Text>
      <Text maxFontSizeMultiplier={1.6} style={[styles.translation, translationStyle(item.translations ? value.language : 'en')]}>{item.translations?.[value.language] ?? 'Übersetzung noch nicht gespeichert.'}</Text>
      {item.sentence ? <View style={styles.context}><Text maxFontSizeMultiplier={1.6} style={styles.label}>IM TEXT</Text><Text maxFontSizeMultiplier={1.6} style={styles.sentence}>{item.sentence}</Text></View> : <Text maxFontSizeMultiplier={1.6} style={styles.legacy}>Früher gespeichert, noch ohne Textstelle. Zum Ergänzen im Text erneut speichern.</Text>}
    </Pressable>} />;
}
const styles = StyleSheet.create({ practice: { backgroundColor: colors.context, borderRadius: 16, padding: 18, gap: 6, marginBottom: 8 }, practiceTitle: { fontFamily: serif, fontSize: 22, fontWeight: '700', color: colors.text }, practiceText: { fontSize: 15, lineHeight: 21, color: colors.muted }, practiceButton: { alignSelf: 'flex-start', marginTop: 8, minWidth: 44, minHeight: 44, paddingHorizontal: 26, borderRadius: 22, backgroundColor: colors.accent, justifyContent: 'center' }, practiceButtonText: { color: 'white', fontSize: 16, fontWeight: '600' }, title: { fontFamily: serif, fontSize: 34, fontWeight: '800', color: colors.text, marginBottom: 24 }, empty: { color: colors.muted, fontSize: 17, lineHeight: 26 }, row: { minWidth: 44, minHeight: 44, paddingVertical: 20, borderBottomWidth: 1, borderColor: colors.border, gap: 10 }, lemma: { fontFamily: serif, fontSize: 27, color: colors.text }, translation: { fontSize: 20, color: colors.text }, context: { backgroundColor: colors.context, borderRadius: 12, padding: 16, gap: 6 }, label: { fontSize: 11, letterSpacing: 0.6, fontWeight: '700', color: colors.muted }, sentence: { fontFamily: serif, fontSize: 18, lineHeight: 26, color: colors.text }, legacy: { color: colors.muted, fontSize: 13, lineHeight: 20 } });
