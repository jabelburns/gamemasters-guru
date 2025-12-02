/**
 * Export Formats for GameMasters.guru
 * Provides formatters for Markdown, HTML, and VTT JSON exports.
 */

import type { 
  ExportCampaign, 
  ExportEntity,
  ExportNpc,
  ExportQuest,
  ExportEncounter,
  ExportLocation,
  ExportItem,
  ExportCreature,
  ExportDungeon,
  ExportFaction,
  EncounterFoe,
  QuestStage,
  LocationRoom
} from "../schema/exportSchemas";
import { ENTITY_TYPE_LABELS } from "../schema/exportSchemas";
import { groupEntitiesByType } from "./exportMappers";

/**
 * Escapes HTML special characters
 */
function escapeHtml(text: string): string {
  return text
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;")
    .replace(/'/g, "&#039;");
}

/**
 * Formats AI details as readable Markdown
 */
function formatAiDetailsMarkdown(ai: any): string {
  if (!ai) return "";
  
  let md = "";
  for (const [key, value] of Object.entries(ai)) {
    if (value === null || value === undefined) continue;
    
    const label = key.replace(/([A-Z])/g, " $1").replace(/^./, s => s.toUpperCase());
    
    if (Array.isArray(value)) {
      if (value.length > 0) {
        md += `- **${label}:** ${value.join(", ")}\n`;
      }
    } else if (typeof value === "string" && value.trim()) {
      md += `- **${label}:** ${value}\n`;
    }
  }
  
  return md;
}

/**
 * Formats AI details as readable HTML
 */
function formatAiDetailsHtml(ai: any): string {
  if (!ai) return "";
  
  let html = '<ul class="ai-details">';
  for (const [key, value] of Object.entries(ai)) {
    if (value === null || value === undefined) continue;
    
    const label = key.replace(/([A-Z])/g, " $1").replace(/^./, s => s.toUpperCase());
    
    if (Array.isArray(value)) {
      if (value.length > 0) {
        html += `<li><strong>${escapeHtml(label)}:</strong> ${escapeHtml(value.join(", "))}</li>`;
      }
    } else if (typeof value === "string" && value.trim()) {
      html += `<li><strong>${escapeHtml(label)}:</strong> ${escapeHtml(value)}</li>`;
    }
  }
  html += '</ul>';
  
  return html;
}

/**
 * Formats an array as Markdown bullet list
 */
function arrayToMdList(arr: string[] | undefined, indent: string = ""): string {
  if (!arr || arr.length === 0) return "";
  return arr.map(item => `${indent}- ${item}`).join("\n") + "\n";
}

/**
 * Formats foes as Markdown
 */
function foesToMarkdown(foes: EncounterFoe[]): string {
  if (!foes || foes.length === 0) return "";
  return foes.map(f => {
    let line = `- **${f.name}**`;
    if (f.count && f.count > 1) line += ` (x${f.count})`;
    if (f.notes) line += `: ${f.notes}`;
    return line;
  }).join("\n") + "\n";
}

/**
 * Formats quest stages as Markdown
 */
function stagesToMarkdown(stages: QuestStage[] | undefined): string {
  if (!stages || stages.length === 0) return "";
  return stages.map((s, i) => {
    let md = `### Stage ${i + 1}: ${s.title}\n`;
    if (s.description) md += `${s.description}\n`;
    if (s.objectives && s.objectives.length > 0) {
      md += `\n**Objectives:**\n`;
      md += arrayToMdList(s.objectives);
    }
    return md;
  }).join("\n");
}

/**
 * Formats rooms as Markdown
 */
function roomsToMarkdown(rooms: LocationRoom[] | undefined): string {
  if (!rooms || rooms.length === 0) return "";
  return rooms.map((r, i) => {
    let md = `### Room ${i + 1}: ${r.name}\n`;
    if (r.description) md += `${r.description}\n`;
    if (r.features && r.features.length > 0) {
      md += `**Features:** ${r.features.join(", ")}\n`;
    }
    if (r.creatures && r.creatures.length > 0) {
      md += `**Creatures:** ${r.creatures.join(", ")}\n`;
    }
    if (r.treasure && r.treasure.length > 0) {
      md += `**Treasure:** ${r.treasure.join(", ")}\n`;
    }
    return md;
  }).join("\n");
}

/**
 * Formats a single entity as Markdown with full structured fields
 */
export function exportEntityToMarkdown(entity: ExportEntity, includeHeader: boolean = true): string {
  const typeLabel = ENTITY_TYPE_LABELS[entity.type] || entity.type;
  let md = "";
  
  if (includeHeader) {
    md += `## ${entity.name}\n`;
    md += `**Type:** ${typeLabel}\n\n`;
  }
  
  if (entity.summary) {
    md += `${entity.summary}\n\n`;
  }

  switch (entity.type) {
    case "npc": {
      const npc = entity as ExportNpc;
      if (npc.systemId) md += `**System:** ${npc.systemId}\n`;
      if (npc.description) md += `\n${npc.description}\n`;
      if (npc.appearance) md += `\n**Appearance:** ${npc.appearance}\n`;
      if (npc.background) md += `\n**Background:** ${npc.background}\n`;
      if (npc.personality && npc.personality.length > 0) md += `**Personality:** ${npc.personality.join(", ")}\n`;
      if (npc.traits && npc.traits.length > 0) md += `**Traits:** ${npc.traits.join(", ")}\n`;
      if (npc.motivations && npc.motivations.length > 0) md += `**Motivations:** ${npc.motivations.join(", ")}\n`;
      if (npc.secrets && npc.secrets.length > 0) {
        md += `\n**Secrets:**\n${arrayToMdList(npc.secrets)}`;
      }
      if (npc.connections && npc.connections.length > 0) {
        md += `\n**Connections:**\n${arrayToMdList(npc.connections)}`;
      }
      break;
    }

    case "quest": {
      const quest = entity as ExportQuest;
      if (quest.description) md += `\n${quest.description}\n`;
      if (quest.objectives && quest.objectives.length > 0) {
        md += `\n**Objectives:**\n${arrayToMdList(quest.objectives)}`;
      }
      if (quest.complications && quest.complications.length > 0) {
        md += `\n**Complications:**\n${arrayToMdList(quest.complications)}`;
      }
      if (quest.hooks && quest.hooks.length > 0) {
        md += `\n**Quest Hooks:**\n${arrayToMdList(quest.hooks)}`;
      }
      if (quest.rewards && quest.rewards.length > 0) {
        md += `\n**Rewards:**\n${arrayToMdList(quest.rewards)}`;
      }
      if (quest.npcs && quest.npcs.length > 0) {
        md += `**NPCs:** ${quest.npcs.join(", ")}\n`;
      }
      if (quest.locations && quest.locations.length > 0) {
        md += `**Locations:** ${quest.locations.join(", ")}\n`;
      }
      if (quest.stages && quest.stages.length > 0) {
        md += `\n${stagesToMarkdown(quest.stages)}`;
      }
      break;
    }

    case "encounter": {
      const enc = entity as ExportEncounter;
      if (enc.difficulty) md += `**Difficulty:** ${enc.difficulty}\n`;
      if (enc.cr) md += `**CR:** ${enc.cr}\n`;
      if (enc.terrain) md += `**Terrain:** ${enc.terrain}\n`;
      if (enc.environment) md += `**Environment:** ${enc.environment}\n`;
      if (enc.description) md += `\n${enc.description}\n`;
      if (enc.foes && enc.foes.length > 0) {
        md += `\n**Foes:**\n${foesToMarkdown(enc.foes)}`;
      }
      if (enc.tactics && enc.tactics.length > 0) {
        md += `\n**Tactics:**\n${arrayToMdList(enc.tactics)}`;
      }
      if (enc.complications && enc.complications.length > 0) {
        md += `\n**Complications:**\n${arrayToMdList(enc.complications)}`;
      }
      if (enc.rewards && enc.rewards.length > 0) {
        md += `\n**Rewards:**\n${arrayToMdList(enc.rewards)}`;
      }
      if (enc.mapNotes) md += `\n**Map Notes:** ${enc.mapNotes}\n`;
      break;
    }

    case "location": {
      const loc = entity as ExportLocation;
      if (loc.atmosphere) md += `**Atmosphere:** ${loc.atmosphere}\n`;
      if (loc.description) md += `\n${loc.description}\n`;
      if (loc.features && loc.features.length > 0) {
        md += `\n**Features:**\n${arrayToMdList(loc.features)}`;
      }
      if (loc.npcs && loc.npcs.length > 0) {
        md += `**NPCs:** ${loc.npcs.join(", ")}\n`;
      }
      if (loc.hooks && loc.hooks.length > 0) {
        md += `\n**Adventure Hooks:**\n${arrayToMdList(loc.hooks)}`;
      }
      if (loc.secrets && loc.secrets.length > 0) {
        md += `\n**Secrets:**\n${arrayToMdList(loc.secrets)}`;
      }
      if (loc.encounters && loc.encounters.length > 0) {
        md += `\n**Encounters:**\n${arrayToMdList(loc.encounters)}`;
      }
      if (loc.rooms && loc.rooms.length > 0) {
        md += `\n${roomsToMarkdown(loc.rooms)}`;
      }
      if (loc.mapNotes) md += `\n**Map Notes:** ${loc.mapNotes}\n`;
      break;
    }

    case "item": {
      const item = entity as ExportItem;
      if (item.rarity) md += `**Rarity:** ${item.rarity}\n`;
      if (item.itemType) md += `**Type:** ${item.itemType}\n`;
      if (item.value) md += `**Value:** ${item.value}\n`;
      if (item.weight) md += `**Weight:** ${item.weight}\n`;
      if (item.attunement) md += `**Attunement:** ${typeof item.attunement === 'string' ? item.attunement : 'Required'}\n`;
      if (item.requirements) md += `**Requirements:** ${item.requirements}\n`;
      if (item.description) md += `\n${item.description}\n`;
      if (item.properties && item.properties.length > 0) {
        md += `\n**Properties:**\n${arrayToMdList(item.properties)}`;
      }
      if (item.effects && item.effects.length > 0) {
        md += `\n**Effects:**\n${arrayToMdList(item.effects)}`;
      }
      if (item.lore) md += `\n**Lore:** ${item.lore}\n`;
      break;
    }

    case "creature": {
      const creature = entity as ExportCreature;
      if (creature.systemId) md += `**System:** ${creature.systemId}\n`;
      if (creature.creatureType) md += `**Creature Type:** ${creature.creatureType}\n`;
      if (creature.size) md += `**Size:** ${creature.size}\n`;
      if (creature.alignment) md += `**Alignment:** ${creature.alignment}\n`;
      if (creature.habitat) md += `**Habitat:** ${creature.habitat}\n`;
      if (creature.description) md += `\n${creature.description}\n`;
      if (creature.behavior) md += `\n**Behavior:** ${creature.behavior}\n`;
      if (creature.abilities && creature.abilities.length > 0) {
        md += `\n**Abilities:**\n${arrayToMdList(creature.abilities)}`;
      }
      if (creature.weaknesses && creature.weaknesses.length > 0) {
        md += `\n**Weaknesses:**\n${arrayToMdList(creature.weaknesses)}`;
      }
      if (creature.lore) md += `\n**Lore:** ${creature.lore}\n`;
      break;
    }

    case "dungeon": {
      const dun = entity as ExportDungeon;
      if (dun.theme) md += `**Theme:** ${dun.theme}\n`;
      if (dun.description) md += `\n${dun.description}\n`;
      if (dun.rooms && dun.rooms.length > 0) {
        md += `\n${roomsToMarkdown(dun.rooms)}`;
      }
      if (dun.encounters && dun.encounters.length > 0) {
        md += `\n**Encounters:**\n${arrayToMdList(dun.encounters)}`;
      }
      if (dun.traps && dun.traps.length > 0) {
        md += `\n**Traps:**\n${arrayToMdList(dun.traps)}`;
      }
      if (dun.puzzles && dun.puzzles.length > 0) {
        md += `\n**Puzzles:**\n${arrayToMdList(dun.puzzles)}`;
      }
      if (dun.boss) md += `\n**Boss:** ${dun.boss}\n`;
      if (dun.treasure && dun.treasure.length > 0) {
        md += `\n**Treasure:**\n${arrayToMdList(dun.treasure)}`;
      }
      if (dun.mapNotes) md += `\n**Map Notes:** ${dun.mapNotes}\n`;
      if (dun.ai) {
        md += `\n### AI Details\n`;
        md += formatAiDetailsMarkdown(dun.ai);
      }
      break;
    }

    case "faction": {
      const fac = entity as ExportFaction;
      if (fac.description) md += `\n${fac.description}\n`;
      if (fac.goals && fac.goals.length > 0) {
        md += `\n**Goals:**\n${arrayToMdList(fac.goals)}`;
      }
      if (fac.methods && fac.methods.length > 0) {
        md += `\n**Methods:**\n${arrayToMdList(fac.methods)}`;
      }
      if (fac.leadership && fac.leadership.length > 0) {
        md += `\n**Leadership:**\n${arrayToMdList(fac.leadership)}`;
      }
      if (fac.members && fac.members.length > 0) {
        md += `\n**Notable Members:**\n${arrayToMdList(fac.members)}`;
      }
      if (fac.rivals && fac.rivals.length > 0) {
        md += `**Rivals:** ${fac.rivals.join(", ")}\n`;
      }
      if (fac.allies && fac.allies.length > 0) {
        md += `**Allies:** ${fac.allies.join(", ")}\n`;
      }
      if (fac.resources && fac.resources.length > 0) {
        md += `\n**Resources:**\n${arrayToMdList(fac.resources)}`;
      }
      if (fac.secrets && fac.secrets.length > 0) {
        md += `\n**Secrets:**\n${arrayToMdList(fac.secrets)}`;
      }
      if (fac.ai) {
        md += `\n### AI Details\n`;
        md += formatAiDetailsMarkdown(fac.ai);
      }
      break;
    }
  }

  const gmNotes = (entity as any).gmNotes;
  if (gmNotes) {
    md += `\n### GM Notes\n${gmNotes}\n`;
  }
  
  if (entity.ai) {
    md += `\n### AI Details\n`;
    md += formatAiDetailsMarkdown(entity.ai);
  }

  const aiMeta = (entity as any).aiMeta;
  if (aiMeta) {
    if (aiMeta.summary) md += `\n**AI Summary:** ${aiMeta.summary}\n`;
    if (aiMeta.flavor) md += `**AI Flavor:** ${aiMeta.flavor}\n`;
    if (aiMeta.hooks && aiMeta.hooks.length > 0) {
      md += `\n**AI Hooks:**\n${arrayToMdList(aiMeta.hooks)}`;
    }
  }
  
  if ("stats" in entity && entity.stats) {
    md += `\n### Stats\n`;
    md += "```json\n" + JSON.stringify(entity.stats, null, 2) + "\n```\n";
  }
  
  return md + "\n";
}

/**
 * Exports a complete campaign to Markdown format
 */
export function exportCampaignToMarkdown(camp: ExportCampaign): string {
  let md = `# ${camp.name}\n\n`;
  
  md += `**System:** ${camp.systemId}\n`;
  if (camp.themeId) md += `**Theme:** ${camp.themeName || camp.themeId}\n`;
  if (camp.tagPacks && camp.tagPacks.length > 0) {
    md += `**Tag Packs:** ${(camp.tagPackNames || camp.tagPacks).join(", ")}\n`;
  }
  md += `\n**Exported:** ${new Date(camp.exportedAt).toLocaleString()}\n`;
  md += `**Version:** ${camp.version}\n\n`;
  
  if (camp.worldSeedSummary || camp.worldSeedConcept) {
    md += `## World Summary\n\n`;
    if (camp.worldSeedConcept) md += `${camp.worldSeedConcept}\n\n`;
    if (camp.worldSeedSummary) md += `${camp.worldSeedSummary}\n\n`;
  }

  if (camp.notes) {
    md += `## Campaign Notes\n\n${camp.notes}\n\n`;
  }
  
  md += `---\n\n`;
  
  const grouped = groupEntitiesByType(camp.entities);
  const typeOrder: string[] = ["npc", "location", "quest", "encounter", "item", "creature", "dungeon", "faction"];
  
  for (const type of typeOrder) {
    const entities = grouped[type];
    if (!entities || entities.length === 0) continue;
    
    const typeLabel = ENTITY_TYPE_LABELS[type] || type;
    md += `# ${typeLabel}s (${entities.length})\n\n`;
    
    for (const entity of entities) {
      md += exportEntityToMarkdown(entity, true);
    }
  }
  
  return md;
}

/**
 * Formats a single entity as HTML with full structured fields
 */
export function exportEntityToHtml(entity: ExportEntity): string {
  const typeLabel = ENTITY_TYPE_LABELS[entity.type] || entity.type;
  
  let html = `<div class="entity entity-${entity.type}">`;
  html += `<h2>${escapeHtml(entity.name)}</h2>`;
  html += `<p class="entity-type"><strong>Type:</strong> ${escapeHtml(typeLabel)}</p>`;
  
  if (entity.summary) {
    html += `<p class="summary">${escapeHtml(entity.summary)}</p>`;
  }

  switch (entity.type) {
    case "npc": {
      const npc = entity as ExportNpc;
      if (npc.systemId) html += `<p><strong>System:</strong> ${escapeHtml(npc.systemId)}</p>`;
      if (npc.appearance) html += `<p><strong>Appearance:</strong> ${escapeHtml(npc.appearance)}</p>`;
      if (npc.background) html += `<p><strong>Background:</strong> ${escapeHtml(npc.background)}</p>`;
      if (npc.personality && npc.personality.length > 0) {
        html += `<p><strong>Personality:</strong> ${escapeHtml(npc.personality.join(", "))}</p>`;
      }
      if (npc.traits && npc.traits.length > 0) {
        html += `<p><strong>Traits:</strong> ${escapeHtml(npc.traits.join(", "))}</p>`;
      }
      if (npc.motivations && npc.motivations.length > 0) {
        html += `<p><strong>Motivations:</strong> ${escapeHtml(npc.motivations.join(", "))}</p>`;
      }
      break;
    }

    case "quest": {
      const quest = entity as ExportQuest;
      if (quest.objectives && quest.objectives.length > 0) {
        html += `<div><strong>Objectives:</strong><ul>${quest.objectives.map(o => `<li>${escapeHtml(o)}</li>`).join('')}</ul></div>`;
      }
      if (quest.complications && quest.complications.length > 0) {
        html += `<div><strong>Complications:</strong><ul>${quest.complications.map(c => `<li>${escapeHtml(c)}</li>`).join('')}</ul></div>`;
      }
      if (quest.rewards && quest.rewards.length > 0) {
        html += `<p><strong>Rewards:</strong> ${escapeHtml(quest.rewards.join(", "))}</p>`;
      }
      break;
    }

    case "encounter": {
      const enc = entity as ExportEncounter;
      if (enc.difficulty) html += `<p><strong>Difficulty:</strong> ${escapeHtml(enc.difficulty)}</p>`;
      if (enc.terrain) html += `<p><strong>Terrain:</strong> ${escapeHtml(enc.terrain)}</p>`;
      if (enc.foes && enc.foes.length > 0) {
        html += `<div><strong>Foes:</strong><ul>${enc.foes.map(f => `<li><strong>${escapeHtml(f.name)}</strong>${f.count && f.count > 1 ? ` (x${f.count})` : ''}${f.notes ? `: ${escapeHtml(f.notes)}` : ''}</li>`).join('')}</ul></div>`;
      }
      if (enc.tactics && enc.tactics.length > 0) {
        html += `<div><strong>Tactics:</strong><ul>${enc.tactics.map(t => `<li>${escapeHtml(t)}</li>`).join('')}</ul></div>`;
      }
      break;
    }

    case "location": {
      const loc = entity as ExportLocation;
      if (loc.atmosphere) html += `<p><strong>Atmosphere:</strong> ${escapeHtml(loc.atmosphere)}</p>`;
      if (loc.features && loc.features.length > 0) {
        html += `<div><strong>Features:</strong><ul>${loc.features.map(f => `<li>${escapeHtml(f)}</li>`).join('')}</ul></div>`;
      }
      if (loc.npcs && loc.npcs.length > 0) {
        html += `<p><strong>NPCs:</strong> ${escapeHtml(loc.npcs.join(", "))}</p>`;
      }
      break;
    }

    case "item": {
      const item = entity as ExportItem;
      if (item.rarity) html += `<p><strong>Rarity:</strong> ${escapeHtml(item.rarity)}</p>`;
      if (item.itemType) html += `<p><strong>Type:</strong> ${escapeHtml(item.itemType)}</p>`;
      if (item.value) html += `<p><strong>Value:</strong> ${escapeHtml(item.value)}</p>`;
      if (item.properties && item.properties.length > 0) {
        html += `<div><strong>Properties:</strong><ul>${item.properties.map(p => `<li>${escapeHtml(p)}</li>`).join('')}</ul></div>`;
      }
      if (item.effects && item.effects.length > 0) {
        html += `<div><strong>Effects:</strong><ul>${item.effects.map(e => `<li>${escapeHtml(e)}</li>`).join('')}</ul></div>`;
      }
      break;
    }

    case "creature": {
      const creature = entity as ExportCreature;
      if (creature.systemId) html += `<p><strong>System:</strong> ${escapeHtml(creature.systemId)}</p>`;
      if (creature.creatureType) html += `<p><strong>Creature Type:</strong> ${escapeHtml(creature.creatureType)}</p>`;
      if (creature.size) html += `<p><strong>Size:</strong> ${escapeHtml(creature.size)}</p>`;
      if (creature.alignment) html += `<p><strong>Alignment:</strong> ${escapeHtml(creature.alignment)}</p>`;
      if (creature.habitat) html += `<p><strong>Habitat:</strong> ${escapeHtml(creature.habitat)}</p>`;
      if (creature.abilities && creature.abilities.length > 0) {
        html += `<div><strong>Abilities:</strong><ul>${creature.abilities.map(a => `<li>${escapeHtml(a)}</li>`).join('')}</ul></div>`;
      }
      break;
    }
  }

  const gmNotes = (entity as any).gmNotes;
  if (gmNotes) {
    html += `<div class="gm-notes"><h3>GM Notes</h3><p>${escapeHtml(gmNotes)}</p></div>`;
  }
  
  if (entity.ai) {
    html += `<div class="ai-section"><h3>AI Details</h3>${formatAiDetailsHtml(entity.ai)}</div>`;
  }

  const aiMeta = (entity as any).aiMeta;
  if (aiMeta && (aiMeta.summary || aiMeta.flavor)) {
    html += `<div class="ai-meta">`;
    if (aiMeta.summary) html += `<p><strong>AI Summary:</strong> ${escapeHtml(aiMeta.summary)}</p>`;
    if (aiMeta.flavor) html += `<p><strong>AI Flavor:</strong> ${escapeHtml(aiMeta.flavor)}</p>`;
    html += `</div>`;
  }
  
  if ("stats" in entity && entity.stats) {
    html += `<div class="stats-section"><h3>Stats</h3><pre>${escapeHtml(JSON.stringify(entity.stats, null, 2))}</pre></div>`;
  }
  
  html += `</div>`;
  
  return html;
}

/**
 * Print-friendly CSS for HTML exports
 */
const PRINT_CSS = `
  * { box-sizing: border-box; }
  body { 
    font-family: 'Segoe UI', system-ui, -apple-system, sans-serif; 
    padding: 20px; 
    max-width: 900px; 
    margin: 0 auto;
    line-height: 1.5;
    color: #1a1a1a;
  }
  h1 { 
    font-size: 2em; 
    margin-bottom: 0.5em; 
    border-bottom: 2px solid #333;
    padding-bottom: 0.3em;
  }
  h2 { 
    font-size: 1.4em; 
    margin-bottom: 0.3em;
    margin-top: 1.5em;
    color: #2c3e50;
  }
  h3 { 
    font-size: 1.1em; 
    margin-bottom: 0.3em;
    margin-top: 1em;
    color: #34495e;
  }
  .meta { 
    color: #666; 
    margin-bottom: 1em;
    font-size: 0.9em;
  }
  .entity { 
    margin-bottom: 2em; 
    padding: 1em;
    border: 1px solid #ddd;
    border-radius: 8px;
    break-inside: avoid;
    page-break-inside: avoid;
  }
  .entity-type {
    color: #666;
    font-size: 0.9em;
    margin-top: 0;
  }
  .summary {
    font-style: italic;
    color: #444;
  }
  .ai-section, .gm-notes {
    background: #f8f9fa;
    padding: 0.75em;
    border-radius: 6px;
    margin-top: 1em;
  }
  .gm-notes {
    background: #fffbeb;
    border-left: 3px solid #f59e0b;
  }
  .ai-details {
    margin: 0;
    padding-left: 1.5em;
  }
  .ai-details li {
    margin-bottom: 0.3em;
  }
  .ai-meta {
    background: #f0f9ff;
    padding: 0.5em;
    border-radius: 4px;
    margin-top: 0.5em;
    font-size: 0.9em;
  }
  .stats-section {
    margin-top: 1em;
  }
  pre { 
    background: #f3f3f3; 
    padding: 10px; 
    border-radius: 4px;
    overflow-x: auto;
    font-size: 0.85em;
  }
  ul {
    margin: 0.5em 0;
    padding-left: 1.5em;
  }
  li {
    margin-bottom: 0.25em;
  }
  .section-divider {
    border-top: 2px solid #eee;
    margin: 2em 0;
  }
  .type-section h1 {
    font-size: 1.6em;
    color: #2c3e50;
    border-bottom: 1px solid #ccc;
  }
  @media print {
    body { padding: 0; }
    .entity { border: 1px solid #999; }
    .no-print { display: none; }
  }
`;

/**
 * Exports a complete campaign to print-friendly HTML
 */
export function exportCampaignToHtml(camp: ExportCampaign): string {
  const grouped = groupEntitiesByType(camp.entities);
  const typeOrder: string[] = ["npc", "location", "quest", "encounter", "item", "creature", "dungeon", "faction"];
  
  let entitiesHtml = "";
  for (const type of typeOrder) {
    const entities = grouped[type];
    if (!entities || entities.length === 0) continue;
    
    const typeLabel = ENTITY_TYPE_LABELS[type] || type;
    entitiesHtml += `<div class="type-section"><h1>${escapeHtml(typeLabel)}s (${entities.length})</h1>`;
    for (const entity of entities) {
      entitiesHtml += exportEntityToHtml(entity);
    }
    entitiesHtml += `</div><div class="section-divider"></div>`;
  }
  
  return `<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>${escapeHtml(camp.name)} - GameMasters.guru Export</title>
  <style>${PRINT_CSS}</style>
</head>
<body>
  <h1>${escapeHtml(camp.name)}</h1>
  <div class="meta">
    <p><strong>System:</strong> ${escapeHtml(camp.systemId)}</p>
    ${camp.themeId ? `<p><strong>Theme:</strong> ${escapeHtml(camp.themeName || camp.themeId)}</p>` : ""}
    ${camp.tagPacks && camp.tagPacks.length > 0 ? `<p><strong>Tag Packs:</strong> ${escapeHtml((camp.tagPackNames || camp.tagPacks).join(", "))}</p>` : ""}
    <p><strong>Exported:</strong> ${new Date(camp.exportedAt).toLocaleString()}</p>
  </div>
  
  ${camp.worldSeedSummary || camp.worldSeedConcept ? `<div class="world-summary"><h2>World Summary</h2>${camp.worldSeedConcept ? `<p>${escapeHtml(camp.worldSeedConcept)}</p>` : ''}${camp.worldSeedSummary ? `<p>${escapeHtml(camp.worldSeedSummary)}</p>` : ''}</div><div class="section-divider"></div>` : ""}
  
  ${camp.notes ? `<div class="campaign-notes"><h2>Campaign Notes</h2><p>${escapeHtml(camp.notes)}</p></div><div class="section-divider"></div>` : ""}
  
  ${entitiesHtml}
  
  <footer class="meta no-print">
    <p>Exported from GameMasters.guru v${camp.version}</p>
  </footer>
</body>
</html>`;
}

/**
 * Exports a single entity to print-friendly HTML
 */
export function exportEntityToHtmlPage(entity: ExportEntity, campaignName?: string): string {
  const typeLabel = ENTITY_TYPE_LABELS[entity.type] || entity.type;
  
  return `<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>${escapeHtml(entity.name)} - ${escapeHtml(typeLabel)} - GameMasters.guru</title>
  <style>${PRINT_CSS}</style>
</head>
<body>
  ${campaignName ? `<p class="meta">From campaign: ${escapeHtml(campaignName)}</p>` : ""}
  ${exportEntityToHtml(entity)}
  <footer class="meta no-print">
    <p>Exported from GameMasters.guru</p>
  </footer>
</body>
</html>`;
}

/**
 * Exports a complete campaign to VTT-compatible JSON
 */
export function exportCampaignToVttJson(camp: ExportCampaign): object {
  return {
    format: "gmg-vtt-export",
    version: camp.version,
    exportedAt: camp.exportedAt,
    campaign: {
      id: camp.id,
      name: camp.name,
      systemId: camp.systemId,
      themeId: camp.themeId || null,
      themeName: camp.themeName || null,
      tagPacks: camp.tagPacks,
      tagPackNames: camp.tagPackNames || null,
      worldSeedSummary: camp.worldSeedSummary || null,
      worldSeedConcept: camp.worldSeedConcept || null,
      notes: camp.notes || null
    },
    entities: camp.entities.map(e => ({
      ...e,
      _gmgType: e.type,
      _exportedFrom: "GameMasters.guru"
    }))
  };
}

/**
 * Exports a single entity to VTT-compatible JSON
 */
export function exportEntityToVttJson(entity: ExportEntity, campaignName?: string): object {
  return {
    format: "gmg-vtt-export",
    version: "1.0.0",
    exportedAt: new Date().toISOString(),
    campaignName: campaignName || null,
    entity: {
      ...entity,
      _gmgType: entity.type,
      _exportedFrom: "GameMasters.guru"
    }
  };
}

/**
 * Exports full app state JSON (for backup/restore)
 */
export function exportFullStateJson(camp: ExportCampaign, rawState?: any): object {
  return {
    format: "gmg-full-export",
    version: camp.version,
    exportedAt: camp.exportedAt,
    campaign: camp,
    rawState: rawState || null
  };
}
