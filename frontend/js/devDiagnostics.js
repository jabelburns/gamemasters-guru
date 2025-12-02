/**
 * Dev Diagnostics Module
 * Developer-only state inspector for debugging GMG systems.
 * Access via /#/dev route or ?debug=1 URL parameter.
 */

const DevDiagnostics = {
  state: {
    expandedSections: {},
    showJson: {}
  },

  init() {
    console.log('[DevDiagnostics] Initializing...');
    this.render();
  },

  refreshAll() {
    console.log('[DevDiagnostics] Refreshing all data...');
    this.render();
  },

  toggleSection(sectionId) {
    this.state.expandedSections[sectionId] = !this.state.expandedSections[sectionId];
    this.render();
  },

  toggleJson(sectionId) {
    this.state.showJson[sectionId] = !this.state.showJson[sectionId];
    this.render();
  },

  escapeHtml(text) {
    if (!text) return '';
    const div = document.createElement('div');
    div.textContent = text;
    return div.innerHTML;
  },

  getThemes() {
    if (typeof GMGGenreEngine !== 'undefined') {
      return GMGGenreEngine.state.themes || [];
    }
    return [];
  },

  getTagPacks() {
    const staticPacks = typeof GMGGenreEngine !== 'undefined' 
      ? (GMGGenreEngine.state.tagPacks || []) 
      : [];
    
    const customPacks = typeof WorldSeedLab !== 'undefined'
      ? WorldSeedLab.getCustomTagPacksAsTagPacks()
      : [];
    
    return {
      static: staticPacks,
      custom: customPacks,
      all: [...staticPacks, ...customPacks]
    };
  },

  getPresets() {
    if (typeof GMGGenreEngine !== 'undefined') {
      return GMGGenreEngine.state.presets || [];
    }
    return [];
  },

  getWorldSeeds() {
    if (typeof WorldSeedLab !== 'undefined') {
      return WorldSeedLab.state.worldSeeds || [];
    }
    return [];
  },

  getCampaigns() {
    if (typeof CampaignManager !== 'undefined') {
      return CampaignManager.state.campaigns || [];
    }
    return [];
  },

  getActiveCampaign() {
    if (typeof CampaignManager !== 'undefined') {
      return CampaignManager.getActiveCampaign();
    }
    return null;
  },

  getSessionEntries() {
    if (typeof CampaignManager !== 'undefined') {
      const active = CampaignManager.getActiveCampaign();
      if (active) {
        return CampaignManager.state.sessionEntries.filter(e => e.campaignId === active.id);
      }
    }
    return [];
  },

  getCurrentSessionLabel() {
    if (typeof CampaignManager !== 'undefined') {
      return CampaignManager.state.currentSessionLabel || null;
    }
    return null;
  },

  getQuickActionsState() {
    if (typeof CampaignManager !== 'undefined') {
      return CampaignManager.state.quickActions || {};
    }
    return {};
  },

  groupEntriesByType(entries) {
    const grouped = {};
    entries.forEach(entry => {
      const type = entry.type || 'UNKNOWN';
      if (!grouped[type]) grouped[type] = [];
      grouped[type].push(entry);
    });
    return grouped;
  },

  renderSection(id, title, count, content, data) {
    const isExpanded = this.state.expandedSections[id] !== false;
    const showJson = this.state.showJson[id] === true;
    
    return `
      <div class="dev-section" style="background: var(--midnight); border: 1px solid var(--card-border); border-radius: 0.75rem; margin-bottom: 1rem; overflow: hidden;">
        <div class="dev-section-header" style="display: flex; justify-content: space-between; align-items: center; padding: 1rem; background: rgba(20, 184, 166, 0.05); cursor: pointer;" onclick="DevDiagnostics.toggleSection('${id}')">
          <div style="display: flex; align-items: center; gap: 0.75rem;">
            <span style="color: var(--arcane); font-size: 1.25rem;">${isExpanded ? '▼' : '▶'}</span>
            <h3 style="margin: 0; font-size: 1rem; color: var(--rune);">${title}</h3>
            <span style="background: var(--arcane); color: var(--obsidian); padding: 0.125rem 0.5rem; border-radius: 9999px; font-size: 0.75rem; font-weight: 600;">${count}</span>
          </div>
          <button onclick="event.stopPropagation(); DevDiagnostics.toggleJson('${id}')" style="background: ${showJson ? 'var(--mystic)' : 'var(--card-border)'}; border: none; color: white; padding: 0.25rem 0.75rem; border-radius: 0.375rem; font-size: 0.75rem; cursor: pointer;">
            ${showJson ? 'Hide JSON' : 'Show JSON'}
          </button>
        </div>
        ${isExpanded ? `
          <div class="dev-section-content" style="padding: 1rem; border-top: 1px solid var(--card-border);">
            ${showJson ? `
              <pre style="background: rgba(0,0,0,0.3); padding: 1rem; border-radius: 0.5rem; overflow-x: auto; font-size: 0.8rem; color: #a5f3fc; max-height: 400px; overflow-y: auto;">${this.escapeHtml(JSON.stringify(data, null, 2))}</pre>
            ` : content}
          </div>
        ` : ''}
      </div>
    `;
  },

  render() {
    const container = document.getElementById('devDiagnosticsContainer');
    if (!container) return;

    const themes = this.getThemes();
    const tagPacks = this.getTagPacks();
    const presets = this.getPresets();
    const worldSeeds = this.getWorldSeeds();
    const campaigns = this.getCampaigns();
    const activeCampaign = this.getActiveCampaign();
    const sessionEntries = this.getSessionEntries();
    const currentSessionLabel = this.getCurrentSessionLabel();
    const quickActionsState = this.getQuickActionsState();
    const groupedEntries = this.groupEntriesByType(sessionEntries);

    let html = `
      <div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(300px, 1fr)); gap: 1rem; margin-bottom: 1.5rem;">
        <div style="background: var(--midnight); border: 1px solid var(--card-border); border-radius: 0.75rem; padding: 1rem;">
          <div style="color: var(--steel); font-size: 0.875rem; margin-bottom: 0.25rem;">Themes</div>
          <div style="color: var(--arcane); font-size: 2rem; font-weight: 700;">${themes.length}</div>
        </div>
        <div style="background: var(--midnight); border: 1px solid var(--card-border); border-radius: 0.75rem; padding: 1rem;">
          <div style="color: var(--steel); font-size: 0.875rem; margin-bottom: 0.25rem;">Tag Packs (Static + Custom)</div>
          <div style="color: var(--arcane); font-size: 2rem; font-weight: 700;">${tagPacks.static.length} + ${tagPacks.custom.length}</div>
        </div>
        <div style="background: var(--midnight); border: 1px solid var(--card-border); border-radius: 0.75rem; padding: 1rem;">
          <div style="color: var(--steel); font-size: 0.875rem; margin-bottom: 0.25rem;">Genre Presets</div>
          <div style="color: var(--arcane); font-size: 2rem; font-weight: 700;">${presets.length}</div>
        </div>
        <div style="background: var(--midnight); border: 1px solid var(--card-border); border-radius: 0.75rem; padding: 1rem;">
          <div style="color: var(--steel); font-size: 0.875rem; margin-bottom: 0.25rem;">World Seeds</div>
          <div style="color: var(--mystic); font-size: 2rem; font-weight: 700;">${worldSeeds.length}</div>
        </div>
        <div style="background: var(--midnight); border: 1px solid var(--card-border); border-radius: 0.75rem; padding: 1rem;">
          <div style="color: var(--steel); font-size: 0.875rem; margin-bottom: 0.25rem;">Campaigns</div>
          <div style="color: var(--mystic); font-size: 2rem; font-weight: 700;">${campaigns.length}</div>
        </div>
        <div style="background: var(--midnight); border: 1px solid var(--card-border); border-radius: 0.75rem; padding: 1rem;">
          <div style="color: var(--steel); font-size: 0.875rem; margin-bottom: 0.25rem;">Session Entries (Active)</div>
          <div style="color: var(--sigil); font-size: 2rem; font-weight: 700;">${sessionEntries.length}</div>
        </div>
      </div>

      ${activeCampaign ? `
        <div style="background: linear-gradient(135deg, rgba(20, 184, 166, 0.1), rgba(140, 75, 255, 0.1)); border: 1px solid var(--arcane); border-radius: 0.75rem; padding: 1rem; margin-bottom: 1.5rem;">
          <div style="display: flex; align-items: center; gap: 0.5rem; margin-bottom: 0.75rem;">
            <span style="color: var(--arcane); font-size: 1.25rem;">⚡</span>
            <h3 style="margin: 0; color: var(--arcane);">Active Campaign</h3>
          </div>
          <div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); gap: 0.75rem;">
            <div><span style="color: var(--steel);">ID:</span> <span style="color: var(--rune); font-family: var(--font-mono); font-size: 0.85rem;">${activeCampaign.id}</span></div>
            <div><span style="color: var(--steel);">Name:</span> <span style="color: var(--rune);">${this.escapeHtml(activeCampaign.name)}</span></div>
            <div><span style="color: var(--steel);">System:</span> <span style="color: var(--rune);">${activeCampaign.primarySystemId}</span></div>
            <div><span style="color: var(--steel);">Theme:</span> <span style="color: var(--rune);">${activeCampaign.primaryThemeId || 'None'}</span></div>
            <div><span style="color: var(--steel);">Tag Packs:</span> <span style="color: var(--rune);">${(activeCampaign.primaryTagPackIds || []).length} selected</span></div>
            ${currentSessionLabel ? `<div><span style="color: var(--steel);">Current Session:</span> <span style="color: var(--sigil);">${this.escapeHtml(currentSessionLabel)}</span></div>` : ''}
          </div>
        </div>
      ` : `
        <div style="background: rgba(217, 59, 59, 0.1); border: 1px solid var(--inferno); border-radius: 0.75rem; padding: 1rem; margin-bottom: 1.5rem; text-align: center;">
          <span style="color: var(--inferno);">No active campaign</span>
        </div>
      `}
    `;

    html += this.renderSection('themes', 'Themes', themes.length, `
      <div style="display: flex; flex-wrap: wrap; gap: 0.5rem;">
        ${themes.map(t => `
          <span style="background: rgba(20, 184, 166, 0.15); color: var(--arcane); padding: 0.25rem 0.75rem; border-radius: 9999px; font-size: 0.8rem;">
            ${t.id}
          </span>
        `).join('')}
      </div>
    `, themes);

    html += this.renderSection('tagpacks', 'Tag Packs', tagPacks.all.length, `
      <div style="margin-bottom: 1rem;">
        <h4 style="color: var(--steel); font-size: 0.85rem; margin: 0 0 0.5rem;">Static (${tagPacks.static.length})</h4>
        <div style="display: flex; flex-wrap: wrap; gap: 0.5rem;">
          ${tagPacks.static.map(t => `
            <span style="background: rgba(20, 184, 166, 0.15); color: var(--arcane); padding: 0.25rem 0.75rem; border-radius: 9999px; font-size: 0.8rem;">
              ${t.id}
            </span>
          `).join('')}
        </div>
      </div>
      ${tagPacks.custom.length > 0 ? `
        <div>
          <h4 style="color: var(--steel); font-size: 0.85rem; margin: 0 0 0.5rem;">Custom (${tagPacks.custom.length})</h4>
          <div style="display: flex; flex-wrap: wrap; gap: 0.5rem;">
            ${tagPacks.custom.map(t => `
              <span style="background: rgba(140, 75, 255, 0.15); color: var(--mystic); padding: 0.25rem 0.75rem; border-radius: 9999px; font-size: 0.8rem;">
                ${t.id || t.displayName}
              </span>
            `).join('')}
          </div>
        </div>
      ` : ''}
    `, tagPacks);

    html += this.renderSection('presets', 'Genre Presets', presets.length, `
      <div style="display: flex; flex-wrap: wrap; gap: 0.5rem;">
        ${presets.map(p => `
          <span style="background: rgba(233, 196, 106, 0.15); color: var(--sigil); padding: 0.25rem 0.75rem; border-radius: 9999px; font-size: 0.8rem;">
            ${p.id}
          </span>
        `).join('')}
      </div>
    `, presets);

    html += this.renderSection('worldseeds', 'World Seeds', worldSeeds.length, `
      ${worldSeeds.length > 0 ? `
        <div style="display: flex; flex-direction: column; gap: 0.5rem;">
          ${worldSeeds.map(s => `
            <div style="background: rgba(140, 75, 255, 0.1); padding: 0.75rem; border-radius: 0.5rem; border-left: 3px solid var(--mystic);">
              <div style="font-weight: 600; color: var(--rune);">${this.escapeHtml(s.name)}</div>
              <div style="font-size: 0.8rem; color: var(--steel); margin-top: 0.25rem;">${this.escapeHtml(s.summary || '').slice(0, 100)}${(s.summary || '').length > 100 ? '...' : ''}</div>
              <div style="font-size: 0.75rem; color: var(--steel); margin-top: 0.25rem; font-family: var(--font-mono);">ID: ${s.id}</div>
            </div>
          `).join('')}
        </div>
      ` : '<p style="color: var(--steel); font-style: italic;">No world seeds created yet.</p>'}
    `, worldSeeds);

    html += this.renderSection('campaigns', 'Campaigns', campaigns.length, `
      ${campaigns.length > 0 ? `
        <div style="display: flex; flex-direction: column; gap: 0.5rem;">
          ${campaigns.map(c => `
            <div style="background: rgba(20, 184, 166, 0.1); padding: 0.75rem; border-radius: 0.5rem; border-left: 3px solid ${c.id === (activeCampaign?.id) ? 'var(--arcane)' : 'var(--card-border)'};">
              <div style="display: flex; justify-content: space-between; align-items: center;">
                <div style="font-weight: 600; color: var(--rune);">${this.escapeHtml(c.name)}</div>
                ${c.id === (activeCampaign?.id) ? '<span style="background: var(--arcane); color: var(--obsidian); padding: 0.1rem 0.5rem; border-radius: 9999px; font-size: 0.7rem; font-weight: 600;">ACTIVE</span>' : ''}
              </div>
              <div style="font-size: 0.8rem; color: var(--steel); margin-top: 0.25rem;">System: ${c.primarySystemId} | Theme: ${c.primaryThemeId || 'None'}</div>
              <div style="font-size: 0.75rem; color: var(--steel); margin-top: 0.25rem; font-family: var(--font-mono);">ID: ${c.id}</div>
            </div>
          `).join('')}
        </div>
      ` : '<p style="color: var(--steel); font-style: italic;">No campaigns created yet.</p>'}
    `, campaigns);

    html += this.renderSection('entries', 'Session Entries (Active Campaign)', sessionEntries.length, `
      ${sessionEntries.length > 0 ? `
        <div style="margin-bottom: 1rem;">
          <h4 style="color: var(--steel); font-size: 0.85rem; margin: 0 0 0.5rem;">By Type</h4>
          <div style="display: flex; flex-wrap: wrap; gap: 0.5rem;">
            ${Object.entries(groupedEntries).map(([type, entries]) => `
              <span style="background: rgba(233, 196, 106, 0.15); color: var(--sigil); padding: 0.25rem 0.75rem; border-radius: 9999px; font-size: 0.8rem;">
                ${type}: ${entries.length}
              </span>
            `).join('')}
          </div>
        </div>
        <div style="display: flex; flex-direction: column; gap: 0.5rem; max-height: 300px; overflow-y: auto;">
          ${sessionEntries.slice(0, 20).map(e => `
            <div style="background: rgba(0,0,0,0.2); padding: 0.5rem 0.75rem; border-radius: 0.375rem; display: flex; justify-content: space-between; align-items: center;">
              <div>
                <span style="color: var(--rune);">${this.escapeHtml(e.label || 'Untitled')}</span>
                <span style="color: var(--steel); font-size: 0.75rem; margin-left: 0.5rem;">${e.type}</span>
                ${e.pinned ? '<span style="color: var(--sigil); margin-left: 0.5rem;">📌</span>' : ''}
                ${e.gmNotes ? '<span style="color: var(--sigil); margin-left: 0.25rem;">📝</span>' : ''}
                ${e.sessionLabel ? `<span style="color: var(--mystic); font-size: 0.7rem; margin-left: 0.5rem;">[${this.escapeHtml(e.sessionLabel)}]</span>` : ''}
              </div>
              <span style="color: var(--steel); font-size: 0.7rem; font-family: var(--font-mono);">${new Date(e.timestamp).toLocaleDateString()}</span>
            </div>
          `).join('')}
          ${sessionEntries.length > 20 ? `<p style="color: var(--steel); font-size: 0.8rem; text-align: center;">...and ${sessionEntries.length - 20} more</p>` : ''}
        </div>
      ` : '<p style="color: var(--steel); font-style: italic;">No session entries for active campaign.</p>'}
    `, sessionEntries);

    html += this.renderSection('quickactions', 'Quick Actions State', Object.keys(quickActionsState).length, `
      <div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(150px, 1fr)); gap: 0.5rem;">
        ${Object.entries(quickActionsState).map(([key, value]) => `
          <div style="background: rgba(0,0,0,0.2); padding: 0.5rem 0.75rem; border-radius: 0.375rem;">
            <div style="color: var(--steel); font-size: 0.75rem;">${key}</div>
            <div style="color: var(--rune); font-weight: 500;">${typeof value === 'boolean' ? (value ? '✓ On' : '✗ Off') : value}</div>
          </div>
        `).join('') || '<p style="color: var(--steel); font-style: italic;">No quick actions state.</p>'}
      </div>
    `, quickActionsState);

    html += `
      <div style="margin-top: 2rem; padding: 1rem; background: rgba(0,0,0,0.3); border-radius: 0.75rem; text-align: center;">
        <p style="color: var(--steel); font-size: 0.85rem; margin: 0;">
          Dev Diagnostics Panel | Access: <code style="background: rgba(20, 184, 166, 0.2); padding: 0.125rem 0.5rem; border-radius: 0.25rem; font-family: var(--font-mono);">/#/dev</code> or <code style="background: rgba(20, 184, 166, 0.2); padding: 0.125rem 0.5rem; border-radius: 0.25rem; font-family: var(--font-mono);">?debug=1</code>
        </p>
      </div>
    `;

    container.innerHTML = html;
    console.log('[DevDiagnostics] Rendered with:', {
      themes: themes.length,
      tagPacks: tagPacks.all.length,
      presets: presets.length,
      worldSeeds: worldSeeds.length,
      campaigns: campaigns.length,
      sessionEntries: sessionEntries.length
    });
  }
};

if (typeof window !== 'undefined') {
  window.DevDiagnostics = DevDiagnostics;
}
