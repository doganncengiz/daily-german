import { Tabs, type BottomTabBarProps } from 'expo-router/js-tabs';
import { ActivityIndicator, Pressable, StyleSheet, Text, View, useWindowDimensions } from 'react-native';
import { useSafeAreaInsets } from 'react-native-safe-area-context';
import { Icon, type IconName } from '../../reader/Icon';
import { colors } from '../../reader/theme';
import { usePreferences } from '../../reader/preferences';
function FloatingBar({ state, descriptors, emitter, navigateToTab }: BottomTabBarProps) {
  const insets = useSafeAreaInsets();
  const { fontScale } = useWindowDimensions();
  return <View style={[styles.bar, { bottom: Math.max(insets.bottom, 16), minHeight: 64 + Math.max(0, Math.min(fontScale, 1.6) - 1) * 24 }]}>
    {state.routes.map((route, index) => {
      const selected = index === state.index;
      const icons: Record<string, IconName> = { index: 'read', words: 'words', settings: 'settings' };
      return <Pressable key={route.key} accessibilityRole="tab" accessibilityState={{ selected }} onPress={() => {
        const event = emitter.emit({ type: 'tabPress', target: route.key, canPreventDefault: true });
        if (!selected && !event.defaultPrevented) navigateToTab(route.key);
      }} style={[styles.item, selected && { backgroundColor: '#e9e7e2' }]}>
        <Icon name={icons[route.name] ?? 'read'} size={22} />
        <Text maxFontSizeMultiplier={1.6} style={[styles.label, selected && { fontWeight: '700' }]}>{descriptors[route.key].options.title}</Text>
      </Pressable>;
    })}
  </View>;
}
export default function TabLayout() {
  const { ready, error } = usePreferences();
  if (!ready) return <View style={styles.loading}><ActivityIndicator /><Text maxFontSizeMultiplier={1.6}>Einstellungen werden geladen …</Text></View>;
  return <View style={{ flex: 1 }}>
    {error && <Text maxFontSizeMultiplier={1.6} accessibilityRole="alert" style={styles.error}>{error}</Text>}
    <Tabs screenOptions={{ headerShown: false, sceneStyle: { backgroundColor: colors.background } }} tabBar={props => <FloatingBar {...props} />}>
      <Tabs.Screen name="index" options={{ title: 'Lesen' }} />
      <Tabs.Screen name="words" options={{ title: 'Wörter' }} />
      <Tabs.Screen name="settings" options={{ title: 'Einstellungen' }} />
    </Tabs>
  </View>;
}
const styles = StyleSheet.create({
  bar: { position: 'absolute', left: 20, right: 20, borderRadius: 32, backgroundColor: '#fafaf8', flexDirection: 'row', alignItems: 'stretch', padding: 6, borderWidth: 1, borderColor: '#0000000d', shadowColor: '#000', shadowOpacity: 0.12, shadowRadius: 12, shadowOffset: { width: 0, height: 6 }, elevation: 8 },
  item: { flex: 1, minWidth: 44, minHeight: 52, borderRadius: 26, alignItems: 'center', justifyContent: 'center', gap: 3, paddingVertical: 5 },
  label: { fontSize: 12, fontWeight: '500', color: colors.text, textAlign: 'center' },
  loading: { flex: 1, justifyContent: 'center', alignItems: 'center', gap: 12 }, error: { padding: 12, color: colors.error },
});
