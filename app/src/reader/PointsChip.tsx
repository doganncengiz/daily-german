import { useCallback, useEffect, useState } from 'react';
import { AppState, Text, View } from 'react-native';
import { useFocusEffect } from 'expo-router';
import { usePreferences } from './preferences';
import { displayedStreak, localDay } from './model';
import { Icon } from './Icon';
import { colors } from './theme';
export function PointsChip() {
  const { value } = usePreferences();
  const [today, setToday] = useState(localDay);
  useFocusEffect(useCallback(() => { setToday(localDay()); }, []));
  useEffect(() => {
    const sub = AppState.addEventListener('change', state => { if (state === 'active') setToday(localDay()); });
    const now = new Date();
    const midnight = new Date(now.getFullYear(), now.getMonth(), now.getDate() + 1);
    const timer = setTimeout(() => setToday(localDay()), midnight.getTime() - now.getTime() + 100);
    return () => { sub.remove(); clearTimeout(timer); };
  }, [today]);
  const streak = displayedStreak(value, today);
  return <View accessible accessibilityLabel={`${value.points} Punkte, ${streak} Tage in Folge`} style={{ flexDirection: 'row', alignItems: 'center', gap: 4, padding: 8, borderRadius: 16, backgroundColor: colors.fill }}>
    <Icon name="points" size={14} color={colors.accent} /><Text maxFontSizeMultiplier={1.6}>{value.points}</Text>
    <Text>·</Text><Icon name="flame" size={14} color={colors.accent} /><Text maxFontSizeMultiplier={1.6}>{streak}</Text>
  </View>;
}
