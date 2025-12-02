import type { Theme, ThemeID } from '../schema/gmgGenreEngine';

export interface ThemeFlavorContext {
  themeName: string;
  adjectives: string[];
  environments: string[];
  archetypes: string[];
  tone: string;
}

export function extractThemeFlavor(theme: Theme | null): ThemeFlavorContext {
  if (!theme) {
    return {
      themeName: 'Neutral',
      adjectives: ['mysterious', 'intriguing', 'unexpected'],
      environments: ['a distant land', 'an unknown realm', 'forgotten territories'],
      archetypes: ['wanderer', 'seeker', 'guardian'],
      tone: 'balanced',
    };
  }

  return {
    themeName: theme.displayName,
    adjectives: theme.exampleAdjectives || [],
    environments: theme.environmentFlavors || [],
    archetypes: theme.npcArchetypes || [],
    tone: theme.primaryGenre,
  };
}

export function getThemeTone(themeId: ThemeID | null): string {
  const tones: Record<ThemeID, string> = {
    HIGH_FANTASY: 'epic and heroic',
    DARK_FANTASY: 'grim and foreboding',
    GRIMDARK: 'brutal and unforgiving',
    SWORD_SORCERY: 'adventurous and pulpy',
    URBAN_FANTASY: 'modern and mystical',
    GOTHIC_HORROR: 'atmospheric and dread-filled',
    COSMIC_HORROR: 'unknowable and sanity-testing',
    CYBERPUNK: 'neon-lit and dystopian',
    SCI_FI_FRONTIER: 'pioneering and vast',
    SPACE_OPERA: 'grand and sweeping',
    MECHA_WAR: 'explosive and mechanical',
    WEIRD_WEST: 'dusty and supernatural',
    PIRATE_SWASHBUCKLE: 'swashbuckling and treasure-seeking',
    POST_APOCALYPTIC: 'desperate and resourceful',
    LIGHTHEARTED_COMEDY: 'whimsical and amusing',
  };

  return themeId ? tones[themeId] : 'neutral and adaptable';
}

export function getThemeAdjectives(theme: Theme | null, count: number = 3): string[] {
  if (!theme || !theme.exampleAdjectives || theme.exampleAdjectives.length === 0) {
    return ['strange', 'unusual', 'remarkable'];
  }

  const shuffled = [...theme.exampleAdjectives].sort(() => Math.random() - 0.5);
  return shuffled.slice(0, Math.min(count, shuffled.length));
}

export function getThemeEnvironment(theme: Theme | null): string {
  if (!theme || !theme.environmentFlavors || theme.environmentFlavors.length === 0) {
    return 'a mysterious location';
  }

  return theme.environmentFlavors[Math.floor(Math.random() * theme.environmentFlavors.length)];
}

export function getThemeArchetype(theme: Theme | null): string {
  if (!theme || !theme.npcArchetypes || theme.npcArchetypes.length === 0) {
    return 'a notable figure';
  }

  return theme.npcArchetypes[Math.floor(Math.random() * theme.npcArchetypes.length)];
}

export function buildThemePromptSection(theme: Theme | null): string {
  if (!theme) {
    return '';
  }

  const lines: string[] = [
    `Theme: ${theme.displayName}`,
    `Genre: ${theme.primaryGenre}`,
  ];

  if (theme.exampleAdjectives && theme.exampleAdjectives.length > 0) {
    lines.push(`Tone: ${theme.exampleAdjectives.slice(0, 3).join(', ')}`);
  }

  if (theme.environmentFlavors && theme.environmentFlavors.length > 0) {
    lines.push(`Setting: ${theme.environmentFlavors[0]}`);
  }

  return lines.join('\n');
}
