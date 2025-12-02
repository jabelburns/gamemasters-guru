/**
 * CharacterWizard - Guided Character Creation
 * 
 * Supports two modes:
 * - Quick Random: Auto-generates stats and options
 * - Custom Build: Manual stat rolling and assignment
 */
const CharacterWizard = {
  state: {
    currentStep: 0,
    systemId: null,
    answers: {},
    rolledStats: null,
    statsAssignment: {},
    generationMode: 'quick_random',
    isActive: false,
    campaignId: null,
    level: 1
  },

  init() {
    console.log('[CharacterWizard] Initialized');
  },

  start(containerId, options = {}) {
    const container = document.getElementById(containerId);
    if (!container) return;

    const systemConfig = typeof CharacterSystems !== 'undefined' 
      ? CharacterSystems.getConfig(options.systemId || 'DND5E')
      : null;

    this.state = {
      currentStep: 0,
      systemId: options.systemId || 'DND5E',
      answers: {},
      rolledStats: null,
      statsAssignment: {},
      generationMode: options.generationMode || 'quick_random',
      isActive: true,
      campaignId: options.campaignId || null,
      level: systemConfig?.defaultLevel || 1
    };

    this.render(containerId);
  },

  getSystemConfig() {
    if (typeof CharacterSystems === 'undefined') return null;
    return CharacterSystems.getConfig(this.state.systemId);
  },

  getSteps() {
    const config = this.getSystemConfig();
    
    const steps = [
      { id: 'mode', title: 'Choose Mode', type: 'mode_select' },
      { id: 'basics', title: 'Basic Info', type: 'basics' },
      { id: 'stats', title: 'Ability Scores', type: 'stats' }
    ];

    if (this.state.generationMode === 'custom_builder') {
      steps.push({ id: 'derived', title: 'Derived Stats', type: 'derived' });
    }

    steps.push({ id: 'complete', title: 'Review & Save', type: 'summary' });

    return steps;
  },

  render(containerId) {
    const container = document.getElementById(containerId);
    if (!container) return;

    const steps = this.getSteps();
    const currentStep = steps[this.state.currentStep];
    const progress = ((this.state.currentStep) / (steps.length - 1)) * 100;

    container.innerHTML = `
      <div class="character-wizard">
        <div class="wizard-progress-bar">
          <div class="wizard-progress-fill" style="width: ${progress}%"></div>
        </div>
        
        <div class="wizard-header">
          <span class="wizard-step-indicator">Step ${this.state.currentStep + 1} of ${steps.length}</span>
          <h3 class="wizard-step-title">${currentStep.title}</h3>
        </div>
        
        <div class="wizard-content" id="wizardStepContent">
          ${this.renderStep(currentStep)}
        </div>
        
        <div class="wizard-navigation">
          ${this.state.currentStep > 0 ? `
            <button type="button" class="wizard-btn wizard-btn-secondary" onclick="CharacterWizard.prevStep('${containerId}')">
              Back
            </button>
          ` : '<div></div>'}
          
          ${currentStep.type === 'summary' ? `
            <button type="button" class="wizard-btn wizard-btn-primary" onclick="CharacterWizard.complete('${containerId}')">
              Create Character
            </button>
          ` : `
            <button type="button" class="wizard-btn wizard-btn-primary" onclick="CharacterWizard.nextStep('${containerId}')">
              ${this.state.currentStep === steps.length - 2 ? 'Review' : 'Next'}
            </button>
          `}
        </div>
      </div>
    `;
  },

  renderStep(step) {
    switch (step.type) {
      case 'mode_select':
        return this.renderModeSelect();
      case 'basics':
        return this.renderBasics();
      case 'stats':
        return this.renderStatsStep();
      case 'derived':
        return this.renderDerivedStats();
      case 'summary':
        return this.renderSummary();
      default:
        return '<p>Unknown step type</p>';
    }
  },

  renderModeSelect() {
    const config = this.getSystemConfig();
    const systemName = config?.label || this.state.systemId;
    const isQuick = this.state.generationMode === 'quick_random';
    const isCustom = this.state.generationMode === 'custom_builder';
    
    return `
      <div class="wizard-mode-select">
        <div class="wizard-icon">🎭</div>
        <h4>How would you like to create your character?</h4>
        <p style="color: var(--steel); margin-bottom: 1.5rem;">System: <strong>${systemName}</strong></p>
        
        <div class="mode-options" style="display: flex; flex-direction: column; gap: 1rem; max-width: 400px; margin: 0 auto;">
          <label class="mode-option ${isQuick ? 'selected' : ''}" style="display: flex; align-items: flex-start; gap: 1rem; padding: 1rem; border: 2px solid ${isQuick ? 'var(--teal)' : 'var(--steel-light)'}; border-radius: 0.5rem; cursor: pointer; background: ${isQuick ? 'var(--teal-faint)' : 'transparent'};">
            <input type="radio" name="generationMode" value="quick_random" ${isQuick ? 'checked' : ''} 
                   onchange="CharacterWizard.setMode('quick_random')" style="margin-top: 0.25rem;">
            <div>
              <strong style="display: block; margin-bottom: 0.25rem;">🎲 Quick Random</strong>
              <span style="color: var(--steel); font-size: 0.875rem;">Auto-generate stats and let fate decide. Great for one-shots or new players.</span>
            </div>
          </label>
          
          <label class="mode-option ${isCustom ? 'selected' : ''}" style="display: flex; align-items: flex-start; gap: 1rem; padding: 1rem; border: 2px solid ${isCustom ? 'var(--teal)' : 'var(--steel-light)'}; border-radius: 0.5rem; cursor: pointer; background: ${isCustom ? 'var(--teal-faint)' : 'transparent'};">
            <input type="radio" name="generationMode" value="custom_builder" ${isCustom ? 'checked' : ''} 
                   onchange="CharacterWizard.setMode('custom_builder')" style="margin-top: 0.25rem;">
            <div>
              <strong style="display: block; margin-bottom: 0.25rem;">🛠️ Custom Build</strong>
              <span style="color: var(--steel); font-size: 0.875rem;">Roll each stat yourself and assign them where you want. Full control over your build.</span>
            </div>
          </label>
        </div>
      </div>
    `;
  },

  renderBasics() {
    const config = this.getSystemConfig();
    const name = this.state.answers.name || '';
    const ancestry = this.state.answers.ancestry || '';
    const archetype = this.state.answers.archetype || '';
    const background = this.state.answers.background || '';
    const level = this.state.level || 1;

    const ancestryOptions = config?.ancestries || ['Human'];
    const archetypeOptions = config?.archetypes || ['Adventurer'];
    const backgroundOptions = config?.backgrounds || ['Wanderer'];

    return `
      <div class="wizard-basics">
        <div class="wizard-form-group">
          <label class="wizard-label">Character Name</label>
          <input type="text" class="wizard-input" value="${name}" 
                 placeholder="Enter character name..." 
                 onchange="CharacterWizard.setAnswer('name', this.value)">
          <p class="wizard-hint">Leave blank for a randomly generated name</p>
        </div>
        
        <div class="wizard-form-row" style="display: grid; grid-template-columns: 1fr 1fr; gap: 1rem; margin-top: 1rem;">
          <div class="wizard-form-group">
            <label class="wizard-label">Ancestry / Species</label>
            <select class="wizard-select" onchange="CharacterWizard.setAnswer('ancestry', this.value)">
              <option value="">-- Select --</option>
              ${ancestryOptions.map(a => `<option value="${a}" ${ancestry === a ? 'selected' : ''}>${a}</option>`).join('')}
            </select>
          </div>
          
          <div class="wizard-form-group">
            <label class="wizard-label">Class / Archetype</label>
            <select class="wizard-select" onchange="CharacterWizard.setAnswer('archetype', this.value)">
              <option value="">-- Select --</option>
              ${archetypeOptions.map(a => `<option value="${a}" ${archetype === a ? 'selected' : ''}>${a}</option>`).join('')}
            </select>
          </div>
        </div>
        
        <div class="wizard-form-row" style="display: grid; grid-template-columns: 2fr 1fr; gap: 1rem; margin-top: 1rem;">
          <div class="wizard-form-group">
            <label class="wizard-label">Background</label>
            <select class="wizard-select" onchange="CharacterWizard.setAnswer('background', this.value)">
              <option value="">-- Select --</option>
              ${backgroundOptions.map(b => `<option value="${b}" ${background === b ? 'selected' : ''}>${b}</option>`).join('')}
            </select>
          </div>
          
          <div class="wizard-form-group">
            <label class="wizard-label">Level</label>
            <input type="number" class="wizard-input" value="${level}" min="1" max="20"
                   onchange="CharacterWizard.setLevel(parseInt(this.value) || 1)">
          </div>
        </div>
      </div>
    `;
  },

  renderStatsStep() {
    if (this.state.generationMode === 'quick_random') {
      return this.renderQuickStats();
    }
    return this.renderCustomStats();
  },

  renderQuickStats() {
    const config = this.getSystemConfig();
    const statKeys = config?.statKeys || ['STR', 'DEX', 'CON', 'INT', 'WIS', 'CHA'];
    
    if (!this.state.rolledStats) {
      return `
        <div class="wizard-stats-roll" style="text-align: center;">
          <div class="wizard-icon">🎲</div>
          <h4>Roll Your Stats</h4>
          <p style="color: var(--steel);">Using: <strong>${this.formatStatMode(config?.statMode)}</strong></p>
          <p class="wizard-hint">Click the button to roll your ${statKeys.length} ability scores</p>
          <button type="button" class="wizard-btn wizard-btn-primary" style="margin-top: 1rem;" onclick="CharacterWizard.rollAllStats()">
            🎲 Roll All Stats
          </button>
        </div>
      `;
    }

    return `
      <div class="wizard-stats-display">
        <h4 style="text-align: center; margin-bottom: 1rem;">Your Rolled Stats</h4>
        <div class="wizard-stats-grid" style="display: grid; grid-template-columns: repeat(auto-fit, minmax(80px, 1fr)); gap: 0.75rem; max-width: 500px; margin: 0 auto;">
          ${statKeys.map(key => `
            <div class="wizard-stat-item" style="text-align: center; padding: 0.75rem; background: var(--color-surface); border-radius: 0.5rem; border: 1px solid var(--steel-light);">
              <span class="stat-name" style="display: block; font-size: 0.75rem; color: var(--steel); text-transform: uppercase;">${key}</span>
              <span class="stat-value" style="display: block; font-size: 1.5rem; font-weight: bold; color: var(--arcane);">${this.state.statsAssignment[key] ?? '?'}</span>
            </div>
          `).join('')}
        </div>
        <div style="text-align: center; margin-top: 1rem;">
          <button type="button" class="wizard-btn wizard-btn-secondary" onclick="CharacterWizard.rollAllStats()">
            🔄 Reroll All
          </button>
        </div>
      </div>
    `;
  },

  renderCustomStats() {
    const config = this.getSystemConfig();
    const statKeys = config?.statKeys || ['STR', 'DEX', 'CON', 'INT', 'WIS', 'CHA'];
    const statMode = config?.statMode || '4d6_drop_lowest';
    
    return `
      <div class="wizard-custom-stats">
        <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 1rem;">
          <div>
            <h4 style="margin: 0;">Build Your Stats</h4>
            <p style="color: var(--steel); font-size: 0.875rem; margin: 0.25rem 0 0 0;">Method: ${this.formatStatMode(statMode)}</p>
          </div>
          <button type="button" class="wizard-btn wizard-btn-secondary" style="padding: 0.5rem 1rem;" onclick="CharacterWizard.rollAllStats()">
            🎲 Roll All
          </button>
        </div>
        
        <div class="stats-table" style="display: flex; flex-direction: column; gap: 0.5rem;">
          ${statKeys.map(key => {
            const value = this.state.statsAssignment[key] ?? '';
            const rollDetail = this.state.rolledStats?.[key];
            return `
              <div class="stat-row" style="display: grid; grid-template-columns: 80px 1fr 100px auto; gap: 0.75rem; align-items: center; padding: 0.5rem; background: var(--color-surface); border-radius: 0.5rem;">
                <span style="font-weight: 600; color: var(--arcane);">${key}</span>
                <div style="display: flex; align-items: center; gap: 0.5rem;">
                  <input type="number" class="wizard-input" value="${value}" min="1" max="30" 
                         style="width: 70px; text-align: center; font-size: 1.25rem; font-weight: bold;"
                         onchange="CharacterWizard.setStatValue('${key}', parseInt(this.value) || 0)">
                  ${rollDetail ? `<span style="font-size: 0.75rem; color: var(--steel);">(${rollDetail.rolls?.join(', ') || ''}${rollDetail.dropped ? ' drop ' + rollDetail.dropped : ''})</span>` : ''}
                </div>
                <button type="button" class="wizard-btn wizard-btn-secondary" style="padding: 0.25rem 0.5rem; font-size: 0.875rem;" 
                        onclick="CharacterWizard.rollSingleStat('${key}')">
                  🎲 Roll
                </button>
                <button type="button" style="background: none; border: none; cursor: pointer; font-size: 1rem; padding: 0.25rem;" 
                        onclick="CharacterWizard.clearStat('${key}')" title="Clear">
                  ✕
                </button>
              </div>
            `;
          }).join('')}
        </div>
        
        ${config?.fixedArrays?.length > 0 ? `
          <div style="margin-top: 1.5rem; padding-top: 1rem; border-top: 1px solid var(--steel-light);">
            <p style="color: var(--steel); font-size: 0.875rem; margin-bottom: 0.5rem;">Or use a standard array:</p>
            <div style="display: flex; flex-wrap: wrap; gap: 0.5rem;">
              ${config.fixedArrays.map((arr, i) => `
                <button type="button" class="wizard-btn wizard-btn-secondary" style="padding: 0.25rem 0.75rem; font-size: 0.875rem;"
                        onclick="CharacterWizard.useFixedArray(${i})">
                  ${arr.join(', ')}
                </button>
              `).join('')}
            </div>
          </div>
        ` : ''}
      </div>
    `;
  },

  renderDerivedStats() {
    const config = this.getSystemConfig();
    const stats = this.state.statsAssignment || {};
    const level = this.state.level || 1;
    
    const derived = typeof CharacterSystems !== 'undefined' 
      ? CharacterSystems.computeDerivedStats(this.state.systemId, stats, level)
      : {};

    return `
      <div class="wizard-derived-stats">
        <div class="wizard-icon" style="text-align: center;">📊</div>
        <h4 style="text-align: center;">Derived Statistics</h4>
        <p style="color: var(--steel); text-align: center; margin-bottom: 1.5rem;">Based on your stats and level ${level}</p>
        
        <div class="derived-stats-grid" style="display: grid; grid-template-columns: repeat(auto-fit, minmax(140px, 1fr)); gap: 1rem; max-width: 500px; margin: 0 auto;">
          ${derived.maxHP !== undefined ? `
            <div class="derived-stat-card" style="text-align: center; padding: 1rem; background: var(--color-surface); border-radius: 0.5rem; border: 2px solid var(--teal);">
              <span style="display: block; font-size: 0.75rem; color: var(--steel); text-transform: uppercase;">Hit Points</span>
              <span style="display: block; font-size: 2rem; font-weight: bold; color: var(--teal);">${derived.maxHP}</span>
            </div>
          ` : ''}
          
          ${derived.defenseLabel ? `
            <div class="derived-stat-card" style="text-align: center; padding: 1rem; background: var(--color-surface); border-radius: 0.5rem; border: 2px solid var(--arcane);">
              <span style="display: block; font-size: 0.75rem; color: var(--steel); text-transform: uppercase;">${derived.defenseLabel}</span>
              <span style="display: block; font-size: 2rem; font-weight: bold; color: var(--arcane);">${derived.defenseValue}</span>
            </div>
          ` : ''}
          
          ${derived.save1Label ? `
            <div class="derived-stat-card" style="text-align: center; padding: 1rem; background: var(--color-surface); border-radius: 0.5rem; border: 1px solid var(--steel-light);">
              <span style="display: block; font-size: 0.75rem; color: var(--steel); text-transform: uppercase;">${derived.save1Label}</span>
              <span style="display: block; font-size: 1.5rem; font-weight: bold;">${CharacterSystems.formatStatModifier(derived.save1Value)}</span>
            </div>
          ` : ''}
          
          ${derived.save2Label ? `
            <div class="derived-stat-card" style="text-align: center; padding: 1rem; background: var(--color-surface); border-radius: 0.5rem; border: 1px solid var(--steel-light);">
              <span style="display: block; font-size: 0.75rem; color: var(--steel); text-transform: uppercase;">${derived.save2Label}</span>
              <span style="display: block; font-size: 1.5rem; font-weight: bold;">${CharacterSystems.formatStatModifier(derived.save2Value)}</span>
            </div>
          ` : ''}
          
          ${derived.save3Label ? `
            <div class="derived-stat-card" style="text-align: center; padding: 1rem; background: var(--color-surface); border-radius: 0.5rem; border: 1px solid var(--steel-light);">
              <span style="display: block; font-size: 0.75rem; color: var(--steel); text-transform: uppercase;">${derived.save3Label}</span>
              <span style="display: block; font-size: 1.5rem; font-weight: bold;">${CharacterSystems.formatStatModifier(derived.save3Value)}</span>
            </div>
          ` : ''}
        </div>
        
        <p style="color: var(--steel); text-align: center; font-size: 0.875rem; margin-top: 1.5rem;">
          These values are calculated from your ability scores and may be adjusted by your GM.
        </p>
      </div>
    `;
  },

  renderSummary() {
    const config = this.getSystemConfig();
    const systemName = config?.label || this.state.systemId;
    const name = this.state.answers.name || 'Unnamed Hero';
    const ancestry = this.state.answers.ancestry || 'Unknown';
    const archetype = this.state.answers.archetype || 'Adventurer';
    const background = this.state.answers.background || 'Wanderer';
    const level = this.state.level || 1;
    const statKeys = config?.statKeys || [];
    
    const derived = typeof CharacterSystems !== 'undefined' 
      ? CharacterSystems.computeDerivedStats(this.state.systemId, this.state.statsAssignment, level)
      : {};

    return `
      <div class="wizard-summary" style="max-width: 500px; margin: 0 auto;">
        <div style="text-align: center; margin-bottom: 1.5rem;">
          <div class="wizard-icon">✨</div>
          <h4 style="margin: 0.5rem 0;">${name}</h4>
          <p style="color: var(--steel); margin: 0;">Level ${level} ${ancestry} ${archetype}</p>
          <p style="color: var(--steel); font-size: 0.875rem; margin: 0.25rem 0 0 0;">${background} • ${systemName}</p>
        </div>
        
        <div class="summary-section" style="background: var(--color-surface); border-radius: 0.5rem; padding: 1rem; margin-bottom: 1rem;">
          <h5 style="margin: 0 0 0.75rem 0; color: var(--arcane);">Ability Scores</h5>
          <div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(60px, 1fr)); gap: 0.5rem;">
            ${statKeys.map(key => `
              <div style="text-align: center;">
                <span style="display: block; font-size: 0.7rem; color: var(--steel);">${key}</span>
                <span style="font-weight: bold;">${this.state.statsAssignment[key] ?? '?'}</span>
              </div>
            `).join('')}
          </div>
        </div>
        
        ${Object.keys(derived).length > 0 ? `
          <div class="summary-section" style="background: var(--color-surface); border-radius: 0.5rem; padding: 1rem; margin-bottom: 1rem;">
            <h5 style="margin: 0 0 0.75rem 0; color: var(--arcane);">Derived Stats</h5>
            <div style="display: flex; flex-wrap: wrap; gap: 1rem; justify-content: center;">
              ${derived.maxHP !== undefined ? `<span><strong>HP:</strong> ${derived.maxHP}</span>` : ''}
              ${derived.defenseLabel ? `<span><strong>${derived.defenseLabel}:</strong> ${derived.defenseValue}</span>` : ''}
              ${derived.save1Label ? `<span><strong>${derived.save1Label}:</strong> ${CharacterSystems.formatStatModifier(derived.save1Value)}</span>` : ''}
              ${derived.save2Label ? `<span><strong>${derived.save2Label}:</strong> ${CharacterSystems.formatStatModifier(derived.save2Value)}</span>` : ''}
              ${derived.save3Label ? `<span><strong>${derived.save3Label}:</strong> ${CharacterSystems.formatStatModifier(derived.save3Value)}</span>` : ''}
            </div>
          </div>
        ` : ''}
        
        <p style="color: var(--steel); text-align: center; font-size: 0.875rem;">
          Review your character and click "Create Character" to save.
        </p>
      </div>
    `;
  },

  formatStatMode(mode) {
    const modes = {
      '4d6_drop_lowest': '4d6, drop lowest',
      '3d6': 'Roll 3d6',
      '2d6_plus_mods': '2d6 with modifiers',
      'fixed_array': 'Standard array',
      'point_buy': 'Point buy'
    };
    return modes[mode] || mode || '4d6, drop lowest';
  },

  setMode(mode) {
    this.state.generationMode = mode;
    this.state.rolledStats = null;
    this.state.statsAssignment = {};
    
    const container = document.querySelector('.character-wizard');
    if (container) {
      const content = document.getElementById('wizardStepContent');
      if (content) {
        content.innerHTML = this.renderModeSelect();
      }
    }
  },

  setAnswer(key, value) {
    this.state.answers[key] = value;
  },

  setLevel(level) {
    this.state.level = Math.max(1, Math.min(20, level));
  },

  setStatValue(key, value) {
    this.state.statsAssignment[key] = value;
  },

  clearStat(key) {
    delete this.state.statsAssignment[key];
    if (this.state.rolledStats) {
      delete this.state.rolledStats[key];
    }
    this.refreshStatsUI();
  },

  rollAllStats() {
    const config = this.getSystemConfig();
    if (!config) return;

    const result = CharacterSystems.rollAllStats(this.state.systemId);
    this.state.rolledStats = result.rollDetails;
    this.state.statsAssignment = result.stats;
    
    this.refreshStatsUI();
  },

  rollSingleStat(key) {
    const result = CharacterSystems.rollSingleStat(this.state.systemId);
    
    if (!this.state.rolledStats) {
      this.state.rolledStats = {};
    }
    this.state.rolledStats[key] = result;
    this.state.statsAssignment[key] = result.total;
    
    this.refreshStatsUI();
  },

  useFixedArray(index) {
    const stats = CharacterSystems.assignFixedArray(this.state.systemId, index);
    this.state.statsAssignment = stats;
    this.state.rolledStats = null;
    
    this.refreshStatsUI();
  },

  refreshStatsUI() {
    const content = document.getElementById('wizardStepContent');
    if (content) {
      content.innerHTML = this.renderStatsStep();
    }
  },

  nextStep(containerId) {
    const steps = this.getSteps();
    if (this.state.currentStep < steps.length - 1) {
      this.state.currentStep++;
      this.render(containerId);
    }
  },

  prevStep(containerId) {
    if (this.state.currentStep > 0) {
      this.state.currentStep--;
      this.render(containerId);
    }
  },

  async complete(containerId) {
    const config = this.getSystemConfig();
    const derived = typeof CharacterSystems !== 'undefined'
      ? CharacterSystems.computeDerivedStats(this.state.systemId, this.state.statsAssignment, this.state.level)
      : {};

    const characterData = {
      id: 'char-' + Date.now().toString(36) + Math.random().toString(36).substr(2, 8),
      name: this.state.answers.name || '',
      systemId: this.state.systemId,
      generationMode: this.state.generationMode,
      level: this.state.level,
      ancestryOrSpecies: this.state.answers.ancestry || '',
      archetypeOrClass: this.state.answers.archetype || '',
      background: this.state.answers.background || '',
      stats: { ...this.state.statsAssignment },
      derivedStats: derived,
      tags: [],
      createdAt: new Date().toISOString(),
      campaignId: this.state.campaignId
    };

    console.log('[CharacterWizard] Character data:', characterData);

    if (typeof generatePlayerCharacterFromWizard === 'function') {
      await generatePlayerCharacterFromWizard(characterData);
    } else if (typeof CharacterGenerator !== 'undefined' && CharacterGenerator.addPlayerCharacter) {
      CharacterGenerator.addPlayerCharacter(characterData);
      
      const container = document.getElementById(containerId);
      if (container) {
        container.innerHTML = `
          <div class="wizard-complete" style="text-align: center; padding: 2rem;">
            <div class="wizard-icon">🎉</div>
            <h4>Character Created!</h4>
            <p>Your character <strong>${characterData.name || 'Unnamed Hero'}</strong> is ready to play.</p>
            <div style="display: flex; gap: 1rem; justify-content: center; margin-top: 1.5rem;">
              <button type="button" class="wizard-btn wizard-btn-secondary" onclick="CharacterWizard.reset('${containerId}')">
                Create Another
              </button>
              <button type="button" class="wizard-btn wizard-btn-primary" onclick="navigateTo('characters')">
                View Characters
              </button>
            </div>
          </div>
        `;
      }
    } else {
      const container = document.getElementById(containerId);
      if (container) {
        container.innerHTML = `
          <div class="wizard-complete" style="text-align: center; padding: 2rem;">
            <div class="wizard-icon">🎉</div>
            <h4>Character Created!</h4>
            <p>Your character <strong>${characterData.name || 'Unnamed Hero'}</strong> is ready.</p>
            <pre style="text-align: left; background: var(--color-surface); padding: 1rem; border-radius: 0.5rem; overflow: auto; max-height: 300px; font-size: 0.75rem;">${JSON.stringify(characterData, null, 2)}</pre>
            <button type="button" class="wizard-btn wizard-btn-primary" onclick="CharacterWizard.reset('${containerId}')" style="margin-top: 1rem;">
              Create Another
            </button>
          </div>
        `;
      }
    }
  },

  reset(containerId) {
    const systemId = this.state.systemId;
    const campaignId = this.state.campaignId;
    
    this.state = {
      currentStep: 0,
      systemId: systemId,
      answers: {},
      rolledStats: null,
      statsAssignment: {},
      generationMode: 'quick_random',
      isActive: true,
      campaignId: campaignId,
      level: 1
    };
    
    this.render(containerId);
  },

  close() {
    this.state.isActive = false;
  }
};

if (typeof window !== 'undefined') {
  window.CharacterWizard = CharacterWizard;
}
