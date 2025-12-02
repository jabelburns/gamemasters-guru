import type { GMGSystemID, Theme, TagPack } from '../schema/gmgGenreEngine';
import { buildFlavorContext, type FlavorContext } from './flavorEngine';
import type { GeneratorType, BaseGeneratorResult } from '../schema/generatorResultTypes';
import { mapToStandardTags } from '../schema/tags';
import { validateGeneratorResult } from '../generators/validateResult';

export interface GeneratorRequest {
  systemId: GMGSystemID;
  theme: Theme | null;
  tagPacks: TagPack[];
  options?: Record<string, any>;
  generatorType?: GeneratorType;
}

export interface GeneratorResult {
  name?: string;
  summary?: string;
  description?: string;
  stats?: Record<string, any>;
  tags?: string[];
  flavor?: {
    adjectives: string[];
    details: string[];
    origin?: string;
    environment?: string;
  };
  systemBlock?: any;
  extra?: any;
  generatorType?: GeneratorType;
}

const MAX_FIELD_LENGTHS: Record<string, number> = {
  name: 60,
  summary: 300,
  description: 300,
  role: 50,
  personality: 150,
  appearance: 150,
  hook: 200,
  objective: 200,
  situation: 200,
};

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

function trimStringFields(result: GeneratorResult): GeneratorResult {
  const trimmed = { ...result };
  
  for (const [field, maxLen] of Object.entries(MAX_FIELD_LENGTHS)) {
    const key = field as keyof GeneratorResult;
    const value = trimmed[key];
    if (typeof value === 'string' && value.length > maxLen) {
      (trimmed as any)[key] = truncateToSentence(value, maxLen);
    }
  }
  
  return trimmed;
}

export function pickRandom<T>(arr: T[]): T | undefined {
  if (!arr || arr.length === 0) return undefined;
  return arr[Math.floor(Math.random() * arr.length)];
}

export function pickMultiple<T>(arr: T[], count: number): T[] {
  if (!arr || arr.length === 0) return [];
  const shuffled = [...arr].sort(() => Math.random() - 0.5);
  return shuffled.slice(0, Math.min(count, arr.length));
}

export function buildGeneratorResult(
  base: Partial<GeneratorResult>,
  flavorContext: FlavorContext,
  generatorType?: GeneratorType
): GeneratorResult {
  const safeAdjectives = flavorContext.adjectives || [];
  const safeDetails: string[] = [];

  if (flavorContext.npcQuirks?.length) {
    safeDetails.push(...pickMultiple(flavorContext.npcQuirks, 1));
  }
  if (flavorContext.creatureTraits?.length) {
    safeDetails.push(...pickMultiple(flavorContext.creatureTraits, 1));
  }
  if (flavorContext.locationDescriptions?.length) {
    safeDetails.push(...pickMultiple(flavorContext.locationDescriptions, 1));
  }
  if (flavorContext.questHooks?.length) {
    safeDetails.push(...pickMultiple(flavorContext.questHooks, 1));
  }

  const rawTags = base.tags || [];
  const normalizedTags = mapToStandardTags(rawTags);

  const result: GeneratorResult = {
    ...base,
    name: base.name || 'Unnamed',
    summary: base.summary || base.description || '',
    description: base.description || '',
    stats: base.stats || {},
    tags: normalizedTags,
    flavor: {
      adjectives: pickMultiple(safeAdjectives, 4),
      details: safeDetails.slice(0, 4),
      origin: pickRandom(flavorContext.locationDescriptions),
      environment: pickRandom(flavorContext.events),
    },
    systemBlock: base.systemBlock || null,
    extra: base.extra || null,
    generatorType: generatorType,
  };

  const trimmed = trimStringFields(result);
  
  if (generatorType) {
    return validateGeneratorResult(trimmed, generatorType);
  }
  
  return trimmed;
}

export function mergeFlavorIntoDescription(
  baseDescription: string,
  flavorContext: FlavorContext
): string {
  const adjective = pickRandom(flavorContext.adjectives);
  const detail = pickRandom(flavorContext.creatureTraits) || pickRandom(flavorContext.npcQuirks);

  let enhanced = baseDescription;

  if (adjective && !enhanced.toLowerCase().includes(adjective.toLowerCase())) {
    enhanced = `${adjective.charAt(0).toUpperCase() + adjective.slice(1)}. ${enhanced}`;
  }

  if (detail) {
    enhanced = `${enhanced} ${detail}`;
  }

  return enhanced.trim();
}

export interface SystemPlugin {
  systemId: GMGSystemID;
  generateNPCBlock: (options: Record<string, any>) => Record<string, any>;
  generateCreatureBlock: (options: Record<string, any>) => Record<string, any>;
  generateItemBlock: (options: Record<string, any>) => Record<string, any>;
  generateQuestBlock?: (options: Record<string, any>) => Record<string, any>;
  generateEncounterBlock?: (options: Record<string, any>) => Record<string, any>;
}

const systemPluginRegistry: Map<GMGSystemID, SystemPlugin> = new Map();

export function registerSystemPlugin(plugin: SystemPlugin): void {
  systemPluginRegistry.set(plugin.systemId, plugin);
}

export function getSystemPlugin(systemId: GMGSystemID): SystemPlugin | undefined {
  return systemPluginRegistry.get(systemId);
}

export function getAllSystemPlugins(): SystemPlugin[] {
  return Array.from(systemPluginRegistry.values());
}
