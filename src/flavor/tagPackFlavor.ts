import type { TagPack } from '../schema/gmgGenreEngine';

export interface TagPackFlavorContext {
  packNames: string[];
  npcTraits: string[];
  creatureTraits: string[];
  itemFlavors: string[];
  locationFlavors: string[];
  questHooks: string[];
  events: string[];
  adjectives: string[];
}

function sampleArray<T>(arr: T[], count: number): T[] {
  if (!arr || arr.length === 0) return [];
  const shuffled = [...arr].sort(() => Math.random() - 0.5);
  return shuffled.slice(0, Math.min(count, arr.length));
}

export function extractTagPackFlavor(tagPacks: TagPack[], sampleCount: number = 3): TagPackFlavorContext {
  const context: TagPackFlavorContext = {
    packNames: [],
    npcTraits: [],
    creatureTraits: [],
    itemFlavors: [],
    locationFlavors: [],
    questHooks: [],
    events: [],
    adjectives: [],
  };

  for (const pack of tagPacks) {
    context.packNames.push(pack.displayName);

    if (pack.tags) {
      context.npcTraits.push(...sampleArray(pack.tags.npcTraits || [], sampleCount));
      context.creatureTraits.push(...sampleArray(pack.tags.creatureTraits || [], sampleCount));
      context.itemFlavors.push(...sampleArray(pack.tags.itemFlavors || [], sampleCount));
      context.locationFlavors.push(...sampleArray(pack.tags.locationFlavors || [], sampleCount));
      context.questHooks.push(...sampleArray(pack.tags.questHooks || [], sampleCount));
      context.events.push(...sampleArray(pack.tags.events || [], sampleCount));
      context.adjectives.push(...sampleArray(pack.tags.adjectives || [], sampleCount));
    }
  }

  return context;
}

export function getRandomNPCTrait(tagPacks: TagPack[]): string | null {
  const allTraits: string[] = [];
  for (const pack of tagPacks) {
    if (pack.tags?.npcTraits) {
      allTraits.push(...pack.tags.npcTraits);
    }
  }
  if (allTraits.length === 0) return null;
  return allTraits[Math.floor(Math.random() * allTraits.length)];
}

export function getRandomCreatureTrait(tagPacks: TagPack[]): string | null {
  const allTraits: string[] = [];
  for (const pack of tagPacks) {
    if (pack.tags?.creatureTraits) {
      allTraits.push(...pack.tags.creatureTraits);
    }
  }
  if (allTraits.length === 0) return null;
  return allTraits[Math.floor(Math.random() * allTraits.length)];
}

export function getRandomItemFlavor(tagPacks: TagPack[]): string | null {
  const allFlavors: string[] = [];
  for (const pack of tagPacks) {
    if (pack.tags?.itemFlavors) {
      allFlavors.push(...pack.tags.itemFlavors);
    }
  }
  if (allFlavors.length === 0) return null;
  return allFlavors[Math.floor(Math.random() * allFlavors.length)];
}

export function getRandomLocationFlavor(tagPacks: TagPack[]): string | null {
  const allFlavors: string[] = [];
  for (const pack of tagPacks) {
    if (pack.tags?.locationFlavors) {
      allFlavors.push(...pack.tags.locationFlavors);
    }
  }
  if (allFlavors.length === 0) return null;
  return allFlavors[Math.floor(Math.random() * allFlavors.length)];
}

export function getRandomQuestHook(tagPacks: TagPack[]): string | null {
  const allHooks: string[] = [];
  for (const pack of tagPacks) {
    if (pack.tags?.questHooks) {
      allHooks.push(...pack.tags.questHooks);
    }
  }
  if (allHooks.length === 0) return null;
  return allHooks[Math.floor(Math.random() * allHooks.length)];
}

export function getRandomEvent(tagPacks: TagPack[]): string | null {
  const allEvents: string[] = [];
  for (const pack of tagPacks) {
    if (pack.tags?.events) {
      allEvents.push(...pack.tags.events);
    }
  }
  if (allEvents.length === 0) return null;
  return allEvents[Math.floor(Math.random() * allEvents.length)];
}

export function getRandomAdjective(tagPacks: TagPack[]): string | null {
  const allAdjectives: string[] = [];
  for (const pack of tagPacks) {
    if (pack.tags?.adjectives) {
      allAdjectives.push(...pack.tags.adjectives);
    }
  }
  if (allAdjectives.length === 0) return null;
  return allAdjectives[Math.floor(Math.random() * allAdjectives.length)];
}

export function buildTagPackPromptSection(tagPacks: TagPack[]): string {
  if (tagPacks.length === 0) {
    return '';
  }

  const context = extractTagPackFlavor(tagPacks, 2);
  const lines: string[] = [
    `Flavor Packs: ${context.packNames.join(', ')}`,
  ];

  if (context.adjectives.length > 0) {
    lines.push(`Tone Adjectives: ${context.adjectives.slice(0, 4).join(', ')}`);
  }

  if (context.npcTraits.length > 0) {
    lines.push(`NPC Flavor: ${context.npcTraits[0]}`);
  }

  if (context.locationFlavors.length > 0) {
    lines.push(`Location Flavor: ${context.locationFlavors[0]}`);
  }

  return lines.join('\n');
}
