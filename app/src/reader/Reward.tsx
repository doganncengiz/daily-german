import { useEffect, useState } from 'react';
import { Text } from 'react-native';
import { colors } from './theme';
// Static feedback deliberately uses no movement/fade, including Reduce Motion.
export function Reward({ text }: { text: string }) {
  const [visible, setVisible] = useState(true);
  useEffect(() => { const timer = setTimeout(() => setVisible(false), 1800); return () => clearTimeout(timer); }, []);
  return visible ? <Text accessibilityLiveRegion="polite" maxFontSizeMultiplier={1.6} style={{ color: colors.accent, fontWeight: '700', fontSize: 14 }}>{text}</Text> : null;
}
