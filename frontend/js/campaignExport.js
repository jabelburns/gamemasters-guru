/**
 * Campaign Export Module for GameMasters.guru
 * Provides export functionality for campaigns and entities in multiple formats:
 * - Markdown (for Obsidian, Notion, Google Docs)
 * - HTML (for printing session handouts)
 * - VTT JSON (for Foundry, Roll20, Albear, etc.)
 * 
 * Aligned with TypeScript schemas in src/schema/exportSchemas.ts
 */

const GMGCampaignExport = (function() {
  'use strict';

  const EXPORT_SCHEMA_VERSION = "gmg-export-v1";
  const EXPORT_VERSION = "1.0.0";

  const ENTITY_TYPE_LABELS = {
    npc: "NPC",
    quest: "Quest",
    encounter: "Encounter",
    location: "Location",
    item: "Item",
    creature: "Creature",
    dungeon: "Dungeon",
    faction: "Faction"
  };

  function escapeHtml(text) {
    if (!text) return "";
    return String(text)
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;")
      .replace(/'/g, "&#039;");
  }

  function normalizeToArray(val) {
    if (!val) return undefined;
    if (Array.isArray(val)) return val.map(String);
    if (typeof val === 'string') return [val];
    return undefined;
  }

  function extractAiMeta(result) {
    if (!result) return undefined;
    const meta = {};
    if (result.aiSummary) meta.summary = result.aiSummary;
    if (result.aiFlavor) meta.flavor = result.aiFlavor;
    if (result.aiHooks) meta.hooks = Array.isArray(result.aiHooks) ? result.aiHooks : [result.aiHooks];
    if (result.aiTags) meta.tags = Array.isArray(result.aiTags) ? result.aiTags : [result.aiTags];
    return Object.keys(meta).length > 0 ? meta : undefined;
  }

  function parseFoes(raw) {
    if (!raw) return [];
    if (!Array.isArray(raw)) return [{ name: String(raw) }];
    return raw.map(foe => {
      if (typeof foe === 'string') return { name: foe };
      return {
        name: foe.name || foe.creature || 'Unknown',
        count: foe.count || foe.quantity || 1,
        notes: foe.notes || foe.description || undefined,
        stats: foe.stats || foe.statBlock || undefined
      };
    });
  }

  function parseQuestStages(raw) {
    if (!raw || !Array.isArray(raw)) return undefined;
    return raw.map(stage => {
      if (typeof stage === 'string') return { title: stage, description: '' };
      return {
        title: stage.title || stage.name || 'Stage',
        description: stage.description || stage.text || '',
        objectives: stage.objectives || stage.goals || undefined
      };
    });
  }

  function parseRooms(raw) {
    if (!raw || !Array.isArray(raw)) return undefined;
    return raw.map(room => {
      if (typeof room === 'string') return { name: room, description: '' };
      return {
        name: room.name || room.title || 'Room',
        description: room.description || room.text || '',
        features: room.features || undefined,
        creatures: room.creatures || room.monsters || undefined,
        treasure: room.treasure || room.loot || undefined
      };
    });
  }

  function mapSessionEntryToExport(entry) {
    if (!entry || !entry.result) return null;
    const r = entry.result;
    const aiMeta = extractAiMeta(r);

    try {
      switch (entry.type) {
        case "NPC":
          return {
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

        case "QUEST":
          return {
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

        case "ENCOUNTER":
          return {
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

        case "LOCATION":
          return {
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

        case "ITEM":
        case "LOOT":
          return {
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

        case "CREATURE":
          return {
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

        case "DUNGEON":
          return {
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

        case "FACTION":
          return {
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

        default:
          return null;
      }
    } catch (e) {
      console.error("[CampaignExport] Error mapping entry:", entry.id, e);
      return null;
    }
  }

  function groupEntitiesByType(entities) {
    const groups = {};
    for (const entity of entities) {
      if (!groups[entity.type]) {
        groups[entity.type] = [];
      }
      groups[entity.type].push(entity);
    }
    return groups;
  }

  function arrayToMdList(arr, indent = "") {
    if (!arr || arr.length === 0) return "";
    return arr.map(item => `${indent}- ${item}`).join("\n") + "\n";
  }

  function foesToMarkdown(foes) {
    if (!foes || foes.length === 0) return "";
    return foes.map(f => {
      let line = `- **${f.name}**`;
      if (f.count && f.count > 1) line += ` (x${f.count})`;
      if (f.notes) line += `: ${f.notes}`;
      return line;
    }).join("\n") + "\n";
  }

  function stagesToMarkdown(stages) {
    if (!stages || stages.length === 0) return "";
    return stages.map((s, i) => {
      let md = `### Stage ${i + 1}: ${s.title}\n`;
      if (s.description) md += `${s.description}\n`;
      if (s.objectives && s.objectives.length > 0) {
        md += `\n**Objectives:**\n${arrayToMdList(s.objectives)}`;
      }
      return md;
    }).join("\n");
  }

  function roomsToMarkdown(rooms) {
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

  function formatAiDetailsMarkdown(ai) {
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

  function formatAiDetailsHtml(ai) {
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

  function entityToMarkdown(entity, includeHeader = true) {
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
        if (entity.systemId) md += `**System:** ${entity.systemId}\n`;
        if (entity.description) md += `\n${entity.description}\n`;
        if (entity.appearance) md += `\n**Appearance:** ${entity.appearance}\n`;
        if (entity.background) md += `\n**Background:** ${entity.background}\n`;
        if (entity.personality && entity.personality.length > 0) md += `**Personality:** ${entity.personality.join(", ")}\n`;
        if (entity.traits && entity.traits.length > 0) md += `**Traits:** ${entity.traits.join(", ")}\n`;
        if (entity.motivations && entity.motivations.length > 0) md += `**Motivations:** ${entity.motivations.join(", ")}\n`;
        if (entity.secrets && entity.secrets.length > 0) {
          md += `\n**Secrets:**\n${arrayToMdList(entity.secrets)}`;
        }
        if (entity.connections && entity.connections.length > 0) {
          md += `\n**Connections:**\n${arrayToMdList(entity.connections)}`;
        }
        break;
      }

      case "quest": {
        if (entity.description) md += `\n${entity.description}\n`;
        if (entity.objectives && entity.objectives.length > 0) {
          md += `\n**Objectives:**\n${arrayToMdList(entity.objectives)}`;
        }
        if (entity.complications && entity.complications.length > 0) {
          md += `\n**Complications:**\n${arrayToMdList(entity.complications)}`;
        }
        if (entity.hooks && entity.hooks.length > 0) {
          md += `\n**Quest Hooks:**\n${arrayToMdList(entity.hooks)}`;
        }
        if (entity.rewards && entity.rewards.length > 0) {
          md += `\n**Rewards:**\n${arrayToMdList(entity.rewards)}`;
        }
        if (entity.npcs && entity.npcs.length > 0) {
          md += `**NPCs:** ${entity.npcs.join(", ")}\n`;
        }
        if (entity.locations && entity.locations.length > 0) {
          md += `**Locations:** ${entity.locations.join(", ")}\n`;
        }
        if (entity.stages && entity.stages.length > 0) {
          md += `\n${stagesToMarkdown(entity.stages)}`;
        }
        break;
      }

      case "encounter": {
        if (entity.difficulty) md += `**Difficulty:** ${entity.difficulty}\n`;
        if (entity.cr) md += `**CR:** ${entity.cr}\n`;
        if (entity.terrain) md += `**Terrain:** ${entity.terrain}\n`;
        if (entity.environment) md += `**Environment:** ${entity.environment}\n`;
        if (entity.description) md += `\n${entity.description}\n`;
        if (entity.foes && entity.foes.length > 0) {
          md += `\n**Foes:**\n${foesToMarkdown(entity.foes)}`;
        }
        if (entity.tactics && entity.tactics.length > 0) {
          md += `\n**Tactics:**\n${arrayToMdList(entity.tactics)}`;
        }
        if (entity.complications && entity.complications.length > 0) {
          md += `\n**Complications:**\n${arrayToMdList(entity.complications)}`;
        }
        if (entity.rewards && entity.rewards.length > 0) {
          md += `\n**Rewards:**\n${arrayToMdList(entity.rewards)}`;
        }
        if (entity.mapNotes) md += `\n**Map Notes:** ${entity.mapNotes}\n`;
        break;
      }

      case "location": {
        if (entity.atmosphere) md += `**Atmosphere:** ${entity.atmosphere}\n`;
        if (entity.description) md += `\n${entity.description}\n`;
        if (entity.features && entity.features.length > 0) {
          md += `\n**Features:**\n${arrayToMdList(entity.features)}`;
        }
        if (entity.npcs && entity.npcs.length > 0) {
          md += `**NPCs:** ${entity.npcs.join(", ")}\n`;
        }
        if (entity.hooks && entity.hooks.length > 0) {
          md += `\n**Adventure Hooks:**\n${arrayToMdList(entity.hooks)}`;
        }
        if (entity.secrets && entity.secrets.length > 0) {
          md += `\n**Secrets:**\n${arrayToMdList(entity.secrets)}`;
        }
        if (entity.encounters && entity.encounters.length > 0) {
          md += `\n**Encounters:**\n${arrayToMdList(entity.encounters)}`;
        }
        if (entity.rooms && entity.rooms.length > 0) {
          md += `\n${roomsToMarkdown(entity.rooms)}`;
        }
        if (entity.mapNotes) md += `\n**Map Notes:** ${entity.mapNotes}\n`;
        break;
      }

      case "item": {
        if (entity.rarity) md += `**Rarity:** ${entity.rarity}\n`;
        if (entity.itemType) md += `**Type:** ${entity.itemType}\n`;
        if (entity.value) md += `**Value:** ${entity.value}\n`;
        if (entity.weight) md += `**Weight:** ${entity.weight}\n`;
        if (entity.attunement) md += `**Attunement:** ${typeof entity.attunement === 'string' ? entity.attunement : 'Required'}\n`;
        if (entity.requirements) md += `**Requirements:** ${entity.requirements}\n`;
        if (entity.description) md += `\n${entity.description}\n`;
        if (entity.properties && entity.properties.length > 0) {
          md += `\n**Properties:**\n${arrayToMdList(entity.properties)}`;
        }
        if (entity.effects && entity.effects.length > 0) {
          md += `\n**Effects:**\n${arrayToMdList(entity.effects)}`;
        }
        if (entity.lore) md += `\n**Lore:** ${entity.lore}\n`;
        break;
      }

      case "creature": {
        if (entity.systemId) md += `**System:** ${entity.systemId}\n`;
        if (entity.creatureType) md += `**Creature Type:** ${entity.creatureType}\n`;
        if (entity.size) md += `**Size:** ${entity.size}\n`;
        if (entity.alignment) md += `**Alignment:** ${entity.alignment}\n`;
        if (entity.habitat) md += `**Habitat:** ${entity.habitat}\n`;
        if (entity.description) md += `\n${entity.description}\n`;
        if (entity.behavior) md += `\n**Behavior:** ${entity.behavior}\n`;
        if (entity.abilities && entity.abilities.length > 0) {
          md += `\n**Abilities:**\n${arrayToMdList(entity.abilities)}`;
        }
        if (entity.weaknesses && entity.weaknesses.length > 0) {
          md += `\n**Weaknesses:**\n${arrayToMdList(entity.weaknesses)}`;
        }
        if (entity.lore) md += `\n**Lore:** ${entity.lore}\n`;
        break;
      }

      case "dungeon": {
        if (entity.theme) md += `**Theme:** ${entity.theme}\n`;
        if (entity.description) md += `\n${entity.description}\n`;
        if (entity.rooms && entity.rooms.length > 0) {
          md += `\n${roomsToMarkdown(entity.rooms)}`;
        }
        if (entity.encounters && entity.encounters.length > 0) {
          md += `\n**Encounters:**\n${arrayToMdList(entity.encounters)}`;
        }
        if (entity.traps && entity.traps.length > 0) {
          md += `\n**Traps:**\n${arrayToMdList(entity.traps)}`;
        }
        if (entity.puzzles && entity.puzzles.length > 0) {
          md += `\n**Puzzles:**\n${arrayToMdList(entity.puzzles)}`;
        }
        if (entity.boss) md += `\n**Boss:** ${entity.boss}\n`;
        if (entity.treasure && entity.treasure.length > 0) {
          md += `\n**Treasure:**\n${arrayToMdList(entity.treasure)}`;
        }
        if (entity.mapNotes) md += `\n**Map Notes:** ${entity.mapNotes}\n`;
        break;
      }

      case "faction": {
        if (entity.description) md += `\n${entity.description}\n`;
        if (entity.goals && entity.goals.length > 0) {
          md += `\n**Goals:**\n${arrayToMdList(entity.goals)}`;
        }
        if (entity.methods && entity.methods.length > 0) {
          md += `\n**Methods:**\n${arrayToMdList(entity.methods)}`;
        }
        if (entity.leadership && entity.leadership.length > 0) {
          md += `\n**Leadership:**\n${arrayToMdList(entity.leadership)}`;
        }
        if (entity.members && entity.members.length > 0) {
          md += `\n**Notable Members:**\n${arrayToMdList(entity.members)}`;
        }
        if (entity.rivals && entity.rivals.length > 0) {
          md += `**Rivals:** ${entity.rivals.join(", ")}\n`;
        }
        if (entity.allies && entity.allies.length > 0) {
          md += `**Allies:** ${entity.allies.join(", ")}\n`;
        }
        if (entity.resources && entity.resources.length > 0) {
          md += `\n**Resources:**\n${arrayToMdList(entity.resources)}`;
        }
        if (entity.secrets && entity.secrets.length > 0) {
          md += `\n**Secrets:**\n${arrayToMdList(entity.secrets)}`;
        }
        break;
      }
    }

    if (entity.gmNotes) {
      md += `\n### GM Notes\n${entity.gmNotes}\n`;
    }

    if (entity.ai) {
      md += `\n### AI Details\n`;
      md += formatAiDetailsMarkdown(entity.ai);
    }

    if (entity.aiMeta) {
      if (entity.aiMeta.summary) md += `\n**AI Summary:** ${entity.aiMeta.summary}\n`;
      if (entity.aiMeta.flavor) md += `**AI Flavor:** ${entity.aiMeta.flavor}\n`;
      if (entity.aiMeta.hooks && entity.aiMeta.hooks.length > 0) {
        md += `\n**AI Hooks:**\n${arrayToMdList(entity.aiMeta.hooks)}`;
      }
    }

    if (entity.stats) {
      md += `\n### Stats\n`;
      md += "```json\n" + JSON.stringify(entity.stats, null, 2) + "\n```\n";
    }

    return md + "\n";
  }

  function entityToHtml(entity) {
    const typeLabel = ENTITY_TYPE_LABELS[entity.type] || entity.type;

    let html = `<div class="entity entity-${entity.type}">`;
    html += `<h2>${escapeHtml(entity.name)}</h2>`;
    html += `<p class="entity-type"><strong>Type:</strong> ${escapeHtml(typeLabel)}</p>`;

    if (entity.summary) {
      html += `<p class="summary">${escapeHtml(entity.summary)}</p>`;
    }

    switch (entity.type) {
      case "npc": {
        if (entity.systemId) html += `<p><strong>System:</strong> ${escapeHtml(entity.systemId)}</p>`;
        if (entity.appearance) html += `<p><strong>Appearance:</strong> ${escapeHtml(entity.appearance)}</p>`;
        if (entity.background) html += `<p><strong>Background:</strong> ${escapeHtml(entity.background)}</p>`;
        if (entity.personality && entity.personality.length > 0) {
          html += `<p><strong>Personality:</strong> ${escapeHtml(entity.personality.join(", "))}</p>`;
        }
        if (entity.traits && entity.traits.length > 0) {
          html += `<p><strong>Traits:</strong> ${escapeHtml(entity.traits.join(", "))}</p>`;
        }
        if (entity.motivations && entity.motivations.length > 0) {
          html += `<p><strong>Motivations:</strong> ${escapeHtml(entity.motivations.join(", "))}</p>`;
        }
        break;
      }

      case "quest": {
        if (entity.objectives && entity.objectives.length > 0) {
          html += `<div><strong>Objectives:</strong><ul>${entity.objectives.map(o => `<li>${escapeHtml(o)}</li>`).join('')}</ul></div>`;
        }
        if (entity.complications && entity.complications.length > 0) {
          html += `<div><strong>Complications:</strong><ul>${entity.complications.map(c => `<li>${escapeHtml(c)}</li>`).join('')}</ul></div>`;
        }
        if (entity.rewards && entity.rewards.length > 0) {
          html += `<p><strong>Rewards:</strong> ${escapeHtml(entity.rewards.join(", "))}</p>`;
        }
        break;
      }

      case "encounter": {
        if (entity.difficulty) html += `<p><strong>Difficulty:</strong> ${escapeHtml(entity.difficulty)}</p>`;
        if (entity.terrain) html += `<p><strong>Terrain:</strong> ${escapeHtml(entity.terrain)}</p>`;
        if (entity.foes && entity.foes.length > 0) {
          html += `<div><strong>Foes:</strong><ul>${entity.foes.map(f => `<li><strong>${escapeHtml(f.name)}</strong>${f.count && f.count > 1 ? ` (x${f.count})` : ''}${f.notes ? `: ${escapeHtml(f.notes)}` : ''}</li>`).join('')}</ul></div>`;
        }
        if (entity.tactics && entity.tactics.length > 0) {
          html += `<div><strong>Tactics:</strong><ul>${entity.tactics.map(t => `<li>${escapeHtml(t)}</li>`).join('')}</ul></div>`;
        }
        break;
      }

      case "location": {
        if (entity.atmosphere) html += `<p><strong>Atmosphere:</strong> ${escapeHtml(entity.atmosphere)}</p>`;
        if (entity.features && entity.features.length > 0) {
          html += `<div><strong>Features:</strong><ul>${entity.features.map(f => `<li>${escapeHtml(f)}</li>`).join('')}</ul></div>`;
        }
        if (entity.npcs && entity.npcs.length > 0) {
          html += `<p><strong>NPCs:</strong> ${escapeHtml(entity.npcs.join(", "))}</p>`;
        }
        break;
      }

      case "item": {
        if (entity.rarity) html += `<p><strong>Rarity:</strong> ${escapeHtml(entity.rarity)}</p>`;
        if (entity.itemType) html += `<p><strong>Type:</strong> ${escapeHtml(entity.itemType)}</p>`;
        if (entity.value) html += `<p><strong>Value:</strong> ${escapeHtml(entity.value)}</p>`;
        if (entity.properties && entity.properties.length > 0) {
          html += `<div><strong>Properties:</strong><ul>${entity.properties.map(p => `<li>${escapeHtml(p)}</li>`).join('')}</ul></div>`;
        }
        if (entity.effects && entity.effects.length > 0) {
          html += `<div><strong>Effects:</strong><ul>${entity.effects.map(e => `<li>${escapeHtml(e)}</li>`).join('')}</ul></div>`;
        }
        break;
      }

      case "creature": {
        if (entity.systemId) html += `<p><strong>System:</strong> ${escapeHtml(entity.systemId)}</p>`;
        if (entity.creatureType) html += `<p><strong>Creature Type:</strong> ${escapeHtml(entity.creatureType)}</p>`;
        if (entity.size) html += `<p><strong>Size:</strong> ${escapeHtml(entity.size)}</p>`;
        if (entity.alignment) html += `<p><strong>Alignment:</strong> ${escapeHtml(entity.alignment)}</p>`;
        if (entity.habitat) html += `<p><strong>Habitat:</strong> ${escapeHtml(entity.habitat)}</p>`;
        if (entity.abilities && entity.abilities.length > 0) {
          html += `<div><strong>Abilities:</strong><ul>${entity.abilities.map(a => `<li>${escapeHtml(a)}</li>`).join('')}</ul></div>`;
        }
        break;
      }

      case "dungeon": {
        if (entity.theme) html += `<p><strong>Theme:</strong> ${escapeHtml(entity.theme)}</p>`;
        if (entity.encounters && entity.encounters.length > 0) {
          html += `<div><strong>Encounters:</strong><ul>${entity.encounters.map(e => `<li>${escapeHtml(e)}</li>`).join('')}</ul></div>`;
        }
        if (entity.traps && entity.traps.length > 0) {
          html += `<div><strong>Traps:</strong><ul>${entity.traps.map(t => `<li>${escapeHtml(t)}</li>`).join('')}</ul></div>`;
        }
        if (entity.boss) html += `<p><strong>Boss:</strong> ${escapeHtml(entity.boss)}</p>`;
        break;
      }

      case "faction": {
        if (entity.goals && entity.goals.length > 0) {
          html += `<div><strong>Goals:</strong><ul>${entity.goals.map(g => `<li>${escapeHtml(g)}</li>`).join('')}</ul></div>`;
        }
        if (entity.leadership && entity.leadership.length > 0) {
          html += `<div><strong>Leadership:</strong><ul>${entity.leadership.map(l => `<li>${escapeHtml(l)}</li>`).join('')}</ul></div>`;
        }
        if (entity.rivals && entity.rivals.length > 0) {
          html += `<p><strong>Rivals:</strong> ${escapeHtml(entity.rivals.join(", "))}</p>`;
        }
        if (entity.allies && entity.allies.length > 0) {
          html += `<p><strong>Allies:</strong> ${escapeHtml(entity.allies.join(", "))}</p>`;
        }
        break;
      }
    }

    if (entity.gmNotes) {
      html += `<div class="gm-notes"><h3>GM Notes</h3><p>${escapeHtml(entity.gmNotes)}</p></div>`;
    }

    if (entity.ai) {
      html += `<div class="ai-section"><h3>AI Details</h3>${formatAiDetailsHtml(entity.ai)}</div>`;
    }

    if (entity.aiMeta && (entity.aiMeta.summary || entity.aiMeta.flavor)) {
      html += `<div class="ai-meta">`;
      if (entity.aiMeta.summary) html += `<p><strong>AI Summary:</strong> ${escapeHtml(entity.aiMeta.summary)}</p>`;
      if (entity.aiMeta.flavor) html += `<p><strong>AI Flavor:</strong> ${escapeHtml(entity.aiMeta.flavor)}</p>`;
      html += `</div>`;
    }

    if (entity.stats) {
      html += `<div class="stats-section"><h3>Stats</h3><pre>${escapeHtml(JSON.stringify(entity.stats, null, 2))}</pre></div>`;
    }

    html += `</div>`;
    return html;
  }

  const PRINT_CSS = `
    * { box-sizing: border-box; }
    body { 
      font-family: 'Segoe UI', system-ui, -apple-system, sans-serif; 
      padding: 20px; 
      max-width: 900px; 
      margin: 0 auto;
      line-height: 1.6;
      color: #1a1a1a;
    }
    h1 { font-size: 2em; margin-bottom: 0.5em; border-bottom: 2px solid #333; padding-bottom: 0.3em; }
    h2 { font-size: 1.4em; margin-bottom: 0.3em; margin-top: 1.5em; color: #2c3e50; }
    h3 { font-size: 1.1em; margin-bottom: 0.3em; margin-top: 1em; color: #34495e; }
    .meta { color: #666; margin-bottom: 1em; font-size: 0.9em; }
    .entity { margin-bottom: 2em; padding: 1.25em; border: 1px solid #ddd; border-radius: 8px; break-inside: avoid; page-break-inside: avoid; background: #fefefe; }
    .entity h2 { margin-top: 0; color: #1a1a1a; border-bottom: 1px solid #e5e7eb; padding-bottom: 0.4em; }
    .entity-type { color: #666; font-size: 0.85em; margin-top: 0; text-transform: uppercase; letter-spacing: 0.05em; }
    .summary { font-style: italic; color: #374151; margin: 0.75em 0; padding: 0.5em; background: #f9fafb; border-radius: 4px; }
    .entity.entity-npc, .entity-type-npc { border-left: 4px solid #3b82f6; }
    .entity.entity-quest, .entity-type-quest { border-left: 4px solid #f97316; }
    .entity.entity-encounter, .entity-type-encounter { border-left: 4px solid #ef4444; }
    .entity.entity-location, .entity-type-location { border-left: 4px solid #22c55e; }
    .entity.entity-item, .entity-type-item { border-left: 4px solid #a855f7; }
    .entity.entity-creature, .entity-type-creature { border-left: 4px solid #3b82f6; }
    .entity.entity-dungeon, .entity-type-dungeon { border-left: 4px solid #6b7280; }
    .entity.entity-faction, .entity-type-faction { border-left: 4px solid #14b8a6; }
    .entity.entity-loot, .entity-type-loot { border-left: 4px solid #eab308; }
    .entity.entity-shop, .entity-type-shop { border-left: 4px solid #ec4899; }
    .entity.entity-tavern, .entity-type-tavern { border-left: 4px solid #8b5cf6; }
    .ai-section { background: #f0f9ff; padding: 0.75em; border-radius: 6px; margin-top: 1em; border: 1px solid #bfdbfe; }
    .ai-section h3 { color: #1e40af; margin-top: 0; }
    .gm-notes { background: #fffbeb; padding: 0.75em; border-radius: 6px; margin-top: 1em; border-left: 4px solid #f59e0b; }
    .gm-notes h3 { color: #92400e; margin-top: 0; }
    .ai-details { margin: 0; padding-left: 1.5em; }
    .ai-details li { margin-bottom: 0.3em; }
    .ai-meta { background: #f0f9ff; padding: 0.5em; border-radius: 4px; margin-top: 0.5em; font-size: 0.9em; }
    .stats-section { margin-top: 1em; }
    .stats-section h3 { color: #374151; }
    pre { background: #f3f4f6; padding: 12px; border-radius: 6px; overflow-x: auto; font-size: 0.85em; font-family: 'JetBrains Mono', 'Fira Code', monospace; border: 1px solid #e5e7eb; }
    ul { margin: 0.5em 0; padding-left: 1.5em; }
    li { margin-bottom: 0.3em; }
    .section-divider { border-top: 2px solid #e5e7eb; margin: 2em 0; }
    .type-section { margin-top: 2em; }
    .type-section h1 { font-size: 1.5em; color: #1f2937; border-bottom: 2px solid #e5e7eb; padding-bottom: 0.4em; margin-bottom: 1em; }
    .world-summary { background: #f0fdf4; padding: 1em; border-radius: 8px; border: 1px solid #bbf7d0; margin-bottom: 1.5em; }
    .world-summary h2 { color: #166534; margin-top: 0; }
    .campaign-notes { background: #fef3c7; padding: 1em; border-radius: 8px; border: 1px solid #fcd34d; margin-bottom: 1.5em; }
    .campaign-notes h2 { color: #92400e; margin-top: 0; }
    footer { margin-top: 2em; padding-top: 1em; border-top: 1px solid #e5e7eb; color: #9ca3af; font-size: 0.85em; }
    @media print { 
      body { padding: 0; font-size: 11pt; } 
      .entity { border: 1px solid #999; box-shadow: none; margin-bottom: 1.5em; } 
      .no-print { display: none; } 
      h1 { font-size: 1.8em; }
      .type-section { page-break-before: always; }
      .type-section:first-of-type { page-break-before: auto; }
    }
  `;

  function buildExportCampaign(campaign, entries, worldSeedSummary, options = {}) {
    const opts = {
      pinnedOnly: true,
      includeAiDetails: true,
      includeStats: true,
      includeGmNotes: true,
      ...options
    };

    const filteredEntries = opts.pinnedOnly 
      ? entries.filter(e => e.pinned)
      : entries;

    let exportEntities = filteredEntries
      .map(mapSessionEntryToExport)
      .filter(e => e !== null);

    if (!opts.includeAiDetails) {
      exportEntities = exportEntities.map(e => ({ ...e, ai: null, aiMeta: undefined }));
    }

    if (!opts.includeStats) {
      exportEntities = exportEntities.map(e => {
        const copy = { ...e };
        if ("stats" in copy) copy.stats = null;
        return copy;
      });
    }

    if (!opts.includeGmNotes) {
      exportEntities = exportEntities.map(e => {
        const copy = { ...e };
        if ("gmNotes" in copy) copy.gmNotes = undefined;
        return copy;
      });
    }

    return {
      schemaVersion: EXPORT_SCHEMA_VERSION,
      id: campaign.id,
      name: campaign.name,
      systemId: campaign.primarySystemId,
      themeId: campaign.primaryThemeId,
      worldSeedSummary: worldSeedSummary || "",
      tagPacks: campaign.primaryTagPackIds || [],
      notes: campaign.notes || undefined,
      entities: exportEntities,
      exportedAt: new Date().toISOString(),
      version: EXPORT_VERSION
    };
  }

  function campaignToMarkdown(camp) {
    let md = `# ${camp.name}\n\n`;
    md += `**System:** ${camp.systemId}\n`;
    if (camp.themeId) md += `**Theme:** ${camp.themeId}\n`;
    if (camp.tagPacks && camp.tagPacks.length > 0) {
      md += `**Tag Packs:** ${camp.tagPacks.join(", ")}\n`;
    }
    md += `\n**Exported:** ${new Date(camp.exportedAt).toLocaleString()}\n`;
    md += `**Version:** ${camp.version}\n\n`;

    if (camp.worldSeedSummary) {
      md += `## World Summary\n\n${camp.worldSeedSummary}\n\n`;
    }

    if (camp.notes) {
      md += `## Campaign Notes\n\n${camp.notes}\n\n`;
    }

    md += `---\n\n`;

    const grouped = groupEntitiesByType(camp.entities);
    const typeOrder = ["npc", "location", "quest", "encounter", "item", "creature", "dungeon", "faction"];

    for (const type of typeOrder) {
      const entities = grouped[type];
      if (!entities || entities.length === 0) continue;

      const typeLabel = ENTITY_TYPE_LABELS[type] || type;
      md += `# ${typeLabel}s (${entities.length})\n\n`;

      for (const entity of entities) {
        md += entityToMarkdown(entity, true);
      }
    }

    return md;
  }

  function campaignToHtml(camp) {
    const grouped = groupEntitiesByType(camp.entities);
    const typeOrder = ["npc", "location", "quest", "encounter", "item", "creature", "dungeon", "faction"];

    let entitiesHtml = "";
    for (const type of typeOrder) {
      const entities = grouped[type];
      if (!entities || entities.length === 0) continue;

      const typeLabel = ENTITY_TYPE_LABELS[type] || type;
      entitiesHtml += `<div class="type-section"><h1>${escapeHtml(typeLabel)}s (${entities.length})</h1>`;
      for (const entity of entities) {
        entitiesHtml += entityToHtml(entity);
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
    ${camp.themeId ? `<p><strong>Theme:</strong> ${escapeHtml(camp.themeId)}</p>` : ""}
    ${camp.tagPacks && camp.tagPacks.length > 0 ? `<p><strong>Tag Packs:</strong> ${escapeHtml(camp.tagPacks.join(", "))}</p>` : ""}
    <p><strong>Exported:</strong> ${new Date(camp.exportedAt).toLocaleString()}</p>
  </div>
  
  ${camp.worldSeedSummary ? `<div class="world-summary"><h2>World Summary</h2><p>${escapeHtml(camp.worldSeedSummary)}</p></div><div class="section-divider"></div>` : ""}
  ${camp.notes ? `<div class="campaign-notes"><h2>Campaign Notes</h2><p>${escapeHtml(camp.notes)}</p></div><div class="section-divider"></div>` : ""}
  
  ${entitiesHtml}
  
  <footer class="meta no-print">
    <p>Exported from GameMasters.guru v${camp.version}</p>
  </footer>
</body>
</html>`;
  }

  function entityToHtmlPage(entity, campaignName) {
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
  ${entityToHtml(entity)}
  <footer class="meta no-print">
    <p>Exported from GameMasters.guru</p>
  </footer>
</body>
</html>`;
  }

  function campaignToVttJson(camp) {
    return {
      format: "gmg-vtt-export",
      schemaVersion: EXPORT_SCHEMA_VERSION,
      version: camp.version,
      exportedAt: camp.exportedAt,
      source: "GameMasters.guru",
      campaign: {
        id: camp.id,
        name: camp.name,
        systemId: camp.systemId,
        themeId: camp.themeId || null,
        tagPacks: camp.tagPacks || [],
        worldSeedSummary: camp.worldSeedSummary || null,
        notes: camp.notes || null
      },
      entities: camp.entities.map(e => cleanEntityForVtt(e))
    };
  }

  function cleanEntityForVtt(entity) {
    const clean = {};
    for (const [key, value] of Object.entries(entity)) {
      if (value === null || value === undefined) continue;
      if (Array.isArray(value) && value.length === 0) continue;
      clean[key] = value;
    }
    clean._gmgType = entity.type;
    clean._exportedFrom = "GameMasters.guru";
    return clean;
  }

  function entityToVttJson(entity, campaignName) {
    return {
      format: "gmg-vtt-export",
      version: EXPORT_VERSION,
      exportedAt: new Date().toISOString(),
      campaignName: campaignName || null,
      entity: {
        ...entity,
        _gmgType: entity.type,
        _exportedFrom: "GameMasters.guru"
      }
    };
  }

  async function copyToClipboard(text) {
    try {
      await navigator.clipboard.writeText(text);
      return true;
    } catch (e) {
      console.error("[CampaignExport] Clipboard copy failed:", e);
      const textarea = document.createElement("textarea");
      textarea.value = text;
      textarea.style.position = "fixed";
      textarea.style.opacity = "0";
      document.body.appendChild(textarea);
      textarea.select();
      const success = document.execCommand("copy");
      document.body.removeChild(textarea);
      return success;
    }
  }

  function downloadFile(content, filename, mimeType) {
    const blob = new Blob([content], { type: mimeType });
    const url = URL.createObjectURL(blob);
    const link = document.createElement("a");
    link.href = url;
    link.download = filename;
    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);
    URL.revokeObjectURL(url);
  }

  function openPrintView(htmlContent) {
    const printWindow = window.open("", "_blank", "width=900,height=700");
    if (printWindow) {
      printWindow.document.write(htmlContent);
      printWindow.document.close();
      setTimeout(() => printWindow.print(), 500);
    } else {
      alert("Please allow popups to use print view.");
    }
  }

  function sanitizeFilename(name) {
    return name
      .replace(/[^a-z0-9\s\-_]/gi, "")
      .replace(/\s+/g, "_")
      .slice(0, 50);
  }

  function getActiveCampaignData() {
    if (typeof CampaignManager === "undefined") {
      console.error("[CampaignExport] CampaignManager not available");
      return null;
    }
    const campaign = CampaignManager.getActiveCampaign();
    if (!campaign) return null;

    const entries = CampaignManager.getSessionEntriesForCampaign(campaign.id);
    let worldSeedSummary = "";

    if (typeof WorldSeedLab !== "undefined" && campaign.worldSeedId) {
      const seeds = WorldSeedLab.getState?.()?.worldSeeds || [];
      const seed = seeds.find(s => s.id === campaign.worldSeedId);
      if (seed) worldSeedSummary = seed.summary || "";
    }

    return { campaign, entries, worldSeedSummary };
  }

  async function exportCampaignMarkdown(options = {}) {
    const data = getActiveCampaignData();
    if (!data) {
      alert("No active campaign to export.");
      return false;
    }

    const exportData = buildExportCampaign(data.campaign, data.entries, data.worldSeedSummary, options);
    const markdown = campaignToMarkdown(exportData);
    const success = await copyToClipboard(markdown);
    
    if (success) {
      showExportNotification("Markdown copied to clipboard!");
    }
    return success;
  }

  function exportCampaignPrint(options = {}) {
    const data = getActiveCampaignData();
    if (!data) {
      alert("No active campaign to export.");
      return;
    }

    const exportData = buildExportCampaign(data.campaign, data.entries, data.worldSeedSummary, options);
    const html = campaignToHtml(exportData);
    openPrintView(html);
  }

  function exportCampaignVttJson(options = {}) {
    const data = getActiveCampaignData();
    if (!data) {
      alert("No active campaign to export.");
      return;
    }

    const exportData = buildExportCampaign(data.campaign, data.entries, data.worldSeedSummary, options);
    const vttJson = campaignToVttJson(exportData);
    const filename = `${sanitizeFilename(data.campaign.name)}_vtt.json`;
    downloadFile(JSON.stringify(vttJson, null, 2), filename, "application/json");
    showExportNotification("VTT JSON downloaded!");
  }

  function exportCampaignFullJson(options = {}) {
    const data = getActiveCampaignData();
    if (!data) {
      alert("No active campaign to export.");
      return;
    }

    const exportData = buildExportCampaign(data.campaign, data.entries, data.worldSeedSummary, { ...options, pinnedOnly: false });
    const fullJson = {
      format: "gmg-full-export",
      version: EXPORT_VERSION,
      exportedAt: new Date().toISOString(),
      campaign: exportData,
      rawCampaign: data.campaign,
      rawEntries: data.entries
    };
    const filename = `${sanitizeFilename(data.campaign.name)}_full.json`;
    downloadFile(JSON.stringify(fullJson, null, 2), filename, "application/json");
    showExportNotification("Full JSON backup downloaded!");
  }

  async function exportEntityMarkdown(entry, campaignName) {
    const entity = mapSessionEntryToExport(entry);
    if (!entity) {
      alert("Unable to export this entry.");
      return false;
    }

    let markdown = "";
    if (campaignName) {
      markdown += `*From campaign: ${campaignName}*\n\n`;
    }
    markdown += entityToMarkdown(entity, true);

    const success = await copyToClipboard(markdown);
    if (success) {
      showExportNotification("Markdown copied to clipboard!");
    }
    return success;
  }

  function exportEntityPrint(entry, campaignName) {
    const entity = mapSessionEntryToExport(entry);
    if (!entity) {
      alert("Unable to export this entry.");
      return;
    }

    const html = entityToHtmlPage(entity, campaignName);
    openPrintView(html);
  }

  function exportEntityJson(entry, campaignName) {
    const entity = mapSessionEntryToExport(entry);
    if (!entity) {
      alert("Unable to export this entry.");
      return;
    }

    const vttJson = entityToVttJson(entity, campaignName);
    const filename = `${sanitizeFilename(entity.name)}_${entity.type}.json`;
    downloadFile(JSON.stringify(vttJson, null, 2), filename, "application/json");
    showExportNotification("Entity JSON downloaded!");
  }

  function showExportNotification(message) {
    const existing = document.querySelector(".export-notification");
    if (existing) existing.remove();

    const notification = document.createElement("div");
    notification.className = "export-notification";
    notification.textContent = message;
    notification.style.cssText = `
      position: fixed;
      bottom: 20px;
      right: 20px;
      background: var(--accent-primary, #4ade80);
      color: var(--text-inverse, #000);
      padding: 12px 20px;
      border-radius: 8px;
      font-weight: 500;
      z-index: 10000;
      animation: slideIn 0.3s ease;
      box-shadow: 0 4px 12px rgba(0,0,0,0.2);
    `;
    document.body.appendChild(notification);

    setTimeout(() => {
      notification.style.animation = "fadeOut 0.3s ease";
      setTimeout(() => notification.remove(), 300);
    }, 2500);
  }

  function renderExportPanel(containerId, options = {}) {
    const container = document.getElementById(containerId);
    if (!container) return;

    const data = getActiveCampaignData();
    const hasCampaign = !!data;
    const entityCount = data ? data.entries.length : 0;
    const pinnedCount = data ? data.entries.filter(e => e.pinned).length : 0;

    container.innerHTML = `
      <div class="export-panel">
        <h3 class="export-panel-title">Export Campaign</h3>
        ${hasCampaign ? `
          <p class="export-panel-info">
            <strong>${escapeHtml(data.campaign.name)}</strong><br>
            ${entityCount} entries (${pinnedCount} pinned)
          </p>
          
          <div class="export-options">
            <label class="export-option">
              <input type="checkbox" id="export-pinned-only" checked>
              <span>Pinned entries only</span>
            </label>
            <label class="export-option">
              <input type="checkbox" id="export-include-ai" checked>
              <span>Include AI details</span>
            </label>
            <label class="export-option">
              <input type="checkbox" id="export-include-stats" checked>
              <span>Include stat blocks</span>
            </label>
            <label class="export-option">
              <input type="checkbox" id="export-include-gmnotes" checked>
              <span>Include GM notes</span>
            </label>
          </div>
          
          <div class="export-buttons">
            <button class="export-btn export-btn-primary" onclick="GMGCampaignExport.exportWithOptions('markdown')">
              Copy Markdown
            </button>
            <button class="export-btn" onclick="GMGCampaignExport.exportWithOptions('print')">
              Print Preview
            </button>
            <button class="export-btn" onclick="GMGCampaignExport.exportWithOptions('vtt')">
              Download VTT JSON
            </button>
            <button class="export-btn export-btn-secondary" onclick="GMGCampaignExport.exportWithOptions('full')">
              Full Backup
            </button>
          </div>
        ` : `
          <p class="export-panel-empty">No active campaign selected.</p>
        `}
      </div>
    `;
  }

  function getExportOptions() {
    return {
      pinnedOnly: document.getElementById("export-pinned-only")?.checked ?? true,
      includeAiDetails: document.getElementById("export-include-ai")?.checked ?? true,
      includeStats: document.getElementById("export-include-stats")?.checked ?? true,
      includeGmNotes: document.getElementById("export-include-gmnotes")?.checked ?? true
    };
  }

  function exportWithOptions(format) {
    const options = getExportOptions();
    switch (format) {
      case "markdown":
        exportCampaignMarkdown(options);
        break;
      case "print":
        exportCampaignPrint(options);
        break;
      case "vtt":
        exportCampaignVttJson(options);
        break;
      case "full":
        exportCampaignFullJson(options);
        break;
    }
  }

  return {
    mapSessionEntryToExport,
    entityToMarkdown,
    entityToHtml,
    buildExportCampaign,
    campaignToMarkdown,
    campaignToHtml,
    campaignToVttJson,
    exportCampaignMarkdown,
    exportCampaignPrint,
    exportCampaignVttJson,
    exportCampaignFullJson,
    exportEntityMarkdown,
    exportEntityPrint,
    exportEntityJson,
    renderExportPanel,
    exportWithOptions,
    showExportNotification,
    ENTITY_TYPE_LABELS
  };
})();

if (typeof window !== "undefined") {
  window.GMGCampaignExport = GMGCampaignExport;
}
