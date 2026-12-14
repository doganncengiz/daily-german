import { Platform } from 'react-native';
export const colors = {
  narration: '#fff0c2', background: '#ffffff', surface: '#ffffff', text: '#1a1a1a', muted: '#6b6b6b',
  accent: '#1f3b57', news: '#c8102e', selected: '#dbe4ee', fill: '#f0efec', border: '#e6e4df',
  right: '#2e7d32', rightFill: '#eaf4ea', wrongFill: '#fbeaec', softAccent: '#d6d4cf', context: '#f6f5f2', error: '#8a2530',
};
// Confirmed in RN 0.88 RCTFontUtils.mm: ui-serif -> UIFontDescriptorSystemDesignSerif.
export const serif = Platform.select({ ios: 'ui-serif', android: 'serif', default: 'Georgia' });
export const textSizes = { small: { fontSize: 18, lineHeight: 29 }, medium: { fontSize: 20, lineHeight: 32 }, large: { fontSize: 23, lineHeight: 37 } };
