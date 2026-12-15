import { useEffect, useState } from 'react';
import { AccessibilityInfo, Linking, PixelRatio, Pressable, StyleSheet, Text, View, type StyleProp, type ViewStyle } from 'react-native';
import { Image } from 'expo-image';
import { imageUrl, type TopicImage } from '../feed/sync';
import { colors } from './theme';

// Start without a transition until the OS preference is known.
export function useReducedMotion() {
  const [reduced, setReduced] = useState(true);
  useEffect(() => {
    let active = true;
    AccessibilityInfo.isReduceMotionEnabled().then(value => { if (active) setReduced(value); }).catch(() => undefined);
    const sub = AccessibilityInfo.addEventListener('reduceMotionChanged', setReduced);
    return () => { active = false; sub.remove(); };
  }, []);
  return reduced;
}

export function TopicPhoto({ image, id, kurz, width, height, reducedMotion, style }: {
  image: TopicImage; id: string; kurz: string; width: number; height: number; reducedMotion: boolean; style?: StyleProp<ViewStyle>;
}) {
  const uri = imageUrl(image, width * PixelRatio.get(), height * PixelRatio.get());
  const [failedUri, setFailedUri] = useState<string | null>(null);
  return <View accessible accessibilityRole="image" accessibilityLabel={image.alt.trim() || `Foto zum Thema ${kurz}`}
    style={[{ width, height, backgroundColor: image.color, overflow: 'hidden' }, style]}>
    {failedUri !== uri && <Image key={uri} source={{ uri }} style={StyleSheet.absoluteFill} accessible={false}
      contentFit="cover" cachePolicy="disk" recyclingKey={id} transition={reducedMotion ? 0 : 200}
      onError={() => setFailedUri(uri)} />}
  </View>;
}

const UNSPLASH = 'https://unsplash.com/?utm_source=lexicon_atlas&utm_medium=referral';
export function PhotoCredit({ image }: { image: TopicImage }) {
  const open = (url: string) => { void Linking.openURL(url).catch(() => undefined); };
  // Explicit theme surface/text keeps the credit readable even with a dark OS
  // appearance; the app currently intentionally uses a light theme.
  return <View style={styles.credit}>
    <Text maxFontSizeMultiplier={1.6} style={styles.text}>Foto:</Text>
    <Pressable accessibilityRole="link" accessibilityLabel={`Foto von ${image.author} auf Unsplash`} onPress={() => open(image.authorLink)} style={styles.link}>
      <Text maxFontSizeMultiplier={1.6} style={[styles.text, styles.author]}>{image.author}</Text>
    </Pressable>
    <Text maxFontSizeMultiplier={1.6} style={styles.text}>/</Text>
    <Pressable accessibilityRole="link" accessibilityLabel="Unsplash öffnen" onPress={() => open(UNSPLASH)} style={styles.link}>
      <Text maxFontSizeMultiplier={1.6} style={[styles.text, styles.author]}>Unsplash</Text>
    </Pressable>
  </View>;
}
const styles = StyleSheet.create({
  credit: { flexDirection: 'row', flexWrap: 'wrap', alignItems: 'center', columnGap: 4, paddingHorizontal: 24, backgroundColor: colors.background },
  text: { fontSize: 12, lineHeight: 18, color: colors.muted },
  author: { fontWeight: '600' },
  link: { minHeight: 44, minWidth: 44, justifyContent: 'center', flexShrink: 1, maxWidth: '100%' },
});
