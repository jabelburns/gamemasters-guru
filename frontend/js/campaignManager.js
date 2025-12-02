/**
 * Campaign Manager
 * 
 * Manages campaigns and session history for GMG.
 * Integrates with Genre Engine to provide campaign-scoped generator context.
 * Includes Quick Actions Toolbar, GM Notes, Session Labels, and Export features.
 */

const CampaignManager = {
  STORAGE_KEY: 'GMG_CAMPAIGN_STATE_V1',

  SESSION_ENTRY_TYPES: [
    'NPC', 'CREATURE', 'ITEM', 'QUEST', 'ENCOUNTER', 
    'LOCATION', 'LOOT', 'DUNGEON', 'PUZZLE', 'FACTION', 
    'SHOP', 'TAVERN', 'GENERIC'
  ],

  NEW_GAME_PRESETS: [
    {
      id: 'dark-souls-grim-fantasy',
      label: 'Dark Souls-like Grim Fantasy',
      description: 'Unforgiving world of ruin, cursed lands, and desperate survival.',
      suggestedSystemId: 'GRIM_PERIL_FANTASY',
      suggestedThemeId: 'DARK_FANTASY',
      suggestedTagPackIds: ['ELDRITCH_CORRUPTION', 'RUINED_LANDS', 'DOOM_PROPHECIES']
    },
    {
      id: 'cozy-high-fantasy',
      label: 'Cozy High Fantasy',
      description: 'Classic heroic adventures in a magical world of wonder.',
      suggestedSystemId: 'DND5E',
      suggestedThemeId: 'HIGH_FANTASY',
      suggestedTagPackIds: ['MAGIC_GLORY', 'CLASSIC_QUESTS', 'QUIRKY_TOWNS']
    },
    {
      id: 'neon-cyberpunk-heist',
      label: 'Neon Cyberpunk Heist',
      description: 'High-tech criminals in a dystopian corporate world.',
      suggestedSystemId: 'CYBERPUNK_TECH_OPS',
      suggestedThemeId: 'CYBERPUNK',
      suggestedTagPackIds: ['CORPORATE_ESPIONAGE', 'NEON_STREETS']
    },
    {
      id: 'frontier-space-crew',
      label: 'Frontier Space Crew',
      description: 'Exploration and survival on the edges of known space.',
      suggestedSystemId: 'SCIFI_SPACEFARING',
      suggestedThemeId: 'SCI_FI_FRONTIER',
      suggestedTagPackIds: ['ALIEN_WORLDS', 'OUTPOST_COLONIES']
    },
    {
      id: 'weird-west-ghost-towns',
      label: 'Weird West Ghost Towns',
      description: 'Supernatural frontier with cursed gunslingers and haunted towns.',
      suggestedSystemId: 'GENERIC_2D6_NARRATIVE',
      suggestedThemeId: 'WEIRD_WEST',
      suggestedTagPackIds: ['FRONTIER_GHOSTS', 'CURSED_GUNS']
    },
    {
      id: 'cosmic-horror-investigation',
      label: 'Cosmic Horror Investigation',
      description: 'Investigators facing unknowable terrors beyond comprehension.',
      suggestedSystemId: 'GLOOM_LODGE_INVESTIGATION',
      suggestedThemeId: 'COSMIC_HORROR',
      suggestedTagPackIds: ['STARRY_VOID', 'MUTATION_SIGNS']
    }
  ],

  state: {
    campaigns: [],
    activeCampaignId: null,
    sessionEntries: [],
    currentSessionLabel: null,
    currentSessionStartedAt: null,
    sessionPrepContext: null,
    sessionPrepConfigId: null,
    historyFilter: {
      type: null,
      pinnedOnly: false,
      currentSessionOnly: false
    },
    autoPinSettings: {
      NPC: false,
      QUEST: false,
      ENCOUNTER: false,
      LOCATION: false,
      ITEM: false
    },
    isLoaded: false
  },

  init() {
    this.loadFromStorage();
    this.state.isLoaded = true;
    console.log('[CampaignManager] Initialized:', {
      campaigns: this.state.campaigns.length,
      entries: this.state.sessionEntries.length,
      activeCampaign: this.state.activeCampaignId || 'none'
    });
  },

  loadFromStorage() {
    try {
      const stored = localStorage.getItem(this.STORAGE_KEY);
      if (stored) {
        const data = JSON.parse(stored);
        this.state.campaigns = data.campaigns || [];
        this.state.activeCampaignId = data.activeCampaignId || null;
        this.state.sessionEntries = data.sessionEntries || [];
        this.state.currentSessionLabel = data.currentSessionLabel || null;
        this.state.currentSessionStartedAt = data.currentSessionStartedAt || null;
        this.state.sessionPrepContext = data.sessionPrepContext || null;
        this.state.sessionPrepConfigId = data.sessionPrepConfigId || null;
        this.state.autoPinSettings = data.autoPinSettings || this.state.autoPinSettings;
      }
    } catch (e) {
      console.error('[CampaignManager] Failed to load from storage:', e);
    }
  },

  saveToStorage() {
    try {
      localStorage.setItem(this.STORAGE_KEY, JSON.stringify({
        campaigns: this.state.campaigns,
        activeCampaignId: this.state.activeCampaignId,
        sessionEntries: this.state.sessionEntries,
        currentSessionLabel: this.state.currentSessionLabel,
        currentSessionStartedAt: this.state.currentSessionStartedAt,
        sessionPrepContext: this.state.sessionPrepContext,
        sessionPrepConfigId: this.state.sessionPrepConfigId,
        autoPinSettings: this.state.autoPinSettings
      }));
      
      if (typeof CloudSync !== 'undefined' && CloudSync.state?.isInitialized && !CloudSync.state?.mergeInProgress) {
        CloudSync.scheduleCloudSave();
      }
    } catch (e) {
      console.error('[CampaignManager] Failed to save to storage:', e);
    }
  },

  setCurrentSessionLabel(label) {
    this.state.currentSessionLabel = label || null;
    this.state.currentSessionStartedAt = label ? new Date().toISOString() : null;
    this.saveToStorage();
    console.log('[CampaignManager] Session label set:', label || 'ended');
  },

  getCurrentSessionLabel() {
    return this.state.currentSessionLabel;
  },

  setAutoPinSetting(type, enabled) {
    if (this.state.autoPinSettings.hasOwnProperty(type)) {
      this.state.autoPinSettings[type] = enabled;
      this.saveToStorage();
    }
  },

  getAutoPinSetting(type) {
    return this.state.autoPinSettings[type] || false;
  },

  generateId(prefix) {
    return `${prefix}-${Date.now()}-${Math.random().toString(16).slice(2, 10)}`;
  },

  addCampaign(campaignData) {
    const now = new Date().toISOString();
    const campaign = {
      id: this.generateId('camp'),
      name: campaignData.name,
      worldSeedId: campaignData.worldSeedId || null,
      primarySystemId: campaignData.primarySystemId || 'DND5E',
      primaryThemeId: campaignData.primaryThemeId || null,
      primaryTagPackIds: campaignData.primaryTagPackIds || [],
      defaultPresetId: campaignData.defaultPresetId || null,
      notes: campaignData.notes || '',
      createdAt: now,
      updatedAt: now
    };
    this.state.campaigns.push(campaign);
    this.saveToStorage();
    console.log('[CampaignManager] Created campaign:', campaign.name);
    return campaign;
  },

  updateCampaign(campaignId, patch) {
    const idx = this.state.campaigns.findIndex(c => c.id === campaignId);
    if (idx >= 0) {
      this.state.campaigns[idx] = {
        ...this.state.campaigns[idx],
        ...patch,
        updatedAt: new Date().toISOString()
      };
      this.saveToStorage();
      return this.state.campaigns[idx];
    }
    return null;
  },

  deleteCampaign(campaignId) {
    this.state.campaigns = this.state.campaigns.filter(c => c.id !== campaignId);
    this.state.sessionEntries = this.state.sessionEntries.filter(e => e.campaignId !== campaignId);
    if (this.state.activeCampaignId === campaignId) {
      this.state.activeCampaignId = null;
    }
    this.saveToStorage();
    console.log('[CampaignManager] Deleted campaign:', campaignId);
  },

  setActiveCampaign(campaignId) {
    this.state.activeCampaignId = campaignId;
    this.saveToStorage();
    this.updateActiveCampaignIndicator();
    console.log('[CampaignManager] Active campaign set:', campaignId || 'none');
  },

  getActiveCampaign() {
    if (!this.state.activeCampaignId) return null;
    return this.state.campaigns.find(c => c.id === this.state.activeCampaignId) || null;
  },

  getCampaignById(campaignId) {
    return this.state.campaigns.find(c => c.id === campaignId) || null;
  },

  getAllCampaigns() {
    return this.state.campaigns;
  },

  addSessionEntry(entryData) {
    const shouldAutoPin = this.getAutoPinSetting(entryData.type);
    const entry = {
      id: this.generateId('entry'),
      campaignId: entryData.campaignId,
      type: entryData.type || 'GENERIC',
      timestamp: new Date().toISOString(),
      systemId: entryData.systemId,
      themeId: entryData.themeId || null,
      tagPackIds: entryData.tagPackIds || [],
      presetId: entryData.presetId || null,
      generatorName: entryData.generatorName || null,
      label: entryData.label || 'Unnamed',
      pinned: entryData.pinned || shouldAutoPin,
      result: entryData.result,
      gmNotes: entryData.gmNotes || '',
      sessionLabel: this.state.currentSessionLabel || null
    };
    this.state.sessionEntries.push(entry);
    this.saveToStorage();
    console.log('[CampaignManager] Added session entry:', entry.label, entry.type, 
      entry.sessionLabel ? `(${entry.sessionLabel})` : '');
    return entry;
  },

  updateSessionEntry(entryId, patch) {
    const idx = this.state.sessionEntries.findIndex(e => e.id === entryId);
    if (idx >= 0) {
      this.state.sessionEntries[idx] = {
        ...this.state.sessionEntries[idx],
        ...patch
      };
      this.saveToStorage();
      return this.state.sessionEntries[idx];
    }
    return null;
  },

  deleteSessionEntry(entryId) {
    this.state.sessionEntries = this.state.sessionEntries.filter(e => e.id !== entryId);
    this.saveToStorage();
  },

  togglePinEntry(entryId) {
    const entry = this.state.sessionEntries.find(e => e.id === entryId);
    if (entry) {
      entry.pinned = !entry.pinned;
      this.saveToStorage();
      return entry;
    }
    return null;
  },

  getSessionEntriesForCampaign(campaignId) {
    return this.state.sessionEntries.filter(e => e.campaignId === campaignId);
  },

  getPinnedEntriesForCampaign(campaignId) {
    return this.state.sessionEntries.filter(e => e.campaignId === campaignId && e.pinned);
  },

  clearSessionEntriesForCampaign(campaignId) {
    this.state.sessionEntries = this.state.sessionEntries.filter(e => e.campaignId !== campaignId);
    this.saveToStorage();
  },

  getFilteredEntries(campaignId) {
    let entries = this.getSessionEntriesForCampaign(campaignId);
    if (this.state.historyFilter.pinnedOnly) {
      entries = entries.filter(e => e.pinned);
    }
    if (this.state.historyFilter.type) {
      entries = entries.filter(e => e.type === this.state.historyFilter.type);
    }
    if (this.state.historyFilter.currentSessionOnly && this.state.currentSessionLabel) {
      entries = entries.filter(e => e.sessionLabel === this.state.currentSessionLabel);
    }
    return entries.sort((a, b) => new Date(b.timestamp) - new Date(a.timestamp));
  },

  setCurrentSessionOnlyFilter(enabled) {
    this.state.historyFilter.currentSessionOnly = enabled;
    this.renderUI();
  },

  getGeneratorContext() {
    const campaign = this.getActiveCampaign();
    if (!campaign) return null;
    return {
      campaignId: campaign.id,
      campaignName: campaign.name,
      systemId: campaign.primarySystemId,
      themeId: campaign.primaryThemeId,
      tagPackIds: campaign.primaryTagPackIds,
      presetId: campaign.defaultPresetId,
      worldSeedId: campaign.worldSeedId
    };
  },

  setSessionPrepContext(context, configId) {
    this.state.sessionPrepContext = context ? { ...context } : null;
    this.state.sessionPrepConfigId = configId || null;
    this.saveToStorage();
    console.log('[CampaignManager] Session prep context saved:', {
      configId: configId,
      systemId: context?.systemId,
      themeId: context?.themeId
    });
  },

  getSessionPrepContext() {
    return this.state.sessionPrepContext;
  },

  getSessionPrepConfigId() {
    return this.state.sessionPrepConfigId;
  },

  clearSessionPrepContext() {
    this.state.sessionPrepContext = null;
    this.state.sessionPrepConfigId = null;
    this.saveToStorage();
  },

  recordGeneration(type, generatorName, label, result, options = {}) {
    const campaign = this.getActiveCampaign();
    if (!campaign) return null;

    const context = this.getGeneratorContext();
    return this.addSessionEntry({
      campaignId: campaign.id,
      type: type,
      systemId: options.systemId || context.systemId,
      themeId: options.themeId || context.themeId,
      tagPackIds: options.tagPackIds || context.tagPackIds,
      presetId: options.presetId || context.presetId,
      generatorName: generatorName,
      label: label,
      pinned: options.autoPinned || false,
      result: result
    });
  },

  updateActiveCampaignIndicator() {
    const indicators = document.querySelectorAll('.campaign-indicator');
    const campaign = this.getActiveCampaign();
    indicators.forEach(el => {
      if (campaign) {
        el.textContent = `Campaign: ${campaign.name}`;
        el.style.display = '';
      } else {
        el.textContent = '';
        el.style.display = 'none';
      }
    });
  },

  escapeHtml(str) {
    if (!str) return '';
    const div = document.createElement('div');
    div.textContent = str;
    return div.innerHTML;
  },

  formatDate(isoString) {
    const date = new Date(isoString);
    return date.toLocaleDateString('en-US', { month: 'short', day: 'numeric', year: 'numeric' });
  },

  formatTime(isoString) {
    const date = new Date(isoString);
    return date.toLocaleTimeString('en-US', { hour: 'numeric', minute: '2-digit' });
  },

  getSystemDisplayName(systemId) {
    const names = {
      'DND5E': 'D&D 5E',
      'PF1': 'Pathfinder 1E',
      'PF2': 'Pathfinder 2E',
      'OSR_BASIC': 'OSR Basic',
      'GENERIC_FANTASY_SRD': 'Generic Fantasy',
      'OSR_ADVANCED': 'OSR Advanced',
      'GENERIC_2D6_NARRATIVE': '2D6 Narrative',
      'NARRATIVE_TAG_SYSTEM': 'Narrative Tags',
      'CINEMATIC_DESCRIPTOR_SYSTEM': 'Cinematic',
      'MOVES_BASED_NARRATIVE': 'Moves-Based',
      'DUAL_DICE_HEROIC': 'Dual Dice',
      'GLOOM_LODGE_INVESTIGATION': 'Investigation',
      'GRIM_PERIL_FANTASY': 'Grim Peril',
      'STARFARER_ADVENTURE': 'Starfarer',
      'CYBERPUNK_TECH_OPS': 'Cyberpunk',
      'SCIFI_SPACEFARING': 'Spacefaring',
      'MECHA_ROBOTICS': 'Mecha',
      'DARK_FANTASY_HORROR': 'Dark Fantasy',
      'DOOM_ENGINE': 'Doom Engine'
    };
    return names[systemId] || systemId;
  },

  getThemeDisplayName(themeId) {
    if (!themeId) return 'None';
    const names = {
      'HIGH_FANTASY': 'High Fantasy',
      'DARK_FANTASY': 'Dark Fantasy',
      'GRIMDARK': 'Grimdark',
      'SWORD_SORCERY': 'Sword & Sorcery',
      'URBAN_FANTASY': 'Urban Fantasy',
      'GOTHIC_HORROR': 'Gothic Horror',
      'COSMIC_HORROR': 'Cosmic Horror',
      'CYBERPUNK': 'Cyberpunk',
      'SCI_FI_FRONTIER': 'Sci-Fi Frontier',
      'SPACE_OPERA': 'Space Opera',
      'MECHA_WAR': 'Mecha War',
      'WEIRD_WEST': 'Weird West',
      'PIRATE_SWASHBUCKLE': 'Pirate',
      'POST_APOCALYPTIC': 'Post-Apocalyptic',
      'LIGHTHEARTED_COMEDY': 'Comedy'
    };
    return names[themeId] || themeId;
  },

  getEntryTypeIcon(type) {
    const icons = {
      'NPC': '👤',
      'CREATURE': '🐉',
      'ITEM': '⚔️',
      'QUEST': '📜',
      'ENCOUNTER': '⚔️',
      'LOCATION': '🏰',
      'LOOT': '💰',
      'DUNGEON': '🏚️',
      'PUZZLE': '🧩',
      'FACTION': '🏴',
      'SHOP': '🛒',
      'TAVERN': '🍺',
      'GENERIC': '📋'
    };
    return icons[type] || '📋';
  },

  formatSessionEntryAsMarkdown(entry) {
    let md = `# ${entry.label || 'Unnamed Entry'}\n\n`;
    md += `**Type:** ${entry.type}\n`;
    md += `**System:** ${this.getSystemDisplayName(entry.systemId)}\n`;
    if (entry.themeId) md += `**Theme:** ${this.getThemeDisplayName(entry.themeId)}\n`;
    md += `**Generated:** ${this.formatDate(entry.timestamp)} at ${this.formatTime(entry.timestamp)}\n`;
    if (entry.sessionLabel) md += `**Session:** ${entry.sessionLabel}\n`;
    if (entry.generatorName) md += `**Generator:** ${entry.generatorName}\n`;
    md += '\n---\n\n';

    if (entry.gmNotes) {
      md += `## GM Notes\n\n${entry.gmNotes}\n\n`;
    }

    md += `## Generated Content\n\n`;
    const result = entry.result;
    if (result) {
      if (result.name) md += `**Name:** ${result.name}\n`;
      if (result.description) md += `\n${result.description}\n`;
      if (result.traits) md += `\n**Traits:** ${Array.isArray(result.traits) ? result.traits.join(', ') : result.traits}\n`;
      if (result.hook) md += `\n**Hook:** ${result.hook}\n`;
      if (result.objectives) md += `\n**Objectives:** ${Array.isArray(result.objectives) ? result.objectives.join(', ') : result.objectives}\n`;
      if (result.statBlock) md += `\n**Stats:** ${typeof result.statBlock === 'object' ? JSON.stringify(result.statBlock, null, 2) : result.statBlock}\n`;
    }
    return md;
  },

  formatSessionEntryAsHTML(entry) {
    let html = `<!DOCTYPE html><html><head><meta charset="UTF-8"><title>${this.escapeHtml(entry.label || 'Entry')}</title>
    <style>body{font-family:system-ui,sans-serif;max-width:800px;margin:2rem auto;padding:1rem;line-height:1.6;}
    h1{color:#14B8A6;border-bottom:2px solid #14B8A6;padding-bottom:0.5rem;}
    h2{color:#8C4BFF;margin-top:1.5rem;}
    .meta{background:#f5f5f5;padding:1rem;border-radius:8px;margin:1rem 0;}
    .notes{background:#fffde7;padding:1rem;border-left:4px solid #ffd700;margin:1rem 0;}
    pre{background:#1e1e2e;color:#cdd6f4;padding:1rem;border-radius:8px;overflow-x:auto;}
    @media print{body{max-width:100%;margin:0;}}</style></head><body>`;
    
    html += `<h1>${this.escapeHtml(entry.label || 'Unnamed Entry')}</h1>`;
    html += `<div class="meta">`;
    html += `<p><strong>Type:</strong> ${entry.type}</p>`;
    html += `<p><strong>System:</strong> ${this.getSystemDisplayName(entry.systemId)}</p>`;
    if (entry.themeId) html += `<p><strong>Theme:</strong> ${this.getThemeDisplayName(entry.themeId)}</p>`;
    html += `<p><strong>Generated:</strong> ${this.formatDate(entry.timestamp)}</p>`;
    if (entry.sessionLabel) html += `<p><strong>Session:</strong> ${this.escapeHtml(entry.sessionLabel)}</p>`;
    html += `</div>`;

    if (entry.gmNotes) {
      html += `<div class="notes"><h2>GM Notes</h2><p>${this.escapeHtml(entry.gmNotes).replace(/\n/g, '<br>')}</p></div>`;
    }

    html += `<h2>Generated Content</h2>`;
    html += `<pre>${this.escapeHtml(JSON.stringify(entry.result, null, 2))}</pre>`;
    html += `</body></html>`;
    return html;
  },

  formatCampaignSummaryAsMarkdown(campaign, entries) {
    let md = `# ${campaign.name}\n\n`;
    md += `**System:** ${this.getSystemDisplayName(campaign.primarySystemId)}\n`;
    if (campaign.primaryThemeId) md += `**Theme:** ${this.getThemeDisplayName(campaign.primaryThemeId)}\n`;
    md += `**Created:** ${this.formatDate(campaign.createdAt)}\n`;
    if (campaign.notes) md += `\n**Notes:** ${campaign.notes}\n`;
    md += '\n---\n\n';

    const grouped = {};
    entries.forEach(e => {
      if (!grouped[e.type]) grouped[e.type] = [];
      grouped[e.type].push(e);
    });

    for (const [type, typeEntries] of Object.entries(grouped)) {
      md += `## ${this.getEntryTypeIcon(type)} ${type}s\n\n`;
      typeEntries.forEach(entry => {
        md += `### ${entry.label || 'Unnamed'}\n`;
        if (entry.result?.description) md += `${entry.result.description}\n`;
        if (entry.gmNotes) md += `\n*GM Notes: ${entry.gmNotes}*\n`;
        md += '\n';
      });
    }
    return md;
  },

  formatCampaignSummaryAsHTML(campaign, entries) {
    let html = `<!DOCTYPE html><html><head><meta charset="UTF-8"><title>${this.escapeHtml(campaign.name)}</title>
    <style>body{font-family:system-ui,sans-serif;max-width:900px;margin:2rem auto;padding:1rem;line-height:1.6;}
    h1{color:#14B8A6;border-bottom:3px solid #14B8A6;padding-bottom:0.5rem;}
    h2{color:#8C4BFF;margin-top:2rem;border-bottom:1px solid #8C4BFF;padding-bottom:0.3rem;}
    h3{color:#333;margin-top:1rem;}
    .campaign-meta{background:#f5f5f5;padding:1rem;border-radius:8px;margin:1rem 0;}
    .entry{background:#fff;border:1px solid #ddd;border-radius:8px;padding:1rem;margin:0.5rem 0;}
    .gm-notes{background:#fffde7;padding:0.5rem 1rem;border-left:3px solid #ffd700;margin-top:0.5rem;font-style:italic;}
    @media print{body{max-width:100%;margin:0;}.entry{break-inside:avoid;}}</style></head><body>`;

    html += `<h1>${this.escapeHtml(campaign.name)}</h1>`;
    html += `<div class="campaign-meta">`;
    html += `<p><strong>System:</strong> ${this.getSystemDisplayName(campaign.primarySystemId)}</p>`;
    if (campaign.primaryThemeId) html += `<p><strong>Theme:</strong> ${this.getThemeDisplayName(campaign.primaryThemeId)}</p>`;
    html += `<p><strong>Created:</strong> ${this.formatDate(campaign.createdAt)}</p>`;
    if (campaign.notes) html += `<p><strong>Notes:</strong> ${this.escapeHtml(campaign.notes)}</p>`;
    html += `</div>`;

    const grouped = {};
    entries.forEach(e => {
      if (!grouped[e.type]) grouped[e.type] = [];
      grouped[e.type].push(e);
    });

    for (const [type, typeEntries] of Object.entries(grouped)) {
      html += `<h2>${this.getEntryTypeIcon(type)} ${type}s (${typeEntries.length})</h2>`;
      typeEntries.forEach(entry => {
        html += `<div class="entry">`;
        html += `<h3>${this.escapeHtml(entry.label || 'Unnamed')}</h3>`;
        if (entry.result?.description) html += `<p>${this.escapeHtml(entry.result.description)}</p>`;
        if (entry.gmNotes) html += `<div class="gm-notes">GM Notes: ${this.escapeHtml(entry.gmNotes)}</div>`;
        html += `</div>`;
      });
    }

    html += `</body></html>`;
    return html;
  },

  async copyToClipboard(text) {
    try {
      await navigator.clipboard.writeText(text);
      return true;
    } catch (err) {
      console.error('[CampaignManager] Clipboard write failed:', err);
      const textarea = document.createElement('textarea');
      textarea.value = text;
      document.body.appendChild(textarea);
      textarea.select();
      try {
        document.execCommand('copy');
        document.body.removeChild(textarea);
        return true;
      } catch (e) {
        document.body.removeChild(textarea);
        return false;
      }
    }
  },

  async copyEntryAsMarkdown(entryId) {
    const entry = this.state.sessionEntries.find(e => e.id === entryId);
    if (!entry) return;
    const md = this.formatSessionEntryAsMarkdown(entry);
    const success = await this.copyToClipboard(md);
    if (success) {
      alert('Entry copied to clipboard as Markdown!');
    } else {
      alert('Failed to copy. Please try again.');
    }
  },

  openEntryPrintView(entryId) {
    const entry = this.state.sessionEntries.find(e => e.id === entryId);
    if (!entry) return;
    const html = this.formatSessionEntryAsHTML(entry);
    const printWindow = window.open('', '_blank');
    printWindow.document.write(html);
    printWindow.document.close();
  },

  async copyCampaignAsMarkdown() {
    const campaign = this.getActiveCampaign();
    if (!campaign) return;
    const entries = this.getPinnedEntriesForCampaign(campaign.id);
    const md = this.formatCampaignSummaryAsMarkdown(campaign, entries);
    const success = await this.copyToClipboard(md);
    if (success) {
      alert('Campaign summary copied to clipboard as Markdown!');
    } else {
      alert('Failed to copy. Please try again.');
    }
  },

  openCampaignPrintView() {
    const campaign = this.getActiveCampaign();
    if (!campaign) return;
    const entries = this.getPinnedEntriesForCampaign(campaign.id);
    const html = this.formatCampaignSummaryAsHTML(campaign, entries);
    const printWindow = window.open('', '_blank');
    printWindow.document.write(html);
    printWindow.document.close();
  },

  promptSetSessionLabel() {
    const current = this.state.currentSessionLabel || '';
    const label = prompt('Enter session label (e.g., "Session 1 - Goblin Mines"):', current);
    if (label !== null) {
      this.setCurrentSessionLabel(label.trim() || null);
      this.renderUI();
    }
  },

  endCurrentSession() {
    if (confirm('End the current session? New content will not be labeled until you start a new session.')) {
      this.setCurrentSessionLabel(null);
      this.renderUI();
    }
  },

  renderUI() {
    const container = document.getElementById('campaignManagerContainer');
    if (!container) return;

    const hasCampaigns = this.state.campaigns.length > 0;

    container.innerHTML = `
      <div class="campaign-manager">
        <div class="cm-header">
          <h2>Session Tracker</h2>
          <p class="cm-subtitle">Organize your campaigns, track generated content, and manage live sessions</p>
        </div>

        ${this.renderSessionBar()}

        ${!hasCampaigns ? this.renderNewUserWelcome() : ''}

        <div class="cm-layout">
          <div class="cm-campaigns-panel">
            <div class="cm-panel-header">
              <h3>Your Campaigns</h3>
              <div class="cm-panel-actions">
                <button id="btnNewCampaign" class="btn btn-primary btn-sm">+ New Campaign</button>
                <button id="btnNewGameWizard" class="btn btn-secondary btn-sm" onclick="CampaignManager.openNewGameWizard()">🎲 New Game Wizard</button>
              </div>
            </div>
            <div id="campaignList" class="cm-campaign-list">
              ${this.renderCampaignList()}
            </div>
          </div>

          <div class="cm-detail-panel">
            <div id="campaignDetail">
              ${this.state.activeCampaignId ? this.renderCampaignDetail() : this.renderEmptyDetail()}
            </div>
          </div>
        </div>

        ${this.renderNewCampaignModal()}
        ${this.renderEntryViewModal()}
        ${this.renderNewGameWizardModal()}
        
        <div class="cloud-sync-section">
          <h3>Cloud Sync</h3>
          <div id="cloudSyncControls"></div>
        </div>
      </div>
    `;

    this.bindEvents();
    
    if (typeof CloudSync !== 'undefined') {
      CloudSync.renderSyncControls('cloudSyncControls');
    }
  },

  renderNewUserWelcome() {
    return `
      <div class="cm-welcome-banner">
        <div class="cm-welcome-icon">
          <svg class="d20-icon" viewBox="0 0 100 100" fill="none" style="width: 80px; height: 80px;">
            <polygon points="50,5 95,35 80,90 20,90 5,35" fill="currentColor" fill-opacity="0.1" stroke="currentColor" stroke-width="2"/>
            <line x1="50" y1="5" x2="50" y2="55" stroke="currentColor" stroke-width="1.5" opacity="0.5"/>
            <line x1="5" y1="35" x2="50" y2="55" stroke="currentColor" stroke-width="1.5" opacity="0.5"/>
            <line x1="95" y1="35" x2="50" y2="55" stroke="currentColor" stroke-width="1.5" opacity="0.5"/>
            <line x1="20" y1="90" x2="50" y2="55" stroke="currentColor" stroke-width="1.5" opacity="0.5"/>
            <line x1="80" y1="90" x2="50" y2="55" stroke="currentColor" stroke-width="1.5" opacity="0.5"/>
            <text x="50" y="72" text-anchor="middle" font-family="Cinzel, serif" font-size="24" font-weight="bold" fill="currentColor">20</text>
          </svg>
        </div>
        <div class="cm-welcome-content">
          <h3>Welcome to GameMasters.guru!</h3>
          <p>Ready to start your first campaign? Use the New Game Wizard to quickly set up a world, campaign, and starter content in minutes.</p>
          <button class="btn btn-primary btn-lg" onclick="CampaignManager.openNewGameWizard()">
            Start New Game Wizard
          </button>
        </div>
      </div>
    `;
  },

  renderSessionBar() {
    const campaign = this.getActiveCampaign();
    const sessionLabel = this.state.currentSessionLabel;

    return `
      <div class="cm-session-bar">
        <div class="cm-session-info">
          ${campaign ? `
            <span class="cm-session-campaign">
              <strong>Active:</strong> ${this.escapeHtml(campaign.name)}
            </span>
            ${sessionLabel ? `
              <span class="cm-session-label">
                <strong>Session:</strong> ${this.escapeHtml(sessionLabel)}
              </span>
            ` : ''}
          ` : '<span class="cm-no-campaign">No active campaign</span>'}
        </div>
        <div class="cm-session-controls">
          ${campaign ? `
            ${sessionLabel ? `
              <button class="btn btn-sm btn-secondary" onclick="CampaignManager.promptSetSessionLabel()">Edit Session</button>
              <button class="btn btn-sm btn-danger" onclick="CampaignManager.endCurrentSession()">End Session</button>
            ` : `
              <button class="btn btn-sm btn-primary" onclick="CampaignManager.promptSetSessionLabel()">Start Session</button>
            `}
          ` : ''}
        </div>
      </div>
      ${campaign ? this.renderQuickActionsToolbar() : ''}
    `;
  },

  renderQuickActionsToolbar() {
    return `
      <div class="cm-quick-actions">
        <div class="cm-quick-actions-header">
          <h4>Quick Actions</h4>
          <span class="cm-quick-actions-hint">Generate content using your active campaign's settings</span>
        </div>
        <div class="cm-quick-actions-buttons">
          <button class="cm-quick-btn" onclick="CampaignManager.quickGenerate('NPC')">
            <span class="cm-quick-icon">👤</span>
            <span>New NPC</span>
          </button>
          <button class="cm-quick-btn" onclick="CampaignManager.quickGenerate('QUEST')">
            <span class="cm-quick-icon">📜</span>
            <span>New Quest</span>
          </button>
          <button class="cm-quick-btn" onclick="CampaignManager.quickGenerate('ENCOUNTER')">
            <span class="cm-quick-icon">⚔️</span>
            <span>New Encounter</span>
          </button>
          <button class="cm-quick-btn" onclick="CampaignManager.quickGenerate('LOCATION')">
            <span class="cm-quick-icon">🏰</span>
            <span>New Location</span>
          </button>
          <button class="cm-quick-btn" onclick="CampaignManager.quickGenerate('ITEM')">
            <span class="cm-quick-icon">🗡️</span>
            <span>New Item</span>
          </button>
        </div>
        <div class="cm-auto-pin-settings">
          <span class="cm-auto-pin-label">Auto-pin:</span>
          ${['NPC', 'QUEST', 'ENCOUNTER', 'LOCATION', 'ITEM'].map(type => `
            <label class="cm-auto-pin-toggle">
              <input type="checkbox" ${this.state.autoPinSettings[type] ? 'checked' : ''} 
                     onchange="CampaignManager.setAutoPinSetting('${type}', this.checked)">
              ${type}
            </label>
          `).join('')}
        </div>
        ${typeof GMGAiEnrichment !== 'undefined' ? GMGAiEnrichment.renderSettingsPanel() : ''}
        ${this.renderExportSection()}
      </div>
    `;
  },

  renderExportSection() {
    const campaign = this.getActiveCampaign();
    if (!campaign) return '';

    const entries = this.getSessionEntriesForCampaign(campaign.id);
    const pinnedCount = entries.filter(e => e.pinned).length;

    return `
      <div class="cm-export-section">
        <div class="cm-export-header">
          <h4>📤 Export Campaign</h4>
        </div>
        <p class="cm-export-info">${entries.length} entries (${pinnedCount} pinned)</p>
        <div class="cm-export-buttons">
          <button class="cm-export-btn" onclick="CampaignManager.openExportModal()">
            Export Options...
          </button>
          <button class="cm-export-btn cm-export-btn-small" onclick="CampaignManager.quickExportMarkdown()" title="Copy pinned as Markdown">
            📋 MD
          </button>
          <button class="cm-export-btn cm-export-btn-small" onclick="CampaignManager.quickExportPrint()" title="Print pinned items">
            🖨️
          </button>
          <button class="cm-export-btn cm-export-btn-small" onclick="CampaignManager.quickExportJson()" title="Download VTT JSON">
            📥
          </button>
        </div>
      </div>
    `;
  },

  openExportModal() {
    if (typeof GMGCampaignExport === 'undefined') {
      alert('Export module not loaded.');
      return;
    }

    const existingModal = document.querySelector('.export-modal');
    if (existingModal) existingModal.remove();

    const modal = document.createElement('div');
    modal.className = 'export-modal';
    modal.innerHTML = `
      <div class="export-modal-content">
        <div class="export-modal-header">
          <h2 class="export-modal-title">Export Campaign</h2>
          <button class="export-modal-close" id="closeExportModal">&times;</button>
        </div>
        <div id="exportPanelContent"></div>
      </div>
    `;
    document.body.appendChild(modal);

    GMGCampaignExport.renderExportPanel('exportPanelContent');

    document.getElementById('closeExportModal')?.addEventListener('click', () => {
      modal.remove();
    });

    modal.addEventListener('click', (e) => {
      if (e.target === modal) {
        modal.remove();
      }
    });
  },

  quickExportMarkdown() {
    if (typeof GMGCampaignExport !== 'undefined') {
      GMGCampaignExport.exportCampaignMarkdown({ pinnedOnly: true });
    } else {
      this.copyCampaignAsMarkdown();
    }
  },

  quickExportPrint() {
    if (typeof GMGCampaignExport !== 'undefined') {
      GMGCampaignExport.exportCampaignPrint({ pinnedOnly: true });
    } else {
      this.openCampaignPrintView();
    }
  },

  quickExportJson() {
    if (typeof GMGCampaignExport !== 'undefined') {
      GMGCampaignExport.exportCampaignVttJson({ pinnedOnly: true });
    }
  },

  quickGenerate(type) {
    const campaign = this.getActiveCampaign();
    if (!campaign) {
      alert('Please select an active campaign first.');
      return;
    }
    
    const routeMap = {
      'NPC': 'creatures',
      'QUEST': 'quests',
      'ENCOUNTER': 'encounter-pack',
      'LOCATION': 'town-hub',
      'ITEM': 'items'
    };
    
    const route = routeMap[type];
    if (route && typeof navigateTo === 'function') {
      navigateTo(route);
    } else {
      alert(`Navigate to the ${type} generator to create content.`);
    }
  },

  renderCampaignList() {
    if (this.state.campaigns.length === 0) {
      return '<div class="cm-empty">No campaigns yet. Click "+ New Campaign" to get started!</div>';
    }

    return this.state.campaigns.map(camp => `
      <div class="cm-campaign-item ${this.state.activeCampaignId === camp.id ? 'active' : ''}" 
           data-campaign-id="${camp.id}">
        <div class="cm-campaign-info" onclick="CampaignManager.selectCampaign('${camp.id}')">
          <div class="cm-campaign-name">${this.escapeHtml(camp.name)}</div>
          <div class="cm-campaign-meta">
            <span class="cm-system-badge">${this.getSystemDisplayName(camp.primarySystemId)}</span>
            ${camp.primaryThemeId ? `<span class="cm-theme-badge">${this.getThemeDisplayName(camp.primaryThemeId)}</span>` : ''}
          </div>
          <div class="cm-campaign-stats">
            <span>${this.getSessionEntriesForCampaign(camp.id).length} items</span>
            <span>${this.getPinnedEntriesForCampaign(camp.id).length} pinned</span>
          </div>
        </div>
        <div class="cm-campaign-actions">
          ${this.state.activeCampaignId === camp.id 
            ? '<span class="cm-active-badge">Active</span>'
            : `<button class="btn btn-sm btn-secondary" onclick="CampaignManager.setActiveCampaign('${camp.id}'); CampaignManager.renderUI();">Set Active</button>`
          }
        </div>
      </div>
    `).join('');
  },

  renderEmptyDetail() {
    return `
      <div class="cm-empty-detail">
        <div class="cm-empty-icon">
          <svg class="d20-icon" viewBox="0 0 100 100" fill="none" style="width: 80px; height: 80px; opacity: 0.5;">
            <polygon points="50,5 95,35 80,90 20,90 5,35" fill="currentColor" fill-opacity="0.1" stroke="currentColor" stroke-width="2"/>
            <line x1="50" y1="5" x2="50" y2="55" stroke="currentColor" stroke-width="1.5" opacity="0.5"/>
            <line x1="5" y1="35" x2="50" y2="55" stroke="currentColor" stroke-width="1.5" opacity="0.5"/>
            <line x1="95" y1="35" x2="50" y2="55" stroke="currentColor" stroke-width="1.5" opacity="0.5"/>
            <line x1="20" y1="90" x2="50" y2="55" stroke="currentColor" stroke-width="1.5" opacity="0.5"/>
            <line x1="80" y1="90" x2="50" y2="55" stroke="currentColor" stroke-width="1.5" opacity="0.5"/>
            <text x="50" y="72" text-anchor="middle" font-family="Cinzel, serif" font-size="24" font-weight="bold" fill="currentColor">20</text>
          </svg>
        </div>
        <h3>No Campaign Selected</h3>
        <p>Select a campaign from the list or create a new one to view session history and pinned items.</p>
      </div>
    `;
  },

  renderCampaignDetail() {
    const campaign = this.getActiveCampaign();
    if (!campaign) return this.renderEmptyDetail();

    return `
      <div class="cm-detail">
        <div class="cm-detail-header">
          <div class="cm-detail-title">
            <h3>${this.escapeHtml(campaign.name)}</h3>
            <span class="cm-active-indicator">Active Campaign</span>
          </div>
          <div class="cm-detail-actions">
            <button class="btn btn-sm btn-secondary" onclick="CampaignManager.openEditModal('${campaign.id}')">Edit</button>
            <button class="btn btn-sm btn-secondary" onclick="CampaignManager.copyCampaignAsMarkdown()" title="Copy to Clipboard">📋 Copy</button>
            <button class="btn btn-sm btn-secondary" onclick="CampaignManager.openCampaignPrintView()" title="Open Print View">🖨️ Print</button>
            <button class="btn btn-sm btn-danger" onclick="CampaignManager.confirmDeleteCampaign('${campaign.id}')">Delete</button>
          </div>
        </div>

        <div class="cm-detail-info">
          <div class="cm-info-row">
            <span class="cm-info-label">System:</span>
            <span class="cm-info-value">${this.getSystemDisplayName(campaign.primarySystemId)}</span>
          </div>
          ${campaign.primaryThemeId ? `
          <div class="cm-info-row">
            <span class="cm-info-label">Theme:</span>
            <span class="cm-info-value">${this.getThemeDisplayName(campaign.primaryThemeId)}</span>
          </div>
          ` : ''}
          ${campaign.primaryTagPackIds.length > 0 ? `
          <div class="cm-info-row">
            <span class="cm-info-label">Tag Packs:</span>
            <span class="cm-info-value">${campaign.primaryTagPackIds.length} selected</span>
          </div>
          ` : ''}
          ${campaign.notes ? `
          <div class="cm-info-row">
            <span class="cm-info-label">Notes:</span>
            <span class="cm-info-value">${this.escapeHtml(campaign.notes)}</span>
          </div>
          ` : ''}
          <div class="cm-info-row">
            <span class="cm-info-label">Created:</span>
            <span class="cm-info-value">${this.formatDate(campaign.createdAt)}</span>
          </div>
        </div>

        ${this.renderPinnedSummary(campaign.id)}
        ${this.renderSessionHistory(campaign.id)}
      </div>
    `;
  },

  renderPinnedSummary(campaignId) {
    const pinned = this.getPinnedEntriesForCampaign(campaignId);
    if (pinned.length === 0) {
      return `
        <div class="cm-pinned-panel">
          <h4>📌 Pinned Items</h4>
          <p class="cm-empty-text">No pinned items yet. Pin important content for quick reference during play.</p>
        </div>
      `;
    }

    const grouped = {};
    pinned.forEach(entry => {
      if (!grouped[entry.type]) grouped[entry.type] = [];
      grouped[entry.type].push(entry);
    });

    return `
      <div class="cm-pinned-panel">
        <h4>📌 Pinned Items (${pinned.length})</h4>
        <div class="cm-pinned-grid">
          ${Object.entries(grouped).map(([type, entries]) => `
            <div class="cm-pinned-group">
              <div class="cm-pinned-type">${this.getEntryTypeIcon(type)} ${type}</div>
              ${entries.map(entry => `
                <div class="cm-pinned-item" onclick="CampaignManager.viewEntry('${entry.id}')">
                  <span class="cm-pinned-label">${this.escapeHtml(entry.label)}</span>
                </div>
              `).join('')}
            </div>
          `).join('')}
        </div>
      </div>
    `;
  },

  renderSessionHistory(campaignId) {
    const entries = this.getFilteredEntries(campaignId);
    const hasCurrentSession = !!this.state.currentSessionLabel;

    return `
      <div class="cm-history-panel">
        <div class="cm-history-header">
          <h4>📜 Session History</h4>
          <div class="cm-history-filters">
            <select id="historyTypeFilter" onchange="CampaignManager.setTypeFilter(this.value)">
              <option value="">All Types</option>
              ${this.SESSION_ENTRY_TYPES.map(type => `
                <option value="${type}" ${this.state.historyFilter.type === type ? 'selected' : ''}>
                  ${this.getEntryTypeIcon(type)} ${type}
                </option>
              `).join('')}
            </select>
            <label class="cm-filter-toggle">
              <input type="checkbox" id="pinnedOnlyFilter" 
                     ${this.state.historyFilter.pinnedOnly ? 'checked' : ''}
                     onchange="CampaignManager.setPinnedOnlyFilter(this.checked)">
              Pinned Only
            </label>
            ${hasCurrentSession ? `
            <label class="cm-filter-toggle">
              <input type="checkbox" id="currentSessionOnlyFilter" 
                     ${this.state.historyFilter.currentSessionOnly ? 'checked' : ''}
                     onchange="CampaignManager.setCurrentSessionOnlyFilter(this.checked)">
              Current Session
            </label>
            ` : ''}
            <button class="btn btn-sm btn-danger" onclick="CampaignManager.confirmClearHistory('${campaignId}')">
              Clear History
            </button>
          </div>
        </div>

        ${entries.length === 0 ? `
          <p class="cm-empty-text">No entries match the current filters.</p>
        ` : `
          <div class="cm-history-list">
            ${entries.map(entry => this.renderHistoryEntry(entry)).join('')}
          </div>
        `}
      </div>
    `;
  },

  renderHistoryEntry(entry) {
    return `
      <div class="cm-history-entry ${entry.pinned ? 'pinned' : ''}">
        <div class="cm-entry-icon">${this.getEntryTypeIcon(entry.type)}</div>
        <div class="cm-entry-content">
          <div class="cm-entry-label">${this.escapeHtml(entry.label)}</div>
          <div class="cm-entry-meta">
            <span class="cm-entry-type">${entry.type}</span>
            <span class="cm-entry-time">${this.formatDate(entry.timestamp)} ${this.formatTime(entry.timestamp)}</span>
            ${entry.sessionLabel ? `<span class="cm-entry-session">${this.escapeHtml(entry.sessionLabel)}</span>` : ''}
            ${entry.gmNotes ? '<span class="cm-entry-has-notes" title="Has GM Notes">📝</span>' : ''}
          </div>
        </div>
        <div class="cm-entry-actions">
          <button class="btn-icon ${entry.pinned ? 'pinned' : ''}" 
                  onclick="CampaignManager.togglePin('${entry.id}')" 
                  title="${entry.pinned ? 'Unpin' : 'Pin'}">
            📌
          </button>
          <button class="btn-icon" onclick="CampaignManager.viewEntry('${entry.id}')" title="View">
            👁️
          </button>
          <button class="btn-icon" onclick="CampaignManager.copyEntryAsMarkdown('${entry.id}')" title="Copy as Markdown">
            📋
          </button>
          <button class="btn-icon" onclick="CampaignManager.openEntryPrintView('${entry.id}')" title="Print View">
            🖨️
          </button>
          <button class="btn-icon" onclick="CampaignManager.confirmDeleteEntry('${entry.id}')" title="Delete">
            🗑️
          </button>
        </div>
      </div>
    `;
  },

  renderNewCampaignModal() {
    return `
      <div id="newCampaignModal" class="cm-modal" style="display:none;">
        <div class="cm-modal-content">
          <div class="cm-modal-header">
            <h3 id="campaignModalTitle">Create New Campaign</h3>
            <button class="cm-close-btn" onclick="CampaignManager.closeModal()">&times;</button>
          </div>
          <form id="campaignForm">
            <input type="hidden" id="editCampaignId" value="">
            
            <div class="cm-form-group">
              <label for="campaignName">Campaign Name *</label>
              <input type="text" id="campaignName" required placeholder="e.g., Rise of the Dragon Lords">
            </div>

            <div class="cm-form-group">
              <label for="campaignWorldSeed">Link to World Seed</label>
              <select id="campaignWorldSeed">
                <option value="">-- No World Seed --</option>
              </select>
            </div>

            <div class="cm-form-group">
              <label for="campaignSystem">Primary Game System *</label>
              <select id="campaignSystem" required></select>
            </div>

            <div class="cm-form-group">
              <label for="campaignTheme">Primary Theme</label>
              <select id="campaignTheme">
                <option value="">-- No Theme --</option>
              </select>
            </div>

            <div class="cm-form-group">
              <label>Tag Packs</label>
              <select id="campaignTagPacks" multiple size="5"></select>
              <small>Hold Ctrl/Cmd to select multiple</small>
            </div>

            <div class="cm-form-group">
              <label for="campaignPreset">Default Preset</label>
              <select id="campaignPreset">
                <option value="">-- No Preset --</option>
              </select>
            </div>

            <div class="cm-form-group">
              <label for="campaignNotes">Notes</label>
              <textarea id="campaignNotes" rows="3" placeholder="Optional campaign notes..."></textarea>
            </div>

            <div class="cm-form-actions">
              <button type="button" class="btn btn-secondary" onclick="CampaignManager.closeModal()">Cancel</button>
              <button type="submit" class="btn btn-primary" id="campaignFormSubmit">Create Campaign</button>
            </div>
          </form>
        </div>
      </div>
    `;
  },

  renderEntryViewModal() {
    return `
      <div id="entryViewModal" class="cm-modal" style="display:none;">
        <div class="cm-modal-content cm-modal-large">
          <div class="cm-modal-header">
            <h3 id="entryViewTitle">Entry Details</h3>
            <button class="cm-close-btn" onclick="CampaignManager.closeEntryModal()">&times;</button>
          </div>
          <div id="entryViewContent" class="cm-entry-view"></div>
        </div>
      </div>
    `;
  },

  bindEvents() {
    const newBtn = document.getElementById('btnNewCampaign');
    if (newBtn) {
      newBtn.addEventListener('click', () => this.openNewModal());
    }

    const form = document.getElementById('campaignForm');
    if (form) {
      form.addEventListener('submit', (e) => {
        e.preventDefault();
        this.handleFormSubmit();
      });
    }
  },

  openNewModal() {
    document.getElementById('campaignModalTitle').textContent = 'Create New Campaign';
    document.getElementById('campaignFormSubmit').textContent = 'Create Campaign';
    document.getElementById('editCampaignId').value = '';
    document.getElementById('campaignForm').reset();
    
    this.populateFormSelects();
    document.getElementById('newCampaignModal').style.display = 'flex';
  },

  openEditModal(campaignId) {
    const campaign = this.getCampaignById(campaignId);
    if (!campaign) return;

    document.getElementById('campaignModalTitle').textContent = 'Edit Campaign';
    document.getElementById('campaignFormSubmit').textContent = 'Save Changes';
    document.getElementById('editCampaignId').value = campaignId;
    
    this.populateFormSelects();

    document.getElementById('campaignName').value = campaign.name;
    document.getElementById('campaignWorldSeed').value = campaign.worldSeedId || '';
    document.getElementById('campaignSystem').value = campaign.primarySystemId;
    document.getElementById('campaignTheme').value = campaign.primaryThemeId || '';
    document.getElementById('campaignPreset').value = campaign.defaultPresetId || '';
    document.getElementById('campaignNotes').value = campaign.notes || '';

    const tagPacksSelect = document.getElementById('campaignTagPacks');
    Array.from(tagPacksSelect.options).forEach(opt => {
      opt.selected = campaign.primaryTagPackIds.includes(opt.value);
    });

    document.getElementById('newCampaignModal').style.display = 'flex';
  },

  closeModal() {
    document.getElementById('newCampaignModal').style.display = 'none';
  },

  closeEntryModal() {
    document.getElementById('entryViewModal').style.display = 'none';
  },

  populateFormSelects() {
    const systemSelect = document.getElementById('campaignSystem');
    const themeSelect = document.getElementById('campaignTheme');
    const tagPacksSelect = document.getElementById('campaignTagPacks');
    const presetSelect = document.getElementById('campaignPreset');
    const worldSeedSelect = document.getElementById('campaignWorldSeed');

    if (systemSelect && typeof GMGGenreEngine !== 'undefined') {
      systemSelect.innerHTML = GMGGenreEngine.SYSTEM_IDS.map(id => 
        `<option value="${id}">${this.getSystemDisplayName(id)}</option>`
      ).join('');
    }

    if (themeSelect && typeof GMGGenreEngine !== 'undefined') {
      themeSelect.innerHTML = '<option value="">-- No Theme --</option>' +
        GMGGenreEngine.state.themes.map(t => 
          `<option value="${t.id}">${t.display_name || t.displayName || t.id}</option>`
        ).join('');
    }

    if (tagPacksSelect && typeof GMGGenreEngine !== 'undefined') {
      let options = GMGGenreEngine.state.tagPacks.map(p => 
        `<option value="${p.id}">${p.display_name || p.displayName || p.id}</option>`
      ).join('');
      
      if (typeof WorldSeedLab !== 'undefined') {
        const customPacks = WorldSeedLab.getCustomTagPacksAsTagPacks();
        if (customPacks.length > 0) {
          options += '<optgroup label="Your World Packs">';
          options += customPacks.map(p => 
            `<option value="${p.id}">${p.displayName || p.id}</option>`
          ).join('');
          options += '</optgroup>';
        }
      }
      tagPacksSelect.innerHTML = options;
    }

    if (presetSelect && typeof GMGGenreEngine !== 'undefined') {
      presetSelect.innerHTML = '<option value="">-- No Preset --</option>' +
        GMGGenreEngine.state.presets.map(p => 
          `<option value="${p.id}">${p.display_name || p.displayName || p.id}</option>`
        ).join('');
    }

    if (worldSeedSelect && typeof WorldSeedLab !== 'undefined') {
      worldSeedSelect.innerHTML = '<option value="">-- No World Seed --</option>' +
        WorldSeedLab.state.worldSeeds.map(s => 
          `<option value="${s.id}">${this.escapeHtml(s.name)}</option>`
        ).join('');
    }
  },

  handleFormSubmit() {
    const editId = document.getElementById('editCampaignId').value;
    const name = document.getElementById('campaignName').value.trim();
    const worldSeedId = document.getElementById('campaignWorldSeed').value || null;
    const primarySystemId = document.getElementById('campaignSystem').value;
    const primaryThemeId = document.getElementById('campaignTheme').value || null;
    const primaryTagPackIds = Array.from(document.getElementById('campaignTagPacks').selectedOptions)
      .map(opt => opt.value);
    const defaultPresetId = document.getElementById('campaignPreset').value || null;
    const notes = document.getElementById('campaignNotes').value.trim();

    if (!name) {
      alert('Please enter a campaign name.');
      return;
    }

    if (editId) {
      this.updateCampaign(editId, {
        name,
        worldSeedId,
        primarySystemId,
        primaryThemeId,
        primaryTagPackIds,
        defaultPresetId,
        notes
      });
    } else {
      const campaign = this.addCampaign({
        name,
        worldSeedId,
        primarySystemId,
        primaryThemeId,
        primaryTagPackIds,
        defaultPresetId,
        notes
      });
      this.setActiveCampaign(campaign.id);
    }

    this.closeModal();
    this.renderUI();
  },

  selectCampaign(campaignId) {
    this.setActiveCampaign(campaignId);
    this.renderUI();
  },

  confirmDeleteCampaign(campaignId) {
    const campaign = this.getCampaignById(campaignId);
    if (!campaign) return;
    
    if (confirm(`Are you sure you want to delete "${campaign.name}"? This will also delete all session history for this campaign.`)) {
      this.deleteCampaign(campaignId);
      this.renderUI();
    }
  },

  confirmDeleteEntry(entryId) {
    if (confirm('Delete this entry from session history?')) {
      this.deleteSessionEntry(entryId);
      this.renderUI();
    }
  },

  confirmClearHistory(campaignId) {
    if (confirm('Clear all session history for this campaign? This cannot be undone.')) {
      this.clearSessionEntriesForCampaign(campaignId);
      this.renderUI();
    }
  },

  togglePin(entryId) {
    this.togglePinEntry(entryId);
    this.renderUI();
  },

  viewEntry(entryId) {
    const entry = this.state.sessionEntries.find(e => e.id === entryId);
    if (!entry) return;

    document.getElementById('entryViewTitle').textContent = 
      `${this.getEntryTypeIcon(entry.type)} ${entry.label}`;
    
    let content = `
      <div class="cm-entry-details">
        <div class="cm-entry-meta-full">
          <p><strong>Type:</strong> ${entry.type}</p>
          <p><strong>Generated:</strong> ${this.formatDate(entry.timestamp)} at ${this.formatTime(entry.timestamp)}</p>
          <p><strong>System:</strong> ${this.getSystemDisplayName(entry.systemId)}</p>
          ${entry.themeId ? `<p><strong>Theme:</strong> ${this.getThemeDisplayName(entry.themeId)}</p>` : ''}
          ${entry.sessionLabel ? `<p><strong>Session:</strong> ${this.escapeHtml(entry.sessionLabel)}</p>` : ''}
          ${entry.generatorName ? `<p><strong>Generator:</strong> ${entry.generatorName}</p>` : ''}
        </div>
        
        <div class="cm-gm-notes-section">
          <h4>📝 GM Notes</h4>
          <textarea id="entryGmNotes" class="cm-gm-notes-input" 
                    placeholder="Add your personal notes about this entry..."
                    data-entry-id="${entry.id}">${this.escapeHtml(entry.gmNotes || '')}</textarea>
          <button class="btn btn-sm btn-primary" onclick="CampaignManager.saveGmNotes('${entry.id}')">
            Save Notes
          </button>
        </div>

        <hr>
        <div class="cm-entry-result">
          <h4>Generated Content</h4>
          <pre>${JSON.stringify(entry.result, null, 2)}</pre>
        </div>
        
        <div class="cm-entry-export-actions">
          <button class="btn btn-secondary" onclick="CampaignManager.copyEntryAsMarkdown('${entry.id}')">
            📋 Copy as Markdown
          </button>
          <button class="btn btn-secondary" onclick="CampaignManager.openEntryPrintView('${entry.id}')">
            🖨️ Open Print View
          </button>
        </div>
      </div>
    `;
    
    document.getElementById('entryViewContent').innerHTML = content;
    document.getElementById('entryViewModal').style.display = 'flex';
  },

  setTypeFilter(type) {
    this.state.historyFilter.type = type || null;
    this.renderUI();
  },

  setPinnedOnlyFilter(checked) {
    this.state.historyFilter.pinnedOnly = checked;
    this.renderUI();
  },

  saveGmNotes(entryId) {
    const textarea = document.getElementById('entryGmNotes');
    if (!textarea) return;
    const notes = textarea.value.trim();
    this.updateSessionEntry(entryId, { gmNotes: notes });
    alert('GM Notes saved!');
  },

  renderNewGameWizardModal() {
    return `
      <div id="newGameWizardModal" class="cm-modal" style="display:none;">
        <div class="cm-modal-content cm-modal-large">
          <div class="cm-modal-header">
            <h3>🎲 New Game Wizard</h3>
            <button class="cm-close-btn" onclick="CampaignManager.closeWizard()">&times;</button>
          </div>
          <div id="wizardContent">
            ${this.renderWizardStep1()}
          </div>
        </div>
      </div>
    `;
  },

  wizardState: {
    step: 1,
    selectedPreset: null,
    gameName: '',
    systemId: 'DND5E',
    themeId: null,
    tagPackIds: []
  },

  openNewGameWizard() {
    this.wizardState = {
      step: 1,
      selectedPreset: null,
      gameName: '',
      systemId: 'DND5E',
      themeId: null,
      tagPackIds: []
    };
    document.getElementById('newGameWizardModal').style.display = 'flex';
    document.getElementById('wizardContent').innerHTML = this.renderWizardStep1();
  },

  closeWizard() {
    document.getElementById('newGameWizardModal').style.display = 'none';
  },

  renderWizardStep1() {
    return `
      <div class="wizard-step">
        <div class="wizard-step-header">
          <span class="wizard-step-number">Step 1 of 3</span>
          <h4>Pick Your Vibe</h4>
          <p>Choose a preset that matches the feel of your game.</p>
        </div>
        <div class="wizard-presets-grid">
          ${this.NEW_GAME_PRESETS.map(preset => `
            <div class="wizard-preset-card ${this.wizardState.selectedPreset?.id === preset.id ? 'selected' : ''}" 
                 onclick="CampaignManager.selectWizardPreset('${preset.id}')">
              <div class="wizard-preset-label">${preset.label}</div>
              <div class="wizard-preset-desc">${preset.description}</div>
              <div class="wizard-preset-tags">
                <span class="wizard-tag system">${this.getSystemDisplayName(preset.suggestedSystemId)}</span>
                <span class="wizard-tag theme">${this.getThemeDisplayName(preset.suggestedThemeId)}</span>
              </div>
            </div>
          `).join('')}
        </div>
        <div class="wizard-actions">
          <button class="btn btn-secondary" onclick="CampaignManager.closeWizard()">Cancel</button>
          <button class="btn btn-primary" onclick="CampaignManager.wizardNextStep()" 
                  ${!this.wizardState.selectedPreset ? 'disabled' : ''}>
            Next: Customize
          </button>
        </div>
      </div>
    `;
  },

  selectWizardPreset(presetId) {
    const preset = this.NEW_GAME_PRESETS.find(p => p.id === presetId);
    if (preset) {
      this.wizardState.selectedPreset = preset;
      this.wizardState.systemId = preset.suggestedSystemId;
      this.wizardState.themeId = preset.suggestedThemeId;
      this.wizardState.tagPackIds = [...preset.suggestedTagPackIds];
      this.wizardState.gameName = preset.label + ' Campaign';
      document.getElementById('wizardContent').innerHTML = this.renderWizardStep1();
    }
  },

  renderWizardStep2() {
    const preset = this.wizardState.selectedPreset;
    return `
      <div class="wizard-step">
        <div class="wizard-step-header">
          <span class="wizard-step-number">Step 2 of 3</span>
          <h4>Customize Your Game</h4>
          <p>Tweak the settings or keep the defaults.</p>
        </div>
        <div class="wizard-form">
          <div class="cm-form-group">
            <label for="wizardGameName">Game Name</label>
            <input type="text" id="wizardGameName" value="${this.escapeHtml(this.wizardState.gameName)}" 
                   onchange="CampaignManager.wizardState.gameName = this.value">
          </div>
          <div class="cm-form-group">
            <label for="wizardSystem">Game System</label>
            <select id="wizardSystem" onchange="CampaignManager.wizardState.systemId = this.value">
              ${typeof GMGGenreEngine !== 'undefined' ? GMGGenreEngine.SYSTEM_IDS.map(id => `
                <option value="${id}" ${this.wizardState.systemId === id ? 'selected' : ''}>
                  ${this.getSystemDisplayName(id)}
                </option>
              `).join('') : `<option value="${this.wizardState.systemId}">${this.getSystemDisplayName(this.wizardState.systemId)}</option>`}
            </select>
          </div>
          <div class="cm-form-group">
            <label for="wizardTheme">Theme</label>
            <select id="wizardTheme" onchange="CampaignManager.wizardState.themeId = this.value">
              ${typeof GMGGenreEngine !== 'undefined' ? GMGGenreEngine.state.themes.map(t => `
                <option value="${t.id}" ${this.wizardState.themeId === t.id ? 'selected' : ''}>
                  ${t.display_name || t.displayName || t.id}
                </option>
              `).join('') : `<option value="${this.wizardState.themeId}">${this.getThemeDisplayName(this.wizardState.themeId)}</option>`}
            </select>
          </div>
          <div class="cm-form-group">
            <label>Tag Packs</label>
            <div class="wizard-tagpacks-list">
              ${this.wizardState.tagPackIds.map(tp => `
                <span class="wizard-tagpack-badge">${tp}</span>
              `).join('')}
            </div>
            <small>Based on your preset selection</small>
          </div>
        </div>
        <div class="wizard-actions">
          <button class="btn btn-secondary" onclick="CampaignManager.wizardPrevStep()">Back</button>
          <button class="btn btn-primary" onclick="CampaignManager.wizardNextStep()">
            Next: Generate Content
          </button>
        </div>
      </div>
    `;
  },

  renderWizardStep3() {
    return `
      <div class="wizard-step">
        <div class="wizard-step-header">
          <span class="wizard-step-number">Step 3 of 3</span>
          <h4>Ready to Create!</h4>
          <p>We'll set up your world, campaign, and generate starter content.</p>
        </div>
        <div class="wizard-summary">
          <div class="wizard-summary-item">
            <span class="wizard-summary-label">Game Name:</span>
            <span class="wizard-summary-value">${this.escapeHtml(this.wizardState.gameName)}</span>
          </div>
          <div class="wizard-summary-item">
            <span class="wizard-summary-label">System:</span>
            <span class="wizard-summary-value">${this.getSystemDisplayName(this.wizardState.systemId)}</span>
          </div>
          <div class="wizard-summary-item">
            <span class="wizard-summary-label">Theme:</span>
            <span class="wizard-summary-value">${this.getThemeDisplayName(this.wizardState.themeId)}</span>
          </div>
        </div>
        <div class="wizard-what-creates">
          <h5>This wizard will create:</h5>
          <ul>
            <li>A new World Seed for your setting</li>
            <li>A Campaign linked to that world</li>
            <li>Set it as your active campaign</li>
            <li>Start "Session 1" for you</li>
          </ul>
        </div>
        <div class="wizard-actions">
          <button class="btn btn-secondary" onclick="CampaignManager.wizardPrevStep()">Back</button>
          <button class="btn btn-primary btn-lg" onclick="CampaignManager.executeWizard()">
            🎲 Create My Game!
          </button>
        </div>
      </div>
    `;
  },

  wizardNextStep() {
    if (this.wizardState.step === 1 && !this.wizardState.selectedPreset) {
      alert('Please select a preset first.');
      return;
    }
    this.wizardState.step++;
    const renderFn = this.wizardState.step === 2 ? this.renderWizardStep2() : this.renderWizardStep3();
    document.getElementById('wizardContent').innerHTML = renderFn;
    
    // Set select values after rendering (template selected attributes don't always work)
    if (this.wizardState.step === 2) {
      setTimeout(() => {
        const systemSelect = document.getElementById('wizardSystem');
        const themeSelect = document.getElementById('wizardTheme');
        if (systemSelect && this.wizardState.systemId) {
          systemSelect.value = this.wizardState.systemId;
        }
        if (themeSelect && this.wizardState.themeId) {
          themeSelect.value = this.wizardState.themeId;
        }
      }, 0);
    }
  },

  wizardPrevStep() {
    this.wizardState.step--;
    const renderFn = this.wizardState.step === 1 ? this.renderWizardStep1() : this.renderWizardStep2();
    document.getElementById('wizardContent').innerHTML = renderFn;
    
    // Set select values after rendering (template selected attributes don't always work)
    if (this.wizardState.step === 2) {
      setTimeout(() => {
        const systemSelect = document.getElementById('wizardSystem');
        const themeSelect = document.getElementById('wizardTheme');
        if (systemSelect && this.wizardState.systemId) {
          systemSelect.value = this.wizardState.systemId;
        }
        if (themeSelect && this.wizardState.themeId) {
          themeSelect.value = this.wizardState.themeId;
        }
      }, 0);
    }
  },

  executeWizard() {
    const gameName = this.wizardState.gameName || 'New Campaign';
    const systemId = this.wizardState.systemId;
    const themeId = this.wizardState.themeId;
    const tagPackIds = this.wizardState.tagPackIds;
    const preset = this.wizardState.selectedPreset;

    const worldSeedId = this.generateId('seed');
    if (typeof WorldSeedLab !== 'undefined') {
      const worldSeed = {
        id: worldSeedId,
        name: gameName + ' World',
        summary: preset ? preset.description : 'A new world awaits...',
        themes: themeId ? [themeId] : [],
        systemHints: [systemId],
        notes: 'Created via New Game Wizard',
        createdAt: new Date().toISOString()
      };
      WorldSeedLab.state.worldSeeds.push(worldSeed);
      WorldSeedLab.saveToStorage();
      console.log('[Wizard] Created World Seed:', worldSeed.name);
    }

    const campaign = this.addCampaign({
      name: gameName,
      worldSeedId: worldSeedId,
      primarySystemId: systemId,
      primaryThemeId: themeId,
      primaryTagPackIds: tagPackIds,
      defaultPresetId: preset?.id || null,
      notes: `Created via New Game Wizard: ${preset?.label || 'Custom'}`
    });

    this.setActiveCampaign(campaign.id);
    this.setCurrentSessionLabel('Session 1');

    this.closeWizard();
    this.renderUI();

    alert(`Your game "${gameName}" is ready! You can now use the Quick Actions to generate NPCs, quests, and more.`);
    console.log('[Wizard] Campaign created:', campaign.name);
  }
};

if (typeof window !== 'undefined') {
  window.CampaignManager = CampaignManager;
}
