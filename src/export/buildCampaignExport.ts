/**
 * Campaign Export Builder for GameMasters.guru
 * Builds complete ExportCampaign objects from campaign and session data.
 */

import type { Campaign, SessionEntry } from "../schema/gmgGenreEngine";
import type { ExportCampaign, ExportEntity, ExportOptions } from "../schema/exportSchemas";
import { DEFAULT_EXPORT_OPTIONS } from "../schema/exportSchemas";
import { mapSessionEntriesToExport } from "./exportMappers";

/**
 * Export version for compatibility tracking
 */
const EXPORT_VERSION = "1.0.0";

/**
 * World Seed data for export context
 */
interface WorldSeedContext {
  summary?: string;
  concept?: string;
  themeName?: string;
  tagPackNames?: string[];
}

/**
 * Builds an ExportCampaign from campaign data and session entries.
 * 
 * @param campaign - The campaign to export
 * @param entries - All session entries for the campaign
 * @param worldSeedContext - Optional world seed context data
 * @param options - Export options (defaults to pinned only, include AI details)
 */
export function buildExportCampaign(
  campaign: Campaign,
  entries: SessionEntry[],
  worldSeedContext?: WorldSeedContext,
  options: Partial<ExportOptions> = {}
): ExportCampaign {
  const opts = { ...DEFAULT_EXPORT_OPTIONS, ...options };

  const filteredEntries = opts.pinnedOnly 
    ? entries.filter(e => e.pinned)
    : entries;

  let exportEntities = mapSessionEntriesToExport(filteredEntries);

  if (!opts.includeAiDetails) {
    exportEntities = exportEntities.map(e => ({ ...e, ai: null, aiMeta: undefined }));
  }

  if (!opts.includeStats) {
    exportEntities = exportEntities.map(e => {
      const copy = { ...e };
      if ("stats" in copy) {
        (copy as any).stats = null;
      }
      return copy;
    });
  }

  if (!opts.includeGmNotes) {
    exportEntities = exportEntities.map(e => {
      const copy = { ...e };
      if ("gmNotes" in copy) {
        (copy as any).gmNotes = undefined;
      }
      return copy;
    });
  }

  return {
    id: campaign.id,
    name: campaign.name,
    worldSeedSummary: worldSeedContext?.summary || "",
    worldSeedConcept: worldSeedContext?.concept || undefined,
    systemId: campaign.primarySystemId,
    themeId: campaign.primaryThemeId || undefined,
    themeName: worldSeedContext?.themeName || undefined,
    tagPacks: campaign.primaryTagPackIds || [],
    tagPackNames: worldSeedContext?.tagPackNames || undefined,
    notes: campaign.notes || undefined,
    entities: exportEntities,
    exportedAt: new Date().toISOString(),
    version: EXPORT_VERSION
  };
}

/**
 * Builds export data for a single entity.
 * 
 * @param entry - The session entry to export
 * @param campaignName - Optional campaign name for context
 * @param options - Export options
 */
export function buildExportEntity(
  entry: SessionEntry,
  campaignName?: string,
  options: Partial<ExportOptions> = {}
): { entity: ExportEntity | null; campaignName?: string; exportedAt: string; version: string } {
  const opts = { ...DEFAULT_EXPORT_OPTIONS, ...options };
  const entities = mapSessionEntriesToExport([entry]);
  let entity = entities[0] || null;

  if (entity && !opts.includeAiDetails) {
    entity = { ...entity, ai: null };
    if ('aiMeta' in entity) {
      (entity as any).aiMeta = undefined;
    }
  }

  if (entity && !opts.includeStats && "stats" in entity) {
    entity = { ...entity, stats: null } as typeof entity;
  }

  if (entity && !opts.includeGmNotes && "gmNotes" in entity) {
    entity = { ...entity };
    (entity as any).gmNotes = undefined;
  }

  return {
    entity,
    campaignName,
    exportedAt: new Date().toISOString(),
    version: EXPORT_VERSION
  };
}

/**
 * Counts entities by type in an export.
 */
export function countEntitiesByType(entities: ExportEntity[]): Record<string, number> {
  const counts: Record<string, number> = {};
  
  for (const entity of entities) {
    counts[entity.type] = (counts[entity.type] || 0) + 1;
  }

  return counts;
}

/**
 * Validates an export campaign structure
 */
export function validateExportCampaign(camp: ExportCampaign): { valid: boolean; errors: string[] } {
  const errors: string[] = [];

  if (!camp.id) errors.push("Missing campaign ID");
  if (!camp.name) errors.push("Missing campaign name");
  if (!camp.systemId) errors.push("Missing system ID");
  if (!camp.exportedAt) errors.push("Missing export timestamp");
  if (!camp.version) errors.push("Missing export version");
  if (!Array.isArray(camp.entities)) errors.push("Entities must be an array");

  return {
    valid: errors.length === 0,
    errors
  };
}
