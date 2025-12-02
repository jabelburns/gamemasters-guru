/**
 * Export Schemas for GameMasters.guru
 * Defines unified export types for NPCs, Quests, Encounters, Locations, and Campaigns.
 * These schemas are used for Markdown, HTML, and VTT JSON exports.
 */

export const EXPORT_SCHEMA_VERSION = "gmg-export-v1";

import type { 
  AiNpcDetails, 
  AiQuestDetails, 
  AiEncounterDetails, 
  AiLocationDetails,
  AiItemDetails,
  AiCreatureDetails
} from "./aiContent";

/**
 * Common metadata for AI enrichment
 */
export interface AiEnrichmentMeta {
  summary?: string;
  flavor?: string;
  hooks?: string[];
  tags?: string[];
}

/**
 * ExportNpc - Unified NPC export structure
 */
export interface ExportNpc {
  id: string;
  name: string;
  type: "npc";
  systemId: string;
  summary: string;
  description?: string;
  traits?: string[];
  personality?: string[];
  appearance?: string;
  background?: string;
  motivations?: string[];
  secrets?: string[];
  connections?: string[];
  stats?: any;
  gmNotes?: string;
  ai?: AiNpcDetails | null;
  aiMeta?: AiEnrichmentMeta;
}

/**
 * ExportQuest - Unified quest export structure
 */
export interface ExportQuest {
  id: string;
  name: string;
  type: "quest";
  summary: string;
  description?: string;
  objectives?: string[];
  complications?: string[];
  rewards?: string[];
  npcs?: string[];
  locations?: string[];
  hooks?: string[];
  stages?: QuestStage[];
  gmNotes?: string;
  ai?: AiQuestDetails | null;
  aiMeta?: AiEnrichmentMeta;
}

/**
 * QuestStage - Structured quest progression
 */
export interface QuestStage {
  title: string;
  description: string;
  objectives?: string[];
}

/**
 * ExportEncounter - Unified encounter export structure
 */
export interface ExportEncounter {
  id: string;
  name: string;
  type: "encounter";
  summary: string;
  description?: string;
  foes: EncounterFoe[];
  terrain?: string;
  environment?: string;
  tactics?: string[];
  complications?: string[];
  rewards?: string[];
  difficulty?: string;
  cr?: string | number;
  mapNotes?: string;
  gmNotes?: string;
  ai?: AiEncounterDetails | null;
  aiMeta?: AiEnrichmentMeta;
}

/**
 * EncounterFoe - Structured foe information
 */
export interface EncounterFoe {
  name: string;
  count?: number;
  notes?: string;
  stats?: any;
}

/**
 * ExportLocation - Unified location export structure
 */
export interface ExportLocation {
  id: string;
  name: string;
  type: "location";
  summary: string;
  description?: string;
  features?: string[];
  atmosphere?: string;
  npcs?: string[];
  secrets?: string[];
  hooks?: string[];
  encounters?: string[];
  rooms?: LocationRoom[];
  mapNotes?: string;
  gmNotes?: string;
  ai?: AiLocationDetails | null;
  aiMeta?: AiEnrichmentMeta;
}

/**
 * LocationRoom - Structured room/area for locations
 */
export interface LocationRoom {
  name: string;
  description: string;
  features?: string[];
  creatures?: string[];
  treasure?: string[];
}

/**
 * ExportItem - Unified item export structure
 */
export interface ExportItem {
  id: string;
  name: string;
  type: "item";
  summary: string;
  description?: string;
  rarity?: string;
  itemType?: string;
  properties?: string[];
  effects?: string[];
  attunement?: boolean | string;
  requirements?: string;
  value?: string;
  weight?: string;
  stats?: any;
  lore?: string;
  gmNotes?: string;
  ai?: AiItemDetails | null;
  aiMeta?: AiEnrichmentMeta;
}

/**
 * ExportCreature - Unified creature export structure
 */
export interface ExportCreature {
  id: string;
  name: string;
  type: "creature";
  systemId: string;
  summary: string;
  description?: string;
  creatureType?: string;
  size?: string;
  alignment?: string;
  habitat?: string;
  behavior?: string;
  abilities?: string[];
  weaknesses?: string[];
  lore?: string;
  stats?: any;
  gmNotes?: string;
  ai?: AiCreatureDetails | null;
  aiMeta?: AiEnrichmentMeta;
}

/**
 * ExportDungeon - Unified dungeon export structure
 */
export interface ExportDungeon {
  id: string;
  name: string;
  type: "dungeon";
  summary: string;
  description?: string;
  theme?: string;
  rooms?: LocationRoom[];
  encounters?: string[];
  traps?: string[];
  puzzles?: string[];
  boss?: string;
  treasure?: string[];
  mapNotes?: string;
  gmNotes?: string;
  ai?: any;
  aiMeta?: AiEnrichmentMeta;
}

/**
 * ExportFaction - Unified faction export structure
 */
export interface ExportFaction {
  id: string;
  name: string;
  type: "faction";
  summary: string;
  description?: string;
  goals?: string[];
  methods?: string[];
  leadership?: string[];
  members?: string[];
  rivals?: string[];
  allies?: string[];
  resources?: string[];
  secrets?: string[];
  gmNotes?: string;
  ai?: any;
  aiMeta?: AiEnrichmentMeta;
}

/**
 * ExportEntity - Union type for all exportable content
 */
export type ExportEntity =
  | ExportNpc
  | ExportQuest
  | ExportEncounter
  | ExportLocation
  | ExportItem
  | ExportCreature
  | ExportDungeon
  | ExportFaction;

/**
 * ExportCampaign - Complete campaign export structure
 */
export interface ExportCampaign {
  schemaVersion: typeof EXPORT_SCHEMA_VERSION;
  id: string;
  name: string;
  systemId: string;
  themeId?: string;
  themeName?: string;
  worldSeedSummary?: string;
  worldSeedConcept?: string;
  tagPacks: string[];
  tagPackNames?: string[];
  regions?: ExportRegion[];
  entities: ExportEntity[];
  notes?: string;
  exportedAt: string;
  version: string;
}

/**
 * ExportRegion - Region data for campaign export
 */
export interface ExportRegion {
  id: string;
  name: string;
  biome?: string;
  dangerLevel?: number;
  description?: string;
  tags?: string[];
}

/**
 * ExportOptions - Options for export operations
 */
export interface ExportOptions {
  includeAiDetails: boolean;
  pinnedOnly: boolean;
  includeStats: boolean;
  includeGmNotes: boolean;
  format: "markdown" | "html" | "vtt-json" | "full-json";
}

/**
 * Default export options
 */
export const DEFAULT_EXPORT_OPTIONS: ExportOptions = {
  includeAiDetails: true,
  pinnedOnly: true,
  includeStats: true,
  includeGmNotes: true,
  format: "markdown"
};

/**
 * EntityTypeLabel - Display labels for entity types
 */
export const ENTITY_TYPE_LABELS: Record<string, string> = {
  npc: "NPC",
  quest: "Quest",
  encounter: "Encounter",
  location: "Location",
  item: "Item",
  creature: "Creature",
  dungeon: "Dungeon",
  faction: "Faction"
};

/**
 * VTT Export Target - Supported VTT platforms
 */
export type VttTarget = "foundry" | "roll20" | "generic";

/**
 * VTT Export metadata
 */
export interface VttExportMeta {
  target: VttTarget;
  formatVersion: string;
  exportedAt: string;
  source: "gamemasters-guru";
}
