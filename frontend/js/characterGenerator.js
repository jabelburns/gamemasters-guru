/**
 * CharacterGenerator Module
 * Provides unified character generation using the same GeneratorContext
 * as NPC/Quest/Encounter/Location generators.
 * 
 * Features:
 * - Full integration with Genre Engine theme/tag system
 * - Player character generation with theme enforcement
 * - QR code generation for sharing with players
 * - Local storage and GM campaign sync
 */

const CharacterGenerator = (function() {
  'use strict';

  const state = {
    isGenerating: false,
    lastCharacter: null,
    characters: [],
    playerCharacters: [],
    isLoaded: false
  };

  const STORAGE_KEY = 'gmg_characters';
  const PLAYER_CHAR_KEY = 'gmg_player_characters';

  function init() {
    loadFromStorage();
    state.isLoaded = true;
    console.log('[CharacterGenerator] Initialized:', {
      characters: state.characters.length,
      playerCharacters: state.playerCharacters.length
    });
  }

  function loadFromStorage() {
    try {
      const stored = localStorage.getItem(STORAGE_KEY);
      if (stored) {
        state.characters = JSON.parse(stored);
      }
      const playerStored = localStorage.getItem(PLAYER_CHAR_KEY);
      if (playerStored) {
        state.playerCharacters = JSON.parse(playerStored);
      }
    } catch (e) {
      console.error('[CharacterGenerator] Failed to load from storage:', e);
    }
  }

  function saveToStorage() {
    try {
      localStorage.setItem(STORAGE_KEY, JSON.stringify(state.characters));
      localStorage.setItem(PLAYER_CHAR_KEY, JSON.stringify(state.playerCharacters));
    } catch (e) {
      console.error('[CharacterGenerator] Failed to save to storage:', e);
    }
  }

  function getGeneratorContext() {
    if (typeof GenreEngine !== 'undefined' && GenreEngine.getEffectiveContext) {
      return GenreEngine.getEffectiveContext();
    }
    
    return {
      systemId: 'DND5E',
      themeId: null,
      tagPackIds: [],
      presetId: null,
      campaignId: null,
      campaignName: null,
      worldSeedId: null
    };
  }

  function buildContextFromParams(params) {
    const defaults = getGeneratorContext();
    return {
      systemId: params.systemId || defaults.systemId || 'DND5E',
      themeId: params.themeId || defaults.themeId || null,
      subThemeId: params.subThemeId || null,
      tagPackIds: params.tagPackIds || defaults.tagPackIds || [],
      regionId: params.regionId || null,
      biomeId: params.biomeId || null,
      difficulty: params.difficulty || null,
      allowCrossGenre: params.allowCrossGenre || false,
      worldSeedId: params.worldSeedId || defaults.worldSeedId || null,
      campaignId: params.campaignId || defaults.campaignId || null,
      sessionId: params.sessionId || null,
      lockDropdowns: params.lockDropdowns || false
    };
  }

  async function generateCharacter(options = {}) {
    if (state.isGenerating) {
      console.warn('[CharacterGenerator] Generation already in progress');
      return null;
    }

    state.isGenerating = true;
    
    try {
      const context = buildContextFromParams(options);
      const playerName = options.playerName || null;

      console.log('[CharacterGenerator] Generating character with context:', context);

      const response = await fetch('/api/characters/generate', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          context: context,
          playerName: playerName
        })
      });

      if (!response.ok) {
        throw new Error(`HTTP ${response.status}: ${response.statusText}`);
      }

      const character = await response.json();
      state.lastCharacter = character;
      
      if (options.saveLocally !== false) {
        state.characters.push(character);
        saveToStorage();
      }

      console.log('[CharacterGenerator] Character generated:', character.name);
      return character;

    } catch (error) {
      console.error('[CharacterGenerator] Generation failed:', error);
      return generateFallbackCharacter(options);
    } finally {
      state.isGenerating = false;
    }
  }

  function generateFallbackCharacter(options = {}) {
    const context = buildContextFromParams(options);
    const theme = context.themeId || 'fantasy';
    
    const fantasyNames = ['Aldric', 'Bronwyn', 'Caelum', 'Dara', 'Eowyn', 'Finn', 'Gwen', 'Hawk'];
    const scifiNames = ['Axel', 'Blaze', 'Cipher', 'Delta', 'Echo', 'Flux', 'Ghost', 'Hex'];
    const modernNames = ['Alex', 'Blake', 'Casey', 'Drew', 'Ellis', 'Finley', 'Grey', 'Harper'];

    const fantasySpecies = ['Human', 'Elf', 'Dwarf', 'Halfling', 'Gnome', 'Half-Elf', 'Tiefling'];
    const scifiSpecies = ['Human', 'Android', 'Cyborg', 'Clone', 'Augmented Human', 'Synth'];
    const fantasyClasses = ['Fighter', 'Wizard', 'Rogue', 'Cleric', 'Ranger', 'Paladin', 'Bard'];
    const scifiClasses = ['Pilot', 'Engineer', 'Soldier', 'Hacker', 'Medic', 'Scientist', 'Smuggler'];

    const isSciFi = theme && (theme.includes('cyber') || theme.includes('space') || theme.includes('sci'));
    const isModern = theme && (theme.includes('modern') || theme.includes('horror'));

    const names = isSciFi ? scifiNames : (isModern ? modernNames : fantasyNames);
    const species = isSciFi ? scifiSpecies : fantasySpecies;
    const classes = isSciFi ? scifiClasses : fantasyClasses;

    const character = {
      id: 'char-' + Date.now().toString(36) + Math.random().toString(36).substr(2, 8),
      name: names[Math.floor(Math.random() * names.length)],
      species_or_type: species[Math.floor(Math.random() * species.length)],
      class_or_role: classes[Math.floor(Math.random() * classes.length)],
      background: 'Adventurer',
      appearance: 'A capable-looking individual ready for adventure.',
      stats_or_attributes: generateBasicStats(context.systemId),
      gear: ['Basic weapon', 'Travel pack', 'Rations'],
      skills: ['Perception', 'Athletics', 'Survival'],
      personality: 'Determined and resourceful.',
      hooks: ['Seeks adventure and fortune'],
      tags: [theme || 'fantasy'],
      systemId: context.systemId,
      themeId: context.themeId,
      createdAt: new Date().toISOString(),
      playerName: options.playerName || null
    };

    state.lastCharacter = character;
    if (options.saveLocally !== false) {
      state.characters.push(character);
      saveToStorage();
    }

    return character;
  }

  function generateBasicStats(systemId) {
    const roll4d6 = () => {
      const rolls = [1,2,3,4].map(() => Math.floor(Math.random() * 6) + 1);
      rolls.sort((a,b) => b - a);
      return rolls[0] + rolls[1] + rolls[2];
    };

    if (systemId && systemId.includes('COC')) {
      return {
        STR: Math.floor(Math.random() * 75) + 15,
        CON: Math.floor(Math.random() * 75) + 15,
        DEX: Math.floor(Math.random() * 75) + 15,
        INT: Math.floor(Math.random() * 50) + 40,
        POW: Math.floor(Math.random() * 75) + 15,
        APP: Math.floor(Math.random() * 75) + 15,
        SIZ: Math.floor(Math.random() * 50) + 40,
        EDU: Math.floor(Math.random() * 50) + 40
      };
    }

    return {
      STR: roll4d6(),
      DEX: roll4d6(),
      CON: roll4d6(),
      INT: roll4d6(),
      WIS: roll4d6(),
      CHA: roll4d6()
    };
  }

  async function syncCharacterToGM(character, campaignId, sessionId = null) {
    if (!character || !campaignId) {
      console.error('[CharacterGenerator] Cannot sync: missing character or campaignId');
      return { success: false, error: 'Missing required data' };
    }

    try {
      const response = await fetch('/api/characters/sync', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          campaignId: campaignId,
          sessionId: sessionId,
          character: character
        })
      });

      if (!response.ok) {
        throw new Error(`HTTP ${response.status}: ${response.statusText}`);
      }

      const result = await response.json();
      console.log('[CharacterGenerator] Character synced to GM:', result);
      
      character.syncedToGM = true;
      character.syncedAt = new Date().toISOString();
      saveToStorage();

      return result;

    } catch (error) {
      console.error('[CharacterGenerator] Sync failed:', error);
      return { success: false, error: error.message };
    }
  }

  async function encodeContextForQR(customContext = null) {
    const context = customContext || buildContextFromParams({});
    
    try {
      const response = await fetch('/api/characters/encode-context', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ context: context })
      });

      if (!response.ok) {
        throw new Error(`HTTP ${response.status}: ${response.statusText}`);
      }

      return await response.json();

    } catch (error) {
      console.error('[CharacterGenerator] Failed to encode context:', error);
      const jsonStr = JSON.stringify(context);
      const encoded = btoa(jsonStr);
      const url = `${window.location.origin}/#/player/character-generator?ctx=${encoded}`;
      return { encodedContext: encoded, url: url };
    }
  }

  function decodeContextFromURL() {
    const hash = window.location.hash;
    const match = hash.match(/ctx=([^&]+)/);
    if (!match) return null;

    try {
      const jsonStr = atob(match[1]);
      return JSON.parse(jsonStr);
    } catch (error) {
      console.error('[CharacterGenerator] Failed to decode context from URL:', error);
      return null;
    }
  }

  function getCharacters() {
    return [...state.characters];
  }

  function getPlayerCharacters() {
    return [...state.playerCharacters];
  }

  function getLastCharacter() {
    return state.lastCharacter;
  }

  function deleteCharacter(characterId) {
    const index = state.characters.findIndex(c => c.id === characterId);
    if (index >= 0) {
      state.characters.splice(index, 1);
      saveToStorage();
      return true;
    }
    return false;
  }

  function addPlayerCharacter(character) {
    character.isPlayerCharacter = true;
    character.addedAt = new Date().toISOString();
    state.playerCharacters.push(character);
    saveToStorage();
  }

  function formatCharacterSummary(character) {
    if (!character) return '';
    return `${character.name} - ${character.species_or_type} ${character.class_or_role}`;
  }

  function formatCharacterForDisplay(character) {
    if (!character) return '';
    
    let html = `
      <div class="character-display">
        <h3 class="character-name">${character.name || 'Unknown'}</h3>
        <div class="character-subtitle">
          ${character.species_or_type || 'Unknown'} ${character.class_or_role || ''}
        </div>
        <div class="character-background">
          <strong>Background:</strong> ${character.background || 'Unknown'}
        </div>
        <div class="character-appearance">
          <strong>Appearance:</strong> ${character.appearance || 'No description'}
        </div>
        <div class="character-personality">
          <strong>Personality:</strong> ${character.personality || 'No description'}
        </div>
    `;

    if (character.stats_or_attributes) {
      const stats = character.stats_or_attributes;
      html += `<div class="character-stats"><strong>Stats:</strong> `;
      html += Object.entries(stats).map(([k, v]) => `${k}: ${v}`).join(' | ');
      html += `</div>`;
    }

    if (character.skills && character.skills.length > 0) {
      html += `<div class="character-skills"><strong>Skills:</strong> ${character.skills.join(', ')}</div>`;
    }

    if (character.gear && character.gear.length > 0) {
      html += `<div class="character-gear"><strong>Gear:</strong> ${character.gear.join(', ')}</div>`;
    }

    if (character.hooks && character.hooks.length > 0) {
      html += `<div class="character-hooks"><strong>Hooks:</strong>`;
      html += `<ul>${character.hooks.map(h => `<li>${h}</li>`).join('')}</ul>`;
      html += `</div>`;
    }

    if (character.tags && character.tags.length > 0) {
      html += `<div class="character-tags">`;
      html += character.tags.map(t => `<span class="tag">${t}</span>`).join(' ');
      html += `</div>`;
    }

    html += `</div>`;
    return html;
  }

  function exportCharacterAsJSON(character) {
    if (!character) return null;
    const blob = new Blob([JSON.stringify(character, null, 2)], { type: 'application/json' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `${character.name || 'character'}-${character.id}.json`;
    document.body.appendChild(a);
    a.click();
    document.body.removeChild(a);
    URL.revokeObjectURL(url);
    return true;
  }

  return {
    init,
    generateCharacter,
    syncCharacterToGM,
    encodeContextForQR,
    decodeContextFromURL,
    getGeneratorContext,
    buildContextFromParams,
    getCharacters,
    getPlayerCharacters,
    getLastCharacter,
    deleteCharacter,
    addPlayerCharacter,
    formatCharacterSummary,
    formatCharacterForDisplay,
    exportCharacterAsJSON,
    get isGenerating() { return state.isGenerating; },
    get isLoaded() { return state.isLoaded; }
  };

})();

if (typeof window !== 'undefined') {
  window.CharacterGenerator = CharacterGenerator;
}
