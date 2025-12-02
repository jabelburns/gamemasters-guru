/**
 * Generator Result Types
 * Standardized minimum field requirements for each generator type.
 * These ensure consistency across all generators and systems.
 */

import type { GMGSystemID, ThemeID, TagPackID } from './gmgGenreEngine';

export type GeneratorType = 'NPC' | 'QUEST' | 'ENCOUNTER' | 'LOCATION' | 'ITEM' | 'CREATURE' | 'LOOT' | 'DUNGEON' | 'FACTION' | 'SHOP' | 'TAVERN' | 'PUZZLE';

export type ToneType = 'heroic' | 'gritty' | 'whimsical' | 'horror' | 'mystic' | 'technoir' | 'neutral';

export interface BaseGeneratorResult {
  name: string;
  summary: string;
  tags: string[];
  systemId?: GMGSystemID;
  themeId?: ThemeID;
  generatorType: GeneratorType;
  flavor?: {
    adjectives: string[];
    details: string[];
    origin?: string;
    environment?: string;
  };
  stats?: Record<string, any>;
  systemBlock?: any;
  extra?: any;
}

export interface NPCResult extends BaseGeneratorResult {
  generatorType: 'NPC';
  role: string;
  personality: string;
  appearance?: string;
  hook?: string;
  motivation?: string;
  secret?: string;
}

export interface QuestResult extends BaseGeneratorResult {
  generatorType: 'QUEST';
  title: string;
  hook: string;
  objective: string;
  stakes?: string;
  complications?: string[];
  rewards?: string[];
}

export interface EncounterResult extends BaseGeneratorResult {
  generatorType: 'ENCOUNTER';
  situation: string;
  foes?: string[];
  environment?: string;
  stakes?: string;
  escalation?: string;
  nonCombatOptions?: string[];
}

export interface LocationResult extends BaseGeneratorResult {
  generatorType: 'LOCATION';
  features?: string[];
  atmosphere?: string;
  inhabitants?: string[];
  secrets?: string[];
  dangers?: string[];
}

export interface ItemResult extends BaseGeneratorResult {
  generatorType: 'ITEM';
  itemType: string;
  rarity?: string;
  properties?: string[];
  origin?: string;
  powers?: string;
  quirk?: string;
}

export interface CreatureResult extends BaseGeneratorResult {
  generatorType: 'CREATURE';
  creatureType: string;
  behavior?: string;
  habitat?: string;
  tactics?: string;
  weaknesses?: string;
  abilities?: string[];
}

export interface LootResult extends BaseGeneratorResult {
  generatorType: 'LOOT';
  items: Array<{
    name: string;
    type: string;
    value?: string;
    description?: string;
  }>;
  totalValue?: string;
}

export interface DungeonResult extends BaseGeneratorResult {
  generatorType: 'DUNGEON';
  dungeonType: string;
  rooms?: Array<{
    name: string;
    description: string;
    features?: string[];
    dangers?: string[];
  }>;
  theme?: string;
  boss?: string;
}

export interface FactionResult extends BaseGeneratorResult {
  generatorType: 'FACTION';
  type: string;
  goals?: string[];
  resources?: string[];
  rivals?: string[];
  allies?: string[];
  leader?: string;
}

export interface ShopResult extends BaseGeneratorResult {
  generatorType: 'SHOP';
  shopType: string;
  owner?: string;
  specialty?: string;
  inventory?: Array<{
    name: string;
    price?: string;
    description?: string;
  }>;
  quirk?: string;
}

export interface TavernResult extends BaseGeneratorResult {
  generatorType: 'TAVERN';
  owner?: string;
  specialty?: string;
  atmosphere?: string;
  patrons?: string[];
  rumors?: string[];
  menu?: string[];
}

export interface PuzzleResult extends BaseGeneratorResult {
  generatorType: 'PUZZLE';
  puzzleType: string;
  difficulty?: string;
  components?: string[];
  solution?: string;
  hints?: string[];
  reward?: string;
}

export type TypedGeneratorResult =
  | NPCResult
  | QuestResult
  | EncounterResult
  | LocationResult
  | ItemResult
  | CreatureResult
  | LootResult
  | DungeonResult
  | FactionResult
  | ShopResult
  | TavernResult
  | PuzzleResult;

export function isNPCResult(result: BaseGeneratorResult): result is NPCResult {
  return result.generatorType === 'NPC';
}

export function isQuestResult(result: BaseGeneratorResult): result is QuestResult {
  return result.generatorType === 'QUEST';
}

export function isEncounterResult(result: BaseGeneratorResult): result is EncounterResult {
  return result.generatorType === 'ENCOUNTER';
}

export function isLocationResult(result: BaseGeneratorResult): result is LocationResult {
  return result.generatorType === 'LOCATION';
}

export function isItemResult(result: BaseGeneratorResult): result is ItemResult {
  return result.generatorType === 'ITEM';
}

export function isCreatureResult(result: BaseGeneratorResult): result is CreatureResult {
  return result.generatorType === 'CREATURE';
}

export const REQUIRED_FIELDS: Record<GeneratorType, string[]> = {
  NPC: ['name', 'summary', 'role', 'personality'],
  QUEST: ['name', 'summary', 'title', 'hook', 'objective'],
  ENCOUNTER: ['name', 'summary', 'situation'],
  LOCATION: ['name', 'summary'],
  ITEM: ['name', 'summary', 'itemType'],
  CREATURE: ['name', 'summary', 'creatureType'],
  LOOT: ['name', 'summary', 'items'],
  DUNGEON: ['name', 'summary', 'dungeonType'],
  FACTION: ['name', 'summary', 'type'],
  SHOP: ['name', 'summary', 'shopType'],
  TAVERN: ['name', 'summary'],
  PUZZLE: ['name', 'summary', 'puzzleType'],
};

export const MAX_FIELD_LENGTHS: Record<string, number> = {
  name: 60,
  summary: 300,
  role: 50,
  personality: 150,
  appearance: 150,
  hook: 200,
  objective: 200,
  stakes: 150,
  situation: 200,
  atmosphere: 150,
  motivation: 150,
  secret: 200,
};
