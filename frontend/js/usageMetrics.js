/**
 * Usage Metrics Module
 * 
 * Lightweight analytics for tracking generator and preset usage.
 * Client-side only, no PII collected.
 */

const UsageMetrics = {
  STORAGE_KEY: 'gmg_usage_metrics',
  MAX_RECENT_PRESETS: 10,

  state: {
    generatorCalls: {},
    presetSelections: {},
    recentPresets: [],
    lastUpdated: null
  },

  init() {
    this.loadFromStorage();
    console.log('[UsageMetrics] Initialized:', {
      generators: Object.keys(this.state.generatorCalls).length,
      presets: Object.keys(this.state.presetSelections).length,
      recentPresets: this.state.recentPresets.length
    });
  },

  loadFromStorage() {
    try {
      const stored = localStorage.getItem(this.STORAGE_KEY);
      if (stored) {
        const data = JSON.parse(stored);
        this.state.generatorCalls = data.generatorCalls || {};
        this.state.presetSelections = data.presetSelections || {};
        this.state.recentPresets = data.recentPresets || [];
        this.state.lastUpdated = data.lastUpdated || null;
      }
    } catch (e) {
      console.error('[UsageMetrics] Failed to load from storage:', e);
    }
  },

  saveToStorage() {
    try {
      this.state.lastUpdated = new Date().toISOString();
      localStorage.setItem(this.STORAGE_KEY, JSON.stringify(this.state));
    } catch (e) {
      console.error('[UsageMetrics] Failed to save to storage:', e);
    }
  },

  incGeneratorCall(generatorType) {
    if (!generatorType) return;
    
    const type = generatorType.toLowerCase();
    this.state.generatorCalls[type] = (this.state.generatorCalls[type] || 0) + 1;
    this.saveToStorage();
    
    console.log('[UsageMetrics] Generator call:', type, this.state.generatorCalls[type]);
  },

  incPresetSelection(presetId) {
    if (!presetId) return;
    
    this.state.presetSelections[presetId] = (this.state.presetSelections[presetId] || 0) + 1;
    
    const recentIndex = this.state.recentPresets.indexOf(presetId);
    if (recentIndex > -1) {
      this.state.recentPresets.splice(recentIndex, 1);
    }
    this.state.recentPresets.unshift(presetId);
    
    if (this.state.recentPresets.length > this.MAX_RECENT_PRESETS) {
      this.state.recentPresets = this.state.recentPresets.slice(0, this.MAX_RECENT_PRESETS);
    }
    
    this.saveToStorage();
    
    console.log('[UsageMetrics] Preset selection:', presetId, this.state.presetSelections[presetId]);
  },

  getGeneratorCalls() {
    return { ...this.state.generatorCalls };
  },

  getPresetSelections() {
    return { ...this.state.presetSelections };
  },

  getRecentPresets(limit = 3) {
    return this.state.recentPresets.slice(0, limit);
  },

  getTopPresets(limit = 3) {
    return Object.entries(this.state.presetSelections)
      .sort((a, b) => b[1] - a[1])
      .slice(0, limit)
      .map(([presetId, count]) => ({ presetId, count }));
  },

  getTopGenerators(limit = 5) {
    return Object.entries(this.state.generatorCalls)
      .sort((a, b) => b[1] - a[1])
      .slice(0, limit)
      .map(([type, count]) => ({ type, count }));
  },

  getTotalGeneratorCalls() {
    return Object.values(this.state.generatorCalls).reduce((a, b) => a + b, 0);
  },

  getTotalPresetSelections() {
    return Object.values(this.state.presetSelections).reduce((a, b) => a + b, 0);
  },

  clearMetrics() {
    this.state = {
      generatorCalls: {},
      presetSelections: {},
      recentPresets: [],
      lastUpdated: null
    };
    this.saveToStorage();
    console.log('[UsageMetrics] Metrics cleared');
  },

  renderDebugPanel(containerId) {
    const container = document.getElementById(containerId);
    if (!container) return;

    const topGenerators = this.getTopGenerators(5);
    const topPresets = this.getTopPresets(5);
    const recentPresets = this.getRecentPresets(5);
    const prepContext = CampaignManager?.getSessionPrepContext?.() || null;

    container.innerHTML = `
      <div class="usage-metrics-debug">
        <h4>Usage Metrics Debug</h4>
        
        <div class="metrics-section">
          <h5>Generator Calls (Total: ${this.getTotalGeneratorCalls()})</h5>
          ${topGenerators.length > 0 ? `
            <ul>
              ${topGenerators.map(g => `<li>${g.type}: ${g.count}</li>`).join('')}
            </ul>
          ` : '<p>No generator calls yet</p>'}
        </div>
        
        <div class="metrics-section">
          <h5>Preset Selections (Total: ${this.getTotalPresetSelections()})</h5>
          ${topPresets.length > 0 ? `
            <ul>
              ${topPresets.map(p => `<li>${p.presetId}: ${p.count}</li>`).join('')}
            </ul>
          ` : '<p>No preset selections yet</p>'}
        </div>
        
        <div class="metrics-section">
          <h5>Recent Presets</h5>
          ${recentPresets.length > 0 ? `
            <ul>
              ${recentPresets.map(p => `<li>${p}</li>`).join('')}
            </ul>
          ` : '<p>No recent presets</p>'}
        </div>
        
        <div class="metrics-section">
          <h5>Session Prep Context</h5>
          ${prepContext ? `
            <pre>${JSON.stringify(prepContext, null, 2)}</pre>
          ` : '<p>No session prep context</p>'}
        </div>
        
        <div class="metrics-section">
          <h5>Current Generator Context</h5>
          <pre>${JSON.stringify(CampaignManager?.getGeneratorContext?.() || {}, null, 2)}</pre>
        </div>
        
        <button class="btn btn-sm btn-secondary" onclick="UsageMetrics.clearMetrics(); UsageMetrics.renderDebugPanel('${containerId}');">
          Clear Metrics
        </button>
        
        <p class="metrics-timestamp">Last updated: ${this.state.lastUpdated || 'Never'}</p>
      </div>
    `;
  },

  renderRecentPresetsBar(containerId, onSelectPreset) {
    const container = document.getElementById(containerId);
    if (!container) return;

    const recentPresets = this.getRecentPresets(3);
    
    if (recentPresets.length === 0) {
      container.innerHTML = '';
      return;
    }

    const presetLabels = this.getPresetLabels();

    container.innerHTML = `
      <div class="recent-presets-bar">
        <span class="recent-presets-label">Recently used:</span>
        <div class="recent-presets-buttons">
          ${recentPresets.map(presetId => `
            <button class="recent-preset-btn" data-preset-id="${presetId}" title="Quick select ${presetLabels[presetId] || presetId}">
              ${presetLabels[presetId] || presetId}
            </button>
          `).join('')}
        </div>
      </div>
    `;

    container.querySelectorAll('.recent-preset-btn').forEach(btn => {
      btn.addEventListener('click', () => {
        const presetId = btn.dataset.presetId;
        if (typeof onSelectPreset === 'function') {
          onSelectPreset(presetId);
        }
      });
    });
  },

  getPresetLabels() {
    if (typeof GMGSimplePresets !== 'undefined' && GMGSimplePresets.getAllPresets) {
      const labels = {};
      const allPresets = GMGSimplePresets.getAllPresets();
      Object.values(allPresets).flat().forEach(preset => {
        if (preset.id) {
          labels[preset.id] = preset.label || preset.id;
        }
      });
      return labels;
    }
    return {};
  }
};

if (typeof window !== 'undefined') {
  window.UsageMetrics = UsageMetrics;
}
