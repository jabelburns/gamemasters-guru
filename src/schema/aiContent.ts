/**
 * AI Content Schema
 * Defines structured types for AI-enriched content in GameMasters.guru
 * These types extend GeneratorResult with detailed, context-aware AI content.
 */

/**
 * AiNpcDetails - Enriched NPC information from AI
 */
export interface AiNpcDetails {
  role: string;
  personality: string;
  appearance: string;
  motivation: string;
  secret?: string;
  relationships?: string[];
  voiceHint?: string;
}

/**
 * AiQuestDetails - Enriched quest information from AI
 */
export interface AiQuestDetails {
  hook: string;
  objective: string;
  complication?: string;
  twist?: string;
  rewards?: string[];
  followUps?: string[];
}

/**
 * AiEncounterDetails - Enriched encounter information from AI
 */
export interface AiEncounterDetails {
  situation: string;
  stakes: string;
  environment: string;
  foePlan?: string;
  escalation?: string;
  nonCombatOptions?: string[];
}

/**
 * AiLocationDetails - Enriched location information from AI
 */
export interface AiLocationDetails {
  overview: string;
  sensoryDetails: string[];
  notableFeatures: string[];
  inhabitants?: string[];
  secrets?: string[];
}

/**
 * AiItemDetails - Enriched item information from AI
 */
export interface AiItemDetails {
  origin: string;
  appearance: string;
  powers: string;
  history?: string;
  quirk?: string;
  rumors?: string[];
}

/**
 * AiCreatureDetails - Enriched creature/monster information from AI
 */
export interface AiCreatureDetails {
  behavior: string;
  habitat: string;
  tactics: string;
  weaknesses?: string;
  legends?: string[];
  roleplayHints?: string;
}

/**
 * AiEnrichmentStatus - Tracks the status of AI enrichment
 */
export type AiEnrichmentStatus = "none" | "pending" | "enriched" | "error";

/**
 * AiEnrichmentMeta - Metadata about AI enrichment for a session entry
 */
export interface AiEnrichmentMeta {
  status: AiEnrichmentStatus;
  enrichedAt?: string;
  revisionCount?: number;
  lastRefineAction?: string;
  errorMessage?: string;
}

/**
 * RefineAction - Predefined refine actions for different content types
 */
export interface RefineAction {
  id: string;
  label: string;
  instruction: string;
  contentTypes: ("NPC" | "QUEST" | "ENCOUNTER" | "LOCATION" | "ITEM" | "CREATURE")[];
}

/**
 * Predefined refine actions available in the UI
 */
export const REFINE_ACTIONS: RefineAction[] = [
  {
    id: "more_tragic",
    label: "Make more tragic",
    instruction: "Make this content feel more tragic without changing the core concept. Add elements of loss, sacrifice, or bittersweet emotion.",
    contentTypes: ["NPC", "QUEST", "LOCATION"]
  },
  {
    id: "more_funny",
    label: "Make funnier",
    instruction: "Add more humor and levity to this content. Include amusing quirks, comedic situations, or witty elements.",
    contentTypes: ["NPC", "QUEST", "ENCOUNTER"]
  },
  {
    id: "more_dangerous",
    label: "Make more dangerous",
    instruction: "Increase the danger and threat level. Add more perilous elements, higher stakes, or deadlier challenges.",
    contentTypes: ["NPC", "ENCOUNTER", "LOCATION", "CREATURE"]
  },
  {
    id: "raise_stakes",
    label: "Raise the stakes",
    instruction: "Increase what's at risk. Make failure more consequential and success more meaningful.",
    contentTypes: ["QUEST", "ENCOUNTER"]
  },
  {
    id: "add_twist",
    label: "Add a twist",
    instruction: "Include an unexpected twist or revelation that subverts expectations while remaining consistent with the content.",
    contentTypes: ["NPC", "QUEST", "LOCATION"]
  },
  {
    id: "more_personal",
    label: "Make more personal",
    instruction: "Add personal stakes and emotional connections. Make it feel more intimate and character-driven.",
    contentTypes: ["NPC", "QUEST"]
  },
  {
    id: "increase_tension",
    label: "Increase tension",
    instruction: "Heighten the dramatic tension. Add time pressure, competing interests, or moral dilemmas.",
    contentTypes: ["ENCOUNTER", "QUEST"]
  },
  {
    id: "add_noncombat",
    label: "Add non-combat options",
    instruction: "Include additional ways to resolve this without fighting. Add diplomatic, stealth, or creative solutions.",
    contentTypes: ["ENCOUNTER"]
  },
  {
    id: "more_mysterious",
    label: "Make more mysterious",
    instruction: "Add layers of mystery and intrigue. Include unanswered questions, hidden elements, and enigmatic details.",
    contentTypes: ["NPC", "LOCATION", "ITEM"]
  },
  {
    id: "more_ancient",
    label: "Make more ancient",
    instruction: "Emphasize age and history. Add references to forgotten times, ancient powers, and long-lost secrets.",
    contentTypes: ["LOCATION", "ITEM", "CREATURE"]
  }
];

/**
 * AI Settings stored in localStorage
 */
export interface AiSettings {
  enabled: boolean;
  autoEnrich: boolean;
  showRefineActions: boolean;
}

/**
 * Default AI settings
 */
export const DEFAULT_AI_SETTINGS: AiSettings = {
  enabled: true,
  autoEnrich: true,
  showRefineActions: true
};

/**
 * AiEnrichRequest - Request payload for AI enrichment endpoints
 */
export interface AiEnrichRequest {
  generatorResult: any;
  campaignId?: string | null;
  refineInstruction?: string;
}

/**
 * AiEnrichResponse - Response from AI enrichment endpoints
 */
export interface AiEnrichResponse<T = any> {
  aiDetails: T | null;
  success: boolean;
  error?: string;
}
