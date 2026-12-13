import { Stack } from 'expo-router';
import { StatusBar } from 'expo-status-bar';
import { GestureHandlerRootView } from 'react-native-gesture-handler';
import { SafeAreaProvider } from 'react-native-safe-area-context';
import { FeedProvider } from '../feed/FeedProvider';
import { PreferencesProvider } from '../reader/preferences';
import { colors } from '../reader/theme';
export default function Layout() {
  return <GestureHandlerRootView style={{ flex: 1 }}><SafeAreaProvider><PreferencesProvider><FeedProvider>
    <StatusBar style="dark" />
    <Stack screenOptions={{ headerTintColor: colors.accent, headerStyle: { backgroundColor: colors.background }, contentStyle: { backgroundColor: colors.background }, headerShadowVisible: false }}>
      <Stack.Screen name="(tabs)" options={{ headerShown: false }} />
      <Stack.Screen name="topic/[id]" options={{ title: 'Lesen', headerBackTitle: 'Lesen', gestureEnabled: true }} />
      <Stack.Screen name="practice" options={{ title: 'Üben', headerBackTitle: 'Wörter', presentation: 'modal' }} />
    </Stack>
  </FeedProvider></PreferencesProvider></SafeAreaProvider></GestureHandlerRootView>;
}
