/**
 * Context Flavor Module
 * Helpers for deriving world keywords, tone, and biome descriptors
 * from World Seeds, Themes, Tag Packs, and Region contexts.
 */

import type { Theme, TagPack, ThemeID, WorldSeed } from '../schema/gmgGenreEngine';
import type { ToneType } from '../schema/generatorResultTypes';
import type { BiomeTag } from '../schema/tags';

export interface RegionContext {
  name?: string;
  biome?: BiomeTag | string;
  themeTags?: string[];
  dangerLevel?: number;
  description?: string;
  connectedRegions?: string[];
}

export interface WorldContext {
  worldSeed?: WorldSeed | null;
  theme?: Theme | null;
  tagPacks?: TagPack[];
  regionContext?: RegionContext | null;
}

const THEME_TONE_MAP: Record<string, ToneType> = {
  HIGH_FANTASY: 'heroic',
  DARK_FANTASY: 'gritty',
  GRIMDARK: 'gritty',
  SWORD_SORCERY: 'heroic',
  URBAN_FANTASY: 'mystic',
  GOTHIC_HORROR: 'horror',
  COSMIC_HORROR: 'horror',
  CYBERPUNK: 'technoir',
  SCI_FI_FRONTIER: 'technoir',
  SPACE_OPERA: 'heroic',
  MECHA_WAR: 'gritty',
  WEIRD_WEST: 'mystic',
  PIRATE_SWASHBUCKLE: 'heroic',
  POST_APOCALYPTIC: 'gritty',
  LIGHTHEARTED_COMEDY: 'whimsical',
};

const BIOME_DESCRIPTORS: Record<string, string[]> = {
  forest: ['shadowed', 'ancient', 'dense', 'verdant', 'moss-covered', 'primeval'],
  mountain: ['craggy', 'snow-capped', 'windswept', 'rocky', 'towering', 'treacherous'],
  desert: ['sun-scorched', 'arid', 'sandy', 'barren', 'wind-worn', 'dune-swept'],
  swamp: ['murky', 'fetid', 'fog-shrouded', 'boggy', 'vine-choked', 'stagnant'],
  tundra: ['frozen', 'desolate', 'ice-bound', 'bleak', 'snow-swept', 'bitter'],
  plains: ['rolling', 'wind-swept', 'golden', 'vast', 'sun-drenched', 'endless'],
  jungle: ['steaming', 'overgrown', 'lush', 'tangled', 'humid', 'primordial'],
  coast: ['salt-sprayed', 'rocky', 'wave-battered', 'sandy', 'windswept', 'tidal'],
  volcanic: ['ash-covered', 'smoldering', 'sulfurous', 'scorched', 'magma-veined', 'smoking'],
  cavern: ['echoing', 'dripping', 'crystalline', 'shadowy', 'winding', 'depths'],
  urban: ['crowded', 'bustling', 'grimy', 'towering', 'neon-lit', 'maze-like'],
  ruins: ['crumbling', 'overgrown', 'ancient', 'haunted', 'forgotten', 'vine-covered'],
};

const TONE_ADJECTIVES: Record<ToneType, string[]> = {
  heroic: ['brave', 'noble', 'stalwart', 'valiant', 'legendary', 'renowned'],
  gritty: ['scarred', 'weathered', 'hardened', 'bitter', 'desperate', 'ruthless'],
  whimsical: ['quirky', 'peculiar', 'mischievous', 'eccentric', 'whimsical', 'curious'],
  horror: ['dreadful', 'unsettling', 'macabre', 'eldritch', 'cursed', 'haunted'],
  mystic: ['enigmatic', 'ethereal', 'arcane', 'otherworldly', 'mystical', 'veiled'],
  technoir: ['chrome', 'neon-lit', 'augmented', 'wired', 'synth', 'digital'],
  neutral: ['experienced', 'capable', 'notable', 'known', 'skilled', 'seasoned'],
};

export function deriveWorldKeywords(
  worldSeed?: WorldSeed | null,
  theme?: Theme | null,
  tagPacks?: TagPack[]
): string[] {
  const keywords: Set<string> = new Set();
  
  if (worldSeed?.summary) {
    const words = worldSeed.summary
      .toLowerCase()
      .split(/\s+/)
      .filter(w => w.length > 4 && !STOP_WORDS.has(w))
      .slice(0, 5);
    words.forEach(w => keywords.add(w));
  }
  
  if (worldSeed?.name) {
    const nameWords = worldSeed.name
      .toLowerCase()
      .split(/\s+/)
      .filter(w => w.length > 3);
    nameWords.forEach(w => keywords.add(w));
  }
  
  if (theme?.exampleAdjectives) {
    theme.exampleAdjectives.slice(0, 3).forEach(adj => keywords.add(adj.toLowerCase()));
  }
  
  if (theme?.displayName) {
    keywords.add(theme.displayName.toLowerCase().replace(/\s+/g, '-'));
  }
  
  if (tagPacks) {
    for (const pack of tagPacks.slice(0, 3)) {
      if (pack.tags?.adjectives) {
        pack.tags.adjectives.slice(0, 2).forEach(adj => keywords.add(adj.toLowerCase()));
      }
    }
  }
  
  return Array.from(keywords).slice(0, 10);
}

export function deriveToneFromTheme(
  themeId?: ThemeID | string | null,
  tagPacks?: TagPack[]
): ToneType {
  if (themeId && THEME_TONE_MAP[themeId]) {
    return THEME_TONE_MAP[themeId];
  }
  
  if (tagPacks && tagPacks.length > 0) {
    const packId = tagPacks[0].id.toUpperCase();
    if (packId.includes('HORROR') || packId.includes('ELDRITCH') || packId.includes('CURSED')) {
      return 'horror';
    }
    if (packId.includes('DOOM') || packId.includes('GRIM') || packId.includes('RUIN')) {
      return 'gritty';
    }
    if (packId.includes('MAGIC') || packId.includes('GLORY') || packId.includes('CLASSIC')) {
      return 'heroic';
    }
    if (packId.includes('SILLY') || packId.includes('QUIRKY')) {
      return 'whimsical';
    }
    if (packId.includes('NEON') || packId.includes('CYBER') || packId.includes('CORP')) {
      return 'technoir';
    }
  }
  
  return 'neutral';
}

export function deriveBiomeDescriptors(regionContext?: RegionContext | null): string[] {
  if (!regionContext?.biome) {
    return ['weathered', 'notable', 'distinctive'];
  }
  
  const biome = regionContext.biome.toLowerCase();
  const descriptors = BIOME_DESCRIPTORS[biome] || BIOME_DESCRIPTORS['plains'];
  
  const shuffled = [...descriptors].sort(() => Math.random() - 0.5);
  return shuffled.slice(0, 3);
}

export function getToneAdjectives(tone: ToneType, count: number = 2): string[] {
  const adjectives = TONE_ADJECTIVES[tone] || TONE_ADJECTIVES['neutral'];
  const shuffled = [...adjectives].sort(() => Math.random() - 0.5);
  return shuffled.slice(0, count);
}

export function buildContextualName(
  baseName: string,
  worldContext: WorldContext,
  generatorType: string
): string {
  const keywords = deriveWorldKeywords(
    worldContext.worldSeed,
    worldContext.theme,
    worldContext.tagPacks
  );
  
  const tone = deriveToneFromTheme(
    worldContext.theme?.id,
    worldContext.tagPacks
  );
  
  const biomeDesc = deriveBiomeDescriptors(worldContext.regionContext);
  
  if (generatorType === 'NPC' && keywords.length > 0 && Math.random() > 0.5) {
    const keyword = keywords[Math.floor(Math.random() * keywords.length)];
    const capitalized = keyword.charAt(0).toUpperCase() + keyword.slice(1);
    return `${baseName} the ${capitalized}`;
  }
  
  if (generatorType === 'LOCATION' && biomeDesc.length > 0) {
    const desc = biomeDesc[0];
    const capitalized = desc.charAt(0).toUpperCase() + desc.slice(1);
    return `The ${capitalized} ${baseName}`;
  }
  
  return baseName;
}

export function buildContextualSummary(
  baseSummary: string,
  worldContext: WorldContext,
  generatorType: string
): string {
  const tone = deriveToneFromTheme(
    worldContext.theme?.id,
    worldContext.tagPacks
  );
  
  const toneAdj = getToneAdjectives(tone, 1)[0];
  const biomeDesc = deriveBiomeDescriptors(worldContext.regionContext);
  
  let enhanced = baseSummary;
  
  if (!enhanced.toLowerCase().includes(toneAdj?.toLowerCase() || '')) {
    if (toneAdj && enhanced.length < 200) {
      const sentences = enhanced.split(/(?<=[.!?])\s+/);
      if (sentences.length > 0) {
        const first = sentences[0];
        const adjCapitalized = toneAdj.charAt(0).toUpperCase() + toneAdj.slice(1);
        sentences[0] = first.replace(/^(A|An|The)\s+/i, `$1 ${toneAdj} `);
        if (sentences[0] === first) {
          sentences[0] = `${adjCapitalized}. ${first}`;
        }
        enhanced = sentences.join(' ');
      }
    }
  }
  
  if (worldContext.regionContext?.name && !enhanced.includes(worldContext.regionContext.name)) {
    if (enhanced.length < 250 && Math.random() > 0.6) {
      enhanced = enhanced.replace(/\.$/, `, in ${worldContext.regionContext.name}.`);
    }
  }
  
  return enhanced.trim();
}

export function getContextualRolePool(
  generatorType: string,
  worldContext: WorldContext
): string[] {
  const biome = worldContext.regionContext?.biome?.toLowerCase() || '';
  const tone = deriveToneFromTheme(worldContext.theme?.id, worldContext.tagPacks);
  
  const baseRoles: Record<string, string[]> = {
    forest: ['ranger', 'druid', 'woodcutter', 'hermit', 'hunter', 'herbalist'],
    mountain: ['miner', 'goatherd', 'hermit', 'scout', 'smith', 'guide'],
    desert: ['nomad', 'trader', 'scavenger', 'water-seeker', 'caravan guard', 'oracle'],
    swamp: ['herbalist', 'hermit', 'tracker', 'witch', 'fisherman', 'smuggler'],
    urban: ['merchant', 'guard', 'artisan', 'noble', 'beggar', 'thief'],
    coast: ['sailor', 'fisherman', 'trader', 'shipwright', 'smuggler', 'dockhand'],
    ruins: ['explorer', 'scavenger', 'archaeologist', 'treasure hunter', 'tomb robber'],
    tundra: ['hunter', 'trapper', 'shaman', 'trader', 'scout', 'herder'],
    jungle: ['guide', 'hunter', 'herbalist', 'shaman', 'explorer', 'tracker'],
    volcanic: ['smith', 'miner', 'fire-keeper', 'oracle', 'survivor', 'cultist'],
    cavern: ['miner', 'explorer', 'hermit', 'cultist', 'smuggler', 'monster hunter'],
  };
  
  const toneRoles: Record<ToneType, string[]> = {
    heroic: ['knight', 'champion', 'guardian', 'hero', 'paladin'],
    gritty: ['mercenary', 'survivor', 'scavenger', 'deserter', 'outlaw'],
    whimsical: ['tinkerer', 'performer', 'eccentric scholar', 'wandering fool'],
    horror: ['cultist', 'cursed soul', 'haunted survivor', 'occultist'],
    mystic: ['oracle', 'seer', 'mystic', 'wandering sage', 'spirit medium'],
    technoir: ['hacker', 'fixer', 'corpo agent', 'street doc', 'runner'],
    neutral: ['traveler', 'merchant', 'local', 'worker', 'official'],
  };
  
  const roles: string[] = [...(baseRoles[biome] || baseRoles['urban'] || [])];
  roles.push(...(toneRoles[tone] || toneRoles['neutral']));
  
  return [...new Set(roles)];
}

const STOP_WORDS = new Set([
  'the', 'and', 'but', 'for', 'with', 'this', 'that', 'from', 'have', 'been',
  'were', 'they', 'their', 'what', 'when', 'where', 'which', 'while', 'about',
  'into', 'through', 'during', 'before', 'after', 'above', 'below', 'between',
  'under', 'again', 'further', 'then', 'once', 'here', 'there', 'when', 'where',
  'why', 'how', 'all', 'each', 'few', 'more', 'most', 'other', 'some', 'such',
]);

export function pickRandom<T>(arr: T[]): T | undefined {
  if (!arr || arr.length === 0) return undefined;
  return arr[Math.floor(Math.random() * arr.length)];
}

export function pickMultiple<T>(arr: T[], count: number): T[] {
  if (!arr || arr.length === 0) return [];
  const shuffled = [...arr].sort(() => Math.random() - 0.5);
  return shuffled.slice(0, Math.min(count, arr.length));
}
