import { SymbolView } from 'expo-symbols';
import type { ComponentProps } from 'react';
import { colors } from './theme';
type Names = ComponentProps<typeof SymbolView>['name'];
const icons = {
  points: { ios: 'star.fill', android: 'star', web: 'star' },
  flame: { ios: 'flame.fill', android: 'local_fire_department', web: 'local_fire_department' },
  read: { ios: 'book', android: 'menu_book', web: 'menu_book' },
  words: { ios: 'bookmark', android: 'bookmark_border', web: 'bookmark_border' },
  saved: { ios: 'bookmark.fill', android: 'bookmark', web: 'bookmark' },
  settings: { ios: 'gearshape', android: 'settings', web: 'settings' },
  personal: { ios: 'slider.horizontal.3', android: 'tune', web: 'tune' },
  office: { ios: 'doc.text', android: 'description', web: 'description' },
  train: { ios: 'tram', android: 'train', web: 'train' },
  work: { ios: 'briefcase', android: 'work_outline', web: 'work_outline' },
  star: { ios: 'star', android: 'star_border', web: 'star_border' },
  sport: { ios: 'sportscourt', android: 'sports_soccer', web: 'sports_soccer' },
  nature: { ios: 'leaf', android: 'eco', web: 'eco' },
  home: { ios: 'house', android: 'home', web: 'home' },
  health: { ios: 'cross.case', android: 'medical_services', web: 'medical_services' },
  family: { ios: 'person.2', android: 'group', web: 'group' },
  close: { ios: 'xmark', android: 'close', web: 'close' },
  back: { ios: 'chevron.left', android: 'chevron_left', web: 'chevron_left' },
  chevron: { ios: 'chevron.right', android: 'chevron_right', web: 'chevron_right' },
  check: { ios: 'checkmark', android: 'check', web: 'check' },
} satisfies Record<string, Names>;
export type IconName = keyof typeof icons;
export function Icon({ name, color = colors.text, size = 22 }: { name: IconName; color?: string; size?: number }) {
  return <SymbolView name={icons[name]} size={size} tintColor={color} weight="regular" style={{ width: size, height: size }} />;
}
