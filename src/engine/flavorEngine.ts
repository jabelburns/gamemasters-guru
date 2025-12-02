import type { Theme, TagPack } from '../schema/gmgGenreEngine';

export interface FlavorContext {
  themeName: string | null;
  adjectives: string[];
  npcQuirks: string[];
  creatureTraits: string[];
  locationDescriptions: string[];
  questHooks: string[];
  events: string[];
  itemDescriptors: string[];
}

export interface FlavorOptions {
  theme?: Theme | null;
  tagPacks?: TagPack[];
  count?: number;
}

function sampleArray<T>(arr: T[], count: number): T[] {
  if (!arr || arr.length === 0) return [];
  const shuffled = [...arr].sort(() => Math.random() - 0.5);
  return shuffled.slice(0, Math.min(count, arr.length));
}

export function buildFlavorContext(options: FlavorOptions): FlavorContext {
  const { theme, tagPacks = [], count = 5 } = options;

  const context: FlavorContext = {
    themeName: theme?.displayName || null,
    adjectives: [],
    npcQuirks: [],
    creatureTraits: [],
    locationDescriptions: [],
    questHooks: [],
    events: [],
    itemDescriptors: [],
  };

  if (theme) {
    context.adjectives.push(...sampleArray(theme.exampleAdjectives || [], count));
    context.npcQuirks.push(...sampleArray(theme.npcArchetypes || [], count));
    context.locationDescriptions.push(...sampleArray(theme.environmentFlavors || [], count));
  }

  for (const pack of tagPacks) {
    if (pack.tags) {
      context.adjectives.push(...sampleArray(pack.tags.adjectives || [], Math.ceil(count / 2)));
      context.npcQuirks.push(...sampleArray(pack.tags.npcTraits || [], Math.ceil(count / 2)));
      context.creatureTraits.push(...sampleArray(pack.tags.creatureTraits || [], Math.ceil(count / 2)));
      context.locationDescriptions.push(...sampleArray(pack.tags.locationFlavors || [], Math.ceil(count / 2)));
      context.questHooks.push(...sampleArray(pack.tags.questHooks || [], Math.ceil(count / 2)));
      context.events.push(...sampleArray(pack.tags.events || [], Math.ceil(count / 2)));
      context.itemDescriptors.push(...sampleArray(pack.tags.itemFlavors || [], Math.ceil(count / 2)));
    }
  }

  return context;
}

export function getRandomAdjective(context: FlavorContext): string {
  if (context.adjectives.length === 0) return '';
  return context.adjectives[Math.floor(Math.random() * context.adjectives.length)];
}

export function getRandomQuirk(context: FlavorContext): string {
  if (context.npcQuirks.length === 0) return '';
  return context.npcQuirks[Math.floor(Math.random() * context.npcQuirks.length)];
}

export function getRandomTrait(context: FlavorContext): string {
  if (context.creatureTraits.length === 0) return '';
  return context.creatureTraits[Math.floor(Math.random() * context.creatureTraits.length)];
}

export function getRandomLocation(context: FlavorContext): string {
  if (context.locationDescriptions.length === 0) return '';
  return context.locationDescriptions[Math.floor(Math.random() * context.locationDescriptions.length)];
}

export function getRandomQuestHook(context: FlavorContext): string {
  if (context.questHooks.length === 0) return '';
  return context.questHooks[Math.floor(Math.random() * context.questHooks.length)];
}

export function getRandomEvent(context: FlavorContext): string {
  if (context.events.length === 0) return '';
  return context.events[Math.floor(Math.random() * context.events.length)];
}

export function getRandomItemDescriptor(context: FlavorContext): string {
  if (context.itemDescriptors.length === 0) return '';
  return context.itemDescriptors[Math.floor(Math.random() * context.itemDescriptors.length)];
}

export function buildFlavoredDescription(baseDescription: string, context: FlavorContext): string {
  const adjective = getRandomAdjective(context);
  const detail = getRandomTrait(context) || getRandomQuirk(context);

  let enhanced = baseDescription;

  if (adjective) {
    enhanced = `${adjective.charAt(0).toUpperCase() + adjective.slice(1)}. ${enhanced}`;
  }

  if (detail) {
    enhanced = `${enhanced} ${detail}`;
  }

  return enhanced.trim();
}

export function buildPromptInjection(context: FlavorContext): string {
  const lines: string[] = [];

  if (context.themeName) {
    lines.push(`Theme: ${context.themeName}`);
  }

  if (context.adjectives.length > 0) {
    lines.push(`Tone: ${context.adjectives.slice(0, 3).join(', ')}`);
  }

  if (context.npcQuirks.length > 0) {
    lines.push(`NPC Flavor: ${context.npcQuirks[0]}`);
  }

  if (context.creatureTraits.length > 0) {
    lines.push(`Creature Flavor: ${context.creatureTraits[0]}`);
  }

  if (context.locationDescriptions.length > 0) {
    lines.push(`Setting: ${context.locationDescriptions[0]}`);
  }

  return lines.join('\n');
}
