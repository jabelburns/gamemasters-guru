// GMG GENRE ENGINE SCHEMA
// Defines base types for Systems, Themes, Tag Packs, and Genre Presets.

export type GMGSystemID =
  | "DND5E"
  | "PF1"
  | "PF2"
  | "OSR_BASIC"
  | "GENERIC_FANTASY_SRD"
  | "OSR_ADVANCED"
  | "GENERIC_2D6_NARRATIVE"
  | "NARRATIVE_TAG_SYSTEM"
  | "CINEMATIC_DESCRIPTOR_SYSTEM"
  | "MOVES_BASED_NARRATIVE"
  | "DUAL_DICE_HEROIC"
  | "GLOOM_LODGE_INVESTIGATION"
  | "GRIM_PERIL_FANTASY"
  | "STARFARER_ADVENTURE"
  | "CYBERPUNK_TECH_OPS"
  | "SCIFI_SPACEFARING"
  | "MECHA_ROBOTICS"
  | "DARK_FANTASY_HORROR"
  | "DOOM_ENGINE";

export type ThemeID =
  | "HIGH_FANTASY"
  | "DARK_FANTASY"
  | "GRIMDARK"
  | "SWORD_SORCERY"
  | "URBAN_FANTASY"
  | "GOTHIC_HORROR"
  | "COSMIC_HORROR"
  | "CYBERPUNK"
  | "SCI_FI_FRONTIER"
  | "SPACE_OPERA"
  | "MECHA_WAR"
  | "WEIRD_WEST"
  | "PIRATE_SWASHBUCKLE"
  | "POST_APOCALYPTIC"
  | "LIGHTHEARTED_COMEDY";

export type TagPackID =
  | "ELDRITCH_CORRUPTION"
  | "RUINED_LANDS"
  | "DOOM_PROPHECIES"
  | "MUTATION_SIGNS"
  | "MAGIC_GLORY"
  | "CLASSIC_QUESTS"
  | "HIDDEN_MAGIC_CITY"
  | "SUPERNATURAL_POLITICS"
  | "CURSED_MANORS"
  | "VAMPIRE_LEGENDS"
  | "STARRY_VOID"
  | "CORPORATE_ESPIONAGE"
  | "NEON_STREETS"
  | "ALIEN_WORLDS"
  | "OUTPOST_COLONIES"
  | "GALACTIC_EMPIRES"
  | "ANCIENT_STAR_RELICS"
  | "MECHA_MODS"
  | "WARFRONT_THEATERS"
  | "PIRATE_SEAS"
  | "TREASURE_MAPS"
  | "FRONTIER_GHOSTS"
  | "CURSED_GUNS"
  | "SCAVENGER_CLANS"
  | "SILLY_MISFORTUNES"
  | "QUIRKY_TOWNS";

export type GenrePresetID =
  | "DARK_SOULS_MODE"
  | "CLASSIC_DUNGEON_CRAWL"
  | "COZY_HIGH_FANTASY"
  | "CYBERPUNK_HEIST"
  | "GALACTIC_CREW_STORY"
  | "SPACE_OPERA_EPIC"
  | "OCCULT_INVESTIGATORS"
  | "MECHA_WARFRONT"
  | "WEIRD_WEST_GHOST_TOWNS"
  | "PIRATE_SANDBOX"
  | "POST_APOC_SURVIVORS"
  | "LIGHTHEARTED_SILLY_QUEST";

export interface Theme {
  id: ThemeID;
  displayName: string;
  description: string;
  primaryGenre: "Fantasy" | "Sci-Fi" | "Horror" | "Modern" | "Mixed";
  suggestedSystems: GMGSystemID[];
  defaultTagPacks: TagPackID[];
  exampleAdjectives: string[];
  environmentFlavors: string[];
  npcArchetypes: string[];
}

export interface TagPack {
  id: TagPackID;
  displayName: string;
  description: string;
  tags: {
    npcTraits: string[];
    creatureTraits: string[];
    itemFlavors: string[];
    locationFlavors: string[];
    questHooks: string[];
    events: string[];
    adjectives: string[];
  };
}

export interface GenrePreset {
  id: GenrePresetID;
  displayName: string;
  description: string;
  systemId: GMGSystemID;
  themeId: ThemeID;
  tagPackIds: TagPackID[];
}

export interface GMGGenreEngine {
  themes: Theme[];
  tagPacks: TagPack[];
  presets: GenrePreset[];
}

export interface CustomTagPack extends Omit<TagPack, 'id'> {
  id: string;
  source: "user";
  createdAt: string;
  worldSeedId: string;
}

export interface WorldSeed {
  id: string;
  name: string;
  summary: string;
  themes: ThemeID[];
  systemHints: GMGSystemID[];
  notes?: string;
  createdAt: string;
}

export interface DynamicContentState {
  worldSeeds: WorldSeed[];
  customTagPacks: CustomTagPack[];
}

// ============================================================================
// CAMPAIGN MANAGER + SESSION HISTORY TYPES
// ============================================================================

/**
 * CampaignID - Unique identifier for campaigns
 * Format: "camp-{timestamp}-{random}"
 */
export type CampaignID = string;

/**
 * Campaign - Represents a GM's campaign/game with its Genre Engine configuration.
 * Links to a WorldSeed (optional), system, theme, tag packs, and preset.
 * All generated content within a campaign is tracked via SessionEntries.
 */
export interface Campaign {
  id: CampaignID;
  name: string;
  worldSeedId?: string;           // optional link to a WorldSeed
  primarySystemId: GMGSystemID;
  primaryThemeId?: ThemeID;
  primaryTagPackIds: string[];    // static + custom tag packs (use string[] for flexibility)
  defaultPresetId?: GenrePresetID;
  notes?: string;
  createdAt: string;              // ISO date
  updatedAt: string;              // ISO date
}

/**
 * SessionEntryType - Categories of content that can be generated and tracked.
 */
export type SessionEntryType =
  | "NPC"
  | "CREATURE"
  | "ITEM"
  | "QUEST"
  | "ENCOUNTER"
  | "LOCATION"
  | "LOOT"
  | "DUNGEON"
  | "PUZZLE"
  | "FACTION"
  | "SHOP"
  | "TAVERN"
  | "GENERIC";

/**
 * SessionEntry - A single piece of generated content within a campaign.
 * Tracks the generator used, context (system/theme/packs), and the full result.
 * Can be pinned for quick reference during play.
 */
export interface SessionEntry {
  id: string;
  campaignId: CampaignID;
  type: SessionEntryType;
  timestamp: string;              // ISO date
  systemId: GMGSystemID;
  themeId?: ThemeID;
  tagPackIds: string[];           // strings for static+custom compatibility
  presetId?: GenrePresetID;
  generatorName?: string;         // e.g., "generateNPC", "generateQuest"
  label?: string;                 // short title for UI display
  pinned: boolean;
  result: any;                    // GeneratorResult or similar - kept generic for flexibility
  gmNotes?: string;               // GM's personal notes for this entry
  sessionLabel?: string;          // e.g., "Session 1 – Goblin Mines"
}

/**
 * CampaignState - Top-level state for campaign management.
 * Tracks all campaigns, the active campaign, and session history entries.
 * Separate from DynamicContentState (which handles WorldSeeds and custom TagPacks).
 */
export interface CampaignState {
  campaigns: Campaign[];
  activeCampaignId?: CampaignID;
  sessionEntries: SessionEntry[];
  currentSessionLabel?: string;       // e.g., "Session 1", labels entries during active play
  currentSessionStartedAt?: string;   // ISO date when current session started
}

// ============================================================================
// CLOUD SYNC: UNIFIED APP STATE
// ============================================================================

/**
 * GMGAppState - Unified state shape for cloud sync.
 * Aggregates DynamicContentState (World Seeds + Custom Tag Packs) and
 * CampaignState (Campaigns, Sessions, History) into a single object.
 * This is the payload sent to/from the cloud sync API.
 */
export interface GMGAppState {
  dynamicContent: DynamicContentState;
  campaign: CampaignState;
  lastUpdatedAt?: string;  // ISO date string of latest save
  version?: number;        // Schema version for future migrations
}

/**
 * CloudSyncStatus - Status of cloud synchronization
 */
export type CloudSyncStatus = "idle" | "syncing" | "success" | "error" | "offline";

/**
 * CloudSyncInfo - Metadata about cloud sync state
 */
export interface CloudSyncInfo {
  status: CloudSyncStatus;
  lastSyncAt?: string;      // ISO date of last successful sync
  userId?: string;          // Anonymous user ID
  errorMessage?: string;    // Last error message if status is 'error'
}

const GMG_Genre_Engine_Schema = {
  ThemeSchema: {} as Theme,
  TagPackSchema: {} as TagPack,
  GenrePresetSchema: {} as GenrePreset,
  ThemeIDValues: [] as ThemeID[],
  TagPackIDValues: [] as TagPackID[],
  GenrePresetIDValues: [] as GenrePresetID[],
  SystemIDValues: [] as GMGSystemID[],
};

export default GMG_Genre_Engine_Schema;
