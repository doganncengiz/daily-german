import { FlatList, StyleSheet, Text, View } from 'react-native';
import { useSafeAreaInsets } from 'react-native-safe-area-context';
import { usePreferences } from '../../reader/preferences';
import { colors, serif } from '../../reader/theme';
export default function Words() {
  const { value } = usePreferences();
  const insets = useSafeAreaInsets();
  const rtl = value.language === 'ar' || value.language === 'fa';
  return <FlatList data={value.saved} keyExtractor={word => word.lemma} contentContainerStyle={{ paddingTop: insets.top + 16, paddingBottom: insets.bottom + 140, paddingHorizontal: 24 }}
    ListHeaderComponent={<Text maxFontSizeMultiplier={1.6} style={styles.title}>Wörter</Text>}
    ListEmptyComponent={<Text maxFontSizeMultiplier={1.6} style={styles.empty}>Deine Wörter warten hier auf dich. Tippe beim Lesen auf ein Wort und wähle „Wort speichern“.</Text>}
    renderItem={({ item }) => <View style={styles.row}>
      <Text maxFontSizeMultiplier={1.6} style={styles.lemma}>{item.lemma}</Text>
      <Text maxFontSizeMultiplier={1.6} style={[styles.translation, { writingDirection: rtl ? 'rtl' : 'ltr', textAlign: rtl ? 'right' : 'left' }]}>{item.translations?.[value.language] ?? 'Übersetzung noch nicht gespeichert.'}</Text>
      {item.sentence ? <View style={styles.context}><Text maxFontSizeMultiplier={1.6} style={styles.label}>IM TEXT</Text><Text maxFontSizeMultiplier={1.6} style={styles.sentence}>{item.sentence}</Text></View> : <Text maxFontSizeMultiplier={1.6} style={styles.legacy}>Früher gespeichert, noch ohne Textstelle. Zum Ergänzen im Text erneut speichern.</Text>}
    </View>} />;
}
const styles = StyleSheet.create({ title: { fontFamily: serif, fontSize: 34, fontWeight: '800', color: colors.text, marginBottom: 24 }, empty: { color: colors.muted, fontSize: 17, lineHeight: 26 }, row: { paddingVertical: 20, borderBottomWidth: 1, borderColor: colors.border, gap: 10 }, lemma: { fontFamily: serif, fontSize: 27, color: colors.text }, translation: { fontSize: 20, color: colors.text }, context: { backgroundColor: colors.context, borderRadius: 12, padding: 16, gap: 6 }, label: { fontSize: 11, letterSpacing: 0.6, fontWeight: '700', color: colors.muted }, sentence: { fontFamily: serif, fontSize: 18, lineHeight: 26, color: colors.text }, legacy: { color: colors.muted, fontSize: 13, lineHeight: 20 } });
