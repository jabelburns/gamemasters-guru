/**
 * World Seed Lab
 * 
 * AI-powered dynamic content engine for custom world building.
 * Users define World Seeds (campaign concepts) and generate custom Tag Packs.
 * Custom packs integrate with the Genre Engine for unified content generation.
 */

const WorldSeedLab = {
  STORAGE_KEY: 'GMG_DYNAMIC_CONTENT_V1',

  state: {
    worldSeeds: [],
    customTagPacks: [],
    selectedSeedId: null,
    isGenerating: false
  },

  init() {
    this.loadFromStorage();
    this.renderUI();
    this.bindEvents();
  },

  loadFromStorage() {
    try {
      const stored = localStorage.getItem(this.STORAGE_KEY);
      if (stored) {
        const data = JSON.parse(stored);
        this.state.worldSeeds = data.worldSeeds || [];
        this.state.customTagPacks = data.customTagPacks || [];
      }
    } catch (e) {
      console.error('[WorldSeedLab] Failed to load from storage:', e);
    }
  },

  saveToStorage() {
    try {
      localStorage.setItem(this.STORAGE_KEY, JSON.stringify({
        worldSeeds: this.state.worldSeeds,
        customTagPacks: this.state.customTagPacks
      }));
      
      if (typeof CloudSync !== 'undefined' && CloudSync.state?.isInitialized && !CloudSync.state?.mergeInProgress) {
        CloudSync.scheduleCloudSave();
      }
    } catch (e) {
      console.error('[WorldSeedLab] Failed to save to storage:', e);
    }
  },

  renderUI() {
    const container = document.getElementById('worldSeedLabContainer');
    if (!container) return;

    container.innerHTML = `
      <div class="world-seed-lab">
        <div class="wsl-header">
          <h2>World Builder Lab</h2>
          <p class="wsl-subtitle">Create custom worlds and generate AI-powered Tag Packs</p>
        </div>

        <div class="wsl-layout">
          <div class="wsl-seeds-panel">
            <div class="wsl-panel-header">
              <h3>Your Worlds</h3>
              <button id="btnNewWorldSeed" class="btn btn-primary btn-sm">+ New World</button>
            </div>
            <div id="worldSeedList" class="wsl-seed-list">
              ${this.renderSeedList()}
            </div>
          </div>

          <div class="wsl-detail-panel">
            <div id="worldSeedDetail">
              ${this.state.selectedSeedId ? this.renderSeedDetail() : this.renderEmptyDetail()}
            </div>
          </div>
        </div>

        <div id="newWorldSeedModal" class="wsl-modal" style="display:none;">
          <div class="wsl-modal-content">
            <div class="wsl-modal-header">
              <h3>Create New World</h3>
              <button class="wsl-close-btn" onclick="WorldSeedLab.closeModal()">&times;</button>
            </div>
            <form id="newWorldSeedForm">
              <div class="wsl-form-group">
                <label for="seedName">World Name *</label>
                <input type="text" id="seedName" required placeholder="e.g., Shattered Moon Isles">
              </div>
              <div class="wsl-form-group">
                <label for="seedSummary">Summary *</label>
                <textarea id="seedSummary" required rows="4" placeholder="Describe your world concept..."></textarea>
              </div>
              <div class="wsl-form-group">
                <label>Themes (select 1-3)</label>
                <div id="themeCheckboxes" class="wsl-checkbox-grid"></div>
              </div>
              <div class="wsl-form-group">
                <label>Compatible Systems (select 1-3)</label>
                <div id="systemCheckboxes" class="wsl-checkbox-grid"></div>
              </div>
              <div class="wsl-form-group">
                <label for="seedNotes">Additional Notes</label>
                <textarea id="seedNotes" rows="2" placeholder="Optional notes for AI generation..."></textarea>
              </div>
              <div class="wsl-form-actions">
                <button type="button" class="btn btn-secondary" onclick="WorldSeedLab.closeModal()">Cancel</button>
                <button type="submit" class="btn btn-primary">Create World</button>
              </div>
            </form>
          </div>
        </div>
      </div>
    `;

    this.loadThemeOptions();
    this.loadSystemOptions();
  },

  renderSeedList() {
    if (this.state.worldSeeds.length === 0) {
      return '<div class="wsl-empty">No worlds created yet. Click "New World" to get started!</div>';
    }

    return this.state.worldSeeds.map(seed => `
      <div class="wsl-seed-item ${this.state.selectedSeedId === seed.id ? 'selected' : ''}" 
           data-seed-id="${seed.id}" onclick="WorldSeedLab.selectSeed('${seed.id}')">
        <div class="wsl-seed-name">${this.escapeHtml(seed.name)}</div>
        <div class="wsl-seed-meta">
          <span class="wsl-seed-date">${this.formatDate(seed.createdAt)}</span>
          <span class="wsl-seed-packs">${this.getPackCountForSeed(seed.id)} packs</span>
        </div>
      </div>
    `).join('');
  },

  renderEmptyDetail() {
    return `
      <div class="wsl-empty-detail">
        <div class="wsl-empty-icon">🌍</div>
        <h3>Select a World</h3>
        <p>Choose a world from the list or create a new one to start generating custom Tag Packs.</p>
      </div>
    `;
  },

  renderSeedDetail() {
    const seed = this.state.worldSeeds.find(s => s.id === this.state.selectedSeedId);
    if (!seed) return this.renderEmptyDetail();

    const packs = this.state.customTagPacks.filter(p => p.worldSeedId === seed.id);

    return `
      <div class="wsl-seed-detail">
        <div class="wsl-detail-header">
          <h3>${this.escapeHtml(seed.name)}</h3>
          <button class="btn btn-danger btn-sm" onclick="WorldSeedLab.deleteSeed('${seed.id}')">Delete World</button>
        </div>
        
        <div class="wsl-detail-section">
          <h4>Summary</h4>
          <p>${this.escapeHtml(seed.summary)}</p>
        </div>

        ${seed.themes?.length > 0 ? `
        <div class="wsl-detail-section">
          <h4>Themes</h4>
          <div class="wsl-tags">${seed.themes.map(t => `<span class="wsl-tag">${this.getThemeDisplayName(t)}</span>`).join('')}</div>
        </div>
        ` : ''}

        ${seed.systemHints?.length > 0 ? `
        <div class="wsl-detail-section">
          <h4>Compatible Systems</h4>
          <div class="wsl-tags">${seed.systemHints.map(s => `<span class="wsl-tag">${this.getSystemDisplayName(s)}</span>`).join('')}</div>
        </div>
        ` : ''}

        ${seed.notes ? `
        <div class="wsl-detail-section">
          <h4>Notes</h4>
          <p>${this.escapeHtml(seed.notes)}</p>
        </div>
        ` : ''}

        <div class="wsl-detail-section wsl-generate-section">
          <h4>AI Tag Pack Generation</h4>
          <div class="wsl-generate-controls">
            <label for="packCount">Number of packs:</label>
            <select id="packCount">
              <option value="1">1 pack</option>
              <option value="2">2 packs</option>
              <option value="3" selected>3 packs</option>
            </select>
            <button id="btnGeneratePacks" class="btn btn-primary" 
                    onclick="WorldSeedLab.generateTagPacks('${seed.id}')"
                    ${this.state.isGenerating ? 'disabled' : ''}>
              ${this.state.isGenerating ? 'Generating...' : 'Generate Tag Packs with AI'}
            </button>
          </div>
        </div>

        <div class="wsl-detail-section">
          <h4>Custom Tag Packs (${packs.length})</h4>
          <div id="customPacksList" class="wsl-packs-list">
            ${packs.length > 0 ? packs.map(pack => this.renderPackItem(pack)).join('') : 
              '<div class="wsl-empty">No custom packs yet. Generate some!</div>'}
          </div>
        </div>
      </div>
    `;
  },

  renderPackItem(pack) {
    return `
      <div class="wsl-pack-item">
        <div class="wsl-pack-header">
          <span class="wsl-pack-name">${this.escapeHtml(pack.displayName)}</span>
          <button class="btn btn-danger btn-xs" onclick="WorldSeedLab.deletePack('${pack.id}')">Remove</button>
        </div>
        <div class="wsl-pack-desc">${this.escapeHtml(pack.description)}</div>
        <div class="wsl-pack-preview">
          <strong>Sample content:</strong>
          <ul>
            ${pack.tags.npcTraits?.slice(0,2).map(t => `<li>${this.escapeHtml(t)}</li>`).join('') || ''}
            ${pack.tags.questHooks?.slice(0,1).map(t => `<li>${this.escapeHtml(t)}</li>`).join('') || ''}
          </ul>
        </div>
      </div>
    `;
  },

  async loadThemeOptions() {
    const container = document.getElementById('themeCheckboxes');
    if (!container) return;

    try {
      const res = await fetch('/api/genre-engine/themes');
      const themes = await res.json();
      
      container.innerHTML = themes.map(theme => `
        <label class="wsl-checkbox">
          <input type="checkbox" name="themes" value="${theme.id}">
          <span>${theme.display_name}</span>
        </label>
      `).join('');
    } catch (e) {
      container.innerHTML = '<em>Failed to load themes</em>';
    }
  },

  SYSTEM_DISPLAY_NAMES: {
    'DND5E': 'D&D 5E',
    'PF1': 'Pathfinder 1E',
    'PF2': 'Pathfinder 2E',
    'OSR_BASIC': 'OSR Basic',
    'OSR_ADVANCED': 'OSR Advanced',
    'GENERIC_FANTASY_SRD': 'Generic Fantasy',
    'GENERIC_2D6_NARRATIVE': '2d6 Narrative',
    'NARRATIVE_TAG_SYSTEM': 'Narrative Tag',
    'CINEMATIC_DESCRIPTOR_SYSTEM': 'Cinematic',
    'MOVES_BASED_NARRATIVE': 'Moves-Based',
    'DUAL_DICE_HEROIC': 'Dual Dice Heroic',
    'GLOOM_LODGE_INVESTIGATION': 'Investigation',
    'GRIM_PERIL_FANTASY': 'Grim Peril',
    'STARFARER_ADVENTURE': 'Starfarer',
    'CYBERPUNK_TECH_OPS': 'Cyberpunk',
    'SCIFI_SPACEFARING': 'Sci-Fi Spacefaring',
    'MECHA_ROBOTICS': 'Mecha',
    'DARK_FANTASY_HORROR': 'Dark Fantasy Horror',
    'DOOM_ENGINE': 'Doom Engine'
  },

  getSystemDisplayName(systemId) {
    return this.SYSTEM_DISPLAY_NAMES[systemId] || systemId;
  },

  getThemeDisplayName(themeId) {
    const theme = GMGGenreEngine?.state?.themes?.find(t => t.id === themeId);
    return theme?.display_name || themeId.replace(/_/g, ' ').replace(/\b\w/g, c => c.toUpperCase());
  },

  async loadSystemOptions() {
    const container = document.getElementById('systemCheckboxes');
    if (!container) return;

    const systems = [
      { id: 'DND5E', name: 'D&D 5E' },
      { id: 'PF2', name: 'Pathfinder 2E' },
      { id: 'OSR_BASIC', name: 'OSR Basic' },
      { id: 'GRIM_PERIL_FANTASY', name: 'Grim Peril' },
      { id: 'DARK_FANTASY_HORROR', name: 'Dark Fantasy Horror' },
      { id: 'NARRATIVE_TAG_SYSTEM', name: 'Narrative Tag' },
      { id: 'CYBERPUNK_TECH_OPS', name: 'Cyberpunk' },
      { id: 'SCIFI_SPACEFARING', name: 'Sci-Fi Spacefaring' },
      { id: 'MECHA_ROBOTICS', name: 'Mecha' },
      { id: 'STARFARER_ADVENTURE', name: 'Starfarer' }
    ];

    container.innerHTML = systems.map(sys => `
      <label class="wsl-checkbox">
        <input type="checkbox" name="systems" value="${sys.id}">
        <span>${sys.name}</span>
      </label>
    `).join('');
  },

  bindEvents() {
    document.getElementById('btnNewWorldSeed')?.addEventListener('click', () => this.openModal());
    document.getElementById('newWorldSeedForm')?.addEventListener('submit', (e) => this.handleCreateSeed(e));
  },

  openModal() {
    const modal = document.getElementById('newWorldSeedModal');
    if (modal) modal.style.display = 'flex';
  },

  closeModal() {
    const modal = document.getElementById('newWorldSeedModal');
    if (modal) modal.style.display = 'none';
    document.getElementById('newWorldSeedForm')?.reset();
  },

  handleCreateSeed(e) {
    e.preventDefault();

    const name = document.getElementById('seedName')?.value?.trim();
    const summary = document.getElementById('seedSummary')?.value?.trim();
    const notes = document.getElementById('seedNotes')?.value?.trim();

    const themes = Array.from(document.querySelectorAll('input[name="themes"]:checked'))
      .map(cb => cb.value).slice(0, 3);
    const systems = Array.from(document.querySelectorAll('input[name="systems"]:checked'))
      .map(cb => cb.value).slice(0, 3);

    if (!name || !summary) {
      alert('Please provide a name and summary for your world.');
      return;
    }

    const seed = {
      id: 'seed-' + Date.now(),
      name,
      summary,
      themes,
      systemHints: systems,
      notes: notes || undefined,
      createdAt: new Date().toISOString()
    };

    this.state.worldSeeds.push(seed);
    this.state.selectedSeedId = seed.id;
    this.saveToStorage();
    this.closeModal();
    this.renderUI();
    this.bindEvents();
  },

  selectSeed(seedId) {
    this.state.selectedSeedId = seedId;
    this.renderUI();
    this.bindEvents();
  },

  deleteSeed(seedId) {
    if (!confirm('Delete this world and all its custom Tag Packs?')) return;

    this.state.worldSeeds = this.state.worldSeeds.filter(s => s.id !== seedId);
    this.state.customTagPacks = this.state.customTagPacks.filter(p => p.worldSeedId !== seedId);
    
    if (this.state.selectedSeedId === seedId) {
      this.state.selectedSeedId = null;
    }

    this.saveToStorage();
    this.renderUI();
    this.bindEvents();
  },

  deletePack(packId) {
    if (!confirm('Remove this Tag Pack?')) return;

    this.state.customTagPacks = this.state.customTagPacks.filter(p => p.id !== packId);
    this.saveToStorage();
    this.renderUI();
    this.bindEvents();
  },

  async generateTagPacks(seedId) {
    const seed = this.state.worldSeeds.find(s => s.id === seedId);
    if (!seed) return;

    const countSelect = document.getElementById('packCount');
    const count = parseInt(countSelect?.value || '1', 10);

    this.state.isGenerating = true;
    this.renderUI();
    this.bindEvents();

    try {
      const res = await fetch('/api/ai/generate_tag_packs', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          worldSeed: seed,
          count
        })
      });

      if (!res.ok) {
        const err = await res.json();
        throw new Error(err.detail || 'Generation failed');
      }

      const data = await res.json();

      if (!data.success && data.message) {
        alert(data.message);
        return;
      }

      for (let i = 0; i < data.packs.length; i++) {
        const pack = data.packs[i];
        const customPack = {
          id: 'custom-' + seed.id + '-' + Date.now() + '-' + i,
          displayName: pack.displayName,
          description: pack.description,
          tags: pack.tags,
          source: 'user',
          createdAt: new Date().toISOString(),
          worldSeedId: seed.id
        };
        this.state.customTagPacks.push(customPack);
      }

      this.saveToStorage();
      alert(`Generated ${data.packs.length} Tag Pack(s) successfully!`);

    } catch (e) {
      console.error('[WorldSeedLab] Generation error:', e);
      alert('Failed to generate Tag Packs: ' + e.message);
    } finally {
      this.state.isGenerating = false;
      this.renderUI();
      this.bindEvents();
    }
  },

  getPackCountForSeed(seedId) {
    return this.state.customTagPacks.filter(p => p.worldSeedId === seedId).length;
  },

  formatDate(isoString) {
    try {
      return new Date(isoString).toLocaleDateString();
    } catch {
      return '';
    }
  },

  escapeHtml(str) {
    if (!str) return '';
    return str.replace(/[&<>"']/g, m => ({
      '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;'
    })[m]);
  },

  getCustomTagPacks() {
    return this.state.customTagPacks;
  },

  getCustomTagPacksAsTagPacks() {
    return this.state.customTagPacks.map(p => ({
      id: p.id,
      displayName: p.displayName,
      description: p.description,
      tags: p.tags
    }));
  }
};

if (typeof window !== 'undefined') {
  window.WorldSeedLab = WorldSeedLab;
}
