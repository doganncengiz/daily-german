import { useState } from 'react';
import { Pressable, ScrollView, StyleSheet, Text, View } from 'react-native';
import { useSafeAreaInsets } from 'react-native-safe-area-context';
import { Choice, ChoiceSheet, languageNames, sizeLabels } from '../../reader/Controls';
import { Icon } from '../../reader/Icon';
import { languages, levels, sizeNames } from '../../reader/model';
import { usePreferences } from '../../reader/preferences';
import { colors, serif } from '../../reader/theme';

type Open = 'language' | 'level' | 'size' | null;

// One compact row per setting; tapping it opens the same sheet the level pill uses.
function Row({ label, value, onPress, last = false }: { label: string; value: string; onPress: () => void; last?: boolean }) {
  return <Pressable accessibilityRole="button" accessibilityLabel={`${label}: ${value}. Ändern`} onPress={onPress}
    style={({ pressed }) => [styles.row, !last && styles.divider, pressed && { backgroundColor: colors.fill }]}>
    <Text maxFontSizeMultiplier={1.6} style={styles.label}>{label}</Text>
    <Text maxFontSizeMultiplier={1.6} style={styles.value}>{value}</Text>
    <Icon name="chevron" color={colors.muted} size={16} />
  </Pressable>;
}

export default function Settings() {
  const { value, update, error } = usePreferences();
  const insets = useSafeAreaInsets();
  const [open, setOpen] = useState<Open>(null);
  const close = () => setOpen(null);
  return <ScrollView contentContainerStyle={[styles.page, { paddingTop: insets.top + 16, paddingBottom: insets.bottom + 140 }]}>
    <Text maxFontSizeMultiplier={1.6} style={styles.title}>Einstellungen</Text>
    {error && <Text accessibilityRole="alert" style={{ color: colors.error, marginBottom: 16 }}>{error}</Text>}
    <View style={styles.group}>
      <Row label="Übersetzung" value={languageNames[value.language]} onPress={() => setOpen('language')} />
      <Row label="Niveau" value={value.level} onPress={() => setOpen('level')} />
      <Row label="Textgröße" value={sizeLabels[value.textSize]} onPress={() => setOpen('size')} last />
    </View>
    <ChoiceSheet title="Übersetzung" visible={open === 'language'} close={close}>
      {languages.map(language => <Choice key={language} label={languageNames[language]} selected={value.language === language} onPress={() => { update(p => ({ ...p, language })); close(); }} />)}
    </ChoiceSheet>
    <ChoiceSheet title="Dein Niveau" visible={open === 'level'} close={close}>
      {levels.map(level => <Choice key={level} label={level} selected={value.level === level} onPress={() => { update(p => ({ ...p, level })); close(); }} />)}
    </ChoiceSheet>
    <ChoiceSheet title="Textgröße" visible={open === 'size'} close={close}>
      {sizeNames.map(textSize => <Choice key={textSize} label={sizeLabels[textSize]} selected={value.textSize === textSize} onPress={() => { update(p => ({ ...p, textSize })); close(); }} />)}
    </ChoiceSheet>
  </ScrollView>;
}

const styles = StyleSheet.create({
  page: { paddingHorizontal: 20 },
  title: { fontFamily: serif, fontSize: 34, fontWeight: '700', color: colors.text, marginBottom: 24 },
  group: { backgroundColor: colors.surface, borderRadius: 14, borderWidth: StyleSheet.hairlineWidth, borderColor: colors.border, overflow: 'hidden' },
  row: { minWidth: 44, minHeight: 52, paddingHorizontal: 16, flexDirection: 'row', alignItems: 'center', gap: 8 },
  divider: { borderBottomWidth: StyleSheet.hairlineWidth, borderColor: colors.border },
  label: { flex: 1, fontSize: 17, color: colors.text },
  value: { fontSize: 17, color: colors.muted },
});
