/**
 * Generator Result Validator
 * Ensures all generator results meet minimum quality standards.
 * Fills defaults, trims lengths, normalizes data, removes malformed content.
 */

import type {
  BaseGeneratorResult,
  GeneratorType,
  NPCResult,
  QuestResult,
  EncounterResult,
  LocationResult,
  ItemResult,
  CreatureResult,
  REQUIRED_FIELDS,
  MAX_FIELD_LENGTHS,
  TypedGeneratorResult,
} from '../schema/generatorResultTypes';
import { normalizeTags, mapToStandardTags } from '../schema/tags';

export interface ValidationOptions {
  strictMode?: boolean;
  normalizeTagsToStandard?: boolean;
  trimToMaxLength?: boolean;
  fillDefaults?: boolean;
}

const DEFAULT_OPTIONS: ValidationOptions = {
  strictMode: false,
  normalizeTagsToStandard: true,
  trimToMaxLength: true,
  fillDefaults: true,
};

const DEFAULT_VALUES: Record<string, string> = {
  name: 'Unnamed',
  summary: 'No description available.',
  role: 'stranger',
  personality: 'Reserved and cautious.',
  title: 'Untitled Quest',
  hook: 'Adventure awaits.',
  objective: 'Complete the task.',
  situation: 'A tense situation unfolds.',
  itemType: 'miscellaneous',
  creatureType: 'unknown',
  dungeonType: 'ruins',
  shopType: 'general store',
  puzzleType: 'logic',
  type: 'unknown',
};

export function validateGeneratorResult<T extends BaseGeneratorResult>(
  result: Partial<T>,
  generatorType: GeneratorType,
  options: ValidationOptions = {}
): T {
  const opts = { ...DEFAULT_OPTIONS, ...options };
  const validated = { ...result } as T;
  
  validated.generatorType = generatorType;
  
  if (opts.fillDefaults) {
    fillRequiredDefaults(validated, generatorType);
  }
  
  if (opts.trimToMaxLength) {
    trimFieldLengths(validated);
  }
  
  normalizeArrayFields(validated);
  
  if (opts.normalizeTagsToStandard && validated.tags) {
    validated.tags = mapToStandardTags(validated.tags);
  }
  
  cleanWhitespace(validated);
  
  removeInvalidValues(validated);
  
  if (validated.flavor) {
    validated.flavor = validateFlavor(validated.flavor);
  }
  
  return validated;
}

function fillRequiredDefaults(result: any, generatorType: GeneratorType): void {
  result.name = ensureString(result.name, DEFAULT_VALUES.name);
  result.summary = ensureString(result.summary, result.description || DEFAULT_VALUES.summary);
  result.tags = ensureArray(result.tags);
  
  switch (generatorType) {
    case 'NPC':
      result.role = ensureString(result.role, DEFAULT_VALUES.role);
      result.personality = ensureString(result.personality, DEFAULT_VALUES.personality);
      break;
    case 'QUEST':
      result.title = ensureString(result.title, result.name || DEFAULT_VALUES.title);
      result.hook = ensureString(result.hook, DEFAULT_VALUES.hook);
      result.objective = ensureString(result.objective, DEFAULT_VALUES.objective);
      result.complications = ensureArray(result.complications);
      result.rewards = ensureArray(result.rewards);
      break;
    case 'ENCOUNTER':
      result.situation = ensureString(result.situation, result.summary || DEFAULT_VALUES.situation);
      result.foes = ensureArray(result.foes);
      result.nonCombatOptions = ensureArray(result.nonCombatOptions);
      break;
    case 'LOCATION':
      result.features = ensureArray(result.features);
      result.inhabitants = ensureArray(result.inhabitants);
      result.secrets = ensureArray(result.secrets);
      result.dangers = ensureArray(result.dangers);
      break;
    case 'ITEM':
      result.itemType = ensureString(result.itemType, result.type || DEFAULT_VALUES.itemType);
      result.properties = ensureArray(result.properties);
      break;
    case 'CREATURE':
      result.creatureType = ensureString(result.creatureType, result.type || DEFAULT_VALUES.creatureType);
      result.abilities = ensureArray(result.abilities);
      break;
    case 'LOOT':
      result.items = ensureArray(result.items);
      break;
    case 'DUNGEON':
      result.dungeonType = ensureString(result.dungeonType, DEFAULT_VALUES.dungeonType);
      result.rooms = ensureArray(result.rooms);
      break;
    case 'FACTION':
      result.type = ensureString(result.type, DEFAULT_VALUES.type);
      result.goals = ensureArray(result.goals);
      result.resources = ensureArray(result.resources);
      break;
    case 'SHOP':
      result.shopType = ensureString(result.shopType, DEFAULT_VALUES.shopType);
      result.inventory = ensureArray(result.inventory);
      break;
    case 'TAVERN':
      result.patrons = ensureArray(result.patrons);
      result.rumors = ensureArray(result.rumors);
      result.menu = ensureArray(result.menu);
      break;
    case 'PUZZLE':
      result.puzzleType = ensureString(result.puzzleType, DEFAULT_VALUES.puzzleType);
      result.components = ensureArray(result.components);
      result.hints = ensureArray(result.hints);
      break;
  }
}

function trimFieldLengths(result: any): void {
  const maxLengths: Record<string, number> = {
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
    title: 80,
    environment: 150,
    behavior: 150,
    habitat: 100,
    tactics: 150,
    powers: 200,
    origin: 150,
    quirk: 100,
    specialty: 100,
    description: 300,
  };
  
  for (const [field, maxLen] of Object.entries(maxLengths)) {
    if (typeof result[field] === 'string' && result[field].length > maxLen) {
      result[field] = truncateToSentence(result[field], maxLen);
    }
  }
}

function truncateToSentence(text: string, maxLength: number): string {
  if (text.length <= maxLength) return text;
  
  const truncated = text.substring(0, maxLength);
  
  const lastPeriod = truncated.lastIndexOf('.');
  const lastExclaim = truncated.lastIndexOf('!');
  const lastQuestion = truncated.lastIndexOf('?');
  
  const lastSentenceEnd = Math.max(lastPeriod, lastExclaim, lastQuestion);
  
  if (lastSentenceEnd > maxLength * 0.5) {
    return truncated.substring(0, lastSentenceEnd + 1);
  }
  
  const lastSpace = truncated.lastIndexOf(' ');
  if (lastSpace > maxLength * 0.7) {
    return truncated.substring(0, lastSpace) + '...';
  }
  
  return truncated + '...';
}

function normalizeArrayFields(result: any): void {
  const arrayFields = [
    'tags', 'complications', 'rewards', 'foes', 'nonCombatOptions',
    'features', 'inhabitants', 'secrets', 'dangers', 'properties',
    'abilities', 'items', 'rooms', 'goals', 'resources', 'rivals',
    'allies', 'inventory', 'patrons', 'rumors', 'menu', 'components',
    'hints', 'relationships', 'followUps', 'sensoryDetails',
    'notableFeatures', 'legends',
  ];
  
  for (const field of arrayFields) {
    if (result[field] !== undefined) {
      if (typeof result[field] === 'string') {
        result[field] = result[field]
          .split(/[,;]/)
          .map((s: string) => s.trim())
          .filter((s: string) => s.length > 0);
      } else if (Array.isArray(result[field])) {
        result[field] = result[field]
          .filter((item: any) => item !== null && item !== undefined)
          .map((item: any) => typeof item === 'string' ? item.trim() : item)
          .filter((item: any) => {
            if (typeof item === 'string') return item.length > 0;
            return true;
          });
        
        if (field === 'tags') {
          result[field] = [...new Set(result[field])];
        }
      }
    }
  }
}

function cleanWhitespace(result: any): void {
  for (const [key, value] of Object.entries(result)) {
    if (typeof value === 'string') {
      result[key] = value.trim().replace(/\s+/g, ' ');
    } else if (Array.isArray(value)) {
      result[key] = value.map((item: any) => {
        if (typeof item === 'string') {
          return item.trim().replace(/\s+/g, ' ');
        }
        return item;
      });
    }
  }
}

function removeInvalidValues(result: any): void {
  for (const [key, value] of Object.entries(result)) {
    if (value === null || value === undefined || value === '') {
      if (!['extra', 'systemBlock', 'stats'].includes(key)) {
        delete result[key];
      }
    }
    
    if (typeof value === 'string') {
      const lower = value.toLowerCase();
      if (
        lower === 'unnamed' ||
        lower === 'unknown' ||
        lower === 'none' ||
        lower === 'n/a' ||
        lower === 'undefined' ||
        lower === 'null'
      ) {
        if (!['name', 'role', 'type'].includes(key)) {
          delete result[key];
        }
      }
    }
  }
}

function validateFlavor(flavor: any): any {
  return {
    adjectives: ensureArray(flavor?.adjectives).slice(0, 5),
    details: ensureArray(flavor?.details).slice(0, 5),
    origin: flavor?.origin || undefined,
    environment: flavor?.environment || undefined,
  };
}

function ensureString(value: any, defaultValue: string): string {
  if (typeof value === 'string' && value.trim().length > 0) {
    return value.trim();
  }
  return defaultValue;
}

function ensureArray<T>(value: any): T[] {
  if (Array.isArray(value)) {
    return value;
  }
  if (typeof value === 'string' && value.trim().length > 0) {
    return value.split(/[,;]/).map(s => s.trim()).filter(s => s.length > 0) as T[];
  }
  return [];
}

export function validateNPCResult(result: Partial<NPCResult>): NPCResult {
  return validateGeneratorResult(result, 'NPC') as NPCResult;
}

export function validateQuestResult(result: Partial<QuestResult>): QuestResult {
  return validateGeneratorResult(result, 'QUEST') as QuestResult;
}

export function validateEncounterResult(result: Partial<EncounterResult>): EncounterResult {
  return validateGeneratorResult(result, 'ENCOUNTER') as EncounterResult;
}

export function validateLocationResult(result: Partial<LocationResult>): LocationResult {
  return validateGeneratorResult(result, 'LOCATION') as LocationResult;
}

export function validateItemResult(result: Partial<ItemResult>): ItemResult {
  return validateGeneratorResult(result, 'ITEM') as ItemResult;
}

export function validateCreatureResult(result: Partial<CreatureResult>): CreatureResult {
  return validateGeneratorResult(result, 'CREATURE') as CreatureResult;
}

export function isValidResult(result: any, generatorType: GeneratorType): boolean {
  if (!result || typeof result !== 'object') return false;
  if (!result.name || typeof result.name !== 'string') return false;
  if (result.name.toLowerCase() === 'unnamed' && !result.summary) return false;
  
  switch (generatorType) {
    case 'NPC':
      return !!result.role;
    case 'QUEST':
      return !!(result.hook || result.objective);
    case 'ENCOUNTER':
      return !!(result.situation || result.summary);
    case 'LOCATION':
      return !!(result.summary || result.features?.length);
    default:
      return true;
  }
}

export function getValidationErrors(result: any, generatorType: GeneratorType): string[] {
  const errors: string[] = [];
  
  if (!result || typeof result !== 'object') {
    errors.push('Result is not a valid object');
    return errors;
  }
  
  if (!result.name || result.name.toLowerCase() === 'unnamed') {
    errors.push('Missing or invalid name');
  }
  
  if (!result.summary && !result.description) {
    errors.push('Missing summary/description');
  }
  
  switch (generatorType) {
    case 'NPC':
      if (!result.role) errors.push('NPC missing role');
      if (!result.personality) errors.push('NPC missing personality');
      break;
    case 'QUEST':
      if (!result.hook) errors.push('Quest missing hook');
      if (!result.objective) errors.push('Quest missing objective');
      break;
    case 'ENCOUNTER':
      if (!result.situation && !result.summary) errors.push('Encounter missing situation');
      break;
  }
  
  return errors;
}
