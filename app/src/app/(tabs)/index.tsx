import { useState } from 'react';
import { router } from 'expo-router';
import { ActivityIndicator, FlatList, Pressable, RefreshControl, ScrollView, StyleSheet, Text, View, useWindowDimensions } from 'react-native';
import { useSafeAreaInsets } from 'react-native-safe-area-context';
import { useFeed } from '../../feed/FeedProvider';
import type { IndexRow, TopicImage } from '../../feed/sync';
import { usePreferences } from '../../reader/preferences';
import { colors, serif } from '../../reader/theme';
import { filterTopics, isDone, isNew, isRead } from '../../reader/model';
import { Choice, ChoiceSheet, LevelPicker } from '../../reader/Controls';
import { TopicPhoto, useReducedMotion } from '../../reader/TopicPhoto';
import { PointsChip } from '../../reader/PointsChip';
import { Icon, type IconName } from '../../reader/Icon';
// Short label and icon per feed area, by name; an unknown new area still shows with its own name.
const areaLook: Record<string, { label: string; icon: IconName }> = {
  'Ämter und Papiere': { label: 'Ämter', icon: 'office' }, 'Unterwegs': { label: 'Unterwegs', icon: 'train' },
  'Arbeit und Geld': { label: 'Arbeit', icon: 'work' }, 'Feste und Bräuche': { label: 'Feste', icon: 'star' },
  'Freizeit und Sport': { label: 'Sport', icon: 'sport' }, 'Natur und Wissen': { label: 'Wissen', icon: 'nature' },
  'Wohnen': { label: 'Wohnen', icon: 'home' }, 'Gesundheit und Alltag': { label: 'Gesundheit', icon: 'health' },
  'Familie und Lernen': { label: 'Familie', icon: 'family' },
};
const look = (area: string) => areaLook[area] ?? { label: area.split(' ')[0], icon: 'star' as IconName };
function TopicCard({ topic, featured, image, reducedMotion }: { topic: IndexRow; featured: boolean; image?: TopicImage; reducedMotion: boolean }) {
  const { width: windowWidth } = useWindowDimensions();
  const [width, setWidth] = useState(windowWidth);
  const { value } = usePreferences();
  const summary = useFeed().summaries[topic.id];
  const read = isRead(value, topic.id, value.level);
  const done = isDone(value, topic.id, value.level);
  const fresh = isNew(topic.datum, topic.id, value.opened);
  return <Pressable onLayout={e => setWidth(e.nativeEvent.layout.width)} accessibilityRole="button" onPress={() => router.push({ pathname: '/topic/[id]', params: { id: topic.id } })} style={({ pressed }) => [styles.card, !featured && styles.row, pressed && { opacity: 0.65 }]}>
    {featured && image && <TopicPhoto image={image} id={topic.id} kurz={topic.kurz} width={width} height={220} reducedMotion={reducedMotion} style={styles.heroImage} />}
    <View style={styles.cardText}><View style={styles.eyebrowRow}>{fresh && <Text maxFontSizeMultiplier={1.6} style={styles.newTag}>NEU</Text>}<Text maxFontSizeMultiplier={1.6} style={styles.eyebrow}>{topic.bereich}</Text></View>
      <Text maxFontSizeMultiplier={1.6} style={featured ? styles.headline : styles.rowTitle}>{summary?.titel[value.level] ?? topic.kurz}</Text>
      {featured && <Text maxFontSizeMultiplier={1.6} style={styles.subtitle}>{topic.untertitel}</Text>}
      <Text maxFontSizeMultiplier={1.6} style={styles.meta}>{summary?.minutes[value.level] ?? 1} Min. · {topic.audio[value.level] ? 'Lesen und hören' : 'Lesen'}{(done || read) && <Text style={styles.done}>  ·  ✓ {done ? 'Geschafft' : 'Gelesen'}</Text>}</Text>
    </View>{!featured && (image ? <TopicPhoto image={image} id={topic.id} kurz={topic.kurz} width={104} height={78} reducedMotion={reducedMotion} style={styles.thumbnail} /> : <View accessible={false} style={styles.thumbnail} />)}
  </Pressable>;
}
export default function Home() {
  const reducedMotion = useReducedMotion();
  const { value, update } = usePreferences();
  const [area, setArea] = useState<string | null>(null);
  const [edit, setEdit] = useState(false);
  const insets = useSafeAreaInsets();
  const feed = useFeed();
  const filtered = filterTopics(feed.rows, area, value.followedAreas);
  const { status } = feed;
  if (status.kind !== 'ready') return <FeedState status={status} retry={() => void feed.refresh()} top={insets.top} />;
  return <View style={{ flex: 1, paddingTop: insets.top }}>
    <View style={styles.header}><Text maxFontSizeMultiplier={1.6} style={styles.title}>Lesen</Text><View style={{ flexDirection: 'row', alignItems: 'center', gap: 8 }}><PointsChip /><LevelPicker /></View></View>
    {feed.notice && <Text maxFontSizeMultiplier={1.6} accessibilityRole="alert" style={styles.notice}>
      {feed.notice === 'offline' ? 'Offline · Du liest die gespeicherten Texte. Neue Texte kommen, sobald du wieder online bist.' : 'Neue Texte brauchen eine neuere Version der App. Deine gespeicherten Texte funktionieren weiter.'}</Text>}
    <FlatList data={filtered} keyExtractor={topic => topic.id} contentContainerStyle={{ paddingBottom: 130 + insets.bottom }}
      refreshControl={<RefreshControl refreshing={feed.refreshing} onRefresh={() => void feed.refresh()} tintColor={colors.accent} />}
      ListHeaderComponent={<>
        <ScrollView horizontal showsHorizontalScrollIndicator={false} contentContainerStyle={styles.areas}>
          {[null, ...feed.areas].map(item => <Pressable key={item ?? 'personal'} accessibilityRole="button" accessibilityState={{ selected: area === item }} accessibilityLabel={item ?? 'Für dich'} onPress={() => setArea(item)} style={styles.area}>
            <View style={[styles.circle, area === item && { backgroundColor: colors.accent }]}><Icon name={item === null ? 'personal' : look(item).icon} color={area === item ? 'white' : colors.text} size={24} /></View>
            <Text maxFontSizeMultiplier={1.6} style={[styles.areaLabel, area === item && { fontWeight: '700' }]}>{item === null ? 'Für dich' : look(item).label}</Text>
          </Pressable>)}
        </ScrollView>
        <View style={styles.filterHeading}><Text maxFontSizeMultiplier={1.6} style={styles.filterTitle}>{area ?? 'Für dich'}</Text><Pressable accessibilityRole="button" onPress={() => setEdit(true)} style={styles.edit}><Text maxFontSizeMultiplier={1.6} style={styles.editText}>Bearbeiten</Text></Pressable></View>
        <View style={{ height: 8, backgroundColor: colors.fill }} />
      </>}
      ListEmptyComponent={<View style={styles.empty}><Text maxFontSizeMultiplier={1.6} style={styles.subtitle}>Für diese Auswahl gibt es noch keine Texte.</Text><Text maxFontSizeMultiplier={1.6} style={styles.meta}>Wähle einen anderen Bereich oder ändere deine Auswahl unter „Bearbeiten“.</Text></View>}
      renderItem={({ item, index: position }) => <TopicCard topic={item} image={item.image} featured={position === 0} reducedMotion={reducedMotion} />} />
    <ChoiceSheet title="Deine Bereiche" visible={edit} close={() => setEdit(false)}>
      <Text maxFontSizeMultiplier={1.6} style={styles.subtitle}>„Für dich“ zeigt die Bereiche, denen du folgst. Ohne Auswahl siehst du alle Themen.</Text>
      {feed.areas.map(item => <Choice key={item} label={item} selected={value.followedAreas.includes(item)} onPress={() => update(p => ({ ...p, followedAreas: p.followedAreas.includes(item) ? p.followedAreas.filter(a => a !== item) : [...p.followedAreas, item] }))} />)}
    </ChoiceSheet>
  </View>;
}
// Shown until the first download is complete (Task 5): progress, offline, error.
function FeedState({ status, retry, top }: { status: ReturnType<typeof useFeed>['status']; retry: () => void; top: number }) {
  const loading = status.kind === 'starting' || status.kind === 'loading';
  const title = loading ? 'Themen werden geladen …' : status.kind === 'offline-empty' ? 'Keine Verbindung' : 'Laden nicht möglich';
  const text = status.kind === 'loading' ? `${status.done} / ${status.total}`
    : status.kind === 'offline-empty' ? 'Zum ersten Laden brauchst du Internet. Danach kannst du auch offline lesen.'
    : status.kind === 'error-empty' ? 'Die Texte konnten nicht vollständig geladen werden. Bitte versuche es noch einmal.' : '';
  return <View style={[styles.state, { paddingTop: top + 40 }]}>
    {loading && <ActivityIndicator color={colors.accent} size="large" />}
    <Text maxFontSizeMultiplier={1.6} accessibilityRole="header" style={styles.stateTitle}>{title}</Text>
    {!!text && <Text maxFontSizeMultiplier={1.6} style={styles.subtitle}>{text}</Text>}
    {!loading && <Pressable accessibilityRole="button" onPress={retry} style={({ pressed }) => [styles.retry, pressed && { opacity: 0.7 }]}>
      <Text maxFontSizeMultiplier={1.6} style={styles.retryText}>Erneut versuchen</Text></Pressable>}
  </View>;
}
const styles = StyleSheet.create({
  state: { flex: 1, alignItems: 'center', paddingHorizontal: 32, gap: 14 }, stateTitle: { fontFamily: serif, fontSize: 26, fontWeight: '700', color: colors.text, textAlign: 'center' },
  retry: { marginTop: 8, minWidth: 44, minHeight: 44, paddingHorizontal: 22, borderRadius: 22, backgroundColor: colors.accent, justifyContent: 'center' }, retryText: { color: 'white', fontSize: 16, fontWeight: '600' },
  notice: { marginHorizontal: 20, marginBottom: 6, paddingHorizontal: 14, paddingVertical: 10, borderRadius: 10, backgroundColor: colors.context, color: colors.muted, fontSize: 13, lineHeight: 18 },
  header: { flexDirection: 'row', alignItems: 'center', justifyContent: 'space-between', paddingHorizontal: 20, paddingTop: 6, paddingBottom: 6 }, title: { fontFamily: serif, fontSize: 34, fontWeight: '800', letterSpacing: -0.8, color: colors.text },
  areas: { paddingHorizontal: 20, paddingTop: 8, paddingBottom: 12, gap: 14 }, area: { alignItems: 'center', gap: 7, minWidth: 62, maxWidth: 100 }, circle: { width: 58, height: 58, borderRadius: 29, backgroundColor: colors.fill, alignItems: 'center', justifyContent: 'center' }, areaLabel: { fontSize: 12, color: colors.text, textAlign: 'center' },
  filterHeading: { paddingHorizontal: 20, flexDirection: 'row', alignItems: 'center', justifyContent: 'space-between' }, filterTitle: { fontSize: 13, fontWeight: '600', color: colors.muted }, edit: { minWidth: 44, minHeight: 44, justifyContent: 'center' }, editText: { color: colors.accent, fontSize: 13 },
  card: { borderBottomWidth: 1, borderColor: colors.border }, row: { flexDirection: 'row', paddingRight: 20, alignItems: 'center', gap: 14 }, cardText: { paddingHorizontal: 20, paddingVertical: 18, gap: 8, flex: 1 },
  eyebrowRow: { flexDirection: 'row', alignItems: 'center', gap: 8 }, newTag: { fontSize: 10, fontWeight: '800', letterSpacing: 0.6, color: 'white', backgroundColor: colors.news, paddingHorizontal: 6, paddingVertical: 2, borderRadius: 3, overflow: 'hidden' }, done: { color: colors.accent, fontWeight: '600' },
  eyebrow: { fontSize: 11, letterSpacing: 0.6, fontWeight: '700', textTransform: 'uppercase', color: colors.accent }, headline: { fontFamily: serif, fontSize: 27, lineHeight: 32, letterSpacing: -0.4, color: colors.text }, rowTitle: { fontFamily: serif, fontSize: 21, lineHeight: 26, letterSpacing: -0.2, color: colors.text },
  subtitle: { color: colors.muted, fontSize: 16, lineHeight: 22 }, meta: { color: colors.muted, fontSize: 13, lineHeight: 20 }, empty: { padding: 24, gap: 12 }, heroImage: { width: '100%', height: 220 }, thumbnail: { width: 104, height: 78, borderRadius: 6, flexShrink: 0 },
});
