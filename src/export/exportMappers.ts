/**
 * Export Mappers for GameMasters.guru
 * Converts SessionEntries to ExportEntities for export operations.
 */

import type { SessionEntry } from "../schema/gmgGenreEngine";
import type { 
  ExportEntity, 
  ExportNpc, 
  ExportQuest, 
  ExportEncounter, 
  ExportLocation,
  ExportItem,
  ExportCreature,
  ExportDungeon,
  ExportFaction,
  AiEnrichmentMeta,
  EncounterFoe,
  QuestStage,
  LocationRoom
} from "../schema/exportSchemas";

/**
 * Extract common AI enrichment metadata from session entry result
 */
function extractAiMeta(result: any): AiEnrichmentMeta | undefined {
  if (!result) return undefined;
  
  const meta: AiEnrichmentMeta = {};
  
  if (result.aiSummary) meta.summary = result.aiSummary;
  if (result.aiFlavor) meta.flavor = result.aiFlavor;
  if (result.aiHooks) meta.hooks = Array.isArray(result.aiHooks) ? result.aiHooks : [result.aiHooks];
  if (result.aiTags) meta.tags = Array.isArray(result.aiTags) ? result.aiTags : [result.aiTags];
  
  if (Object.keys(meta).length === 0) return undefined;
  return meta;
}

/**
 * Safely convert foes array to structured EncounterFoe objects
 */
function parseFoes(raw: any): EncounterFoe[] {
  if (!raw) return [];
  if (!Array.isArray(raw)) return [{ name: String(raw) }];
  
  return raw.map((foe: any) => {
    if (typeof foe === 'string') {
      return { name: foe };
    }
    return {
      name: foe.name || foe.creature || 'Unknown',
      count: foe.count || foe.quantity || 1,
      notes: foe.notes || foe.description || undefined,
      stats: foe.stats || foe.statBlock || undefined
    };
  });
}

/**
 * Safely convert stages array to structured QuestStage objects
 */
function parseQuestStages(raw: any): QuestStage[] | undefined {
  if (!raw || !Array.isArray(raw)) return undefined;
  
  return raw.map((stage: any) => {
    if (typeof stage === 'string') {
      return { title: stage, description: '' };
    }
    return {
      title: stage.title || stage.name || 'Stage',
      description: stage.description || stage.text || '',
      objectives: stage.objectives || stage.goals || undefined
    };
  });
}

/**
 * Safely convert rooms array to structured LocationRoom objects
 */
function parseRooms(raw: any): LocationRoom[] | undefined {
  if (!raw || !Array.isArray(raw)) return undefined;
  
  return raw.map((room: any) => {
    if (typeof room === 'string') {
      return { name: room, description: '' };
    }
    return {
      name: room.name || room.title || 'Room',
      description: room.description || room.text || '',
      features: room.features || undefined,
      creatures: room.creatures || room.monsters || undefined,
      treasure: room.treasure || room.loot || undefined
    };
  });
}

/**
 * Normalize array or string to string array
 */
function normalizeToArray(val: any): string[] | undefined {
  if (!val) return undefined;
  if (Array.isArray(val)) return val.map(String);
  if (typeof val === 'string') return [val];
  return undefined;
}

/**
 * Maps a SessionEntry to an ExportEntity based on its type.
 * Returns null if the entry type is not supported or data is missing.
 */
export function mapSessionEntryToExport(entry: SessionEntry): ExportEntity | null {
  const r = entry.result;
  if (!r) return null;

  const aiMeta = extractAiMeta(r);

  try {
    switch (entry.type) {
      case "NPC": {
        const npc: ExportNpc = {
          id: entry.id,
          name: r.name || r.title || "Unnamed NPC",
          type: "npc",
          systemId: entry.systemId || "GENERIC_FANTASY_SRD",
          summary: r.summary || r.description || "",
          description: r.description || r.backstory || undefined,
          traits: normalizeToArray(r.traits),
          personality: normalizeToArray(r.personality || r.personalityTraits),
          appearance: r.appearance || r.physicalDescription || undefined,
          background: r.background || r.history || undefined,
          motivations: normalizeToArray(r.motivations || r.goals),
          secrets: normalizeToArray(r.secrets),
          connections: normalizeToArray(r.connections || r.relationships),
          stats: r.stats || r.statBlock || null,
          gmNotes: entry.gmNotes || r.gmNotes || undefined,
          ai: r.aiNpcDetails || r.aiDetails || null,
          aiMeta
        };
        return npc;
      }

      case "QUEST": {
        const quest: ExportQuest = {
          id: entry.id,
          name: r.title || r.name || "Unnamed Quest",
          type: "quest",
          summary: r.summary || r.description || "",
          description: r.description || r.overview || undefined,
          objectives: normalizeToArray(r.objectives || r.goals),
          complications: normalizeToArray(r.complications || r.twists),
          rewards: normalizeToArray(r.rewards),
          npcs: normalizeToArray(r.npcs || r.characters),
          locations: normalizeToArray(r.locations),
          hooks: normalizeToArray(r.hooks || r.questHooks),
          stages: parseQuestStages(r.stages || r.phases),
          gmNotes: entry.gmNotes || r.gmNotes || undefined,
          ai: r.aiQuestDetails || r.aiDetails || null,
          aiMeta
        };
        return quest;
      }

      case "ENCOUNTER": {
        const encounter: ExportEncounter = {
          id: entry.id,
          name: r.name || r.title || "Unnamed Encounter",
          type: "encounter",
          summary: r.summary || r.description || "",
          description: r.description || r.setup || undefined,
          foes: parseFoes(r.foes || r.enemies || r.creatures || r.monsters),
          terrain: r.terrain || r.environment || undefined,
          environment: r.environment || r.setting || undefined,
          tactics: normalizeToArray(r.tactics),
          complications: normalizeToArray(r.complications || r.twists),
          rewards: normalizeToArray(r.rewards || r.treasure),
          difficulty: r.difficulty || r.encounterDifficulty || undefined,
          cr: r.cr || r.challengeRating || undefined,
          mapNotes: r.mapNotes || r.battlemap || undefined,
          gmNotes: entry.gmNotes || r.gmNotes || undefined,
          ai: r.aiEncounterDetails || r.aiDetails || null,
          aiMeta
        };
        return encounter;
      }

      case "LOCATION": {
        const loc: ExportLocation = {
          id: entry.id,
          name: r.name || r.title || "Unnamed Location",
          type: "location",
          summary: r.summary || r.description || "",
          description: r.description || r.overview || undefined,
          features: normalizeToArray(r.features || r.notableFeatures),
          atmosphere: r.atmosphere || r.ambiance || undefined,
          npcs: normalizeToArray(r.npcs || r.inhabitants),
          secrets: normalizeToArray(r.secrets || r.hiddenDetails),
          hooks: normalizeToArray(r.hooks || r.adventureHooks),
          encounters: normalizeToArray(r.encounters || r.dangers),
          rooms: parseRooms(r.rooms || r.areas),
          mapNotes: r.mapNotes || r.layoutNotes || undefined,
          gmNotes: entry.gmNotes || r.gmNotes || undefined,
          ai: r.aiLocationDetails || r.aiDetails || null,
          aiMeta
        };
        return loc;
      }

      case "ITEM":
      case "LOOT": {
        const item: ExportItem = {
          id: entry.id,
          name: r.name || r.title || "Unnamed Item",
          type: "item",
          summary: r.summary || r.description || "",
          description: r.description || r.flavorText || undefined,
          rarity: r.rarity || r.tier || undefined,
          itemType: r.itemType || r.type || r.category || undefined,
          properties: normalizeToArray(r.properties || r.abilities),
          effects: normalizeToArray(r.effects || r.magicEffects),
          attunement: r.attunement || r.requiresAttunement || undefined,
          requirements: r.requirements || r.prerequisites || undefined,
          value: r.value || r.cost || r.price || undefined,
          weight: r.weight || undefined,
          stats: r.stats || r.mechanicalProperties || null,
          lore: r.lore || r.history || undefined,
          gmNotes: entry.gmNotes || r.gmNotes || undefined,
          ai: r.aiItemDetails || r.aiDetails || null,
          aiMeta
        };
        return item;
      }

      case "CREATURE": {
        const creature: ExportCreature = {
          id: entry.id,
          name: r.name || r.title || "Unnamed Creature",
          type: "creature",
          systemId: entry.systemId || "GENERIC_FANTASY_SRD",
          summary: r.summary || r.description || "",
          description: r.description || r.flavorText || undefined,
          creatureType: r.creatureType || r.type || undefined,
          size: r.size || undefined,
          alignment: r.alignment || undefined,
          habitat: r.habitat || r.environment || undefined,
          behavior: r.behavior || r.tactics || undefined,
          abilities: normalizeToArray(r.abilities || r.specialAbilities),
          weaknesses: normalizeToArray(r.weaknesses || r.vulnerabilities),
          lore: r.lore || r.history || undefined,
          stats: r.stats || r.statBlock || null,
          gmNotes: entry.gmNotes || r.gmNotes || undefined,
          ai: r.aiCreatureDetails || r.aiDetails || null,
          aiMeta
        };
        return creature;
      }

      case "DUNGEON": {
        const dungeon: ExportDungeon = {
          id: entry.id,
          name: r.name || r.title || "Unnamed Dungeon",
          type: "dungeon",
          summary: r.summary || r.description || "",
          description: r.description || r.overview || undefined,
          theme: r.theme || r.dungeonTheme || undefined,
          rooms: parseRooms(r.rooms || r.areas),
          encounters: normalizeToArray(r.encounters),
          traps: normalizeToArray(r.traps || r.hazards),
          puzzles: normalizeToArray(r.puzzles),
          boss: r.boss || r.finalEncounter || undefined,
          treasure: normalizeToArray(r.treasure || r.loot),
          mapNotes: r.mapNotes || r.layoutNotes || undefined,
          gmNotes: entry.gmNotes || r.gmNotes || undefined,
          ai: r.aiDungeonDetails || r.aiDetails || null,
          aiMeta
        };
        return dungeon;
      }

      case "FACTION": {
        const faction: ExportFaction = {
          id: entry.id,
          name: r.name || r.title || "Unnamed Faction",
          type: "faction",
          summary: r.summary || r.description || "",
          description: r.description || r.overview || undefined,
          goals: normalizeToArray(r.goals || r.objectives),
          methods: normalizeToArray(r.methods || r.tactics),
          leadership: normalizeToArray(r.leadership || r.leaders),
          members: normalizeToArray(r.members || r.notableMembers),
          rivals: normalizeToArray(r.rivals || r.enemies),
          allies: normalizeToArray(r.allies),
          resources: normalizeToArray(r.resources),
          secrets: normalizeToArray(r.secrets),
          gmNotes: entry.gmNotes || r.gmNotes || undefined,
          ai: r.aiFactionDetails || r.aiDetails || null,
          aiMeta
        };
        return faction;
      }

      case "PUZZLE":
      case "SHOP":
      case "TAVERN":
      case "GENERIC":
      default:
        return null;
    }
  } catch (e) {
    console.error("[ExportMappers] Error mapping entry:", entry.id, e);
    return null;
  }
}

/**
 * Maps multiple SessionEntries to ExportEntities.
 * Filters out null results.
 */
export function mapSessionEntriesToExport(entries: SessionEntry[]): ExportEntity[] {
  return entries
    .map(mapSessionEntryToExport)
    .filter((e): e is ExportEntity => e !== null);
}

/**
 * Gets a display name for an entity type.
 */
export function getEntityTypeLabel(type: ExportEntity["type"] | string): string {
  const labels: Record<string, string> = {
    npc: "NPC",
    quest: "Quest",
    encounter: "Encounter",
    location: "Location",
    item: "Item",
    creature: "Creature",
    dungeon: "Dungeon",
    faction: "Faction"
  };
  return labels[type] || type;
}

/**
 * Extracts a label/title from a SessionEntry for display.
 */
export function extractEntryLabel(entry: SessionEntry): string {
  if (entry.label) return entry.label;
  const r = entry.result;
  if (!r) return `${entry.type} (${entry.id.slice(-6)})`;
  return r.name || r.title || `${entry.type} (${entry.id.slice(-6)})`;
}

/**
 * Groups export entities by type for organized output
 */
export function groupEntitiesByType(entities: ExportEntity[]): Record<string, ExportEntity[]> {
  const grouped: Record<string, ExportEntity[]> = {};
  
  for (const entity of entities) {
    const type = entity.type;
    if (!grouped[type]) {
      grouped[type] = [];
    }
    grouped[type].push(entity);
  }
  
  return grouped;
}
