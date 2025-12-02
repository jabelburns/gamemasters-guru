/**
 * Session Prep Module
 * 
 * "Prep Tonight's Session" - Orchestrates existing generators to create
 * a coherent session kit with NPCs, encounters, locations, and quests.
 * 
 * Uses current campaign context (system, theme, presets, tag packs) to ensure
 * thematic consistency across all generated content.
 */

const SessionPrep = {
  CONFIGS: {
    STANDARD_SESSION: {
      id: 'STANDARD_SESSION',
      label: 'Standard Session Kit',
      description: 'Balanced mix for a typical game session.',
      icon: '🎲',
      npcCount: 3,
      encounterCount: 2,
      locationCount: 2,
      questCount: 1
    },
    COMBAT_HEAVY: {
      id: 'COMBAT_HEAVY',
      label: 'Combat Heavy',
      description: 'Focus on encounters and tactical challenges.',
      icon: '⚔️',
      npcCount: 2,
      encounterCount: 3,
      locationCount: 1,
      questCount: 0
    },
    SOCIAL_HEAVY: {
      id: 'SOCIAL_HEAVY',
      label: 'Social & Roleplay',
      description: 'More NPCs and quests for narrative-heavy sessions.',
      icon: '🎭',
      npcCount: 5,
      encounterCount: 1,
      locationCount: 2,
      questCount: 2
    },
    EXPLORATION: {
      id: 'EXPLORATION',
      label: 'Exploration Focus',
      description: 'Locations and mysteries to discover.',
      icon: '🗺️',
      npcCount: 2,
      encounterCount: 2,
      locationCount: 3,
      questCount: 1
    },
    QUICK_PREP: {
      id: 'QUICK_PREP',
      label: 'Quick Prep',
      description: 'Minimal kit for short or improv sessions.',
      icon: '⚡',
      npcCount: 2,
      encounterCount: 1,
      locationCount: 1,
      questCount: 0
    }
  },

  SIMPLE_PRESETS: [
    {
      id: 'one_shot_easy',
      label: 'One-Shot (Easy Night)',
      description: 'Low danger, a couple of fights, light roleplay.',
      icon: '🌟',
      difficultyTag: 'Easy',
      partySizeDefault: 4,
      avgLevelDefault: 3,
      difficultyTarget: 'easy',
      encounterCount: 2,
      npcCount: 2,
      locationCount: 1,
      questCount: 1,
      includeBoss: false,
      includeSocialScenes: true,
      includeExplorationScenes: true
    },
    {
      id: 'standard_session',
      label: 'Standard Session',
      description: 'Balanced mix of encounters and scenes for a typical game night.',
      icon: '🎲',
      difficultyTag: 'Standard',
      partySizeDefault: 4,
      avgLevelDefault: 5,
      difficultyTarget: 'standard',
      encounterCount: 3,
      npcCount: 3,
      locationCount: 2,
      questCount: 1,
      includeBoss: false,
      includeSocialScenes: true,
      includeExplorationScenes: true
    },
    {
      id: 'boss_night',
      label: 'Boss Night',
      description: 'Climactic boss fight plus light lead-in scenes.',
      icon: '👹',
      difficultyTag: 'Hard',
      partySizeDefault: 4,
      avgLevelDefault: 7,
      difficultyTarget: 'hard',
      encounterCount: 2,
      npcCount: 2,
      locationCount: 1,
      questCount: 0,
      includeBoss: true,
      includeSocialScenes: false,
      includeExplorationScenes: true
    },
    {
      id: 'deadly_gauntlet',
      label: 'Deadly Gauntlet',
      description: 'High danger, multiple tough encounters, minimal downtime.',
      icon: '💀',
      difficultyTag: 'Deadly',
      partySizeDefault: 4,
      avgLevelDefault: 8,
      difficultyTarget: 'deadly',
      encounterCount: 4,
      npcCount: 1,
      locationCount: 1,
      questCount: 0,
      includeBoss: true,
      includeSocialScenes: false,
      includeExplorationScenes: false
    }
  ],

  DIFFICULTY_OPTIONS: [
    { value: 'easy', label: 'Easy', description: 'Low danger encounters' },
    { value: 'standard', label: 'Standard', description: 'Balanced challenge' },
    { value: 'hard', label: 'Hard', description: 'Tough but fair' },
    { value: 'deadly', label: 'Deadly', description: 'High risk of TPK' },
    { value: 'mixed', label: 'Mixed', description: 'Variety of difficulties' }
  ],

  state: {
    isPrepping: false,
    lastPrepResults: null,
    lastPrepTimestamp: null,
    selectedConfigId: 'STANDARD_SESSION',
    mode: 'simple',
    selectedPresetId: 'standard_session',
    advancedOptions: {
      partySize: 4,
      averageLevel: 5,
      difficultyTarget: 'standard',
      encounterCount: 3,
      includeBoss: false,
      includeSocialScenes: true,
      includeExplorationScenes: true,
      notes: ''
    }
  },

  init() {
    this.loadSettings();
  },

  loadSettings() {
    try {
      const savedMode = localStorage.getItem('gmg_prep_mode');
      const savedPartySize = localStorage.getItem('gmg_prep_party_size');
      const savedAvgLevel = localStorage.getItem('gmg_prep_avg_level');
      const savedPresetId = localStorage.getItem('gmg_prep_preset_id');
      
      if (savedMode) this.state.mode = savedMode;
      if (savedPartySize) this.state.advancedOptions.partySize = parseInt(savedPartySize) || 4;
      if (savedAvgLevel) this.state.advancedOptions.averageLevel = parseInt(savedAvgLevel) || 5;
      if (savedPresetId) this.state.selectedPresetId = savedPresetId;
    } catch (e) {
      console.warn('[SessionPrep] Failed to load settings:', e);
    }
  },

  saveSettings() {
    try {
      localStorage.setItem('gmg_prep_mode', this.state.mode);
      localStorage.setItem('gmg_prep_party_size', this.state.advancedOptions.partySize.toString());
      localStorage.setItem('gmg_prep_avg_level', this.state.advancedOptions.averageLevel.toString());
      localStorage.setItem('gmg_prep_preset_id', this.state.selectedPresetId);
    } catch (e) {
      console.warn('[SessionPrep] Failed to save settings:', e);
    }
  },

  getSimplePreset(presetId) {
    return this.SIMPLE_PRESETS.find(p => p.id === presetId) || this.SIMPLE_PRESETS[1];
  },

  getConfig(configId) {
    return this.CONFIGS[configId] || this.CONFIGS.STANDARD_SESSION;
  },

  getAllConfigs() {
    return Object.values(this.CONFIGS);
  },

  getGeneratorContext() {
    const campaignContext = CampaignManager.getGeneratorContext();
    if (!campaignContext) return null;

    const genreState = (typeof GMGGenreEngine !== 'undefined') 
      ? GMGGenreEngine.getSelectedState() 
      : {};

    return {
      campaignId: campaignContext.campaignId,
      campaignName: campaignContext.campaignName,
      systemId: genreState.systemId || campaignContext.systemId || 'DND5E',
      themeId: genreState.themeId || campaignContext.themeId || 'HIGH_FANTASY',
      tagPackIds: genreState.tagPackIds?.length > 0 
        ? genreState.tagPackIds 
        : (campaignContext.tagPackIds || []),
      presetId: genreState.presetId || campaignContext.presetId,
      worldSeedId: campaignContext.worldSeedId
    };
  },

  canPrep() {
    const campaign = CampaignManager.getActiveCampaign();
    return !!campaign;
  },

  getReadinessMessage() {
    const campaign = CampaignManager.getActiveCampaign();
    if (!campaign) {
      return { ready: false, message: 'Select or create a campaign first.' };
    }

    const context = this.getGeneratorContext();
    if (!context.themeId) {
      return { ready: true, message: 'No theme selected - using default fantasy theme.', warning: true };
    }

    return { ready: true, message: `Ready to prep for ${campaign.name}` };
  },

  async runSessionPrep(configId) {
    if (this.state.isPrepping) {
      console.warn('[SessionPrep] Prep already in progress');
      return null;
    }

    const config = this.getConfig(configId);
    const context = this.getGeneratorContext();
    
    if (!context) {
      throw new Error('No active campaign - cannot prep session');
    }

    this.state.isPrepping = true;
    this.state.selectedConfigId = configId;
    
    CampaignManager.setSessionPrepContext(context, configId);
    
    const results = {
      npcs: [],
      encounters: [],
      locations: [],
      quests: [],
      errors: [],
      config: config,
      context: context,
      timestamp: new Date().toISOString()
    };

    try {
      this.showProgressUI(config);

      if (config.npcCount > 0) {
        this.updateProgress('Generating NPCs...', 0, this.getTotalCount(config));
        results.npcs = await this.generateNPCs(config.npcCount, context, results.errors);
        if (typeof UsageMetrics !== 'undefined') {
          for (let i = 0; i < results.npcs.length; i++) UsageMetrics.incGeneratorCall('npc');
        }
      }

      if (config.encounterCount > 0) {
        this.updateProgress('Generating Encounters...', config.npcCount, this.getTotalCount(config));
        results.encounters = await this.generateEncounters(config.encounterCount, context, results.errors);
        if (typeof UsageMetrics !== 'undefined') {
          for (let i = 0; i < results.encounters.length; i++) UsageMetrics.incGeneratorCall('encounter');
        }
      }

      if (config.locationCount > 0) {
        this.updateProgress('Generating Locations...', config.npcCount + config.encounterCount, this.getTotalCount(config));
        results.locations = await this.generateLocations(config.locationCount, context, results.errors);
        if (typeof UsageMetrics !== 'undefined') {
          for (let i = 0; i < results.locations.length; i++) UsageMetrics.incGeneratorCall('location');
        }
      }

      if (config.questCount > 0) {
        this.updateProgress('Generating Quests...', config.npcCount + config.encounterCount + config.locationCount, this.getTotalCount(config));
        results.quests = await this.generateQuests(config.questCount, context, results.errors);
        if (typeof UsageMetrics !== 'undefined') {
          for (let i = 0; i < results.quests.length; i++) UsageMetrics.incGeneratorCall('quest');
        }
      }

      this.state.lastPrepResults = results;
      this.state.lastPrepTimestamp = results.timestamp;
      
      this.hideProgressUI();
      this.showResultsSummary(results);
      
      if (typeof SessionDashboard !== 'undefined') {
        SessionDashboard.refresh();
      }

      console.log('[SessionPrep] Session prep complete:', {
        npcs: results.npcs.length,
        encounters: results.encounters.length,
        locations: results.locations.length,
        quests: results.quests.length,
        errors: results.errors.length
      });

      return results;

    } catch (error) {
      console.error('[SessionPrep] Session prep failed:', error);
      results.errors.push(`Critical error: ${error.message}`);
      this.hideProgressUI();
      this.showError(error.message);
      return results;
    } finally {
      this.state.isPrepping = false;
    }
  },

  getTotalCount(config) {
    return config.npcCount + config.encounterCount + config.locationCount + config.questCount;
  },

  async generateNPCs(count, context, errors) {
    const npcs = [];
    const genreTheme = this.getGenreThemeString(context.themeId);
    
    for (let i = 0; i < count; i++) {
      try {
        const response = await fetch('/api/npc-web', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({
            system: context.systemId,
            count: 1,
            genre_theme: genreTheme,
            tag_pack_ids: context.tagPackIds?.join(',') || ''
          })
        });

        if (response.ok) {
          const data = await response.json();
          if (data.npcs && data.npcs.length > 0) {
            const npc = data.npcs[0];
            const entry = this.recordEntry('NPC', npc.name || `NPC ${i + 1}`, npc, context);
            npcs.push(entry);
          } else {
            errors.push(`NPC ${i + 1}: Empty response from server`);
          }
        } else {
          errors.push(`NPC ${i + 1}: Server error (${response.status})`);
        }
      } catch (error) {
        console.error(`[SessionPrep] Failed to generate NPC ${i + 1}:`, error);
        errors.push(`NPC ${i + 1}: ${error.message || 'Network error'}`);
      }
    }
    return npcs;
  },

  async generateEncounters(count, context, errors) {
    const encounters = [];
    const genreTheme = this.getGenreThemeString(context.themeId);
    
    for (let i = 0; i < count; i++) {
      try {
        const response = await fetch('/api/encounter-pack', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({
            system: context.systemId,
            count: 1,
            genre_theme: genreTheme,
            tag_pack_ids: context.tagPackIds?.join(',') || ''
          })
        });

        if (response.ok) {
          const data = await response.json();
          if (data.encounters && data.encounters.length > 0) {
            const encounter = data.encounters[0];
            const entry = this.recordEntry('ENCOUNTER', encounter.name || `Encounter ${i + 1}`, encounter, context);
            encounters.push(entry);
          } else {
            errors.push(`Encounter ${i + 1}: Empty response from server`);
          }
        } else {
          errors.push(`Encounter ${i + 1}: Server error (${response.status})`);
        }
      } catch (error) {
        console.error(`[SessionPrep] Failed to generate encounter ${i + 1}:`, error);
        errors.push(`Encounter ${i + 1}: ${error.message || 'Network error'}`);
      }
    }
    return encounters;
  },

  async generateLocations(count, context, errors) {
    const locations = [];
    const genreTheme = this.getGenreThemeString(context.themeId);
    
    for (let i = 0; i < count; i++) {
      try {
        const response = await fetch('/api/town-hub', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({
            system: context.systemId,
            settlement_size: 'village',
            genre_theme: genreTheme,
            tag_pack_ids: context.tagPackIds?.join(',') || ''
          })
        });

        if (response.ok) {
          const data = await response.json();
          const locationName = data.name || data.title || `Location ${i + 1}`;
          const entry = this.recordEntry('LOCATION', locationName, data, context);
          locations.push(entry);
        } else {
          errors.push(`Location ${i + 1}: Server error (${response.status})`);
        }
      } catch (error) {
        console.error(`[SessionPrep] Failed to generate location ${i + 1}:`, error);
        errors.push(`Location ${i + 1}: ${error.message || 'Network error'}`);
      }
    }
    return locations;
  },

  async generateQuests(count, context, errors) {
    const quests = [];
    const genreTheme = this.getGenreThemeString(context.themeId);
    
    for (let i = 0; i < count; i++) {
      try {
        const response = await fetch('/api/quests/', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({
            system: context.systemId,
            scope: 'one_shot',
            tone: 'standard',
            genre_theme: genreTheme,
            tag_pack_ids: context.tagPackIds?.join(',') || ''
          })
        });

        if (response.ok) {
          const data = await response.json();
          const questName = data.name || data.title || `Quest ${i + 1}`;
          const entry = this.recordEntry('QUEST', questName, data, context);
          quests.push(entry);
        } else {
          errors.push(`Quest ${i + 1}: Server error (${response.status})`);
        }
      } catch (error) {
        console.error(`[SessionPrep] Failed to generate quest ${i + 1}:`, error);
        errors.push(`Quest ${i + 1}: ${error.message || 'Network error'}`);
      }
    }
    return quests;
  },

  getGenreThemeString(themeId) {
    const themeMap = {
      'HIGH_FANTASY': 'fantasy',
      'DARK_FANTASY': 'dark-fantasy',
      'GRIMDARK': 'dark-fantasy',
      'SWORD_SORCERY': 'fantasy',
      'URBAN_FANTASY': 'urban-fantasy',
      'GOTHIC_HORROR': 'horror-gothic',
      'COSMIC_HORROR': 'horror-cosmic',
      'CYBERPUNK': 'cyberpunk',
      'SCI_FI_FRONTIER': 'sci-fi-frontier',
      'SPACE_OPERA': 'space-opera',
      'MECHA_WAR': 'mecha',
      'WEIRD_WEST': 'weird-west',
      'PIRATE_SWASHBUCKLE': 'pirate',
      'POST_APOCALYPTIC': 'post-apocalyptic',
      'LIGHTHEARTED_COMEDY': 'fantasy'
    };
    return themeMap[themeId] || 'fantasy';
  },

  recordEntry(type, label, result, context) {
    const entry = CampaignManager.addSessionEntry({
      campaignId: context.campaignId,
      type: type,
      systemId: context.systemId,
      themeId: context.themeId,
      tagPackIds: context.tagPackIds,
      presetId: context.presetId,
      generatorName: 'Session Prep',
      label: label,
      pinned: true,
      tags: ['session_prep'],
      data: result,
      result: result
    });
    return entry;
  },

  showProgressUI(config) {
    let modal = document.getElementById('sessionPrepProgressModal');
    if (!modal) {
      modal = document.createElement('div');
      modal.id = 'sessionPrepProgressModal';
      modal.className = 'session-prep-modal-overlay';
      document.body.appendChild(modal);
    }

    const total = this.getTotalCount(config);
    modal.innerHTML = `
      <div class="session-prep-modal session-prep-progress">
        <div class="session-prep-header">
          <span class="session-prep-icon">⏳</span>
          <h3>Preparing Session Kit</h3>
        </div>
        <div class="session-prep-progress-content">
          <div class="session-prep-status" id="sessionPrepStatus">Starting...</div>
          <div class="session-prep-progress-bar">
            <div class="session-prep-progress-fill" id="sessionPrepProgressFill" style="width: 0%"></div>
          </div>
          <div class="session-prep-counts">
            <span>${config.npcCount} NPCs</span>
            <span>${config.encounterCount} Encounters</span>
            <span>${config.locationCount} Locations</span>
            <span>${config.questCount} Quests</span>
          </div>
        </div>
      </div>
    `;
    modal.style.display = 'flex';
  },

  updateProgress(status, current, total) {
    const statusEl = document.getElementById('sessionPrepStatus');
    const fillEl = document.getElementById('sessionPrepProgressFill');
    
    if (statusEl) statusEl.textContent = status;
    if (fillEl) fillEl.style.width = `${Math.round((current / total) * 100)}%`;
  },

  hideProgressUI() {
    const modal = document.getElementById('sessionPrepProgressModal');
    if (modal) modal.style.display = 'none';
  },

  showResultsSummary(results) {
    const totalCount = results.npcs.length + results.encounters.length + 
                       results.locations.length + results.quests.length;
    
    if (totalCount === 0 && results.errors.length > 0) {
      this.showToast('Session prep failed. Check your connection and try again.', 'error');
      console.error('[SessionPrep] All generators failed:', results.errors);
      return;
    }
    
    if (totalCount === 0) {
      this.showToast('No content generated. Check your connection.', 'warning');
      return;
    }

    const successMessage = `Session kit ready: ${results.npcs.length} NPCs, ${results.encounters.length} encounters, ${results.locations.length} locations, ${results.quests.length} quests pinned!`;
    
    if (results.errors.length > 0) {
      this.showToast(`${successMessage} (${results.errors.length} items failed - check console)`, 'warning');
      console.warn('[SessionPrep] Partial failures:', results.errors);
    } else {
      this.showToast(successMessage, 'success');
    }
  },

  showError(message) {
    this.showToast(`Session prep failed: ${message}`, 'error');
  },

  showToast(message, type = 'info') {
    if (typeof showToast === 'function') {
      showToast(message, type);
    } else {
      console.log(`[SessionPrep] ${type.toUpperCase()}: ${message}`);
    }
  },

  renderPrepButton(containerId) {
    const container = document.getElementById(containerId);
    if (!container) return;

    const readiness = this.getReadinessMessage();
    
    container.innerHTML = `
      <button class="session-prep-btn ${readiness.ready ? '' : 'disabled'}" 
              onclick="SessionPrep.openPrepModal()"
              ${readiness.ready ? '' : 'disabled'}
              title="${readiness.message}">
        <span class="session-prep-btn-icon">🎬</span>
        <span class="session-prep-btn-text">Prep Tonight's Session</span>
      </button>
    `;
  },

  openPrepModal() {
    if (!this.canPrep()) {
      this.showToast('Please select or create a campaign first.', 'warning');
      return;
    }

    let modal = document.getElementById('sessionPrepModal');
    if (!modal) {
      modal = document.createElement('div');
      modal.id = 'sessionPrepModal';
      modal.className = 'session-prep-modal-overlay';
      document.body.appendChild(modal);
    }

    const context = this.getGeneratorContext();
    const campaign = CampaignManager.getActiveCampaign();
    const themeName = CampaignManager.getThemeDisplayName(context?.themeId);
    const isSimple = this.state.mode === 'simple';
    const preset = this.getSimplePreset(this.state.selectedPresetId);

    modal.innerHTML = `
      <div class="session-prep-modal session-prep-modal-enhanced">
        <div class="session-prep-header">
          <span class="session-prep-icon">🎬</span>
          <h3>Prep Tonight's Session</h3>
          <button class="session-prep-close" onclick="SessionPrep.closePrepModal()">&times;</button>
        </div>
        
        <div class="session-prep-context">
          <div class="session-prep-context-row">
            <span class="session-prep-context-label">Campaign:</span>
            <span class="session-prep-context-value">${campaign?.name || 'None'}</span>
          </div>
          <div class="session-prep-context-row">
            <span class="session-prep-context-label">Theme:</span>
            <span class="session-prep-context-value">${themeName}</span>
          </div>
        </div>

        <!-- Mode Toggle -->
        <div class="session-prep-mode-toggle">
          <button class="session-prep-mode-btn ${isSimple ? 'active' : ''}" 
                  onclick="SessionPrep.setMode('simple')">
            ⚡ Simple
          </button>
          <button class="session-prep-mode-btn ${!isSimple ? 'active' : ''}" 
                  onclick="SessionPrep.setMode('advanced')">
            ⚙️ Advanced
          </button>
        </div>

        <!-- Simple Mode Content -->
        <div id="sessionPrepSimpleMode" style="display: ${isSimple ? 'block' : 'none'};">
          <div class="session-prep-presets">
            ${this.SIMPLE_PRESETS.map(p => `
              <label class="session-prep-preset-option ${p.id === this.state.selectedPresetId ? 'selected' : ''}">
                <input type="radio" name="sessionPrepPreset" value="${p.id}" 
                       ${p.id === this.state.selectedPresetId ? 'checked' : ''}
                       onchange="SessionPrep.selectPreset('${p.id}')">
                <div class="session-prep-preset-content">
                  <span class="session-prep-preset-icon">${p.icon}</span>
                  <div class="session-prep-preset-text">
                    <strong>${p.label}</strong>
                    <span class="session-prep-preset-difficulty ${p.difficultyTarget}">${p.difficultyTag}</span>
                    <span class="session-prep-preset-desc">${p.description}</span>
                  </div>
                  <div class="session-prep-preset-meta">
                    <span>Party: ${p.partySizeDefault} @ Lv${p.avgLevelDefault}</span>
                  </div>
                </div>
              </label>
            `).join('')}
          </div>
          
          <div class="session-prep-simple-overrides">
            <div class="session-prep-override-row">
              <label>
                <span>Party Size</span>
                <input type="number" id="simplePrepPartySize" min="1" max="10" 
                       value="${this.state.advancedOptions.partySize}"
                       onchange="SessionPrep.updateSimpleOverride('partySize', this.value)">
              </label>
              <label>
                <span>Average Level</span>
                <input type="number" id="simplePrepAvgLevel" min="1" max="20" 
                       value="${this.state.advancedOptions.averageLevel}"
                       onchange="SessionPrep.updateSimpleOverride('averageLevel', this.value)">
              </label>
            </div>
          </div>
        </div>

        <!-- Advanced Mode Content -->
        <div id="sessionPrepAdvancedMode" style="display: ${!isSimple ? 'block' : 'none'};">
          <div class="session-prep-advanced-grid">
            <div class="session-prep-field">
              <label>Party Size</label>
              <input type="number" id="advPrepPartySize" min="1" max="10" 
                     value="${this.state.advancedOptions.partySize}"
                     onchange="SessionPrep.updateAdvancedOption('partySize', this.value)">
            </div>
            <div class="session-prep-field">
              <label>Average Level</label>
              <input type="number" id="advPrepAvgLevel" min="1" max="20" 
                     value="${this.state.advancedOptions.averageLevel}"
                     onchange="SessionPrep.updateAdvancedOption('averageLevel', this.value)">
            </div>
            <div class="session-prep-field">
              <label>Difficulty</label>
              <select id="advPrepDifficulty" onchange="SessionPrep.updateAdvancedOption('difficultyTarget', this.value)">
                ${this.DIFFICULTY_OPTIONS.map(d => `
                  <option value="${d.value}" ${this.state.advancedOptions.difficultyTarget === d.value ? 'selected' : ''}>
                    ${d.label}
                  </option>
                `).join('')}
              </select>
            </div>
            <div class="session-prep-field">
              <label>Encounter Count</label>
              <input type="number" id="advPrepEncounterCount" min="1" max="6" 
                     value="${this.state.advancedOptions.encounterCount}"
                     onchange="SessionPrep.updateAdvancedOption('encounterCount', this.value)">
            </div>
          </div>
          
          <div class="session-prep-checkboxes">
            <label class="session-prep-checkbox">
              <input type="checkbox" id="advPrepIncludeBoss" 
                     ${this.state.advancedOptions.includeBoss ? 'checked' : ''}
                     onchange="SessionPrep.updateAdvancedOption('includeBoss', this.checked)">
              <span>Include Boss Encounter</span>
            </label>
            <label class="session-prep-checkbox">
              <input type="checkbox" id="advPrepIncludeSocial" 
                     ${this.state.advancedOptions.includeSocialScenes ? 'checked' : ''}
                     onchange="SessionPrep.updateAdvancedOption('includeSocialScenes', this.checked)">
              <span>Include Social Scenes</span>
            </label>
            <label class="session-prep-checkbox">
              <input type="checkbox" id="advPrepIncludeExploration" 
                     ${this.state.advancedOptions.includeExplorationScenes ? 'checked' : ''}
                     onchange="SessionPrep.updateAdvancedOption('includeExplorationScenes', this.checked)">
              <span>Include Exploration Scenes</span>
            </label>
          </div>
          
          <div class="session-prep-field session-prep-notes">
            <label>Special Requests (Optional)</label>
            <textarea id="advPrepNotes" rows="2" 
                      placeholder="Anything specific you want tonight?"
                      onchange="SessionPrep.updateAdvancedOption('notes', this.value)">${this.state.advancedOptions.notes || ''}</textarea>
          </div>
        </div>

        <div class="session-prep-footer">
          <button class="session-prep-cancel-btn" onclick="SessionPrep.closePrepModal()">Cancel</button>
          <button class="session-prep-start-btn" onclick="SessionPrep.startPrep()">
            <span>🎲</span> Generate Session Kit
          </button>
        </div>
      </div>
    `;

    modal.style.display = 'flex';
  },

  setMode(mode) {
    this.state.mode = mode;
    this.saveSettings();
    
    const simpleSection = document.getElementById('sessionPrepSimpleMode');
    const advancedSection = document.getElementById('sessionPrepAdvancedMode');
    
    if (simpleSection) simpleSection.style.display = mode === 'simple' ? 'block' : 'none';
    if (advancedSection) advancedSection.style.display = mode === 'advanced' ? 'block' : 'none';
    
    document.querySelectorAll('.session-prep-mode-btn').forEach(btn => {
      const isActive = (mode === 'simple' && btn.textContent.includes('Simple')) ||
                       (mode === 'advanced' && btn.textContent.includes('Advanced'));
      btn.classList.toggle('active', isActive);
    });
  },

  selectPreset(presetId) {
    this.state.selectedPresetId = presetId;
    const preset = this.getSimplePreset(presetId);
    
    this.state.advancedOptions.partySize = preset.partySizeDefault;
    this.state.advancedOptions.averageLevel = preset.avgLevelDefault;
    
    const partySizeInput = document.getElementById('simplePrepPartySize');
    const avgLevelInput = document.getElementById('simplePrepAvgLevel');
    if (partySizeInput) partySizeInput.value = preset.partySizeDefault;
    if (avgLevelInput) avgLevelInput.value = preset.avgLevelDefault;
    
    document.querySelectorAll('.session-prep-preset-option').forEach(el => {
      el.classList.toggle('selected', el.querySelector('input').value === presetId);
    });
    
    this.saveSettings();
  },

  updateSimpleOverride(key, value) {
    const numValue = parseInt(value) || (key === 'partySize' ? 4 : 5);
    this.state.advancedOptions[key] = numValue;
    this.saveSettings();
  },

  updateAdvancedOption(key, value) {
    if (key === 'partySize' || key === 'averageLevel' || key === 'encounterCount') {
      this.state.advancedOptions[key] = parseInt(value) || 1;
    } else if (key === 'includeBoss' || key === 'includeSocialScenes' || key === 'includeExplorationScenes') {
      this.state.advancedOptions[key] = !!value;
    } else {
      this.state.advancedOptions[key] = value;
    }
    this.saveSettings();
  },

  selectConfig(configId) {
    this.state.selectedConfigId = configId;
    document.querySelectorAll('.session-prep-config-option').forEach(el => {
      el.classList.toggle('selected', el.querySelector('input').value === configId);
    });
  },

  closePrepModal() {
    const modal = document.getElementById('sessionPrepModal');
    if (modal) modal.style.display = 'none';
  },

  async startPrep() {
    this.closePrepModal();
    
    if (this.state.mode === 'simple') {
      const preset = this.getSimplePreset(this.state.selectedPresetId);
      const options = {
        mode: 'simple',
        presetId: this.state.selectedPresetId,
        partySize: this.state.advancedOptions.partySize || preset.partySizeDefault,
        averageLevel: this.state.advancedOptions.averageLevel || preset.avgLevelDefault,
        difficultyTarget: preset.difficultyTarget,
        encounterCount: preset.encounterCount,
        npcCount: preset.npcCount,
        locationCount: preset.locationCount,
        questCount: preset.questCount,
        includeBoss: preset.includeBoss,
        includeSocialScenes: preset.includeSocialScenes,
        includeExplorationScenes: preset.includeExplorationScenes
      };
      await this.runSessionPrepWithOptions(options);
    } else {
      const options = {
        mode: 'advanced',
        partySize: this.state.advancedOptions.partySize,
        averageLevel: this.state.advancedOptions.averageLevel,
        difficultyTarget: this.state.advancedOptions.difficultyTarget,
        encounterCount: this.state.advancedOptions.encounterCount,
        includeBoss: this.state.advancedOptions.includeBoss,
        includeSocialScenes: this.state.advancedOptions.includeSocialScenes,
        includeExplorationScenes: this.state.advancedOptions.includeExplorationScenes,
        notes: this.state.advancedOptions.notes,
        npcCount: this.state.advancedOptions.includeSocialScenes ? 3 : 2,
        locationCount: this.state.advancedOptions.includeExplorationScenes ? 2 : 1,
        questCount: 1
      };
      await this.runSessionPrepWithOptions(options);
    }
  },

  async runSessionPrepWithOptions(options) {
    if (this.state.isPrepping) {
      console.warn('[SessionPrep] Prep already in progress');
      return null;
    }

    const context = this.getGeneratorContext();
    if (!context) {
      throw new Error('No active campaign - cannot prep session');
    }

    this.state.isPrepping = true;
    
    const config = {
      npcCount: options.npcCount || 3,
      encounterCount: options.encounterCount || 2,
      locationCount: options.locationCount || 2,
      questCount: options.questCount || 1,
      partySize: options.partySize || 4,
      averageLevel: options.averageLevel || 5,
      difficultyTarget: options.difficultyTarget || 'standard',
      includeBoss: options.includeBoss || false,
      notes: options.notes || ''
    };

    const extendedContext = {
      ...context,
      partySize: config.partySize,
      averageLevel: config.averageLevel,
      difficultyTarget: config.difficultyTarget,
      includeBoss: config.includeBoss,
      notes: config.notes
    };
    
    CampaignManager.setSessionPrepContext(extendedContext, options.presetId || 'CUSTOM');
    
    const results = {
      npcs: [],
      encounters: [],
      locations: [],
      quests: [],
      errors: [],
      config: config,
      context: extendedContext,
      timestamp: new Date().toISOString()
    };

    try {
      this.showProgressUI(config);

      if (config.npcCount > 0) {
        this.updateProgress('Generating NPCs...', 0, this.getTotalCountFromConfig(config));
        results.npcs = await this.generateNPCs(config.npcCount, extendedContext, results.errors);
        if (typeof UsageMetrics !== 'undefined') {
          for (let i = 0; i < results.npcs.length; i++) UsageMetrics.incGeneratorCall('npc');
        }
      }

      if (config.encounterCount > 0) {
        this.updateProgress('Generating Encounters...', config.npcCount, this.getTotalCountFromConfig(config));
        results.encounters = await this.generateEncountersWithDifficulty(config.encounterCount, extendedContext, results.errors);
        if (typeof UsageMetrics !== 'undefined') {
          for (let i = 0; i < results.encounters.length; i++) UsageMetrics.incGeneratorCall('encounter');
        }
      }

      if (config.locationCount > 0) {
        this.updateProgress('Generating Locations...', config.npcCount + config.encounterCount, this.getTotalCountFromConfig(config));
        results.locations = await this.generateLocations(config.locationCount, extendedContext, results.errors);
        if (typeof UsageMetrics !== 'undefined') {
          for (let i = 0; i < results.locations.length; i++) UsageMetrics.incGeneratorCall('location');
        }
      }

      if (config.questCount > 0) {
        this.updateProgress('Generating Quests...', config.npcCount + config.encounterCount + config.locationCount, this.getTotalCountFromConfig(config));
        results.quests = await this.generateQuests(config.questCount, extendedContext, results.errors);
        if (typeof UsageMetrics !== 'undefined') {
          for (let i = 0; i < results.quests.length; i++) UsageMetrics.incGeneratorCall('quest');
        }
      }

      this.state.lastPrepResults = results;
      this.state.lastPrepTimestamp = results.timestamp;
      
      this.hideProgressUI();
      this.showResultsSummary(results);
      
      if (typeof SessionDashboard !== 'undefined') {
        SessionDashboard.refresh();
      }

      console.log('[SessionPrep] Session prep complete:', {
        npcs: results.npcs.length,
        encounters: results.encounters.length,
        locations: results.locations.length,
        quests: results.quests.length,
        errors: results.errors.length,
        difficulty: config.difficultyTarget,
        partyInfo: `${config.partySize} players @ level ${config.averageLevel}`
      });

      return results;

    } catch (error) {
      console.error('[SessionPrep] Session prep failed:', error);
      results.errors.push(`Critical error: ${error.message}`);
      this.hideProgressUI();
      this.showError(error.message);
      return results;
    } finally {
      this.state.isPrepping = false;
    }
  },

  getTotalCountFromConfig(config) {
    return config.npcCount + config.encounterCount + config.locationCount + config.questCount;
  },

  async generateEncountersWithDifficulty(count, context, errors) {
    const encounters = [];
    const genreTheme = this.getGenreThemeString(context.themeId);
    const difficultyTarget = context.difficultyTarget || 'standard';
    const partySize = context.partySize || 4;
    const averageLevel = context.averageLevel || 5;
    const includeBoss = context.includeBoss || false;
    
    for (let i = 0; i < count; i++) {
      try {
        let encounterDifficulty = difficultyTarget;
        if (difficultyTarget === 'mixed') {
          const difficulties = ['easy', 'standard', 'hard'];
          encounterDifficulty = difficulties[i % difficulties.length];
        }
        
        if (includeBoss && i === count - 1) {
          encounterDifficulty = 'deadly';
        }

        const response = await fetch('/api/encounter-pack', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({
            system: context.systemId,
            count: 1,
            genre_theme: genreTheme,
            tag_pack_ids: context.tagPackIds?.join(',') || '',
            difficulty: encounterDifficulty,
            party_size: partySize,
            average_level: averageLevel,
            include_boss: includeBoss && i === count - 1
          })
        });

        if (response.ok) {
          const data = await response.json();
          if (data.encounters && data.encounters.length > 0) {
            const encounter = data.encounters[0];
            encounter.difficultyTarget = encounterDifficulty;
            encounter.partyInfo = { size: partySize, level: averageLevel };
            const entry = this.recordEntry('ENCOUNTER', encounter.name || `Encounter ${i + 1}`, encounter, context);
            encounters.push(entry);
          } else {
            errors.push(`Encounter ${i + 1}: Empty response from server`);
          }
        } else {
          errors.push(`Encounter ${i + 1}: Server error (${response.status})`);
        }
      } catch (error) {
        console.error(`[SessionPrep] Failed to generate encounter ${i + 1}:`, error);
        errors.push(`Encounter ${i + 1}: ${error.message || 'Network error'}`);
      }
    }
    return encounters;
  },

  renderSessionKit(containerId) {
    const container = document.getElementById(containerId);
    if (!container) return;

    const campaign = CampaignManager.getActiveCampaign();
    if (!campaign) {
      container.innerHTML = '';
      return;
    }

    const entries = CampaignManager.getSessionEntriesForCampaign(campaign.id);
    const sessionPrepEntries = entries.filter(e => 
      e.pinned && e.tags && e.tags.includes('session_prep')
    );

    if (sessionPrepEntries.length === 0) {
      container.innerHTML = '';
      return;
    }

    const npcs = sessionPrepEntries.filter(e => e.type === 'NPC');
    const encounters = sessionPrepEntries.filter(e => e.type === 'ENCOUNTER');
    const locations = sessionPrepEntries.filter(e => e.type === 'LOCATION');
    const quests = sessionPrepEntries.filter(e => e.type === 'QUEST');

    container.innerHTML = `
      <div class="session-kit-panel">
        <div class="session-kit-header">
          <span class="session-kit-icon">🎬</span>
          <h4>Session Kit</h4>
          <button class="session-kit-clear" onclick="SessionPrep.clearSessionKit()" title="Clear session kit">
            ✕
          </button>
        </div>
        <div class="session-kit-content">
          ${npcs.length > 0 ? `
            <div class="session-kit-section">
              <span class="session-kit-section-label">👤 NPCs:</span>
              ${npcs.map(e => `<a class="session-kit-link" onclick="SessionDashboard.selectEntry('${e.id}')">${this.escapeHtml(e.label)}</a>`).join(', ')}
            </div>
          ` : ''}
          ${encounters.length > 0 ? `
            <div class="session-kit-section">
              <span class="session-kit-section-label">⚔️ Encounters:</span>
              ${encounters.map(e => `<a class="session-kit-link" onclick="SessionDashboard.selectEntry('${e.id}')">${this.escapeHtml(e.label)}</a>`).join(', ')}
            </div>
          ` : ''}
          ${locations.length > 0 ? `
            <div class="session-kit-section">
              <span class="session-kit-section-label">📍 Locations:</span>
              ${locations.map(e => `<a class="session-kit-link" onclick="SessionDashboard.selectEntry('${e.id}')">${this.escapeHtml(e.label)}</a>`).join(', ')}
            </div>
          ` : ''}
          ${quests.length > 0 ? `
            <div class="session-kit-section">
              <span class="session-kit-section-label">📜 Quests:</span>
              ${quests.map(e => `<a class="session-kit-link" onclick="SessionDashboard.selectEntry('${e.id}')">${this.escapeHtml(e.label)}</a>`).join(', ')}
            </div>
          ` : ''}
        </div>
      </div>
    `;
  },

  clearSessionKit() {
    const campaign = CampaignManager.getActiveCampaign();
    if (!campaign) return;

    const entries = CampaignManager.getSessionEntriesForCampaign(campaign.id);
    entries.forEach(entry => {
      if (entry.tags && entry.tags.includes('session_prep')) {
        const idx = entry.tags.indexOf('session_prep');
        entry.tags.splice(idx, 1);
        entry.pinned = false;
      }
    });

    CampaignManager.saveToStorage();
    CampaignManager.clearSessionPrepContext();
    
    if (typeof SessionDashboard !== 'undefined') {
      SessionDashboard.refresh();
    }

    this.showToast('Session kit cleared', 'info');
  },

  async regenerateSessionPrepEntry(entryId) {
    const prepContext = CampaignManager.getSessionPrepContext();
    
    if (!prepContext) {
      this.showToast("No session prep context found. Run 'Prep Tonight's Session' again.", 'warning');
      return null;
    }

    const campaign = CampaignManager.getActiveCampaign();
    if (!campaign) {
      this.showToast('No active campaign.', 'warning');
      return null;
    }

    const entries = CampaignManager.getSessionEntriesForCampaign(campaign.id);
    const entry = entries.find(e => e.id === entryId);
    
    if (!entry) {
      this.showToast('Entry not found.', 'warning');
      return null;
    }

    const hasSessionPrepTag = entry.tags && entry.tags.includes('session_prep');
    if (!hasSessionPrepTag) {
      this.showToast('This entry is not a session prep item.', 'warning');
      return null;
    }

    this.showToast(`Regenerating ${entry.type}...`, 'info');
    
    try {
      let newResult = null;
      let newLabel = null;

      switch (entry.type) {
        case 'NPC':
          newResult = await this.regenerateSingleNPC(prepContext);
          newLabel = newResult?.name || entry.label;
          break;
        case 'ENCOUNTER':
          newResult = await this.regenerateSingleEncounter(prepContext);
          newLabel = newResult?.name || entry.label;
          break;
        case 'LOCATION':
          newResult = await this.regenerateSingleLocation(prepContext);
          newLabel = newResult?.name || newResult?.title || entry.label;
          break;
        case 'QUEST':
          newResult = await this.regenerateSingleQuest(prepContext);
          newLabel = newResult?.name || newResult?.title || entry.label;
          break;
        default:
          this.showToast(`Cannot regenerate type: ${entry.type}`, 'warning');
          return null;
      }

      if (!newResult) {
        this.showToast(`Failed to regenerate ${entry.type}. Try again.`, 'error');
        return null;
      }

      const regenCount = (entry.regenCount || 0) + 1;
      CampaignManager.updateSessionEntry(entryId, {
        result: newResult,
        data: newResult,
        label: newLabel,
        regenCount: regenCount,
        lastRegenAt: new Date().toISOString()
      });

      if (typeof SessionDashboard !== 'undefined') {
        SessionDashboard.refresh();
        SessionDashboard.selectEntry(entryId);
      }

      this.showToast(`${entry.type} regenerated successfully!`, 'success');
      return newResult;

    } catch (error) {
      console.error('[SessionPrep] Regenerate failed:', error);
      this.showToast(`Regeneration failed: ${error.message}`, 'error');
      return null;
    }
  },

  async regenerateSingleNPC(context) {
    const genreTheme = this.getGenreThemeString(context.themeId);
    
    const response = await fetch('/api/npc-web', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        system: context.systemId,
        count: 1,
        genre_theme: genreTheme,
        tag_pack_ids: context.tagPackIds?.join(',') || ''
      })
    });

    if (response.ok) {
      const data = await response.json();
      if (data.npcs && data.npcs.length > 0) {
        return data.npcs[0];
      }
    }
    return null;
  },

  async regenerateSingleEncounter(context) {
    const genreTheme = this.getGenreThemeString(context.themeId);
    
    const response = await fetch('/api/encounter-pack', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        system: context.systemId,
        count: 1,
        genre_theme: genreTheme,
        tag_pack_ids: context.tagPackIds?.join(',') || ''
      })
    });

    if (response.ok) {
      const data = await response.json();
      if (data.encounters && data.encounters.length > 0) {
        return data.encounters[0];
      }
    }
    return null;
  },

  async regenerateSingleLocation(context) {
    const genreTheme = this.getGenreThemeString(context.themeId);
    
    const response = await fetch('/api/town-hub', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        system: context.systemId,
        settlement_size: 'village',
        genre_theme: genreTheme,
        tag_pack_ids: context.tagPackIds?.join(',') || ''
      })
    });

    if (response.ok) {
      return await response.json();
    }
    return null;
  },

  async regenerateSingleQuest(context) {
    const genreTheme = this.getGenreThemeString(context.themeId);
    
    const response = await fetch('/api/quests/', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        system: context.systemId,
        scope: 'one_shot',
        tone: 'standard',
        genre_theme: genreTheme,
        tag_pack_ids: context.tagPackIds?.join(',') || ''
      })
    });

    if (response.ok) {
      return await response.json();
    }
    return null;
  },

  escapeHtml(str) {
    if (!str) return '';
    const div = document.createElement('div');
    div.textContent = str;
    return div.innerHTML;
  },

  /**
   * Quick Campaign Picker Modal
   * Used by the home quick prep section when no campaign is active
   */
  quickCampaignPickerResolve: null,

  openQuickCampaignPickerModal() {
    return new Promise((resolve) => {
      this.quickCampaignPickerResolve = resolve;

      let modal = document.getElementById('quickCampaignPickerModal');
      if (!modal) {
        modal = document.createElement('div');
        modal.id = 'quickCampaignPickerModal';
        modal.className = 'session-prep-modal-overlay';
        document.body.appendChild(modal);
      }

      const campaigns = CampaignManager.getAllCampaigns()
        .sort((a, b) => new Date(b.updatedAt) - new Date(a.updatedAt));

      const today = new Date().toLocaleDateString('en-US', { month: 'short', day: 'numeric', year: 'numeric' });
      const defaultName = `One-Shot – ${today}`;

      modal.innerHTML = `
        <div class="session-prep-modal quick-campaign-picker-modal">
          <div class="session-prep-header">
            <span class="session-prep-icon">📋</span>
            <h3>Choose a Campaign for This Session</h3>
            <button class="session-prep-close" onclick="SessionPrep.closeQuickCampaignPicker()">&times;</button>
          </div>
          
          <p class="qcp-intro">Your session kit needs a campaign to live in. Choose an existing one or create a quick one-shot campaign.</p>

          <div class="qcp-tabs">
            <button class="qcp-tab active" data-tab="existing" onclick="SessionPrep.switchCampaignPickerTab('existing')">
              Existing Campaigns
            </button>
            <button class="qcp-tab" data-tab="new" onclick="SessionPrep.switchCampaignPickerTab('new')">
              Create New
            </button>
          </div>

          <div class="qcp-tab-content" id="qcpTabExisting">
            ${campaigns.length > 0 ? `
              <div class="qcp-campaign-list">
                ${campaigns.map((c, i) => `
                  <label class="qcp-campaign-item ${i === 0 ? 'selected' : ''}">
                    <input type="radio" name="qcpExistingCampaign" value="${c.id}" ${i === 0 ? 'checked' : ''}
                           onchange="SessionPrep.selectExistingCampaign('${c.id}')">
                    <div class="qcp-campaign-info">
                      <span class="qcp-campaign-name">${this.escapeHtml(c.name)}</span>
                      <span class="qcp-campaign-meta">
                        ${c.primarySystemId || 'Generic'} 
                        ${c.primaryThemeId ? `• ${CampaignManager.getThemeDisplayName(c.primaryThemeId)}` : ''}
                      </span>
                      <span class="qcp-campaign-date">Last used: ${new Date(c.updatedAt).toLocaleDateString()}</span>
                    </div>
                  </label>
                `).join('')}
              </div>
            ` : `
              <div class="qcp-no-campaigns">
                <p>No campaigns yet. Switch to "Create New" to start one!</p>
              </div>
            `}
          </div>

          <div class="qcp-tab-content" id="qcpTabNew" style="display: none;">
            <div class="qcp-new-campaign-form">
              <label class="qcp-form-label">
                Campaign Name
                <input type="text" id="qcpNewCampaignName" class="qcp-input" 
                       value="${defaultName}" placeholder="Enter campaign name">
              </label>
              <label class="qcp-form-label">
                Game System (optional)
                <select id="qcpNewCampaignSystem" class="qcp-select">
                  <option value="DND5E">D&D 5E</option>
                  <option value="PATHFINDER_2E">Pathfinder 2E</option>
                  <option value="CALL_CTHULHU">Call of Cthulhu</option>
                  <option value="CYBERPUNK_RED">Cyberpunk RED</option>
                  <option value="GENERIC_2D6_NARRATIVE">Generic / Other</option>
                </select>
              </label>
            </div>
          </div>

          <div class="session-prep-footer">
            <button class="session-prep-cancel-btn" onclick="SessionPrep.closeQuickCampaignPicker()">Cancel</button>
            <button class="session-prep-start-btn" id="qcpStartBtn" onclick="SessionPrep.confirmQuickCampaignPicker()">
              <span>🎲</span> Start Session
            </button>
          </div>
        </div>
      `;

      modal.style.display = 'flex';

      this.state.qcpSelectedTab = 'existing';
      this.state.qcpSelectedCampaignId = campaigns.length > 0 ? campaigns[0].id : null;

      this.updateQcpStartButton();
    });
  },

  switchCampaignPickerTab(tab) {
    this.state.qcpSelectedTab = tab;

    document.querySelectorAll('.qcp-tab').forEach(t => {
      t.classList.toggle('active', t.dataset.tab === tab);
    });
    document.getElementById('qcpTabExisting').style.display = tab === 'existing' ? 'block' : 'none';
    document.getElementById('qcpTabNew').style.display = tab === 'new' ? 'block' : 'none';

    this.updateQcpStartButton();
  },

  selectExistingCampaign(campaignId) {
    this.state.qcpSelectedCampaignId = campaignId;
    document.querySelectorAll('.qcp-campaign-item').forEach(item => {
      item.classList.toggle('selected', item.querySelector('input').value === campaignId);
    });
    this.updateQcpStartButton();
  },

  updateQcpStartButton() {
    const btn = document.getElementById('qcpStartBtn');
    if (!btn) return;

    let valid = false;
    if (this.state.qcpSelectedTab === 'existing') {
      valid = !!this.state.qcpSelectedCampaignId;
    } else {
      const nameInput = document.getElementById('qcpNewCampaignName');
      valid = nameInput && nameInput.value.trim().length > 0;
    }

    btn.disabled = !valid;
  },

  closeQuickCampaignPicker() {
    const modal = document.getElementById('quickCampaignPickerModal');
    if (modal) modal.style.display = 'none';
    
    if (this.quickCampaignPickerResolve) {
      this.quickCampaignPickerResolve(null);
      this.quickCampaignPickerResolve = null;
    }
  },

  confirmQuickCampaignPicker() {
    let result = null;

    if (this.state.qcpSelectedTab === 'existing') {
      if (this.state.qcpSelectedCampaignId) {
        result = { type: 'existing', campaignId: this.state.qcpSelectedCampaignId };
      }
    } else {
      const nameInput = document.getElementById('qcpNewCampaignName');
      const systemSelect = document.getElementById('qcpNewCampaignSystem');
      const name = nameInput?.value.trim();
      const systemId = systemSelect?.value || 'DND5E';

      if (name) {
        const campaign = CampaignManager.addCampaign({
          name: name,
          primarySystemId: systemId,
          primaryThemeId: null,
          primaryTagPackIds: [],
          notes: 'Created via Quick Session Prep'
        });
        result = { type: 'new', campaignId: campaign.id };
      }
    }

    const modal = document.getElementById('quickCampaignPickerModal');
    if (modal) modal.style.display = 'none';

    if (this.quickCampaignPickerResolve) {
      this.quickCampaignPickerResolve(result);
      this.quickCampaignPickerResolve = null;
    }
  },

  /**
   * Quick prep handler for the home page Step 2
   * Opens campaign picker if no active campaign, then runs session prep
   */
  async onQuickPrepGenerate() {
    let campaignId = CampaignManager.state.activeCampaignId;

    if (!campaignId) {
      const result = await this.openQuickCampaignPickerModal();
      if (!result) {
        return;
      }
      campaignId = result.campaignId;
      CampaignManager.setActiveCampaign(campaignId);
    }

    this.openPrepModal();
  }
};

if (typeof window !== 'undefined') {
  window.SessionPrep = SessionPrep;
}
