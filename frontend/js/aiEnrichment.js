/**
 * AI Enrichment Module
 * Provides AI-powered content enrichment for generated content in GameMasters.guru
 * Uses campaign and world context to enhance NPCs, quests, encounters, locations, items, and creatures.
 * 
 * IMPORTANT: AI enrichment ONLY fills ai*Details fields - it NEVER modifies core generator data.
 * The AI layer provides ADDITIONAL context without overwriting name, summary, tags, or stats.
 */

const GMGAiEnrichment = (function() {
  'use strict';

  const STORAGE_KEY = 'GMG_AI_SETTINGS';

  const AI_STATUS = {
    IDLE: 'idle',
    ENHANCING: 'enhancing',
    ENHANCED: 'enhanced',
    ERROR: 'error'
  };

  const DEFAULT_SETTINGS = {
    enabled: true,
    autoEnrich: true,
    showRefineActions: true
  };

  const PROTECTED_FIELDS = new Set([
    'name', 'title', 'summary', 'description', 'stats', 'tags',
    'systemBlock', 'flavor', 'extra', 'id', 'generatorType',
    'role', 'personality', 'appearance', 'hook', 'objective',
    'situation', 'foes', 'nonCombatOptions', 'difficulty',
    'features', 'dangers', 'secrets', 'inhabitants', 'atmosphere'
  ]);

  const REFINE_ACTIONS = {
    NPC: [
      { id: 'more_tragic', label: 'Make more tragic', instruction: 'Make this NPC feel more tragic without changing their core role. Add elements of loss, sacrifice, or bittersweet emotion.' },
      { id: 'more_funny', label: 'Make funnier', instruction: 'Add more humor and levity to this NPC. Include amusing quirks, comedic mannerisms, or witty personality traits.' },
      { id: 'more_dangerous', label: 'Make more dangerous', instruction: 'Increase the threat this NPC poses. Add more menacing elements, hidden capabilities, or deadly intentions.' },
      { id: 'add_twist', label: 'Add a twist', instruction: 'Include an unexpected secret or revelation about this NPC that subverts expectations while remaining consistent.' },
      { id: 'more_mysterious', label: 'Make more mysterious', instruction: 'Add layers of mystery and intrigue. Include unanswered questions, hidden motives, and enigmatic details.' }
    ],
    QUEST: [
      { id: 'raise_stakes', label: 'Raise the stakes', instruction: 'Increase what\'s at risk. Make failure more consequential and success more meaningful.' },
      { id: 'add_twist', label: 'Add a twist', instruction: 'Include an unexpected twist or revelation that subverts expectations while remaining consistent with the quest.' },
      { id: 'more_personal', label: 'Make more personal', instruction: 'Add personal stakes and emotional connections. Make it feel more intimate and character-driven.' },
      { id: 'increase_tension', label: 'Increase tension', instruction: 'Heighten the dramatic tension. Add time pressure, competing interests, or moral dilemmas.' }
    ],
    ENCOUNTER: [
      { id: 'increase_tension', label: 'Increase tension', instruction: 'Heighten the dramatic tension. Add environmental hazards, time pressure, or escalating threats.' },
      { id: 'add_noncombat', label: 'Add non-combat options', instruction: 'Include additional ways to resolve this without fighting. Add diplomatic, stealth, or creative solutions.' },
      { id: 'more_dangerous', label: 'Make more dangerous', instruction: 'Increase the danger and threat level. Add more perilous elements or deadlier challenges.' }
    ],
    LOCATION: [
      { id: 'more_mysterious', label: 'Make more mysterious', instruction: 'Add layers of mystery and intrigue. Include hidden areas, unanswered questions, and enigmatic details.' },
      { id: 'more_dangerous', label: 'Make more dangerous', instruction: 'Increase the danger. Add environmental hazards, hostile elements, or lurking threats.' },
      { id: 'more_ancient', label: 'Make more ancient', instruction: 'Emphasize age and history. Add references to forgotten times, ancient powers, and long-lost secrets.' }
    ],
    ITEM: [
      { id: 'more_mysterious', label: 'Make more mysterious', instruction: 'Add mystery to this item. Include unknown origins, cryptic inscriptions, or enigmatic properties.' },
      { id: 'more_ancient', label: 'Make more ancient', instruction: 'Emphasize age and history. Add references to legendary wielders, forgotten empires, or cosmic origins.' },
      { id: 'add_quirk', label: 'Add a quirk', instruction: 'Give this item a unique personality or unusual behavior that makes it memorable.' }
    ],
    CREATURE: [
      { id: 'more_dangerous', label: 'Make more dangerous', instruction: 'Increase the threat level. Add deadlier capabilities, cunning tactics, or terrifying aspects.' },
      { id: 'more_mysterious', label: 'Make more mysterious', instruction: 'Add mystery to this creature. Include unknown origins, strange behaviors, or legendary status.' },
      { id: 'more_ancient', label: 'Make more ancient', instruction: 'Emphasize age and primal power. Connect it to ancient times, primordial forces, or forgotten eras.' }
    ]
  };

  const CONTENT_TYPE_MAP = {
    'NPC': 'npc',
    'QUEST': 'quest',
    'ENCOUNTER': 'encounter',
    'LOCATION': 'location',
    'DUNGEON': 'location',
    'ITEM': 'item',
    'LOOT': 'item',
    'CREATURE': 'creature',
    'FACTION': 'npc',
    'SHOP': 'location',
    'TAVERN': 'location'
  };

  let settings = { ...DEFAULT_SETTINGS };
  let listeners = [];

  function init() {
    loadSettings();
    console.log('[AiEnrichment] Initialized:', { settings });
  }

  function loadSettings() {
    try {
      const stored = localStorage.getItem(STORAGE_KEY);
      if (stored) {
        settings = { ...DEFAULT_SETTINGS, ...JSON.parse(stored) };
      }
    } catch (e) {
      console.warn('[AiEnrichment] Failed to load settings:', e);
    }
  }

  function saveSettings() {
    try {
      localStorage.setItem(STORAGE_KEY, JSON.stringify(settings));
      notifyListeners('settingsChanged', settings);
    } catch (e) {
      console.warn('[AiEnrichment] Failed to save settings:', e);
    }
  }

  function getSettings() {
    return { ...settings };
  }

  function updateSettings(newSettings) {
    settings = { ...settings, ...newSettings };
    saveSettings();
  }

  function isEnabled() {
    return settings.enabled;
  }

  function isAutoEnrichEnabled() {
    return settings.enabled && settings.autoEnrich;
  }

  function shouldShowRefineActions() {
    return settings.enabled && settings.showRefineActions;
  }

  function addListener(callback) {
    listeners.push(callback);
    return () => {
      listeners = listeners.filter(l => l !== callback);
    };
  }

  function notifyListeners(event, data) {
    listeners.forEach(l => {
      try {
        l(event, data);
      } catch (e) {
        console.error('[AiEnrichment] Listener error:', e);
      }
    });
  }

  function getApiEndpoint(contentType) {
    const mapped = CONTENT_TYPE_MAP[contentType] || contentType.toLowerCase();
    return `/api/ai/enrich/${mapped}`;
  }

  function buildContext() {
    const context = {
      campaign: null,
      worldSeed: null,
      pinnedEntries: []
    };

    if (typeof GMGCampaignManager !== 'undefined') {
      const activeCampaign = GMGCampaignManager.getActiveCampaign();
      if (activeCampaign) {
        context.campaign = {
          id: activeCampaign.id,
          name: activeCampaign.name,
          primarySystemId: activeCampaign.primarySystemId,
          primaryThemeId: activeCampaign.primaryThemeId,
          notes: activeCampaign.notes
        };

        const entries = GMGCampaignManager.getEntriesForCampaign(activeCampaign.id);
        context.pinnedEntries = entries
          .filter(e => e.pinned)
          .slice(0, 5)
          .map(e => ({
            id: e.id,
            type: e.type,
            label: e.label,
            result: e.result
          }));
      }
    }

    if (typeof GMGWorldSeedLab !== 'undefined' && context.campaign?.worldSeedId) {
      const state = GMGWorldSeedLab.getState();
      const worldSeed = state.worldSeeds.find(ws => ws.id === context.campaign.worldSeedId);
      if (worldSeed) {
        context.worldSeed = {
          id: worldSeed.id,
          name: worldSeed.name,
          summary: worldSeed.summary,
          themes: worldSeed.themes,
          notes: worldSeed.notes
        };
      }
    }

    return context;
  }

  async function enrichContent(contentType, generatorResult, refineInstruction = null) {
    if (!isEnabled()) {
      console.log('[AiEnrichment] AI is disabled, skipping enrichment');
      return { success: false, error: 'AI enrichment is disabled' };
    }

    const endpoint = getApiEndpoint(contentType);
    const context = buildContext();

    const requestBody = {
      generatorResult,
      campaign: context.campaign,
      worldSeed: context.worldSeed,
      pinnedEntries: context.pinnedEntries,
      refineInstruction
    };

    try {
      console.log('[AiEnrichment] Enriching content:', { contentType, endpoint });
      
      const response = await fetch(endpoint, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(requestBody)
      });

      if (!response.ok) {
        throw new Error(`HTTP ${response.status}: ${response.statusText}`);
      }

      const data = await response.json();
      
      if (data.success && data.aiDetails) {
        console.log('[AiEnrichment] Enrichment successful:', data.aiDetails);
        notifyListeners('enrichmentComplete', { contentType, aiDetails: data.aiDetails });
        return { success: true, aiDetails: data.aiDetails };
      } else {
        console.warn('[AiEnrichment] Enrichment returned no data:', data.error);
        return { success: false, error: data.error || 'No AI details returned' };
      }

    } catch (error) {
      console.error('[AiEnrichment] Enrichment failed:', error);
      notifyListeners('enrichmentError', { contentType, error: error.message });
      return { success: false, error: error.message };
    }
  }

  async function enrichNpc(generatorResult, refineInstruction = null) {
    return enrichContent('NPC', generatorResult, refineInstruction);
  }

  async function enrichQuest(generatorResult, refineInstruction = null) {
    return enrichContent('QUEST', generatorResult, refineInstruction);
  }

  async function enrichEncounter(generatorResult, refineInstruction = null) {
    return enrichContent('ENCOUNTER', generatorResult, refineInstruction);
  }

  async function enrichLocation(generatorResult, refineInstruction = null) {
    return enrichContent('LOCATION', generatorResult, refineInstruction);
  }

  async function enrichItem(generatorResult, refineInstruction = null) {
    return enrichContent('ITEM', generatorResult, refineInstruction);
  }

  async function enrichCreature(generatorResult, refineInstruction = null) {
    return enrichContent('CREATURE', generatorResult, refineInstruction);
  }

  function getRefineActions(contentType) {
    const type = contentType.toUpperCase();
    return REFINE_ACTIONS[type] || [];
  }

  function getAiDetailKey(contentType) {
    const type = contentType.toUpperCase();
    const keyMap = {
      'NPC': 'aiNpcDetails',
      'QUEST': 'aiQuestDetails',
      'ENCOUNTER': 'aiEncounterDetails',
      'LOCATION': 'aiLocationDetails',
      'DUNGEON': 'aiLocationDetails',
      'ITEM': 'aiItemDetails',
      'LOOT': 'aiItemDetails',
      'CREATURE': 'aiCreatureDetails',
      'FACTION': 'aiNpcDetails',
      'SHOP': 'aiLocationDetails',
      'TAVERN': 'aiLocationDetails'
    };
    return keyMap[type] || null;
  }

  function hasAiDetails(result, contentType) {
    const key = getAiDetailKey(contentType);
    return key && result && result[key];
  }

  function getAiDetails(result, contentType) {
    const key = getAiDetailKey(contentType);
    return key && result ? result[key] : null;
  }

  function mergeAiDetails(result, contentType, aiDetails) {
    const key = getAiDetailKey(contentType);
    if (!key) return result;

    const currentRevision = result.aiEnrichmentMeta?.revisionCount || 0;

    return {
      ...result,
      [key]: aiDetails,
      aiEnrichmentMeta: {
        status: AI_STATUS.ENHANCED,
        enrichedAt: new Date().toISOString(),
        revisionCount: currentRevision + 1
      }
    };
  }

  function setAiStatus(result, status, errorMessage = null) {
    return {
      ...result,
      aiEnrichmentMeta: {
        ...result.aiEnrichmentMeta,
        status: status,
        errorMessage: errorMessage,
        lastUpdate: new Date().toISOString()
      }
    };
  }

  function getAiStatus(result) {
    return result?.aiEnrichmentMeta?.status || AI_STATUS.IDLE;
  }

  function isEnhancing(result) {
    return getAiStatus(result) === AI_STATUS.ENHANCING;
  }

  function isEnhanced(result) {
    return getAiStatus(result) === AI_STATUS.ENHANCED;
  }

  function hasError(result) {
    return getAiStatus(result) === AI_STATUS.ERROR;
  }

  function renderAiDetailsHtml(aiDetails, contentType) {
    if (!aiDetails) return '';

    const type = contentType.toUpperCase();
    let html = '<div class="ai-details-container">';

    switch (type) {
      case 'NPC':
        html += renderNpcDetails(aiDetails);
        break;
      case 'QUEST':
        html += renderQuestDetails(aiDetails);
        break;
      case 'ENCOUNTER':
        html += renderEncounterDetails(aiDetails);
        break;
      case 'LOCATION':
      case 'DUNGEON':
      case 'SHOP':
      case 'TAVERN':
        html += renderLocationDetails(aiDetails);
        break;
      case 'ITEM':
      case 'LOOT':
        html += renderItemDetails(aiDetails);
        break;
      case 'CREATURE':
        html += renderCreatureDetails(aiDetails);
        break;
      default:
        html += renderGenericDetails(aiDetails);
    }

    html += '</div>';
    return html;
  }

  function renderNpcDetails(details) {
    let html = '<div class="ai-section-npc">';
    if (details.role) html += `<div class="ai-field"><span class="ai-label">Role:</span> ${escapeHtml(details.role)}</div>`;
    if (details.personality) html += `<div class="ai-field"><span class="ai-label">Personality:</span> ${escapeHtml(details.personality)}</div>`;
    if (details.appearance) html += `<div class="ai-field"><span class="ai-label">Appearance:</span> ${escapeHtml(details.appearance)}</div>`;
    if (details.motivation) html += `<div class="ai-field"><span class="ai-label">Motivation:</span> ${escapeHtml(details.motivation)}</div>`;
    if (details.secret) html += `<div class="ai-field ai-secret"><span class="ai-label">Secret:</span> ${escapeHtml(details.secret)}</div>`;
    if (details.voiceHint) html += `<div class="ai-field"><span class="ai-label">Voice Hint:</span> ${escapeHtml(details.voiceHint)}</div>`;
    if (details.relationships && details.relationships.length > 0) {
      html += '<div class="ai-field"><span class="ai-label">Relationships:</span><ul class="ai-list">';
      details.relationships.forEach(r => { html += `<li>${escapeHtml(r)}</li>`; });
      html += '</ul></div>';
    }
    html += '</div>';
    return html;
  }

  function renderQuestDetails(details) {
    let html = '<div class="ai-section-quest">';
    if (details.hook) html += `<div class="ai-field"><span class="ai-label">Hook:</span> ${escapeHtml(details.hook)}</div>`;
    if (details.objective) html += `<div class="ai-field"><span class="ai-label">Objective:</span> ${escapeHtml(details.objective)}</div>`;
    if (details.complication) html += `<div class="ai-field"><span class="ai-label">Complication:</span> ${escapeHtml(details.complication)}</div>`;
    if (details.twist) html += `<div class="ai-field ai-secret"><span class="ai-label">Twist:</span> ${escapeHtml(details.twist)}</div>`;
    if (details.rewards && details.rewards.length > 0) {
      html += '<div class="ai-field"><span class="ai-label">Rewards:</span><ul class="ai-list">';
      details.rewards.forEach(r => { html += `<li>${escapeHtml(r)}</li>`; });
      html += '</ul></div>';
    }
    if (details.followUps && details.followUps.length > 0) {
      html += '<div class="ai-field"><span class="ai-label">Follow-ups:</span><ul class="ai-list">';
      details.followUps.forEach(f => { html += `<li>${escapeHtml(f)}</li>`; });
      html += '</ul></div>';
    }
    html += '</div>';
    return html;
  }

  function renderEncounterDetails(details) {
    let html = '<div class="ai-section-encounter">';
    if (details.situation) html += `<div class="ai-field"><span class="ai-label">Situation:</span> ${escapeHtml(details.situation)}</div>`;
    if (details.stakes) html += `<div class="ai-field"><span class="ai-label">Stakes:</span> ${escapeHtml(details.stakes)}</div>`;
    if (details.environment) html += `<div class="ai-field"><span class="ai-label">Environment:</span> ${escapeHtml(details.environment)}</div>`;
    if (details.foePlan) html += `<div class="ai-field"><span class="ai-label">Foe's Plan:</span> ${escapeHtml(details.foePlan)}</div>`;
    if (details.escalation) html += `<div class="ai-field"><span class="ai-label">Escalation:</span> ${escapeHtml(details.escalation)}</div>`;
    if (details.nonCombatOptions && details.nonCombatOptions.length > 0) {
      html += '<div class="ai-field"><span class="ai-label">Non-Combat Options:</span><ul class="ai-list">';
      details.nonCombatOptions.forEach(o => { html += `<li>${escapeHtml(o)}</li>`; });
      html += '</ul></div>';
    }
    html += '</div>';
    return html;
  }

  function renderLocationDetails(details) {
    let html = '<div class="ai-section-location">';
    if (details.overview) html += `<div class="ai-field"><span class="ai-label">Overview:</span> ${escapeHtml(details.overview)}</div>`;
    if (details.sensoryDetails && details.sensoryDetails.length > 0) {
      html += '<div class="ai-field"><span class="ai-label">Sensory Details:</span><ul class="ai-list">';
      details.sensoryDetails.forEach(s => { html += `<li>${escapeHtml(s)}</li>`; });
      html += '</ul></div>';
    }
    if (details.notableFeatures && details.notableFeatures.length > 0) {
      html += '<div class="ai-field"><span class="ai-label">Notable Features:</span><ul class="ai-list">';
      details.notableFeatures.forEach(f => { html += `<li>${escapeHtml(f)}</li>`; });
      html += '</ul></div>';
    }
    if (details.inhabitants && details.inhabitants.length > 0) {
      html += '<div class="ai-field"><span class="ai-label">Inhabitants:</span><ul class="ai-list">';
      details.inhabitants.forEach(i => { html += `<li>${escapeHtml(i)}</li>`; });
      html += '</ul></div>';
    }
    if (details.secrets && details.secrets.length > 0) {
      html += '<div class="ai-field ai-secret"><span class="ai-label">Secrets:</span><ul class="ai-list">';
      details.secrets.forEach(s => { html += `<li>${escapeHtml(s)}</li>`; });
      html += '</ul></div>';
    }
    html += '</div>';
    return html;
  }

  function renderItemDetails(details) {
    let html = '<div class="ai-section-item">';
    if (details.origin) html += `<div class="ai-field"><span class="ai-label">Origin:</span> ${escapeHtml(details.origin)}</div>`;
    if (details.appearance) html += `<div class="ai-field"><span class="ai-label">Appearance:</span> ${escapeHtml(details.appearance)}</div>`;
    if (details.powers) html += `<div class="ai-field"><span class="ai-label">Powers:</span> ${escapeHtml(details.powers)}</div>`;
    if (details.history) html += `<div class="ai-field"><span class="ai-label">History:</span> ${escapeHtml(details.history)}</div>`;
    if (details.quirk) html += `<div class="ai-field"><span class="ai-label">Quirk:</span> ${escapeHtml(details.quirk)}</div>`;
    if (details.rumors && details.rumors.length > 0) {
      html += '<div class="ai-field"><span class="ai-label">Rumors:</span><ul class="ai-list">';
      details.rumors.forEach(r => { html += `<li>${escapeHtml(r)}</li>`; });
      html += '</ul></div>';
    }
    html += '</div>';
    return html;
  }

  function renderCreatureDetails(details) {
    let html = '<div class="ai-section-creature">';
    if (details.behavior) html += `<div class="ai-field"><span class="ai-label">Behavior:</span> ${escapeHtml(details.behavior)}</div>`;
    if (details.habitat) html += `<div class="ai-field"><span class="ai-label">Habitat:</span> ${escapeHtml(details.habitat)}</div>`;
    if (details.tactics) html += `<div class="ai-field"><span class="ai-label">Tactics:</span> ${escapeHtml(details.tactics)}</div>`;
    if (details.weaknesses) html += `<div class="ai-field"><span class="ai-label">Weaknesses:</span> ${escapeHtml(details.weaknesses)}</div>`;
    if (details.roleplayHints) html += `<div class="ai-field"><span class="ai-label">Roleplay Hints:</span> ${escapeHtml(details.roleplayHints)}</div>`;
    if (details.legends && details.legends.length > 0) {
      html += '<div class="ai-field"><span class="ai-label">Legends:</span><ul class="ai-list">';
      details.legends.forEach(l => { html += `<li>${escapeHtml(l)}</li>`; });
      html += '</ul></div>';
    }
    html += '</div>';
    return html;
  }

  function renderGenericDetails(details) {
    let html = '<div class="ai-section-generic">';
    Object.entries(details).forEach(([key, value]) => {
      if (Array.isArray(value)) {
        html += `<div class="ai-field"><span class="ai-label">${escapeHtml(formatLabel(key))}:</span><ul class="ai-list">`;
        value.forEach(v => { html += `<li>${escapeHtml(String(v))}</li>`; });
        html += '</ul></div>';
      } else if (value) {
        html += `<div class="ai-field"><span class="ai-label">${escapeHtml(formatLabel(key))}:</span> ${escapeHtml(String(value))}</div>`;
      }
    });
    html += '</div>';
    return html;
  }

  function formatLabel(camelCase) {
    return camelCase.replace(/([A-Z])/g, ' $1').replace(/^./, s => s.toUpperCase());
  }

  function escapeHtml(text) {
    const div = document.createElement('div');
    div.textContent = text;
    return div.innerHTML;
  }

  function renderRefineActionsHtml(contentType, entryId) {
    if (!shouldShowRefineActions()) return '';

    const actions = getRefineActions(contentType);
    if (actions.length === 0) return '';

    let html = '<div class="ai-refine-actions">';
    html += '<div class="ai-refine-label">Refine with AI:</div>';
    html += '<div class="ai-refine-buttons">';
    actions.forEach(action => {
      html += `<button class="ai-refine-btn" data-action-id="${action.id}" data-entry-id="${entryId}" data-content-type="${contentType}" title="${escapeHtml(action.instruction)}">${escapeHtml(action.label)}</button>`;
    });
    html += '</div></div>';
    return html;
  }

  function renderEnrichButtonHtml(contentType, entryId) {
    if (!isEnabled()) return '';

    return `<button class="ai-enrich-btn" data-entry-id="${entryId}" data-content-type="${contentType}">Enrich with AI</button>`;
  }

  function renderEnrichingIndicator() {
    return '<div class="ai-enriching-indicator"><span class="ai-spinner"></span> Enhancing with AI...</div>';
  }

  function renderEnrichedBadge() {
    return '<span class="ai-enriched-badge">AI Enhanced</span>';
  }

  function renderErrorIndicator(errorMessage) {
    return `<div class="ai-error-indicator">
      <span class="ai-error-icon">!</span> 
      <span class="ai-error-text">${errorMessage || 'AI enhancement failed'}</span>
      <button class="ai-retry-btn">Retry</button>
    </div>`;
  }

  function renderStatusIndicator(result, contentType, entryId) {
    const status = getAiStatus(result);
    
    switch (status) {
      case AI_STATUS.ENHANCING:
        return renderEnrichingIndicator();
      case AI_STATUS.ENHANCED:
        return renderEnrichedBadge();
      case AI_STATUS.ERROR:
        const errorMsg = result?.aiEnrichmentMeta?.errorMessage;
        return renderErrorIndicator(errorMsg);
      case AI_STATUS.IDLE:
      default:
        return hasAiDetails(result, contentType) ? renderEnrichedBadge() : '';
    }
  }

  function renderSettingsPanel() {
    const s = getSettings();
    return `
      <div class="ai-settings-panel">
        <div class="ai-settings-title">AI Enhancement Settings</div>
        <div class="ai-setting-row">
          <div>
            <div class="ai-setting-label">Enable AI Enhancement</div>
            <div class="ai-setting-description">Add AI-generated details to your content</div>
          </div>
          <div class="ai-toggle ${s.enabled ? 'active' : ''}" 
               data-setting="enabled"
               onclick="GMGAiEnrichment.toggleSetting('enabled')"></div>
        </div>
        <div class="ai-setting-row">
          <div>
            <div class="ai-setting-label">Auto-Enrich New Content</div>
            <div class="ai-setting-description">Automatically enhance newly generated content</div>
          </div>
          <div class="ai-toggle ${s.autoEnrich ? 'active' : ''}" 
               data-setting="autoEnrich"
               onclick="GMGAiEnrichment.toggleSetting('autoEnrich')"></div>
        </div>
        <div class="ai-setting-row">
          <div>
            <div class="ai-setting-label">Show Refine Actions</div>
            <div class="ai-setting-description">Display "Refine with AI" buttons on enhanced content</div>
          </div>
          <div class="ai-toggle ${s.showRefineActions ? 'active' : ''}" 
               data-setting="showRefineActions"
               onclick="GMGAiEnrichment.toggleSetting('showRefineActions')"></div>
        </div>
      </div>
    `;
  }

  function toggleSetting(key) {
    const current = settings[key];
    updateSettings({ [key]: !current });
    
    const toggle = document.querySelector(`.ai-toggle[data-setting="${key}"]`);
    if (toggle) {
      toggle.classList.toggle('active');
    }
  }

  return {
    init,
    getSettings,
    updateSettings,
    isEnabled,
    isAutoEnrichEnabled,
    shouldShowRefineActions,
    addListener,
    enrichContent,
    enrichNpc,
    enrichQuest,
    enrichEncounter,
    enrichLocation,
    enrichItem,
    enrichCreature,
    getRefineActions,
    getAiDetailKey,
    hasAiDetails,
    getAiDetails,
    mergeAiDetails,
    setAiStatus,
    getAiStatus,
    isEnhancing,
    isEnhanced,
    hasError,
    renderAiDetailsHtml,
    renderRefineActionsHtml,
    renderEnrichButtonHtml,
    renderEnrichingIndicator,
    renderEnrichedBadge,
    renderErrorIndicator,
    renderStatusIndicator,
    renderSettingsPanel,
    toggleSetting,
    AI_STATUS,
    PROTECTED_FIELDS
  };
})();

if (typeof window !== 'undefined') {
  window.GMGAiEnrichment = GMGAiEnrichment;
}
