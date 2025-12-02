/**
 * GMG Simple Presets Configuration
 * Curated scenario presets for Simple mode that map to existing themes/systems/tag packs
 */

const GMGSimplePresets = {
  PRESETS: [
    {
      id: "CLASSIC_DUNGEON_CRAWL",
      label: "Classic Dungeon Crawl",
      icon: "🏰",
      description: "Traditional fantasy dungeon exploration with traps, monsters, and treasure",
      systemId: "DND5E",
      themeId: "HIGH_FANTASY",
      tagPackIds: ["CLASSIC_QUESTS", "MAGIC_GLORY"],
      defaultDifficulty: "standard",
      defaultDungeonSize: "medium",
      genre: "fantasy"
    },
    {
      id: "DARK_FANTASY_HORROR",
      label: "Dark Fantasy Horror",
      icon: "🦇",
      description: "Grimdark settings with eldritch corruption and cursed lands",
      systemId: "DARK_FANTASY_HORROR",
      themeId: "DARK_FANTASY",
      tagPackIds: ["ELDRITCH_CORRUPTION", "RUINED_LANDS", "DOOM_PROPHECIES"],
      defaultDifficulty: "hard",
      defaultDungeonSize: "large",
      genre: "fantasy"
    },
    {
      id: "SPACE_OPERA_MISSIONS",
      label: "Space Opera Missions",
      icon: "🚀",
      description: "Epic sci-fi adventures across alien worlds and galactic empires",
      systemId: "SCIFI_SPACEFARING",
      themeId: "SPACE_OPERA",
      tagPackIds: ["ALIEN_WORLDS", "GALACTIC_EMPIRES", "STARRY_VOID"],
      defaultDifficulty: "standard",
      defaultDungeonSize: "medium",
      genre: "scifi"
    },
    {
      id: "CYBERPUNK_HEIST",
      label: "Cyberpunk Heist",
      icon: "🌃",
      description: "Neon-lit corporate espionage in a high-tech dystopian future",
      systemId: "CYBERPUNK_TECH_OPS",
      themeId: "CYBERPUNK",
      tagPackIds: ["NEON_STREETS", "CORPORATE_ESPIONAGE"],
      defaultDifficulty: "hard",
      defaultDungeonSize: "small",
      genre: "scifi"
    },
    {
      id: "WEIRD_WEST_FRONTIER",
      label: "Weird West Frontier",
      icon: "🤠",
      description: "Supernatural western adventures with ghost towns and cursed gunslingers",
      systemId: "GRIM_PERIL_FANTASY",
      themeId: "WEIRD_WEST",
      tagPackIds: ["FRONTIER_GHOSTS", "CURSED_GUNS"],
      defaultDifficulty: "standard",
      defaultDungeonSize: "small",
      genre: "weird_west"
    },
    {
      id: "POST_APOC_SURVIVAL",
      label: "Post-Apocalyptic Survival",
      icon: "☢️",
      description: "Scavenge through wastelands and fight for survival in a ruined world",
      systemId: "DOOM_ENGINE",
      themeId: "POST_APOCALYPTIC",
      tagPackIds: ["SCAVENGER_CLANS", "MUTATION_SIGNS"],
      defaultDifficulty: "deadly",
      defaultDungeonSize: "large",
      genre: "post_apoc"
    },
    {
      id: "PIRATE_ADVENTURE",
      label: "Pirate Adventure",
      icon: "🏴‍☠️",
      description: "Swashbuckling high seas adventure with treasure hunts and naval battles",
      systemId: "GENERIC_FANTASY_SRD",
      themeId: "PIRATE_SWASHBUCKLE",
      tagPackIds: ["PIRATE_SEAS", "TREASURE_MAPS"],
      defaultDifficulty: "standard",
      defaultDungeonSize: "medium",
      genre: "fantasy"
    },
    {
      id: "COSMIC_HORROR",
      label: "Cosmic Horror Investigation",
      icon: "👁️",
      description: "Lovecraftian investigations into unknowable entities and forbidden knowledge",
      systemId: "GLOOM_LODGE_INVESTIGATION",
      themeId: "COSMIC_HORROR",
      tagPackIds: ["ELDRITCH_CORRUPTION", "STARRY_VOID"],
      defaultDifficulty: "hard",
      defaultDungeonSize: "small",
      genre: "horror"
    },
    {
      id: "MECHA_WARFRONT",
      label: "Mecha Warfront",
      icon: "🤖",
      description: "Giant robot warfare across massive battlefields",
      systemId: "MECHA_ROBOTICS",
      themeId: "MECHA_WAR",
      tagPackIds: ["MECHA_MODS", "WARFRONT_THEATERS"],
      defaultDifficulty: "hard",
      defaultDungeonSize: "large",
      genre: "scifi"
    },
    {
      id: "LIGHTHEARTED_QUEST",
      label: "Lighthearted Quest",
      icon: "🎉",
      description: "Fun, whimsical adventures with quirky characters and silly situations",
      systemId: "GENERIC_FANTASY_SRD",
      themeId: "LIGHTHEARTED_COMEDY",
      tagPackIds: ["SILLY_MISFORTUNES", "QUIRKY_TOWNS"],
      defaultDifficulty: "easy",
      defaultDungeonSize: "small",
      genre: "fantasy"
    },
    {
      id: "SCI_FI_FRONTIER",
      label: "Sci-Fi Frontier",
      icon: "🌌",
      description: "Explore uncharted space, colonize new worlds, discover ancient relics",
      systemId: "STARFARER_ADVENTURE",
      themeId: "SCI_FI_FRONTIER",
      tagPackIds: ["OUTPOST_COLONIES", "ANCIENT_STAR_RELICS", "ALIEN_WORLDS"],
      defaultDifficulty: "standard",
      defaultDungeonSize: "medium",
      genre: "scifi"
    },
    {
      id: "GOTHIC_MANOR",
      label: "Gothic Manor",
      icon: "🏚️",
      description: "Haunted estates, vampire legends, and Victorian horror mysteries",
      systemId: "GLOOM_LODGE_INVESTIGATION",
      themeId: "GOTHIC_HORROR",
      tagPackIds: ["CURSED_MANORS", "VAMPIRE_LEGENDS"],
      defaultDifficulty: "hard",
      defaultDungeonSize: "medium",
      genre: "horror"
    }
  ],

  TAG_RECOMMENDATIONS: {
    "HIGH_FANTASY": ["CLASSIC_QUESTS", "MAGIC_GLORY", "HIDDEN_MAGIC_CITY"],
    "DARK_FANTASY": ["ELDRITCH_CORRUPTION", "RUINED_LANDS", "DOOM_PROPHECIES"],
    "GRIMDARK": ["ELDRITCH_CORRUPTION", "RUINED_LANDS", "DOOM_PROPHECIES", "MUTATION_SIGNS"],
    "SWORD_SORCERY": ["CLASSIC_QUESTS", "TREASURE_MAPS", "RUINED_LANDS"],
    "URBAN_FANTASY": ["HIDDEN_MAGIC_CITY", "SUPERNATURAL_POLITICS"],
    "GOTHIC_HORROR": ["CURSED_MANORS", "VAMPIRE_LEGENDS", "DOOM_PROPHECIES"],
    "COSMIC_HORROR": ["ELDRITCH_CORRUPTION", "STARRY_VOID", "DOOM_PROPHECIES"],
    "CYBERPUNK": ["NEON_STREETS", "CORPORATE_ESPIONAGE"],
    "SCI_FI_FRONTIER": ["ALIEN_WORLDS", "OUTPOST_COLONIES", "ANCIENT_STAR_RELICS"],
    "SPACE_OPERA": ["ALIEN_WORLDS", "GALACTIC_EMPIRES", "STARRY_VOID", "ANCIENT_STAR_RELICS"],
    "MECHA_WAR": ["MECHA_MODS", "WARFRONT_THEATERS"],
    "WEIRD_WEST": ["FRONTIER_GHOSTS", "CURSED_GUNS"],
    "PIRATE_SWASHBUCKLE": ["PIRATE_SEAS", "TREASURE_MAPS"],
    "POST_APOCALYPTIC": ["SCAVENGER_CLANS", "MUTATION_SIGNS", "RUINED_LANDS"],
    "LIGHTHEARTED_COMEDY": ["SILLY_MISFORTUNES", "QUIRKY_TOWNS"]
  },

  GENRE_DETECTION: {
    isSciFi(themeId) {
      const t = (themeId || '').toLowerCase();
      return t.includes('sci') || t.includes('space') || t.includes('cyber') || 
             t.includes('mecha') || t === 'space_opera' || t === 'sci_fi_frontier';
    },
    
    isModern(themeId) {
      const t = (themeId || '').toLowerCase();
      return t.includes('modern') || t.includes('urban') || t.includes('cyberpunk');
    },
    
    isHorror(themeId) {
      const t = (themeId || '').toLowerCase();
      return t.includes('horror') || t.includes('cosmic') || t.includes('gothic');
    },
    
    isPostApoc(themeId) {
      const t = (themeId || '').toLowerCase();
      return t.includes('post') || t.includes('apoc') || t.includes('wasteland');
    },
    
    isWestern(themeId) {
      const t = (themeId || '').toLowerCase();
      return t.includes('west') || t.includes('frontier');
    },
    
    getGenreCategory(themeId) {
      if (this.isSciFi(themeId)) return 'scifi';
      if (this.isPostApoc(themeId)) return 'post_apoc';
      if (this.isWestern(themeId)) return 'weird_west';
      if (this.isHorror(themeId)) return 'horror';
      if (this.isModern(themeId)) return 'modern';
      return 'fantasy';
    }
  },

  getPreset(presetId) {
    return this.PRESETS.find(p => p.id === presetId) || null;
  },

  getPresetsByGenre(genre) {
    return this.PRESETS.filter(p => p.genre === genre);
  },

  getRecommendedTagPacks(themeId) {
    return this.TAG_RECOMMENDATIONS[themeId] || [];
  },

  getAllPresets() {
    return [...this.PRESETS];
  },

  renderPresetPicker(containerId, options = {}) {
    const container = document.getElementById(containerId);
    if (!container) return;

    const presets = this.getAllPresets();
    const currentPresetId = options.selectedPresetId || null;
    const onChange = options.onChange || (() => {});
    const selectId = options.selectId || 'simplePresetSelect';

    container.innerHTML = `
      <div class="preset-picker-container">
        <label for="${selectId}" class="preset-picker-label">
          Choose Your Vibe
        </label>
        <select id="${selectId}" class="preset-picker-select">
          <option value="">-- Pick a Scenario --</option>
          ${presets.map(p => `
            <option value="${p.id}" ${p.id === currentPresetId ? 'selected' : ''}>
              ${p.icon} ${p.label}
            </option>
          `).join('')}
        </select>
        <div id="${selectId}Description" class="preset-picker-description">
          ${currentPresetId ? (this.getPreset(currentPresetId)?.description || '') : 'Select a scenario preset to get started'}
        </div>
      </div>
    `;

    const select = document.getElementById(selectId);
    const descEl = document.getElementById(`${selectId}Description`);

    if (select) {
      select.addEventListener('change', (e) => {
        const presetId = e.target.value;
        const preset = this.getPreset(presetId);
        
        if (descEl) {
          descEl.textContent = preset ? preset.description : 'Select a scenario preset to get started';
        }
        
        onChange(preset);
      });
    }
  },

  renderRecommendedTagPacks(containerId, themeId, options = {}) {
    const container = document.getElementById(containerId);
    if (!container) return;

    const recommended = this.getRecommendedTagPacks(themeId);
    if (recommended.length === 0) {
      container.innerHTML = '';
      return;
    }

    const selectedIds = options.selectedTagPackIds || [];
    const onChange = options.onChange || (() => {});
    const tagPacks = options.allTagPacks || [];

    const recommendedPacks = tagPacks.filter(tp => recommended.includes(tp.id));

    container.innerHTML = `
      <div class="recommended-tags-section">
        <h5 class="recommended-tags-header">
          Recommended for this theme
        </h5>
        <div class="recommended-tags-list">
          ${recommendedPacks.map(pack => `
            <label class="recommended-tag-item ${selectedIds.includes(pack.id) ? 'selected' : ''}">
              <input type="checkbox" 
                     value="${pack.id}" 
                     ${selectedIds.includes(pack.id) ? 'checked' : ''}
                     data-recommended="true">
              <span class="tag-name">${pack.display_name || pack.id}</span>
            </label>
          `).join('')}
        </div>
      </div>
    `;

    container.querySelectorAll('input[type="checkbox"]').forEach(cb => {
      cb.addEventListener('change', (e) => {
        const packId = e.target.value;
        const isChecked = e.target.checked;
        const parent = e.target.closest('.recommended-tag-item');
        
        if (parent) {
          parent.classList.toggle('selected', isChecked);
        }
        
        onChange(packId, isChecked);
      });
    });
  },

  applyPresetToGenreEngine(preset) {
    if (!preset || typeof GMGGenreEngine === 'undefined') return false;

    if (preset.systemId) {
      GMGGenreEngine.setSystem(preset.systemId);
    }
    if (preset.themeId) {
      GMGGenreEngine.setTheme(preset.themeId);
    }
    if (preset.tagPackIds && preset.tagPackIds.length > 0) {
      GMGGenreEngine.setTagPacks(preset.tagPackIds);
    }

    if (typeof UsageMetrics !== 'undefined' && preset.id) {
      UsageMetrics.incPresetSelection(preset.id);
    }

    console.log(`[GMGSimplePresets] Applied preset: ${preset.label}`);
    return true;
  },

  getSimpleOptionsFromPreset(preset) {
    if (!preset) return {};

    return {
      difficulty: preset.defaultDifficulty || 'standard',
      dungeonSize: preset.defaultDungeonSize || 'medium',
      systemId: preset.systemId,
      themeId: preset.themeId,
      tagPackIds: preset.tagPackIds || [],
      genre: preset.genre || 'fantasy'
    };
  }
};

if (typeof window !== 'undefined') {
  window.GMGSimplePresets = GMGSimplePresets;
}
