import { useState, type ReactNode } from 'react';
import { Modal, Pressable, ScrollView, StyleSheet, Text, View } from 'react-native';
import { useSafeAreaInsets } from 'react-native-safe-area-context';
import { levels, sizeNames, isRead, isDone } from './model';
import { usePreferences } from './preferences';
import { colors, serif } from './theme';
import { Icon } from './Icon';
export const languageNames = { en: 'English', tr: 'Türkçe', sq: 'Shqip', uk: 'Українська', ar: 'العربية', fa: 'فارسی' };
export const sizeLabels = { small: 'Klein', medium: 'Mittel', large: 'Groß' };
export function ChoiceSheet({ title, visible, close, children }: { title: string; visible: boolean; close: () => void; children: ReactNode }) {
  const insets = useSafeAreaInsets();
  return <Modal visible={visible} transparent animationType="slide" onRequestClose={close}>
    <View style={styles.overlay}><Pressable accessibilityRole="button" accessibilityLabel="Schließen" style={StyleSheet.absoluteFill} onPress={close} />
      <View accessibilityViewIsModal style={[styles.sheet, { paddingBottom: Math.max(insets.bottom, 24) }]}>
        <View style={styles.heading}><Text maxFontSizeMultiplier={1.6} style={styles.title}>{title}</Text><Pressable accessibilityRole="button" accessibilityLabel="Schließen" style={styles.touch} onPress={close}><Icon name="close" /></Pressable></View>
        <ScrollView>{children}</ScrollView>
      </View>
    </View>
  </Modal>;
}
export function Choice({ label, selected, onPress }: { label: string; selected: boolean; onPress: () => void }) {
  return <Pressable accessibilityRole="button" accessibilityState={{ selected }} onPress={onPress} style={styles.choice}>
    <Text maxFontSizeMultiplier={1.6} style={[styles.choiceText, selected && { color: colors.accent, fontWeight: '600' }]}>{label}</Text>{selected && <Icon name="check" color={colors.accent} />}
  </Pressable>;
}
// With `topicId` (in the reader), levels already read show a mark.
export function LevelPicker({ outlined = false, topicId }: { outlined?: boolean; topicId?: string }) {
  const { value, update } = usePreferences();
  const [open, setOpen] = useState(false);
  return <><Pressable accessibilityRole="button" accessibilityLabel={`Niveau wählen, aktuell ${value.level}`} style={styles.touch} onPress={() => setOpen(true)}>
    <Text maxFontSizeMultiplier={1.6} style={[styles.pill, outlined && styles.outlined]}>{value.level} ▾</Text>
  </Pressable><ChoiceSheet title="Dein Niveau" visible={open} close={() => setOpen(false)}>{levels.map(level => <Choice key={level} label={!topicId ? level : isDone(value, topicId, level) ? `${level}  ·  ✓ geschafft` : isRead(value, topicId, level) ? `${level}  ·  ✓ gelesen` : level} selected={level === value.level} onPress={() => { update(p => ({ ...p, level })); setOpen(false); }} />)}</ChoiceSheet></>;
}
export function SizePicker() {
  const { value, update } = usePreferences();
  const [open, setOpen] = useState(false);
  return <><Pressable accessibilityRole="button" accessibilityLabel="Textgröße wählen" style={styles.touch} onPress={() => setOpen(true)}><Text maxFontSizeMultiplier={1.6} style={{ fontFamily: serif, fontSize: 20, color: colors.text }}>Aa</Text></Pressable>
    <ChoiceSheet title="Textgröße" visible={open} close={() => setOpen(false)}>{sizeNames.map(textSize => <Choice key={textSize} label={sizeLabels[textSize]} selected={value.textSize === textSize} onPress={() => { update(p => ({ ...p, textSize })); setOpen(false); }} />)}</ChoiceSheet></>;
}
export const styles = StyleSheet.create({
  touch: { minWidth: 44, minHeight: 44, justifyContent: 'center', alignItems: 'center' },
  pill: { backgroundColor: colors.accent, color: 'white', paddingHorizontal: 14, paddingVertical: 8, borderRadius: 20, fontWeight: '700', fontSize: 15, overflow: 'hidden' },
  outlined: { backgroundColor: 'white', color: colors.accent, borderWidth: 1.5, borderColor: colors.accent, fontSize: 14, paddingVertical: 5 },
  overlay: { flex: 1, backgroundColor: '#00000033', justifyContent: 'flex-end' },
  sheet: { backgroundColor: colors.surface, borderTopLeftRadius: 22, borderTopRightRadius: 22, padding: 24, maxHeight: '80%' },
  heading: { flexDirection: 'row', justifyContent: 'space-between', alignItems: 'center', marginBottom: 12 }, title: { fontFamily: serif, fontSize: 28, color: colors.text, flex: 1 },
  choice: { minWidth: 44, minHeight: 52, paddingVertical: 12, flexDirection: 'row', justifyContent: 'space-between', alignItems: 'center', borderBottomWidth: StyleSheet.hairlineWidth, borderColor: colors.border, gap: 12 },
  choiceText: { fontSize: 17, color: colors.text, flex: 1 },
});
