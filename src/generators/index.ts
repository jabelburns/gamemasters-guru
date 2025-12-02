import type { GMGSystemID, Theme, TagPack, ThemeID, TagPackID } from '../schema/gmgGenreEngine';
import { buildFlavorContext, type FlavorContext } from '../engine/flavorEngine';
import { buildGeneratorResult, type GeneratorResult } from '../engine/generatorPipeline';
import { getSystem } from '../systems';
import { generateName, generateCreatureName, generateItemName, generateLocationName } from '../flavor/nameFlavor';
import { extractThemeFlavor } from '../flavor/themeFlavor';
import { extractTagPackFlavor } from '../flavor/tagPackFlavor';
import {
  buildTemplateContext,
  generateNPCSummary,
  generateNPCPersonality,
  generateNPCAppearance,
  generateQuestHook,
  generateEncounterSummary,
  generateLocationSummary,
  generateLocationAtmosphere,
} from './templates';
import { deriveToneFromTheme } from './contextFlavor';

export * from './contextFlavor';
export * from './templates';
export * from './validateResult';
export * from '../schema/generatorResultTypes';
export * from '../schema/tags';

export interface GeneratorRequestByID {
  systemId: GMGSystemID;
  themeId?: ThemeID | null;
  tagPackIds?: TagPackID[];
  presetId?: string | null;
  options?: Record<string, any>;
}

export interface GeneratorRequest {
  systemId: GMGSystemID;
  theme: Theme | null;
  tagPacks: TagPack[];
  options?: Record<string, any>;
}

export type { GeneratorResult };

export function generateNPC(req: GeneratorRequest): GeneratorResult {
  const system = getSystem(req.systemId);
  if (!system) {
    throw new Error(`Unknown system: ${req.systemId}`);
  }

  const systemBlock = system.generateNPCStats(req.options || {});
  const flavorContext = buildFlavorContext({ theme: req.theme, tagPacks: req.tagPacks });
  const name = generateName(req.theme, req.tagPacks);
  
  const tone = deriveToneFromTheme(req.theme);
  const templateCtx = buildTemplateContext(
    tone,
    flavorContext.adjectives || [],
    flavorContext.npcQuirks || [],
    flavorContext.locationDescriptions || [],
    flavorContext.questHooks || [],
    [],
    []
  );
  
  const summary = generateNPCSummary(templateCtx);
  const personality = generateNPCPersonality(templateCtx);
  const appearance = generateNPCAppearance(templateCtx);
  const role = req.options?.role || pickRandomFromArray(['merchant', 'guard', 'traveler', 'scholar', 'artisan', 'noble', 'commoner']) || 'stranger';
  const hook = flavorContext.questHooks.length > 0 
    ? flavorContext.questHooks[Math.floor(Math.random() * flavorContext.questHooks.length)]
    : 'Needs help with a pressing matter.';

  const baseResult: Partial<GeneratorResult> = {
    name,
    summary,
    stats: systemBlock,
    systemBlock,
    tags: ['npc', role],
  };
  
  (baseResult as any).role = role;
  (baseResult as any).personality = personality;
  (baseResult as any).appearance = appearance;
  (baseResult as any).hook = hook;

  return buildGeneratorResult(baseResult, flavorContext, 'NPC');
}

function pickRandomFromArray<T>(arr: T[]): T | undefined {
  if (!arr || arr.length === 0) return undefined;
  return arr[Math.floor(Math.random() * arr.length)];
}

export function generateCreature(req: GeneratorRequest): GeneratorResult {
  const system = getSystem(req.systemId);
  if (!system) {
    throw new Error(`Unknown system: ${req.systemId}`);
  }

  const systemBlock = system.generateCreatureStats(req.options || {});
  const flavorContext = buildFlavorContext({ theme: req.theme, tagPacks: req.tagPacks });
  const name = generateCreatureName(req.theme, req.tagPacks, req.options?.type);

  const baseResult: Partial<GeneratorResult> = {
    name,
    stats: systemBlock,
    systemBlock,
    tags: ['creature', req.options?.type || 'beast'],
  };

  return buildGeneratorResult(baseResult, flavorContext, 'CREATURE');
}

export function generateItem(req: GeneratorRequest): GeneratorResult {
  const system = getSystem(req.systemId);
  if (!system) {
    throw new Error(`Unknown system: ${req.systemId}`);
  }

  const systemBlock = system.generateItemStats(req.options || {});
  const flavorContext = buildFlavorContext({ theme: req.theme, tagPacks: req.tagPacks });
  const name = generateItemName(req.theme, req.tagPacks, req.options?.type);

  const baseResult: Partial<GeneratorResult> = {
    name,
    stats: systemBlock,
    systemBlock,
    tags: ['item', req.options?.type || 'weapon'],
  };

  return buildGeneratorResult(baseResult, flavorContext, 'ITEM');
}

export function generateEncounter(req: GeneratorRequest): GeneratorResult {
  const system = getSystem(req.systemId);
  if (!system) {
    throw new Error(`Unknown system: ${req.systemId}`);
  }

  const encounterBlock = system.generateEncounterStats ? 
    system.generateEncounterStats(req.options || {}) : 
    { difficulty: req.options?.difficulty || 'Medium', enemies: [] };

  const flavorContext = buildFlavorContext({ theme: req.theme, tagPacks: req.tagPacks });
  const locationName = generateLocationName(req.theme, req.tagPacks);
  
  const tone = deriveToneFromTheme(req.theme);
  const templateCtx = buildTemplateContext(
    tone,
    flavorContext.adjectives || [],
    [],
    flavorContext.locationDescriptions || [],
    flavorContext.questHooks || [],
    [],
    []
  );
  
  const summary = generateEncounterSummary(templateCtx);
  const foes = encounterBlock.enemies || ['hostile forces'];
  const nonCombatOptions = ['Negotiate a truce', 'Create a distraction', 'Find an alternate route'];

  const baseResult: Partial<GeneratorResult> = {
    name: `Encounter at ${locationName}`,
    summary,
    stats: encounterBlock,
    systemBlock: encounterBlock,
    tags: ['encounter', 'combat'],
    extra: {
      location: locationName,
    },
  };
  
  (baseResult as any).situation = summary;
  (baseResult as any).foes = foes;
  (baseResult as any).nonCombatOptions = nonCombatOptions;
  (baseResult as any).difficulty = encounterBlock.difficulty || req.options?.difficulty || 'Medium';

  return buildGeneratorResult(baseResult, flavorContext, 'ENCOUNTER');
}

export function generateQuest(req: GeneratorRequest): GeneratorResult {
  const flavorContext = buildFlavorContext({ theme: req.theme, tagPacks: req.tagPacks });
  const themeFlavor = extractThemeFlavor(req.theme);
  const tagPackFlavor = extractTagPackFlavor(req.tagPacks);
  
  const tone = deriveToneFromTheme(req.theme);
  const templateCtx = buildTemplateContext(
    tone,
    flavorContext.adjectives || [],
    flavorContext.npcQuirks || [],
    flavorContext.locationDescriptions || [],
    flavorContext.questHooks || [],
    [],
    []
  );
  
  const questHook = generateQuestHook(templateCtx);
  const location = generateLocationName(req.theme, req.tagPacks);
  const questTitle = questHook.length > 40 ? `Quest: ${questHook.substring(0, 40)}...` : `Quest: ${questHook}`;
  const objectives = [
    'Investigate the disturbance',
    'Confront the source',
    'Return with proof',
  ];
  const stakes = 'Failure means dire consequences for the region.';
  const complications = ['Time is running out', 'A rival faction interferes'];
  const rewards = ['Gold', 'Reputation', 'A valuable item'];

  const baseResult: Partial<GeneratorResult> = {
    name: questTitle,
    summary: questHook,
    tags: ['quest'],
    extra: {
      location,
      themeTone: themeFlavor.tone,
    },
  };
  
  (baseResult as any).title = questTitle;
  (baseResult as any).hook = questHook;
  (baseResult as any).objective = objectives[0];
  (baseResult as any).stakes = stakes;
  (baseResult as any).complications = complications;
  (baseResult as any).rewards = rewards;

  return buildGeneratorResult(baseResult, flavorContext, 'QUEST');
}

export function generateLocation(req: GeneratorRequest): GeneratorResult {
  const flavorContext = buildFlavorContext({ theme: req.theme, tagPacks: req.tagPacks });
  const name = generateLocationName(req.theme, req.tagPacks);
  
  const tone = deriveToneFromTheme(req.theme);
  const templateCtx = buildTemplateContext(
    tone,
    flavorContext.adjectives || [],
    [],
    flavorContext.locationDescriptions || [],
    flavorContext.questHooks || [],
    [],
    []
  );
  
  const summary = generateLocationSummary(templateCtx);
  const atmosphere = generateLocationAtmosphere(templateCtx);
  const features = ['Notable landmark', 'Hidden passage', 'Ancient markings'];
  const dangers = ['Environmental hazard', 'Hostile creatures'];
  const secrets = ['Lost treasure rumored nearby'];
  const inhabitants = ['Local wildlife', 'Occasional travelers'];

  const baseResult: Partial<GeneratorResult> = {
    name,
    summary,
    tags: ['location'],
    extra: {
      treasures: [],
    },
  };
  
  (baseResult as any).atmosphere = atmosphere;
  (baseResult as any).features = features;
  (baseResult as any).dangers = dangers;
  (baseResult as any).secrets = secrets;
  (baseResult as any).inhabitants = inhabitants;

  return buildGeneratorResult(baseResult, flavorContext, 'LOCATION');
}

export interface GeneratorDebugInfo {
  request: GeneratorRequest;
  systemId: GMGSystemID;
  themeId: string | null;
  tagPackIds: string[];
  flavorContext: FlavorContext;
  systemBlock: any;
  finalResult: GeneratorResult;
}

export function generateWithDebug(
  generatorFn: (req: GeneratorRequest) => GeneratorResult,
  req: GeneratorRequest
): GeneratorDebugInfo {
  const flavorContext = buildFlavorContext({ theme: req.theme, tagPacks: req.tagPacks });
  const system = getSystem(req.systemId);
  const systemBlock = system ? system.generateNPCStats(req.options || {}) : {};

  const finalResult = generatorFn(req);

  return {
    request: req,
    systemId: req.systemId,
    themeId: req.theme?.id || null,
    tagPackIds: req.tagPacks.map(p => p.id),
    flavorContext,
    systemBlock,
    finalResult,
  };
}
