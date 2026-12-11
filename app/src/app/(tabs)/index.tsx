import { useState } from 'react';
import { router } from 'expo-router';
import { FlatList, Image, Pressable, ScrollView, StyleSheet, Text, View, type ImageSourcePropType } from 'react-native';
import { useSafeAreaInsets } from 'react-native-safe-area-context';
import index from '../../../feed-sample/v1/index.json';
import { topics } from '../../data/topics';
import { audio } from '../../data/audio';
import { usePreferences } from '../../reader/preferences';
import { colors, serif } from '../../reader/theme';
import { filterTopics, join, readingMinutes, type Topic } from '../../reader/model';
import { Choice, ChoiceSheet, LevelPicker } from '../../reader/Controls';
import { Icon, type IconName } from '../../reader/Icon';
const labels = ['Ämter', 'Unterwegs', 'Arbeit', 'Feste', 'Sport', 'Wissen', 'Wohnen', 'Gesundheit', 'Familie'];
const icons: IconName[] = ['office', 'train', 'work', 'star', 'sport', 'nature', 'home', 'health', 'family'];
function TopicCard({ topic, featured, image }: { topic: Topic; featured: boolean; image?: ImageSourcePropType }) {
  const { value } = usePreferences();
  const reading = topic.levels[value.level];
  return <Pressable accessibilityRole="button" onPress={() => router.push({ pathname: '/topic/[id]', params: { id: topic.id } })} style={({ pressed }) => [styles.card, !featured && styles.row, pressed && { opacity: 0.65 }]}>
    {featured && image && <Image source={image} style={styles.heroImage} />}
    <View style={styles.cardText}><Text maxFontSizeMultiplier={1.6} style={styles.eyebrow}>{topic.bereich}</Text>
      <Text maxFontSizeMultiplier={1.6} style={featured ? styles.headline : styles.rowTitle}>{join(reading.titel)}</Text>
      {featured && <Text maxFontSizeMultiplier={1.6} style={styles.subtitle}>{topic.untertitel}</Text>}
      <Text maxFontSizeMultiplier={1.6} style={styles.meta}>{readingMinutes(reading)} Min. · {audio[`${topic.id}-${value.level}`] ? 'Lesen und hören' : 'Lesen'}</Text>
    </View>{!featured && image && <Image source={image} style={styles.thumbnail} />}
  </Pressable>;
}
export default function Home() {
  const { value, update } = usePreferences();
  const [area, setArea] = useState<string | null>(null);
  const [edit, setEdit] = useState(false);
  const insets = useSafeAreaInsets();
  const filtered = filterTopics(topics, area, value.followedAreas);
  return <View style={{ flex: 1, paddingTop: insets.top }}>
    <View style={styles.header}><Text maxFontSizeMultiplier={1.6} style={styles.title}>Lesen</Text><LevelPicker /></View>
    <FlatList data={filtered} keyExtractor={topic => topic.id} contentContainerStyle={{ paddingBottom: 130 + insets.bottom }}
      ListHeaderComponent={<>
        <ScrollView horizontal showsHorizontalScrollIndicator={false} contentContainerStyle={styles.areas}>
          {[null, ...index.areas].map((item, i) => <Pressable key={item ?? 'personal'} accessibilityRole="button" accessibilityState={{ selected: area === item }} accessibilityLabel={item ?? 'Für dich'} onPress={() => setArea(item)} style={styles.area}>
            <View style={[styles.circle, area === item && { backgroundColor: colors.accent }]}><Icon name={i === 0 ? 'personal' : icons[i - 1]} color={area === item ? 'white' : colors.text} size={24} /></View>
            <Text maxFontSizeMultiplier={1.6} style={[styles.areaLabel, area === item && { fontWeight: '700' }]}>{i === 0 ? 'Für dich' : labels[i - 1]}</Text>
          </Pressable>)}
        </ScrollView>
        <View style={styles.filterHeading}><Text maxFontSizeMultiplier={1.6} style={styles.filterTitle}>{area ?? 'Für dich'}</Text><Pressable accessibilityRole="button" onPress={() => setEdit(true)} style={styles.edit}><Text maxFontSizeMultiplier={1.6} style={styles.editText}>Bearbeiten</Text></Pressable></View>
        <View style={{ height: 8, backgroundColor: colors.fill }} />
      </>}
      ListEmptyComponent={<View style={styles.empty}><Text maxFontSizeMultiplier={1.6} style={styles.subtitle}>Für diese Auswahl gibt es in der Leseprobe noch keine Texte.</Text><Text maxFontSizeMultiplier={1.6} style={styles.meta}>Wähle einen anderen Bereich oder ändere deine Auswahl unter „Bearbeiten“.</Text></View>}
      renderItem={({ item, index: position }) => <TopicCard topic={item} featured={position === 0} />} />
    <ChoiceSheet title="Deine Bereiche" visible={edit} close={() => setEdit(false)}>
      <Text maxFontSizeMultiplier={1.6} style={styles.subtitle}>„Für dich“ zeigt die Bereiche, denen du folgst. Ohne Auswahl siehst du alle Themen.</Text>
      {index.areas.map(item => <Choice key={item} label={item} selected={value.followedAreas.includes(item)} onPress={() => update(p => ({ ...p, followedAreas: p.followedAreas.includes(item) ? p.followedAreas.filter(a => a !== item) : [...p.followedAreas, item] }))} />)}
    </ChoiceSheet>
  </View>;
}
const styles = StyleSheet.create({
  header: { flexDirection: 'row', alignItems: 'center', justifyContent: 'space-between', paddingHorizontal: 20, paddingTop: 6, paddingBottom: 6 }, title: { fontFamily: serif, fontSize: 34, fontWeight: '800', letterSpacing: -0.8, color: colors.text },
  areas: { paddingHorizontal: 20, paddingTop: 8, paddingBottom: 12, gap: 14 }, area: { alignItems: 'center', gap: 7, minWidth: 62, maxWidth: 100 }, circle: { width: 58, height: 58, borderRadius: 29, backgroundColor: colors.fill, alignItems: 'center', justifyContent: 'center' }, areaLabel: { fontSize: 12, color: colors.text, textAlign: 'center' },
  filterHeading: { paddingHorizontal: 20, flexDirection: 'row', alignItems: 'center', justifyContent: 'space-between' }, filterTitle: { fontSize: 13, fontWeight: '600', color: colors.muted }, edit: { minHeight: 44, justifyContent: 'center' }, editText: { color: colors.accent, fontSize: 13 },
  card: { borderBottomWidth: 1, borderColor: colors.border }, row: { flexDirection: 'row', paddingRight: 20, alignItems: 'center', gap: 14 }, cardText: { paddingHorizontal: 20, paddingVertical: 18, gap: 8, flex: 1 },
  eyebrow: { fontSize: 11, letterSpacing: 0.6, fontWeight: '700', textTransform: 'uppercase', color: colors.accent }, headline: { fontFamily: serif, fontSize: 27, lineHeight: 32, letterSpacing: -0.4, color: colors.text }, rowTitle: { fontFamily: serif, fontSize: 21, lineHeight: 26, letterSpacing: -0.2, color: colors.text },
  subtitle: { color: colors.muted, fontSize: 16, lineHeight: 22 }, meta: { color: colors.muted, fontSize: 13, lineHeight: 20 }, empty: { padding: 24, gap: 12 }, heroImage: { width: '100%', height: 220 }, thumbnail: { width: 104, height: 78 },
});
