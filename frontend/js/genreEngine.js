// GMG GENRE ENGINE SCHEMA (JavaScript Module)
// Defines base types and integrates with the Genre Engine API.

const GMGGenreEngine = {
  SYSTEM_IDS: [
    "DND5E", "PF1", "PF2", "OSR_BASIC", "GENERIC_FANTASY_SRD", "OSR_ADVANCED",
    "GENERIC_2D6_NARRATIVE", "NARRATIVE_TAG_SYSTEM", "CINEMATIC_DESCRIPTOR_SYSTEM",
    "MOVES_BASED_NARRATIVE", "DUAL_DICE_HEROIC", "GLOOM_LODGE_INVESTIGATION",
    "GRIM_PERIL_FANTASY", "STARFARER_ADVENTURE", "CYBERPUNK_TECH_OPS",
    "SCIFI_SPACEFARING", "MECHA_ROBOTICS", "DARK_FANTASY_HORROR", "DOOM_ENGINE"
  ],

  THEME_IDS: [
    "HIGH_FANTASY", "DARK_FANTASY", "GRIMDARK", "SWORD_SORCERY", "URBAN_FANTASY",
    "GOTHIC_HORROR", "COSMIC_HORROR", "CYBERPUNK", "SCI_FI_FRONTIER", "SPACE_OPERA",
    "MECHA_WAR", "WEIRD_WEST", "PIRATE_SWASHBUCKLE", "POST_APOCALYPTIC", "LIGHTHEARTED_COMEDY"
  ],

  TAG_PACK_IDS: [
    "ELDRITCH_CORRUPTION", "RUINED_LANDS", "DOOM_PROPHECIES", "MUTATION_SIGNS",
    "MAGIC_GLORY", "CLASSIC_QUESTS", "HIDDEN_MAGIC_CITY", "SUPERNATURAL_POLITICS",
    "CURSED_MANORS", "VAMPIRE_LEGENDS", "STARRY_VOID", "CORPORATE_ESPIONAGE",
    "NEON_STREETS", "ALIEN_WORLDS", "OUTPOST_COLONIES", "GALACTIC_EMPIRES",
    "ANCIENT_STAR_RELICS", "MECHA_MODS", "WARFRONT_THEATERS", "PIRATE_SEAS",
    "TREASURE_MAPS", "FRONTIER_GHOSTS", "CURSED_GUNS", "SCAVENGER_CLANS",
    "SILLY_MISFORTUNES", "QUIRKY_TOWNS"
  ],

  GENRE_PRESET_IDS: [
    "DARK_SOULS_MODE", "CLASSIC_DUNGEON_CRAWL", "COZY_HIGH_FANTASY", "CYBERPUNK_HEIST",
    "GALACTIC_CREW_STORY", "SPACE_OPERA_EPIC", "OCCULT_INVESTIGATORS", "MECHA_WARFRONT",
    "WEIRD_WEST_GHOST_TOWNS", "PIRATE_SANDBOX", "POST_APOC_SURVIVORS", "LIGHTHEARTED_SILLY_QUEST"
  ],

  state: {
    selectedSystemId: null,
    selectedThemeId: null,
    selectedTagPackIds: [],
    selectedPresetId: null,
    themes: [],
    tagPacks: [],
    presets: [],
    isLoaded: false
  },

  async init() {
    if (this.state.isLoaded) return;
    try {
      const [themesRes, tagPacksRes, presetsRes] = await Promise.all([
        fetch('/api/genre-engine/themes'),
        fetch('/api/genre-engine/tag-packs'),
        fetch('/api/genre-engine/presets')
      ]);

      if (themesRes.ok) this.state.themes = await themesRes.json();
      if (tagPacksRes.ok) this.state.tagPacks = await tagPacksRes.json();
      if (presetsRes.ok) this.state.presets = await presetsRes.json();
      
      this.state.isLoaded = true;
      console.log('[GenreEngine] Loaded:', {
        themes: this.state.themes.length,
        tagPacks: this.state.tagPacks.length,
        presets: this.state.presets.length
      });
    } catch (err) {
      console.error('[GenreEngine] Failed to load registries:', err);
    }
  },

  setPreset(presetId) {
    const preset = this.state.presets.find(p => p.id === presetId);
    if (preset) {
      this.state.selectedPresetId = presetId;
      this.state.selectedThemeId = preset.theme_id;
      this.state.selectedTagPackIds = [...preset.tag_pack_ids];
      this.updateUIFromState();
      this.updatePreview('genrePreviewPanel');
      return preset;
    }
    return null;
  },

  setTheme(themeId) {
    this.state.selectedThemeId = themeId;
    this.state.selectedPresetId = null;
    this.updateUIFromState();
    this.updatePreview('genrePreviewPanel');
    this.updateRecommendedTagPacks('genreTagPacksSelectRecommended');
  },

  setTagPacks(tagPackIds) {
    this.state.selectedTagPackIds = tagPackIds;
    this.state.selectedPresetId = null;
    this.updateUIFromState();
    this.updatePreview('genrePreviewPanel');
  },

  setSystem(systemId) {
    this.state.selectedSystemId = systemId;
    this.state.selectedPresetId = null;
  },

  updateUIFromState() {
    const themeSelect = document.getElementById('genreThemeSelect');
    const tagPacksSelect = document.getElementById('genreTagPacksSelect');
    const presetSelect = document.getElementById('genrePresetSelect');

    if (themeSelect && this.state.selectedThemeId) {
      themeSelect.value = this.state.selectedThemeId;
    }
    if (tagPacksSelect) {
      Array.from(tagPacksSelect.options).forEach(opt => {
        opt.selected = this.state.selectedTagPackIds.includes(opt.value);
      });
    }
    if (presetSelect && this.state.selectedPresetId) {
      presetSelect.value = this.state.selectedPresetId;
    }
  },

  async getFlavorContext(count = 3) {
    const params = {
      theme_id: this.state.selectedThemeId,
      tag_pack_ids: this.state.selectedTagPackIds,
      preset_id: this.state.selectedPresetId,
      count: count
    };

    try {
      const res = await fetch('/api/genre-engine/flavor-injection', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(params)
      });
      
      if (res.ok) {
        return await res.json();
      }
    } catch (err) {
      console.error('[GenreEngine] Failed to get flavor context:', err);
    }
    return null;
  },

  getSelectedState() {
    return {
      systemId: this.state.selectedSystemId,
      themeId: this.state.selectedThemeId,
      tagPackIds: [...this.state.selectedTagPackIds],
      presetId: this.state.selectedPresetId
    };
  },

  renderThemeSelect(containerId, options = {}) {
    const container = document.getElementById(containerId);
    if (!container) return;

    const label = options.label || 'Genre Theme';
    const id = options.id || 'genreThemeSelect';

    container.innerHTML = `
      <label for="${id}">${label}</label>
      <select id="${id}">
        <option value="">-- Select Theme --</option>
        ${this.state.themes.map(t => `<option value="${t.id}">${t.display_name}</option>`).join('')}
      </select>
    `;

    document.getElementById(id).addEventListener('change', (e) => {
      this.setTheme(e.target.value || null);
    });
  },

  renderTagPacksSelect(containerId, options = {}) {
    const container = document.getElementById(containerId);
    if (!container) return;

    const label = options.label || 'Tag Packs';
    const id = options.id || 'genreTagPacksSelect';
    const showRecommended = options.showRecommended !== false;
    const recommendedContainerId = options.recommendedContainerId || `${id}Recommended`;

    const corePacksHtml = this.state.tagPacks.map(p => 
      `<option value="${p.id}">${p.display_name}</option>`
    ).join('');

    let customPacksHtml = '';
    if (typeof WorldSeedLab !== 'undefined' && typeof WorldSeedLab.getCustomTagPacksAsTagPacks === 'function') {
      try {
        const customPacks = WorldSeedLab.getCustomTagPacksAsTagPacks();
        if (customPacks && customPacks.length > 0) {
          customPacksHtml = `
            <optgroup label="Your World Packs">
              ${customPacks.map(p => `<option value="${p.id}">✨ ${p.displayName}</option>`).join('')}
            </optgroup>
          `;
        }
      } catch (e) {
        console.warn('[GenreEngine] Could not load custom tag packs:', e);
      }
    }

    container.innerHTML = `
      ${showRecommended ? `<div id="${recommendedContainerId}" style="margin-bottom: 0.75rem;"></div>` : ''}
      <label for="${id}">${label} <small style="color: var(--steel); font-weight: normal;">(multi-select)</small></label>
      <select id="${id}" multiple style="min-height: 100px;">
        <optgroup label="Core Packs">
          ${corePacksHtml}
        </optgroup>
        ${customPacksHtml}
      </select>
    `;

    document.getElementById(id).addEventListener('change', (e) => {
      const selected = Array.from(e.target.selectedOptions).map(o => o.value);
      this.setTagPacks(selected);
    });
    
    if (showRecommended) {
      this.updateRecommendedTagPacks(recommendedContainerId);
    }
  },
  
  updateRecommendedTagPacks(containerId) {
    const container = document.getElementById(containerId);
    if (!container) return;
    
    const themeId = this.state.selectedThemeId;
    if (!themeId || typeof GMGSimplePresets === 'undefined') {
      container.innerHTML = '';
      return;
    }
    
    const recommendations = GMGSimplePresets.TAG_RECOMMENDATIONS[themeId];
    if (!recommendations || recommendations.length === 0) {
      container.innerHTML = '';
      return;
    }
    
    const recommendedPacks = recommendations.map(packId => {
      const pack = this.state.tagPacks.find(p => p.id === packId);
      if (!pack) return null;
      const isSelected = this.state.selectedTagPackIds.includes(packId);
      return { ...pack, isSelected };
    }).filter(Boolean);
    
    if (recommendedPacks.length === 0) {
      container.innerHTML = '';
      return;
    }
    
    container.innerHTML = `
      <div class="recommended-tags-section">
        <h5 class="recommended-tags-header">Recommended for this theme</h5>
        <div class="recommended-tags-list">
          ${recommendedPacks.map(pack => `
            <label class="recommended-tag-item ${pack.isSelected ? 'selected' : ''}" data-pack-id="${pack.id}">
              <input type="checkbox" ${pack.isSelected ? 'checked' : ''} />
              <span class="tag-name">${pack.display_name}</span>
            </label>
          `).join('')}
        </div>
      </div>
    `;
    
    container.querySelectorAll('.recommended-tag-item').forEach(item => {
      item.addEventListener('click', (e) => {
        if (e.target.tagName === 'INPUT') return;
        const checkbox = item.querySelector('input[type="checkbox"]');
        checkbox.checked = !checkbox.checked;
        this.handleRecommendedTagToggle(item.dataset.packId, checkbox.checked);
      });
      
      item.querySelector('input[type="checkbox"]').addEventListener('change', (e) => {
        this.handleRecommendedTagToggle(item.dataset.packId, e.target.checked);
      });
    });
  },
  
  handleRecommendedTagToggle(packId, isChecked) {
    const currentPacks = [...this.state.selectedTagPackIds];
    
    if (isChecked && !currentPacks.includes(packId)) {
      currentPacks.push(packId);
    } else if (!isChecked) {
      const idx = currentPacks.indexOf(packId);
      if (idx > -1) currentPacks.splice(idx, 1);
    }
    
    this.setTagPacks(currentPacks);
    
    const selectEl = document.getElementById('genreTagPacksSelect');
    if (selectEl) {
      Array.from(selectEl.options).forEach(opt => {
        opt.selected = currentPacks.includes(opt.value);
      });
    }
    
    const recommendedContainerId = 'genreTagPacksSelectRecommended';
    this.updateRecommendedTagPacks(recommendedContainerId);
  },

  renderPresetSelect(containerId, options = {}) {
    const container = document.getElementById(containerId);
    if (!container) return;

    const label = options.label || 'Quick Preset';
    const id = options.id || 'genrePresetSelect';

    container.innerHTML = `
      <label for="${id}">${label}</label>
      <select id="${id}">
        <option value="">-- Manual Setup --</option>
        ${this.state.presets.map(p => `<option value="${p.id}">${p.icon || '🎲'} ${p.display_name}</option>`).join('')}
      </select>
    `;

    document.getElementById(id).addEventListener('change', (e) => {
      if (e.target.value) {
        this.setPreset(e.target.value);
      } else {
        this.state.selectedPresetId = null;
      }
    });
  },

  renderGenrePanel(containerId, options = {}) {
    const container = document.getElementById(containerId);
    if (!container) return;

    const showPreview = options.showPreview !== false;
    const previewId = options.previewId || 'genrePreviewPanel';

    container.innerHTML = `
      <div style="background: rgba(139, 92, 246, 0.1); border: 1px solid rgba(139, 92, 246, 0.3); border-radius: 0.75rem; padding: 1rem; margin-bottom: 1rem;">
        <h4 style="margin: 0 0 0.75rem 0; color: #a78bfa; font-family: var(--font-display); font-size: 0.875rem; letter-spacing: 0.05em; text-transform: uppercase;">
          🎭 Genre Engine
        </h4>
        <div class="row" style="gap: 1rem;">
          <div id="genrePresetContainer" style="flex: 1;"></div>
          <div id="genreThemeContainer" style="flex: 1;"></div>
        </div>
        <div class="row" style="margin-top: 0.75rem;">
          <div id="genreTagPacksContainer" style="flex: 1;"></div>
        </div>
        ${showPreview ? `<div id="${previewId}" style="margin-top: 1rem;"></div>` : ''}
      </div>
    `;

    this.renderPresetSelect('genrePresetContainer', { label: 'Quick Preset' });
    this.renderThemeSelect('genreThemeContainer', { label: 'Theme' });
    this.renderTagPacksSelect('genreTagPacksContainer', { label: 'Flavor Packs' });
    
    if (showPreview) {
      this.renderPreviewPanel(previewId);
    }
  },

  async fetchPreview() {
    try {
      const params = {
        theme_id: this.state.selectedThemeId,
        tag_pack_ids: this.state.selectedTagPackIds,
        preset_id: this.state.selectedPresetId
      };

      const res = await fetch('/api/genre-engine/preview', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(params)
      });

      if (res.ok) {
        return await res.json();
      }
    } catch (err) {
      console.error('[GenreEngine] Failed to fetch preview:', err);
    }
    return null;
  },

  renderPreviewPanel(containerId) {
    const container = document.getElementById(containerId);
    if (!container) return;

    container.innerHTML = `
      <div style="background: rgba(20, 184, 166, 0.05); border: 1px dashed rgba(20, 184, 166, 0.3); border-radius: 0.5rem; padding: 0.75rem;">
        <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 0.5rem;">
          <span style="font-size: 0.75rem; color: var(--teal); font-weight: 600;">Flavor Preview</span>
          <button id="refreshPreviewBtn" style="font-size: 0.7rem; padding: 0.25rem 0.5rem; background: rgba(20, 184, 166, 0.2); border: none; border-radius: 0.25rem; color: var(--teal); cursor: pointer;">
            🔄 Refresh
          </button>
        </div>
        <div id="previewContent" style="font-size: 0.8rem; color: var(--steel); line-height: 1.4;">
          <em>Select a theme or preset to see flavor samples...</em>
        </div>
      </div>
    `;

    document.getElementById('refreshPreviewBtn')?.addEventListener('click', () => {
      this.updatePreview(containerId);
    });

    this.updatePreview(containerId);
  },

  async updatePreview(containerId) {
    const previewContent = document.getElementById('previewContent');
    if (!previewContent) return;

    if (!this.state.selectedThemeId && !this.state.selectedPresetId && this.state.selectedTagPackIds.length === 0) {
      previewContent.innerHTML = '<em>Select a theme or preset to see flavor samples...</em>';
      return;
    }

    previewContent.innerHTML = '<em style="color: var(--teal);">Loading preview...</em>';

    const preview = await this.fetchPreview();
    if (!preview) {
      previewContent.innerHTML = '<em>Could not load preview.</em>';
      return;
    }

    const samples = [];
    
    if (preview.theme_name && preview.theme_name !== 'No theme selected') {
      samples.push(`<strong style="color: var(--teal);">Theme:</strong> ${preview.theme_name}`);
    }
    
    if (preview.npc_quirk) {
      samples.push(`<strong style="color: #a78bfa;">NPC Quirk:</strong> "${preview.npc_quirk}"`);
    }
    
    if (preview.creature_trait) {
      samples.push(`<strong style="color: #f472b6;">Creature:</strong> "${preview.creature_trait}"`);
    }
    
    if (preview.location_description) {
      samples.push(`<strong style="color: #60a5fa;">Location:</strong> "${preview.location_description}"`);
    }
    
    if (preview.quest_hook) {
      samples.push(`<strong style="color: #fbbf24;">Quest Hook:</strong> "${preview.quest_hook}"`);
    }
    
    if (preview.atmospheric_event) {
      samples.push(`<strong style="color: #f87171;">Event:</strong> "${preview.atmospheric_event}"`);
    }
    
    if (preview.combined_adjectives && preview.combined_adjectives.length > 0) {
      samples.push(`<strong style="color: var(--steel);">Tone:</strong> ${preview.combined_adjectives.join(', ')}`);
    }

    if (samples.length > 0) {
      previewContent.innerHTML = samples.map(s => `<div style="margin-bottom: 0.4rem;">${s}</div>`).join('');
    } else {
      previewContent.innerHTML = '<em>No flavor elements available for current selection.</em>';
    }
  },

  buildGeneratorRequest(options = {}) {
    return {
      system_id: this.state.selectedSystemId || 'DND5E',
      theme_id: this.state.selectedThemeId || null,
      tag_pack_ids: this.state.selectedTagPackIds || [],
      preset_id: this.state.selectedPresetId || null,
      options: options
    };
  },

  async getFlavorContextForGenerator(generatorType = 'general') {
    const params = {
      theme_id: this.state.selectedThemeId,
      tag_pack_ids: this.state.selectedTagPackIds,
      preset_id: this.state.selectedPresetId,
      generator_type: generatorType
    };

    try {
      const res = await fetch('/api/genre-engine/flavor-injection', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(params)
      });
      
      if (res.ok) {
        return await res.json();
      }
    } catch (err) {
      console.error('[GenreEngine] Failed to get flavor context for generator:', err);
    }
    return null;
  },

  renderDebugPanel(containerId) {
    const container = document.getElementById(containerId);
    if (!container) return;

    container.innerHTML = `
      <details style="background: rgba(30, 30, 40, 0.9); border: 1px solid rgba(139, 92, 246, 0.3); border-radius: 0.5rem; padding: 0.75rem; margin-top: 1rem;">
        <summary style="cursor: pointer; font-size: 0.75rem; color: #a78bfa; font-weight: 600; text-transform: uppercase; letter-spacing: 0.05em;">
          🔧 Generator Debug Panel (Dev Only)
        </summary>
        <div id="debugPanelContent" style="margin-top: 0.75rem; font-size: 0.7rem; color: var(--steel);">
          <div style="margin-bottom: 0.5rem;">
            <strong style="color: var(--teal);">System ID:</strong> 
            <span id="debugSystemId">${this.state.selectedSystemId || 'None'}</span>
          </div>
          <div style="margin-bottom: 0.5rem;">
            <strong style="color: #a78bfa;">Theme ID:</strong> 
            <span id="debugThemeId">${this.state.selectedThemeId || 'None'}</span>
          </div>
          <div style="margin-bottom: 0.5rem;">
            <strong style="color: #f472b6;">Tag Pack IDs:</strong> 
            <span id="debugTagPackIds">${this.state.selectedTagPackIds.join(', ') || 'None'}</span>
          </div>
          <div style="margin-bottom: 0.5rem;">
            <strong style="color: #fbbf24;">Preset ID:</strong> 
            <span id="debugPresetId">${this.state.selectedPresetId || 'None'}</span>
          </div>
          <div style="margin-top: 0.75rem;">
            <button id="debugFetchContext" style="font-size: 0.65rem; padding: 0.25rem 0.5rem; background: rgba(139, 92, 246, 0.3); border: 1px solid rgba(139, 92, 246, 0.5); border-radius: 0.25rem; color: #a78bfa; cursor: pointer;">
              Fetch Full Context
            </button>
          </div>
          <pre id="debugContextJson" style="margin-top: 0.5rem; padding: 0.5rem; background: rgba(0,0,0,0.3); border-radius: 0.25rem; max-height: 200px; overflow: auto; white-space: pre-wrap; word-break: break-all; display: none;"></pre>
        </div>
      </details>
    `;

    document.getElementById('debugFetchContext')?.addEventListener('click', async () => {
      const contextJson = document.getElementById('debugContextJson');
      if (!contextJson) return;

      contextJson.style.display = 'block';
      contextJson.textContent = 'Loading...';

      try {
        const params = new URLSearchParams();
        if (this.state.selectedThemeId) params.append('theme_id', this.state.selectedThemeId);
        if (this.state.selectedTagPackIds.length > 0) params.append('tag_pack_ids', this.state.selectedTagPackIds.join(','));
        if (this.state.selectedPresetId) params.append('preset_id', this.state.selectedPresetId);

        const res = await fetch(`/api/genre-engine/preview?${params.toString()}`);
        if (res.ok) {
          const context = await res.json();
          contextJson.textContent = JSON.stringify(context, null, 2);
        } else {
          contextJson.textContent = 'Failed to fetch context';
        }
      } catch (err) {
        contextJson.textContent = `Error: ${err.message}`;
      }
    });
  },

  updateDebugPanel() {
    const debugSystemId = document.getElementById('debugSystemId');
    const debugThemeId = document.getElementById('debugThemeId');
    const debugTagPackIds = document.getElementById('debugTagPackIds');
    const debugPresetId = document.getElementById('debugPresetId');

    if (debugSystemId) debugSystemId.textContent = this.state.selectedSystemId || 'None';
    if (debugThemeId) debugThemeId.textContent = this.state.selectedThemeId || 'None';
    if (debugTagPackIds) debugTagPackIds.textContent = this.state.selectedTagPackIds.join(', ') || 'None';
    if (debugPresetId) debugPresetId.textContent = this.state.selectedPresetId || 'None';
  },

  renderGenrePanelWithDebug(containerId, options = {}) {
    const container = document.getElementById(containerId);
    if (!container) return;

    const showDebug = options.showDebug !== false && (window.location.search.includes('debug=1') || localStorage.getItem('gmg_debug') === '1');
    const debugId = options.debugId || 'genreDebugPanel';

    this.renderGenrePanel(containerId, options);

    if (showDebug) {
      const debugContainer = document.createElement('div');
      debugContainer.id = debugId;
      container.querySelector('div')?.appendChild(debugContainer);
      this.renderDebugPanel(debugId);
    }
  },

  getEffectiveContext() {
    const uiState = this.getSelectedState();
    
    if (typeof CampaignManager !== 'undefined' && CampaignManager.state.isLoaded) {
      const campaignContext = CampaignManager.getGeneratorContext();
      if (campaignContext) {
        const tagPackIds = [...new Set([
          ...(campaignContext.tagPackIds || []),
          ...(uiState.tagPackIds || [])
        ])];
        
        return {
          systemId: uiState.systemId || campaignContext.systemId || 'DND5E',
          themeId: uiState.themeId || campaignContext.themeId || null,
          tagPackIds: tagPackIds,
          presetId: uiState.presetId || campaignContext.presetId || null,
          campaignId: campaignContext.campaignId,
          campaignName: campaignContext.campaignName,
          worldSeedId: campaignContext.worldSeedId
        };
      }
    }
    
    return {
      systemId: uiState.systemId || 'DND5E',
      themeId: uiState.themeId || null,
      tagPackIds: uiState.tagPackIds || [],
      presetId: uiState.presetId || null,
      campaignId: null,
      campaignName: null,
      worldSeedId: null
    };
  },

  buildCampaignAwareRequest(options = {}) {
    const context = this.getEffectiveContext();
    return {
      system_id: context.systemId,
      theme_id: context.themeId,
      tag_pack_ids: context.tagPackIds,
      preset_id: context.presetId,
      campaign_id: context.campaignId,
      options: options
    };
  },

  recordGeneratedContent(type, generatorName, label, result, overrides = {}) {
    if (typeof CampaignManager === 'undefined' || !CampaignManager.state.isLoaded) {
      return null;
    }
    
    const campaign = CampaignManager.getActiveCampaign();
    if (!campaign) {
      return null;
    }
    
    const context = this.getEffectiveContext();
    
    return CampaignManager.addSessionEntry({
      campaignId: campaign.id,
      type: type,
      systemId: overrides.systemId || context.systemId,
      themeId: overrides.themeId || context.themeId,
      tagPackIds: overrides.tagPackIds || context.tagPackIds,
      presetId: overrides.presetId || context.presetId,
      generatorName: generatorName,
      label: label,
      pinned: overrides.autoPinned || false,
      result: result
    });
  },

  applyFromCampaign() {
    if (typeof CampaignManager === 'undefined' || !CampaignManager.state.isLoaded) {
      return false;
    }
    
    const campaign = CampaignManager.getActiveCampaign();
    if (!campaign) {
      return false;
    }
    
    this.state.selectedSystemId = campaign.primarySystemId;
    if (campaign.primaryThemeId) {
      this.state.selectedThemeId = campaign.primaryThemeId;
    }
    if (campaign.primaryTagPackIds && campaign.primaryTagPackIds.length > 0) {
      this.state.selectedTagPackIds = [...campaign.primaryTagPackIds];
    }
    if (campaign.defaultPresetId) {
      this.state.selectedPresetId = campaign.defaultPresetId;
    }
    
    this.updateUIFromState();
    console.log('[GenreEngine] Applied context from campaign:', campaign.name);
    return true;
  },

  renderCampaignIndicator(containerId) {
    const container = document.getElementById(containerId);
    if (!container) return;
    
    if (typeof CampaignManager === 'undefined' || !CampaignManager.state.isLoaded) {
      container.innerHTML = '';
      return;
    }
    
    const campaign = CampaignManager.getActiveCampaign();
    if (!campaign) {
      container.innerHTML = `
        <div class="genre-campaign-indicator inactive">
          <span>No active campaign</span>
          <a href="#/campaign-manager" class="btn btn-sm btn-link">Set up campaign</a>
        </div>
      `;
      return;
    }
    
    container.innerHTML = `
      <div class="genre-campaign-indicator active">
        <span class="campaign-badge">🎲 ${this.escapeHtml(campaign.name)}</span>
        <button class="btn-icon btn-sm" onclick="GMGGenreEngine.applyFromCampaign(); GMGGenreEngine.updateUIFromState();" title="Load campaign defaults">↻</button>
      </div>
    `;
  },

  escapeHtml(str) {
    if (!str) return '';
    const div = document.createElement('div');
    div.textContent = str;
    return div.innerHTML;
  }
};

if (typeof window !== 'undefined') {
  window.GMGGenreEngine = GMGGenreEngine;
}
