/**
 * Standardized Tags Vocabulary
 * Defines canonical tag sets for consistent tagging across all generators.
 * Using these standard tags enables filtering, searching, and future logic.
 */

export const NPC_ROLE_TAGS = [
  'merchant', 'noble', 'criminal', 'sage', 'soldier', 'healer',
  'artisan', 'priest', 'scholar', 'guard', 'performer', 'servant',
  'leader', 'outcast', 'traveler', 'spy', 'assassin', 'diplomat',
  'farmer', 'hunter', 'miner', 'sailor', 'innkeeper', 'smith',
  'mystic', 'hermit', 'beggar', 'thief', 'mercenary', 'knight'
] as const;

export const NPC_TONE_TAGS = [
  'friendly', 'suspicious', 'hostile', 'tragic', 'comic', 'mysterious',
  'helpful', 'greedy', 'proud', 'humble', 'nervous', 'confident',
  'secretive', 'boastful', 'melancholy', 'cheerful', 'cunning', 'naive'
] as const;

export const NPC_PLOT_TAGS = [
  'questgiver', 'rival', 'mentor', 'villain', 'ally', 'informant',
  'obstacle', 'contact', 'victim', 'witness', 'traitor', 'redeemed',
  'patron', 'target', 'messenger', 'guide', 'guardian', 'fugitive'
] as const;

export const QUEST_TYPE_TAGS = [
  'investigation', 'escort', 'dungeon', 'heist', 'social', 'exploration',
  'rescue', 'delivery', 'hunt', 'defense', 'infiltration', 'diplomacy',
  'retrieval', 'sabotage', 'competition', 'mystery', 'survival', 'revenge'
] as const;

export const QUEST_STAKES_TAGS = [
  'town_safety', 'personal_reputation', 'faction_power', 'wealth',
  'life_death', 'world_fate', 'family_honor', 'knowledge', 'freedom',
  'love', 'territory', 'artifact', 'legacy', 'justice', 'survival'
] as const;

export const ENCOUNTER_TYPE_TAGS = [
  'combat', 'social', 'hazard', 'puzzle', 'stealth', 'chase',
  'negotiation', 'trap', 'ambush', 'exploration', 'ritual', 'competition'
] as const;

export const ENCOUNTER_THREAT_TAGS = [
  'trivial', 'low', 'medium', 'high', 'deadly', 'overwhelming'
] as const;

export const LOCATION_TYPE_TAGS = [
  'dungeon', 'wilderness', 'urban', 'settlement', 'ruins', 'sacred',
  'underground', 'aquatic', 'aerial', 'planar', 'mobile', 'hidden'
] as const;

export const LOCATION_ATMOSPHERE_TAGS = [
  'ominous', 'peaceful', 'busy', 'abandoned', 'mysterious', 'festive',
  'dangerous', 'ancient', 'corrupted', 'holy', 'industrial', 'natural'
] as const;

export const ITEM_RARITY_TAGS = [
  'common', 'uncommon', 'rare', 'very_rare', 'legendary', 'artifact', 'unique'
] as const;

export const ITEM_TYPE_TAGS = [
  'weapon', 'armor', 'accessory', 'consumable', 'tool', 'treasure',
  'scroll', 'potion', 'wand', 'staff', 'ring', 'amulet', 'book', 'key'
] as const;

export const CREATURE_TYPE_TAGS = [
  'beast', 'humanoid', 'undead', 'fiend', 'celestial', 'elemental',
  'fey', 'dragon', 'aberration', 'construct', 'giant', 'monstrosity',
  'ooze', 'plant', 'swarm', 'spirit', 'machine', 'alien'
] as const;

export const CREATURE_ROLE_TAGS = [
  'brute', 'artillery', 'controller', 'lurker', 'skirmisher', 'leader',
  'minion', 'solo', 'elite', 'standard', 'hazard', 'companion'
] as const;

export const FACTION_TYPE_TAGS = [
  'guild', 'cult', 'military', 'political', 'criminal', 'religious',
  'mercantile', 'academic', 'noble_house', 'secret_society', 'tribe'
] as const;

export const BIOME_TAGS = [
  'forest', 'mountain', 'desert', 'swamp', 'tundra', 'plains',
  'jungle', 'coast', 'volcanic', 'cavern', 'urban', 'ruins'
] as const;

export type NPCRoleTag = typeof NPC_ROLE_TAGS[number];
export type NPCToneTag = typeof NPC_TONE_TAGS[number];
export type NPCPlotTag = typeof NPC_PLOT_TAGS[number];
export type QuestTypeTag = typeof QUEST_TYPE_TAGS[number];
export type QuestStakesTag = typeof QUEST_STAKES_TAGS[number];
export type EncounterTypeTag = typeof ENCOUNTER_TYPE_TAGS[number];
export type EncounterThreatTag = typeof ENCOUNTER_THREAT_TAGS[number];
export type LocationTypeTag = typeof LOCATION_TYPE_TAGS[number];
export type LocationAtmosphereTag = typeof LOCATION_ATMOSPHERE_TAGS[number];
export type ItemRarityTag = typeof ITEM_RARITY_TAGS[number];
export type ItemTypeTag = typeof ITEM_TYPE_TAGS[number];
export type CreatureTypeTag = typeof CREATURE_TYPE_TAGS[number];
export type CreatureRoleTag = typeof CREATURE_ROLE_TAGS[number];
export type FactionTypeTag = typeof FACTION_TYPE_TAGS[number];
export type BiomeTag = typeof BIOME_TAGS[number];

export type StandardTag =
  | NPCRoleTag
  | NPCToneTag
  | NPCPlotTag
  | QuestTypeTag
  | QuestStakesTag
  | EncounterTypeTag
  | EncounterThreatTag
  | LocationTypeTag
  | LocationAtmosphereTag
  | ItemRarityTag
  | ItemTypeTag
  | CreatureTypeTag
  | CreatureRoleTag
  | FactionTypeTag
  | BiomeTag;

const ALL_STANDARD_TAGS = new Set<string>([
  ...NPC_ROLE_TAGS,
  ...NPC_TONE_TAGS,
  ...NPC_PLOT_TAGS,
  ...QUEST_TYPE_TAGS,
  ...QUEST_STAKES_TAGS,
  ...ENCOUNTER_TYPE_TAGS,
  ...ENCOUNTER_THREAT_TAGS,
  ...LOCATION_TYPE_TAGS,
  ...LOCATION_ATMOSPHERE_TAGS,
  ...ITEM_RARITY_TAGS,
  ...ITEM_TYPE_TAGS,
  ...CREATURE_TYPE_TAGS,
  ...CREATURE_ROLE_TAGS,
  ...FACTION_TYPE_TAGS,
  ...BIOME_TAGS,
]);

export function isStandardTag(tag: string): boolean {
  return ALL_STANDARD_TAGS.has(tag.toLowerCase());
}

export function normalizeTag(tag: string): string {
  return tag.toLowerCase().trim().replace(/\s+/g, '_');
}

export function normalizeTags(tags: string[]): string[] {
  return [...new Set(tags.map(normalizeTag))];
}

export function findMatchingStandardTag(input: string): string | null {
  const normalized = normalizeTag(input);
  if (ALL_STANDARD_TAGS.has(normalized)) {
    return normalized;
  }
  
  for (const tag of ALL_STANDARD_TAGS) {
    if (tag.includes(normalized) || normalized.includes(tag)) {
      return tag;
    }
  }
  
  return null;
}

export function mapToStandardTags(rawTags: string[]): string[] {
  const result: string[] = [];
  
  for (const raw of rawTags) {
    const standard = findMatchingStandardTag(raw);
    if (standard) {
      result.push(standard);
    } else {
      result.push(normalizeTag(raw));
    }
  }
  
  return [...new Set(result)];
}

export function getTagsForGeneratorType(
  generatorType: string
): readonly string[] {
  switch (generatorType.toUpperCase()) {
    case 'NPC':
      return [...NPC_ROLE_TAGS, ...NPC_TONE_TAGS, ...NPC_PLOT_TAGS];
    case 'QUEST':
      return [...QUEST_TYPE_TAGS, ...QUEST_STAKES_TAGS];
    case 'ENCOUNTER':
      return [...ENCOUNTER_TYPE_TAGS, ...ENCOUNTER_THREAT_TAGS];
    case 'LOCATION':
      return [...LOCATION_TYPE_TAGS, ...LOCATION_ATMOSPHERE_TAGS, ...BIOME_TAGS];
    case 'ITEM':
      return [...ITEM_TYPE_TAGS, ...ITEM_RARITY_TAGS];
    case 'CREATURE':
      return [...CREATURE_TYPE_TAGS, ...CREATURE_ROLE_TAGS];
    case 'FACTION':
      return FACTION_TYPE_TAGS;
    default:
      return [];
  }
}
