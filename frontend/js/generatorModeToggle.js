/**
 * Generator Mode Toggle Module
 * Manages Simple/Advanced mode for all generator panels
 * Now with preset-driven Simple mode support
 */

const GeneratorModeToggle = {
  state: {},

  init(generatorId, options = {}) {
    const isAdvanced = options.defaultAdvanced || false;
    
    this.state[generatorId] = {
      isAdvanced: isAdvanced,
      simpleControlsId: options.simpleControlsId || `${generatorId}SimpleControls`,
      advancedOptionsId: options.advancedOptionsId || `${generatorId}AdvancedOptions`,
      onModeChange: options.onModeChange || null,
      selectedPresetId: null,
      simpleOptions: {
        tone: 'standard',
        danger: 'standard',
        size: 'medium',
        type: 'any'
      }
    };
    
    this.updateVisibility(generatorId);
    
    if (window.GMGGeneratorUI) {
      window.GMGGeneratorUI.applyConfigForGenerator(generatorId, isAdvanced);
    }
    
    return this;
  },

  getMode(generatorId) {
    return this.state[generatorId]?.isAdvanced ? 'advanced' : 'simple';
  },

  isAdvanced(generatorId) {
    return this.state[generatorId]?.isAdvanced || false;
  },

  setMode(generatorId, isAdvanced) {
    if (!this.state[generatorId]) {
      this.state[generatorId] = {};
    }
    this.state[generatorId].isAdvanced = isAdvanced;
    this.updateVisibility(generatorId);
    
    const toggle = document.querySelector(`[data-generator="${generatorId}"]`);
    if (toggle) {
      toggle.setAttribute('data-mode', isAdvanced ? 'advanced' : 'simple');
      toggle.querySelectorAll('.generator-mode-btn').forEach(btn => {
        const btnMode = btn.getAttribute('data-mode');
        btn.classList.toggle('active', btnMode === (isAdvanced ? 'advanced' : 'simple'));
      });
    }
    
    if (window.GMGGeneratorUI) {
      window.GMGGeneratorUI.applyConfigForGenerator(generatorId, isAdvanced);
    }
    
    if (this.state[generatorId].onModeChange) {
      this.state[generatorId].onModeChange(isAdvanced);
    }
  },

  toggle(generatorId) {
    const currentMode = this.isAdvanced(generatorId);
    this.setMode(generatorId, !currentMode);
  },

  updateVisibility(generatorId) {
    const state = this.state[generatorId];
    if (!state) return;
    
    const simpleControls = document.getElementById(state.simpleControlsId);
    const advancedOptions = document.getElementById(state.advancedOptionsId);
    
    if (simpleControls) {
      simpleControls.classList.toggle('hidden', state.isAdvanced);
    }
    if (advancedOptions) {
      advancedOptions.classList.toggle('hidden', !state.isAdvanced);
    }
  },

  renderToggle(generatorId, options = {}) {
    const hint = options.hint || 'Simple mode shows fewer options';
    const isAdvanced = this.isAdvanced(generatorId);
    
    return `
      <div class="generator-mode-toggle" data-generator="${generatorId}" data-mode="${isAdvanced ? 'advanced' : 'simple'}">
        <span class="generator-mode-toggle-label">Mode:</span>
        <div class="generator-mode-toggle-buttons">
          <button type="button" 
                  class="generator-mode-btn ${!isAdvanced ? 'active' : ''}" 
                  data-mode="simple"
                  onclick="GeneratorModeToggle.setMode('${generatorId}', false)">
            Simple
          </button>
          <button type="button" 
                  class="generator-mode-btn ${isAdvanced ? 'active' : ''}" 
                  data-mode="advanced"
                  onclick="GeneratorModeToggle.setMode('${generatorId}', true)">
            Advanced
          </button>
        </div>
        <span class="generator-mode-hint">${hint}</span>
      </div>
    `;
  },

  getSimpleControlsHtml(generatorId, controls) {
    const isAdvanced = this.isAdvanced(generatorId);
    const rows = [];
    let currentRow = [];
    
    controls.forEach((control, index) => {
      currentRow.push(this.renderControl(control));
      if (currentRow.length === 3 || index === controls.length - 1) {
        rows.push(`<div class="simple-control-row">${currentRow.join('')}</div>`);
        currentRow = [];
      }
    });
    
    return `
      <div id="${generatorId}SimpleControls" class="generator-simple-controls ${isAdvanced ? 'hidden' : ''}">
        <h3>Quick Setup</h3>
        ${rows.join('')}
      </div>
    `;
  },

  renderControl(control) {
    const { type, id, label, options, value, placeholder } = control;
    
    if (type === 'select') {
      const optionsHtml = options.map(opt => {
        const optValue = typeof opt === 'object' ? opt.value : opt;
        const optLabel = typeof opt === 'object' ? opt.label : opt;
        const selected = optValue === value ? 'selected' : '';
        return `<option value="${optValue}" ${selected}>${optLabel}</option>`;
      }).join('');
      
      return `
        <div class="simple-control-group">
          <label for="${id}">${label}</label>
          <select id="${id}">${optionsHtml}</select>
        </div>
      `;
    }
    
    if (type === 'text') {
      return `
        <div class="simple-control-group">
          <label for="${id}">${label}</label>
          <input type="text" id="${id}" placeholder="${placeholder || ''}" value="${value || ''}">
        </div>
      `;
    }
    
    return '';
  },

  wrapAdvancedOptions(generatorId, content) {
    const isAdvanced = this.isAdvanced(generatorId);
    return `
      <div id="${generatorId}AdvancedOptions" class="generator-advanced-options ${!isAdvanced ? 'hidden' : ''}">
        ${content}
      </div>
    `;
  },

  mapSimpleToAdvanced(generatorType, simpleValues) {
    const mappings = {
      dungeon: {
        size: (val) => {
          const sizeSelect = document.getElementById('dungeonSizeSelect');
          if (sizeSelect) {
            const sizeMap = { 'tiny': 'small', 'small': 'small', 'medium': 'medium', 'large': 'large' };
            sizeSelect.value = sizeMap[val] || 'medium';
          }
        },
        danger: (val) => {
          const partyLevel = document.getElementById('partyLevelSelect');
          if (partyLevel) {
            const levelMap = { 'easy': '3', 'standard': '5', 'hard': '8', 'deadly': '12' };
            partyLevel.value = levelMap[val] || '5';
          }
        },
        environment: (val) => {
          const themeSelect = document.getElementById('dungeonThemeSelect');
          if (themeSelect && val) themeSelect.value = val;
        }
      },
      quest: {
        type: (val) => {
          const themeSelect = document.getElementById('questTheme');
          if (themeSelect) {
            const typeMap = {
              'investigation': 'Exploration',
              'escort': 'Escort',
              'dungeon': 'Retrieval',
              'social': 'Diplomacy',
              'heist': 'Heist'
            };
            themeSelect.value = typeMap[val] || '';
          }
        },
        stakes: (val) => {
          const scopeSelect = document.getElementById('questScope');
          if (scopeSelect) {
            const stakesMap = { 'low': 'Side Quest', 'medium': 'Standard', 'high': 'Major' };
            scopeSelect.value = stakesMap[val] || 'Standard';
          }
        },
        tone: (val) => {
          const toneSelect = document.getElementById('questTone');
          if (toneSelect) {
            const toneMap = { 'heroic': 'Heroic', 'neutral': 'Mystery', 'grim': 'Dark' };
            toneSelect.value = toneMap[val] || 'Heroic';
          }
        }
      },
      npcWeb: {
        role: (val) => {
          const focusInput = document.getElementById('npcWebFocus');
          if (focusInput) {
            const roleMap = {
              'any': '',
              'guild': 'thieves guild in the harbor district',
              'court': 'noble court and aristocratic politics',
              'merchants': 'merchant alliance and trade networks',
              'military': 'military officers and command structure',
              'cult': 'secret cult with hidden agenda'
            };
            focusInput.value = roleMap[val] || '';
          }
        },
        tone: (val) => {
          const themeSelect = document.getElementById('npcWebThemeSelect');
          if (themeSelect) {
            const toneMap = { 'light': 'fantasy', 'neutral': 'fantasy', 'dark': 'horror' };
            themeSelect.value = toneMap[val] || 'fantasy';
          }
        },
        size: (val) => {
          const countSelect = document.getElementById('npcWebCount');
          if (countSelect) {
            countSelect.value = val || '5';
          }
        }
      },
      encounterPack: {
        danger: (val) => {
          const difficultySelect = document.getElementById('encounterPackDifficulty');
          if (difficultySelect) {
            const dangerMap = { 'easy': 'Easy', 'standard': 'Medium', 'hard': 'Hard', 'deadly': 'Deadly' };
            difficultySelect.value = dangerMap[val] || 'Medium';
          }
        },
        type: (val) => {
          const levelSelect = document.getElementById('encounterPackLevel');
          const sizeSelect = document.getElementById('encounterPackSize');
          if (val === 'balanced') {
          } else if (val === 'combat') {
            if (levelSelect) levelSelect.value = '5';
          } else if (val === 'social') {
            if (levelSelect) levelSelect.value = '3';
          }
        }
      },
      townHub: {
        type: (val) => {
          const sizeSelect = document.getElementById('townHubSize');
          if (sizeSelect) {
            const typeMap = { 
              'village': 'Village', 
              'town': 'Town', 
              'city': 'City', 
              'outpost': 'Hamlet',
              'station': 'Mega-Hub'
            };
            sizeSelect.value = typeMap[val] || 'Town';
          }
        },
        tone: (val) => {
          const themeSelect = document.getElementById('townHubThemeSelect');
          if (themeSelect) {
            const toneMap = { 
              'safe': 'fantasy', 
              'neutral': 'fantasy', 
              'tense': 'steampunk',
              'hostile': 'horror'
            };
            themeSelect.value = toneMap[val] || 'fantasy';
          }
        }
      }
    };
    
    const generatorMappings = mappings[generatorType];
    if (generatorMappings && simpleValues) {
      Object.entries(simpleValues).forEach(([key, value]) => {
        if (generatorMappings[key]) {
          generatorMappings[key](value);
        }
      });
    }
  },

  getSimpleValues(generatorId) {
    const values = {};
    const container = document.getElementById(`${generatorId}SimpleControls`);
    if (!container) return values;
    
    container.querySelectorAll('select, input').forEach(el => {
      values[el.id.replace(`${generatorId}Simple`, '').toLowerCase()] = el.value;
    });
    
    return values;
  },

  applySimpleAndGenerate(generatorId, generateBtnId) {
    const simpleValues = this.getSimpleValues(generatorId);
    console.log(`[GeneratorModeToggle] Applying simple values for ${generatorId}:`, simpleValues);
    
    this.mapSimpleToAdvanced(generatorId, simpleValues);
    
    const generateBtn = document.getElementById(generateBtnId);
    if (generateBtn) {
      generateBtn.click();
    }
  },

  setPreset(generatorId, presetId) {
    if (!this.state[generatorId]) {
      this.init(generatorId);
    }
    
    this.state[generatorId].selectedPresetId = presetId;
    
    if (typeof GMGSimplePresets !== 'undefined' && presetId) {
      const preset = GMGSimplePresets.getPreset(presetId);
      if (preset) {
        GMGSimplePresets.applyPresetToGenreEngine(preset);
        
        this.state[generatorId].simpleOptions = {
          ...this.state[generatorId].simpleOptions,
          ...GMGSimplePresets.getSimpleOptionsFromPreset(preset)
        };
        
        console.log(`[GeneratorModeToggle] Applied preset ${preset.label} to ${generatorId}`);
      }
    }
  },

  getSelectedPreset(generatorId) {
    const state = this.state[generatorId];
    if (!state || !state.selectedPresetId) return null;
    
    if (typeof GMGSimplePresets !== 'undefined') {
      return GMGSimplePresets.getPreset(state.selectedPresetId);
    }
    return null;
  },

  setSimpleOption(generatorId, key, value) {
    if (!this.state[generatorId]) {
      this.init(generatorId);
    }
    this.state[generatorId].simpleOptions[key] = value;
  },

  getSimpleOptions(generatorId) {
    return this.state[generatorId]?.simpleOptions || {};
  },

  renderPresetDrivenSimpleControls(generatorId, options = {}) {
    const isAdvanced = this.isAdvanced(generatorId);
    const presetPickerId = options.presetPickerId || `${generatorId}PresetPicker`;
    const controls = options.controls || [];
    const generateBtnId = options.generateBtnId || `${generatorId}GenerateBtn`;
    const generateLabel = options.generateLabel || 'Generate';

    const controlRows = [];
    let currentRow = [];
    
    controls.forEach((control, index) => {
      currentRow.push(this.renderControl(control));
      if (currentRow.length === 3 || index === controls.length - 1) {
        controlRows.push(`<div class="simple-control-row">${currentRow.join('')}</div>`);
        currentRow = [];
      }
    });

    const recentPresetsId = `${generatorId}RecentPresets`;
    
    return `
      <div id="${generatorId}SimpleControls" class="generator-simple-controls ${isAdvanced ? 'hidden' : ''}">
        <div id="${recentPresetsId}"></div>
        <div id="${presetPickerId}"></div>
        
        ${controls.length > 0 ? `
          <div class="simple-mode-divider">Fine-tune</div>
          ${controlRows.join('')}
        ` : ''}
        
        <button type="button" 
                class="simple-generate-btn" 
                id="${generateBtnId}"
                onclick="GeneratorModeToggle.applyPresetAndGenerate('${generatorId}', '${options.advancedGenerateBtnId || generateBtnId}')">
          ${generateLabel}
        </button>
      </div>
    `;
  },

  applyPresetAndGenerate(generatorId, advancedGenerateBtnId) {
    const state = this.state[generatorId];
    if (!state) return;

    const preset = this.getSelectedPreset(generatorId);
    if (preset) {
      GMGSimplePresets.applyPresetToGenreEngine(preset);
    }

    const simpleValues = this.getSimpleValues(generatorId);
    this.mapSimpleToAdvanced(generatorId, simpleValues);

    if (advancedGenerateBtnId) {
      const generateBtn = document.getElementById(advancedGenerateBtnId);
      if (generateBtn) {
        generateBtn.click();
      }
    }
  },

  initPresetPicker(generatorId, containerId, options = {}) {
    if (typeof GMGSimplePresets === 'undefined') {
      console.warn('[GeneratorModeToggle] GMGSimplePresets not loaded');
      return;
    }

    const onChange = (preset) => {
      if (preset) {
        this.setPreset(generatorId, preset.id);
        
        if (options.onPresetChange) {
          options.onPresetChange(preset);
        }
      }
    };

    GMGSimplePresets.renderPresetPicker(containerId, {
      selectedPresetId: this.state[generatorId]?.selectedPresetId || null,
      onChange: onChange,
      selectId: options.selectId || `${generatorId}PresetSelect`
    });

    const recentPresetsId = `${generatorId}RecentPresets`;
    if (typeof UsageMetrics !== 'undefined') {
      UsageMetrics.renderRecentPresetsBar(recentPresetsId, (presetId) => {
        const preset = GMGSimplePresets.getPreset(presetId);
        if (preset) {
          this.setPreset(generatorId, presetId);
          GMGSimplePresets.applyPresetToGenreEngine(preset);
          
          const selectEl = document.querySelector(`#${options.selectId || `${generatorId}PresetSelect`}`);
          if (selectEl) {
            selectEl.value = presetId;
          }
          
          if (options.onPresetChange) {
            options.onPresetChange(preset);
          }
        }
      });
    }
  },

  renderRecommendedTags(containerId, themeId, options = {}) {
    if (typeof GMGSimplePresets === 'undefined') {
      console.warn('[GeneratorModeToggle] GMGSimplePresets not loaded');
      return;
    }

    const allTagPacks = (typeof GMGGenreEngine !== 'undefined' && GMGGenreEngine.state.tagPacks) 
      ? GMGGenreEngine.state.tagPacks 
      : [];

    const selectedIds = (typeof GMGGenreEngine !== 'undefined') 
      ? GMGGenreEngine.state.selectedTagPackIds 
      : [];

    const onChange = (packId, isChecked) => {
      if (typeof GMGGenreEngine !== 'undefined') {
        const current = [...GMGGenreEngine.state.selectedTagPackIds];
        if (isChecked && !current.includes(packId)) {
          current.push(packId);
        } else if (!isChecked) {
          const idx = current.indexOf(packId);
          if (idx > -1) current.splice(idx, 1);
        }
        GMGGenreEngine.setTagPacks(current);
      }
    };

    GMGSimplePresets.renderRecommendedTagPacks(containerId, themeId, {
      selectedTagPackIds: selectedIds,
      allTagPacks: allTagPacks,
      onChange: onChange
    });
  },

  getGenreCategory(themeId) {
    if (typeof GMGSimplePresets !== 'undefined') {
      return GMGSimplePresets.GENRE_DETECTION.getGenreCategory(themeId);
    }
    return 'fantasy';
  }
};

if (typeof window !== 'undefined') {
  window.GeneratorModeToggle = GeneratorModeToggle;
}
