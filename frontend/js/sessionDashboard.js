/**
 * Session Dashboard / GM Screen
 * 
 * Unified "run a game" interface that combines:
 * - Campaign header with session controls + timer
 * - Quick Actions toolbar
 * - Pinned items panel
 * - Entry detail pane with GM notes
 * - Mini session log
 * 
 * Fully integrates with CampaignManager for state management.
 */

const SessionDashboard = {
  state: {
    selectedEntryId: null,
    elapsedSeconds: 0,
    timerStartTime: null,
    timerInterval: null,
    currentSessionOnly: true,
    isInitialized: false,
    searchQuery: '',
    typeFilter: 'all',
    aiDetailsCollapsed: {},
    notesSaveStatus: null,
    mobileActiveTab: 'actions',
    showKeyboardHelp: false
  },

  keyboardShortcuts: {
    'n': { action: 'newNpc', label: 'N', description: 'New NPC' },
    'q': { action: 'newQuest', label: 'Q', description: 'New Quest' },
    'e': { action: 'newEncounter', label: 'E', description: 'New Encounter' },
    'l': { action: 'newLocation', label: 'L', description: 'New Location' },
    'i': { action: 'newItem', label: 'I', description: 'New Item' },
    's': { action: 'focusSearch', label: 'S', description: 'Focus Search' },
    'p': { action: 'togglePinned', label: 'P', description: 'Toggle Pinned Panel' },
    '?': { action: 'showHelp', label: '?', description: 'Keyboard Shortcuts' },
    'Escape': { action: 'clearSelection', label: 'Esc', description: 'Clear Selection' }
  },

  init() {
    if (this.state.isInitialized) return;
    this.state.isInitialized = true;
    this.bindKeyboardShortcuts();
    console.log('[SessionDashboard] Initialized');
  },

  isInputFocused() {
    const activeEl = document.activeElement;
    if (!activeEl) return false;
    const tagName = activeEl.tagName.toLowerCase();
    return tagName === 'input' || tagName === 'textarea' || activeEl.isContentEditable;
  },

  bindKeyboardShortcuts() {
    if (this._keyboardBound) return;
    this._keyboardBound = true;

    window.addEventListener('keydown', (e) => {
      const container = document.getElementById('sessionDashboardContainer');
      if (!container || container.style.display === 'none') return;
      if (this.isInputFocused() && e.key !== 'Escape') return;

      const key = e.key.toLowerCase();
      const shortcut = this.keyboardShortcuts[e.key] || this.keyboardShortcuts[key];
      
      if (!shortcut) return;

      switch (shortcut.action) {
        case 'newNpc':
          e.preventDefault();
          window.location.hash = '#/creatures';
          break;
        case 'newQuest':
          e.preventDefault();
          window.location.hash = '#/quests';
          break;
        case 'newEncounter':
          e.preventDefault();
          window.location.hash = '#/encounter-pack';
          break;
        case 'newLocation':
          e.preventDefault();
          window.location.hash = '#/town-hub';
          break;
        case 'newItem':
          e.preventDefault();
          window.location.hash = '#/items';
          break;
        case 'focusSearch':
          e.preventDefault();
          const searchInput = document.getElementById('sessionLogSearch');
          if (searchInput) {
            searchInput.focus();
            searchInput.select();
          }
          break;
        case 'togglePinned':
          e.preventDefault();
          this.cyclePinnedSelection(e.shiftKey ? -1 : 1);
          break;
        case 'showHelp':
          e.preventDefault();
          this.toggleKeyboardHelp();
          break;
        case 'clearSelection':
          e.preventDefault();
          if (this.state.showKeyboardHelp) {
            this.toggleKeyboardHelp();
          } else {
            this.state.selectedEntryId = null;
            this.refresh();
          }
          break;
      }
    });
  },

  cyclePinnedSelection(direction) {
    const campaign = CampaignManager.getActiveCampaign();
    if (!campaign) return;
    
    const entries = CampaignManager.getSessionEntriesForCampaign(campaign.id);
    const pinnedEntries = entries.filter(e => e.pinned);
    if (pinnedEntries.length === 0) return;

    const currentIndex = pinnedEntries.findIndex(e => e.id === this.state.selectedEntryId);
    let newIndex;
    
    if (currentIndex === -1) {
      newIndex = direction > 0 ? 0 : pinnedEntries.length - 1;
    } else {
      newIndex = (currentIndex + direction + pinnedEntries.length) % pinnedEntries.length;
    }
    
    this.state.selectedEntryId = pinnedEntries[newIndex].id;
    this.refresh();
  },

  toggleKeyboardHelp() {
    this.state.showKeyboardHelp = !this.state.showKeyboardHelp;
    this.renderKeyboardHelpOverlay();
  },

  renderKeyboardHelpOverlay() {
    let overlay = document.getElementById('keyboardHelpOverlay');
    
    if (!this.state.showKeyboardHelp) {
      if (overlay) overlay.remove();
      return;
    }

    if (!overlay) {
      overlay = document.createElement('div');
      overlay.id = 'keyboardHelpOverlay';
      overlay.className = 'keyboard-help-overlay';
      document.body.appendChild(overlay);
    }

    const shortcuts = Object.values(this.keyboardShortcuts);
    overlay.innerHTML = `
      <div class="keyboard-help-modal">
        <div class="keyboard-help-header">
          <h3>Keyboard Shortcuts</h3>
          <button class="keyboard-help-close" onclick="SessionDashboard.toggleKeyboardHelp()">&times;</button>
        </div>
        <div class="keyboard-help-content">
          ${shortcuts.map(s => `
            <div class="keyboard-shortcut-row">
              <kbd>${s.label}</kbd>
              <span>${s.description}</span>
            </div>
          `).join('')}
        </div>
        <div class="keyboard-help-footer">
          Press <kbd>Esc</kbd> or <kbd>?</kbd> to close
        </div>
      </div>
    `;

    overlay.addEventListener('click', (e) => {
      if (e.target === overlay) this.toggleKeyboardHelp();
    });
  },

  renderUI(container) {
    const campaign = CampaignManager.getActiveCampaign();
    
    if (!campaign) {
      container.innerHTML = this.renderNoCampaign();
      return;
    }

    const allEntries = CampaignManager.getSessionEntriesForCampaign(campaign.id);
    const pinnedEntries = allEntries.filter(e => e.pinned);
    const currentSessionLabel = CampaignManager.getCurrentSessionLabel();

    const activeTab = this.state.mobileActiveTab;
    
    container.innerHTML = `
      <div class="session-dashboard">
        ${this.renderHeader(campaign, currentSessionLabel)}
        
        <div class="session-container">
          <aside class="session-left ${activeTab === 'pinned' ? 'mobile-active' : ''}">
            ${this.renderPinnedPanel(pinnedEntries)}
          </aside>
          
          <main class="session-center">
            ${this.renderQuickActions()}
            ${this.renderDetailPane(pinnedEntries, allEntries)}
          </main>
          
          <aside class="session-right ${activeTab === 'log' ? 'mobile-active' : ''}">
            ${this.renderSessionLog(allEntries, currentSessionLabel)}
          </aside>
        </div>
        
        ${this.renderMobileTabBar()}
      </div>
    `;

    this.bindEvents();
    this.bindMobileTabEvents();
    this.startTimer();
  },

  renderMobileTabBar() {
    const activeTab = this.state.mobileActiveTab;
    return `
      <div class="mobile-tab-bar">
        <button class="mobile-tab ${activeTab === 'actions' ? 'active' : ''}" data-tab="actions">
          <span class="mobile-tab-icon">⚡</span>
          <span class="mobile-tab-label">Actions</span>
        </button>
        <button class="mobile-tab ${activeTab === 'pinned' ? 'active' : ''}" data-tab="pinned">
          <span class="mobile-tab-icon">📌</span>
          <span class="mobile-tab-label">Pinned</span>
        </button>
        <button class="mobile-tab ${activeTab === 'detail' ? 'active' : ''}" data-tab="detail">
          <span class="mobile-tab-icon">📋</span>
          <span class="mobile-tab-label">Detail</span>
        </button>
        <button class="mobile-tab ${activeTab === 'log' ? 'active' : ''}" data-tab="log">
          <span class="mobile-tab-icon">📜</span>
          <span class="mobile-tab-label">Log</span>
        </button>
      </div>
    `;
  },

  bindMobileTabEvents() {
    document.querySelectorAll('.mobile-tab').forEach(tab => {
      if (tab._mobileTabBound) return;
      tab._mobileTabBound = true;
      
      tab.addEventListener('click', () => {
        const newTab = tab.dataset.tab;
        this.state.mobileActiveTab = newTab;
        
        document.querySelectorAll('.mobile-tab').forEach(t => t.classList.remove('active'));
        tab.classList.add('active');
        
        document.querySelector('.session-left')?.classList.remove('mobile-active');
        document.querySelector('.session-right')?.classList.remove('mobile-active');
        
        if (newTab === 'pinned') {
          document.querySelector('.session-left')?.classList.add('mobile-active');
        } else if (newTab === 'log') {
          document.querySelector('.session-right')?.classList.add('mobile-active');
        }
      });
    });
  },

  renderNoCampaign() {
    return `
      <div class="session-dashboard">
        <div class="session-no-campaign">
          <div class="no-campaign-icon">🎲</div>
          <h2>No Active Campaign</h2>
          <p>You need an active campaign to use the GM Screen.</p>
          <p>Create or activate a campaign in the Campaign Manager to get started.</p>
          <div class="no-campaign-actions">
            <a href="#/campaign-manager" class="btn btn-primary">
              <span>📋</span> Go to Campaign Manager
            </a>
            <a href="#/campaigns/new" class="btn btn-secondary">
              <span>✨</span> Quick Start: New Game Wizard
            </a>
          </div>
        </div>
      </div>
    `;
  },

  renderHeader(campaign, currentSessionLabel) {
    const systemName = CampaignManager.getSystemDisplayName(campaign.primarySystemId);
    const themeName = campaign.primaryThemeId 
      ? CampaignManager.getThemeDisplayName(campaign.primaryThemeId) 
      : null;

    return `
      <header class="session-header">
        <div class="session-header-left">
          <div class="session-campaign-info">
            <h1 class="session-campaign-name">${this.escapeHtml(campaign.name)}</h1>
            <div class="session-campaign-meta">
              <span class="meta-badge system">${systemName}</span>
              ${themeName ? `<span class="meta-badge theme">${themeName}</span>` : ''}
            </div>
          </div>
        </div>
        
        <div class="session-header-center">
          <div class="session-controls">
            <div class="session-label-control">
              ${currentSessionLabel 
                ? `<span class="current-session-badge">📍 ${this.escapeHtml(currentSessionLabel)}</span>`
                : `<span class="no-session-badge">No session active</span>`
              }
            </div>
            <div class="session-buttons">
              <button class="btn btn-sm btn-primary" id="btnSetSessionLabel">
                ${currentSessionLabel ? 'Change Session' : 'Start Session'}
              </button>
              ${currentSessionLabel ? `
                <button class="btn btn-sm btn-secondary" id="btnClearSession">
                  End Session
                </button>
              ` : ''}
            </div>
          </div>
        </div>
        
        <div class="session-header-right">
          <div class="session-timer" id="sessionTimer">
            <span class="timer-icon">⏱️</span>
            <span class="timer-value">00:00:00</span>
          </div>
          <div class="session-header-actions">
            <a href="#/region-map" class="btn btn-sm btn-icon" title="Region Map">
              🗺️
            </a>
            <button class="btn btn-sm btn-icon" id="btnShareCampaign" title="Share Campaign with Players">
              🔗
            </button>
            <button class="btn btn-sm btn-icon" id="btnExportSession" title="Export Campaign">
              📤
            </button>
            <button class="btn btn-sm btn-icon" id="btnPrintSession" title="Print View">
              🖨️
            </button>
          </div>
        </div>
      </header>
    `;
  },

  renderPinnedPanel(pinnedEntries) {
    const grouped = this.groupEntriesByType(pinnedEntries);
    const groupOrder = ['NPC', 'CREATURE', 'QUEST', 'ENCOUNTER', 'LOCATION', 'ITEM', 'LOOT', 'DUNGEON', 'FACTION', 'SHOP', 'TAVERN', 'PUZZLE', 'GENERIC'];

    return `
      <div class="pinned-panel">
        <div class="panel-header">
          <h3><span>📌</span> Pinned Items</h3>
          <div class="panel-header-right">
            <button class="btn-help-kbd" title="Keyboard shortcuts (?)" onclick="SessionDashboard.toggleKeyboardHelp()">?</button>
            <span class="pinned-count">${pinnedEntries.length}</span>
          </div>
        </div>
        <div class="pinned-content">
          ${pinnedEntries.length === 0 
            ? `<div class="pinned-empty">
                <p>No pinned items yet.</p>
                <p class="hint">Pin important items from the session log for quick access.</p>
                <p class="hint">Press <kbd>?</kbd> for keyboard shortcuts</p>
               </div>`
            : groupOrder
                .filter(type => grouped[type]?.length > 0)
                .map(type => this.renderPinnedGroup(type, grouped[type], pinnedEntries))
                .join('')
          }
        </div>
      </div>
    `;
  },

  renderPinnedGroup(type, entries, allPinnedEntries) {
    const icon = CampaignManager.getEntryTypeIcon(type);
    const typeColor = this.getTypeColor(type);
    
    const sortedEntries = [...entries].sort((a, b) => {
      const aOrder = a.orderIndex ?? 999;
      const bOrder = b.orderIndex ?? 999;
      return aOrder - bOrder;
    });

    return `
      <div class="pinned-group" style="--type-color: ${typeColor};">
        <div class="pinned-group-header">
          <span>${icon} ${type}s</span>
          <span class="group-count">${entries.length}</span>
        </div>
        <div class="pinned-group-items">
          ${sortedEntries.map((entry, idx) => `
            <div class="pinned-item ${this.state.selectedEntryId === entry.id ? 'selected' : ''}" 
                 data-entry-id="${entry.id}">
              <div class="pinned-item-content">
                <span class="pinned-item-label">${this.escapeHtml(entry.label || 'Unnamed')}</span>
              </div>
              <div class="pinned-item-actions">
                ${idx > 0 ? `<button class="pinned-move-btn pinned-move-up" data-entry-id="${entry.id}" title="Move up">▲</button>` : '<span class="pinned-move-placeholder"></span>'}
                ${idx < sortedEntries.length - 1 ? `<button class="pinned-move-btn pinned-move-down" data-entry-id="${entry.id}" title="Move down">▼</button>` : '<span class="pinned-move-placeholder"></span>'}
                <button class="pinned-unpin-btn" data-entry-id="${entry.id}" title="Unpin">✕</button>
              </div>
            </div>
          `).join('')}
        </div>
      </div>
    `;
  },

  handleMovePinned(entryId, direction) {
    const campaign = CampaignManager.getActiveCampaign();
    if (!campaign) return;

    const entries = CampaignManager.getSessionEntriesForCampaign(campaign.id);
    const entry = entries.find(e => e.id === entryId);
    if (!entry || !entry.pinned) return;

    const sameTypePinned = entries
      .filter(e => e.pinned && e.type === entry.type)
      .sort((a, b) => (a.orderIndex ?? 999) - (b.orderIndex ?? 999));

    const currentIndex = sameTypePinned.findIndex(e => e.id === entryId);
    const newIndex = currentIndex + direction;

    if (newIndex < 0 || newIndex >= sameTypePinned.length) return;

    sameTypePinned.forEach((e, idx) => {
      const newOrder = idx === currentIndex ? newIndex : 
                       idx === newIndex ? currentIndex : idx;
      CampaignManager.updateSessionEntry(e.id, { orderIndex: newOrder });
    });

    this.refresh();
  },

  renderQuickActions() {
    const hasCampaign = !!CampaignManager.getActiveCampaign();
    
    return `
      <div class="quick-actions-toolbar">
        <div class="quick-actions-header">
          <h3><span>⚡</span> Quick Actions</h3>
          ${hasCampaign ? `
            <button class="session-prep-btn" onclick="SessionPrep.openPrepModal()" title="Generate a complete session kit">
              <span class="session-prep-btn-icon">🎬</span>
              <span class="session-prep-btn-text">Prep Session</span>
            </button>
          ` : ''}
        </div>
        <div id="sessionKitContainer"></div>
        <div class="quick-actions-grid">
          <a href="#/creatures" class="quick-action-btn">
            <span class="qa-icon">🐉</span>
            <span class="qa-label">NPC</span>
          </a>
          <a href="#/quests" class="quick-action-btn">
            <span class="qa-icon">📜</span>
            <span class="qa-label">Quest</span>
          </a>
          <a href="#/encounter-pack" class="quick-action-btn">
            <span class="qa-icon">⚔️</span>
            <span class="qa-label">Encounter</span>
          </a>
          <a href="#/loot" class="quick-action-btn">
            <span class="qa-icon">💰</span>
            <span class="qa-label">Loot</span>
          </a>
          <a href="#/items" class="quick-action-btn">
            <span class="qa-icon">🗡️</span>
            <span class="qa-label">Item</span>
          </a>
          <a href="#/town-hub" class="quick-action-btn">
            <span class="qa-icon">🏘️</span>
            <span class="qa-label">Town</span>
          </a>
          <a href="#/tavern" class="quick-action-btn">
            <span class="qa-icon">🍺</span>
            <span class="qa-label">Tavern</span>
          </a>
          <a href="#/puzzles" class="quick-action-btn">
            <span class="qa-icon">🧩</span>
            <span class="qa-label">Puzzle</span>
          </a>
          <a href="#/dungeon-room" class="quick-action-btn">
            <span class="qa-icon">🏚️</span>
            <span class="qa-label">Dungeon</span>
          </a>
          <a href="#/chaos" class="quick-action-btn chaos-btn">
            <span class="qa-icon">🎲</span>
            <span class="qa-label">Chaos</span>
          </a>
        </div>
      </div>
    `;
  },

  renderDetailPane(pinnedEntries, allEntries) {
    let selectedEntry = null;
    
    if (this.state.selectedEntryId) {
      selectedEntry = allEntries.find(e => e.id === this.state.selectedEntryId);
    }
    
    if (!selectedEntry && pinnedEntries.length > 0) {
      selectedEntry = pinnedEntries[0];
      this.state.selectedEntryId = selectedEntry.id;
    }

    if (!selectedEntry) {
      return `
        <div class="detail-pane">
          <div class="detail-empty">
            <div class="empty-icon">📋</div>
            <h3>No Item Selected</h3>
            <p>Select a pinned item to view details, or generate new content using Quick Actions above.</p>
          </div>
        </div>
      `;
    }

    const isSessionPrepEntry = selectedEntry.tags && selectedEntry.tags.includes('session_prep');
    
    return `
      <div class="detail-pane">
        <div class="detail-header">
          <div class="detail-title">
            <span class="detail-icon">${CampaignManager.getEntryTypeIcon(selectedEntry.type)}</span>
            <h2>${this.escapeHtml(selectedEntry.label || 'Unnamed')}</h2>
            ${isSessionPrepEntry ? '<span class="session-prep-badge">Session Prep</span>' : ''}
          </div>
          <div class="detail-actions">
            ${isSessionPrepEntry ? `
              <button class="btn btn-sm btn-primary" id="btnRegenEntry" data-entry-id="${selectedEntry.id}" title="Regenerate with same session prep context">
                🔄 Regen
              </button>
            ` : ''}
            <button class="btn btn-sm btn-secondary" id="btnShareEntry" data-entry-id="${selectedEntry.id}" data-entry-type="${selectedEntry.type}" data-entry-label="${this.escapeHtml(selectedEntry.label || 'Unnamed')}" title="Share this item">
              🔗 Share
            </button>
            <button class="btn btn-sm btn-secondary" id="btnCopyMarkdown" data-entry-id="${selectedEntry.id}">
              📋 Copy MD
            </button>
            <button class="btn btn-sm btn-secondary" id="btnPrintEntry" data-entry-id="${selectedEntry.id}">
              🖨️ Print
            </button>
            <button class="btn btn-sm btn-secondary" id="btnDownloadJson" data-entry-id="${selectedEntry.id}">
              📥 JSON
            </button>
            <button class="btn btn-sm btn-danger" id="btnUnpinEntry" data-entry-id="${selectedEntry.id}">
              📌 Unpin
            </button>
          </div>
        </div>
        
        <div class="detail-meta">
          <span class="detail-meta-item">
            <strong>Type:</strong> ${selectedEntry.type}
          </span>
          <span class="detail-meta-item">
            <strong>System:</strong> ${CampaignManager.getSystemDisplayName(selectedEntry.systemId)}
          </span>
          ${selectedEntry.themeId ? `
            <span class="detail-meta-item">
              <strong>Theme:</strong> ${CampaignManager.getThemeDisplayName(selectedEntry.themeId)}
            </span>
          ` : ''}
          ${selectedEntry.sessionLabel ? `
            <span class="detail-meta-item">
              <strong>Session:</strong> ${this.escapeHtml(selectedEntry.sessionLabel)}
            </span>
          ` : ''}
          <span class="detail-meta-item">
            <strong>Created:</strong> ${CampaignManager.formatTime(selectedEntry.timestamp)}
          </span>
        </div>

        <div class="detail-content">
          ${this.renderEntryContent(selectedEntry)}
        </div>

        <div class="detail-notes">
          <div class="notes-header">
            <div class="notes-header-left">
              <h4><span>📝</span> GM Notes</h4>
              <span class="notes-hint">Private - not shown to players</span>
            </div>
            <span class="notes-save-status" id="notesSaveStatus"></span>
          </div>
          <textarea 
            class="gm-notes-textarea" 
            id="gmNotesTextarea"
            data-entry-id="${selectedEntry.id}"
            placeholder="Add your GM notes here... (auto-saves)"
            oninput="this.style.height = 'auto'; this.style.height = this.scrollHeight + 'px';"
          >${this.escapeHtml(selectedEntry.gmNotes || '')}</textarea>
        </div>
      </div>
    `;
  },

  renderEntryContent(entry) {
    const result = entry.result;
    if (!result) {
      return '<p class="no-content">No content data available.</p>';
    }

    let html = '<div class="entry-content-body">';

    if (result.name && result.name !== entry.label) {
      html += `<div class="content-field"><strong>Name:</strong> ${this.escapeHtml(result.name)}</div>`;
    }

    if (result.description) {
      html += `<div class="content-field description">${this.escapeHtml(result.description)}</div>`;
    }

    if (result.appearance) {
      html += `<div class="content-field"><strong>Appearance:</strong> ${this.escapeHtml(result.appearance)}</div>`;
    }

    if (result.personality) {
      html += `<div class="content-field"><strong>Personality:</strong> ${this.escapeHtml(result.personality)}</div>`;
    }

    if (result.hook) {
      html += `<div class="content-field"><strong>Hook:</strong> ${this.escapeHtml(result.hook)}</div>`;
    }

    if (result.traits && Array.isArray(result.traits)) {
      html += `<div class="content-field"><strong>Traits:</strong> ${result.traits.map(t => this.escapeHtml(t)).join(', ')}</div>`;
    }

    if (result.objectives && Array.isArray(result.objectives)) {
      html += `<div class="content-field"><strong>Objectives:</strong><ul>${result.objectives.map(o => `<li>${this.escapeHtml(o)}</li>`).join('')}</ul></div>`;
    }

    if (result.rewards) {
      html += `<div class="content-field"><strong>Rewards:</strong> ${this.escapeHtml(typeof result.rewards === 'object' ? JSON.stringify(result.rewards) : result.rewards)}</div>`;
    }

    if (result.statBlock) {
      html += `<div class="content-field stat-block"><strong>Stats:</strong><pre>${this.escapeHtml(typeof result.statBlock === 'object' ? JSON.stringify(result.statBlock, null, 2) : result.statBlock)}</pre></div>`;
    }

    if (result.lore) {
      html += `<div class="content-field"><strong>Lore:</strong> ${this.escapeHtml(result.lore)}</div>`;
    }

    if (result.secrets && Array.isArray(result.secrets)) {
      html += `<div class="content-field secrets"><strong>Secrets:</strong><ul>${result.secrets.map(s => `<li>${this.escapeHtml(s)}</li>`).join('')}</ul></div>`;
    }

    html += '</div>';
    
    html += this.renderAiEnrichmentSection(entry);
    
    return html;
  },
  
  renderAiEnrichmentSection(entry) {
    if (typeof GMGAiEnrichment === 'undefined') return '';
    
    const result = entry.result || {};
    const entryType = entry.type || 'NPC';
    const aiDetails = GMGAiEnrichment.getAiDetails(result, entryType);
    const isCollapsed = this.state.aiDetailsCollapsed[entry.id] ?? true;
    
    let html = '<div class="entry-detail-ai-section" data-entry-id="' + entry.id + '">';
    
    if (aiDetails) {
      html += `
        <div class="entry-detail-ai-header collapsible">
          <button class="ai-section-toggle" data-entry-id="${entry.id}">
            <span class="toggle-icon">${isCollapsed ? '▶' : '▼'}</span>
            <span class="entry-detail-ai-title">AI Enhanced Content ${GMGAiEnrichment.renderEnrichedBadge()}</span>
          </button>
        </div>
        <div class="ai-section-content ${isCollapsed ? 'collapsed' : ''}">
          ${GMGAiEnrichment.renderAiDetailsHtml(aiDetails, entryType)}
          ${GMGAiEnrichment.renderRefineActionsHtml(entryType, entry.id)}
        </div>
      `;
    } else if (GMGAiEnrichment.isEnabled()) {
      html += `
        <div class="entry-detail-ai-header">
          <div class="entry-detail-ai-title">AI Enhancement Available</div>
        </div>
        <p style="color: var(--steel, #9BA1A6); font-size: 0.875rem; margin-bottom: 0.75rem;">
          Add AI-generated details like personality, motivation, secrets, and roleplay hints.
        </p>
        ${GMGAiEnrichment.renderEnrichButtonHtml(entryType, entry.id)}
      `;
    }
    
    html += '</div>';
    return html;
  },

  toggleAiSection(entryId) {
    this.state.aiDetailsCollapsed[entryId] = !this.state.aiDetailsCollapsed[entryId];
    
    const content = document.querySelector(`.entry-detail-ai-section[data-entry-id="${entryId}"] .ai-section-content`);
    const toggle = document.querySelector(`.ai-section-toggle[data-entry-id="${entryId}"] .toggle-icon`);
    
    if (content && toggle) {
      content.classList.toggle('collapsed');
      toggle.textContent = content.classList.contains('collapsed') ? '▶' : '▼';
    }
  },

  getTypeColor(type) {
    const typeColors = {
      'NPC': 'var(--color-type-npc, #3b82f6)',
      'CREATURE': 'var(--color-type-creature, #3b82f6)',
      'QUEST': 'var(--color-type-quest, #f97316)',
      'ENCOUNTER': 'var(--color-type-encounter, #ef4444)',
      'LOCATION': 'var(--color-type-location, #22c55e)',
      'ITEM': 'var(--color-type-item, #a855f7)',
      'LOOT': 'var(--color-type-loot, #eab308)',
      'DUNGEON': 'var(--color-type-dungeon, #6b7280)',
      'FACTION': 'var(--color-type-faction, #14b8a6)',
      'SHOP': 'var(--color-type-shop, #ec4899)',
      'TAVERN': 'var(--color-type-tavern, #8b5cf6)',
      'PUZZLE': 'var(--color-type-puzzle, #06b6d4)',
      'GENERIC': 'var(--color-text-muted)'
    };
    return typeColors[type] || typeColors['GENERIC'];
  },

  getAvailableTypes(entries) {
    const types = new Set(entries.map(e => e.type));
    return ['all', ...Array.from(types).sort()];
  },

  filterEntriesBySearch(entries) {
    const query = this.state.searchQuery.toLowerCase().trim();
    if (!query) return entries;
    
    return entries.filter(entry => {
      const label = (entry.label || '').toLowerCase();
      const notes = (entry.gmNotes || '').toLowerCase();
      const description = (entry.result?.description || '').toLowerCase();
      const name = (entry.result?.name || '').toLowerCase();
      
      return label.includes(query) || 
             notes.includes(query) || 
             description.includes(query) ||
             name.includes(query);
    });
  },

  filterEntriesByType(entries) {
    if (this.state.typeFilter === 'all') return entries;
    return entries.filter(e => e.type === this.state.typeFilter);
  },

  renderSessionLog(allEntries, currentSessionLabel) {
    const sortedEntries = [...allEntries].sort((a, b) => 
      new Date(b.timestamp) - new Date(a.timestamp)
    );

    let filteredEntries = this.state.currentSessionOnly && currentSessionLabel
      ? sortedEntries.filter(e => e.sessionLabel === currentSessionLabel)
      : sortedEntries;

    const availableTypes = this.getAvailableTypes(sortedEntries);
    
    if (this.state.typeFilter !== 'all' && !availableTypes.includes(this.state.typeFilter)) {
      this.state.typeFilter = 'all';
    }

    filteredEntries = this.filterEntriesByType(filteredEntries);
    filteredEntries = this.filterEntriesBySearch(filteredEntries);

    const displayEntries = filteredEntries.slice(0, 25);

    return `
      <div class="session-log-panel">
        <div class="panel-header">
          <h3><span>📜</span> Session Log</h3>
          <span class="log-count">${filteredEntries.length}</span>
        </div>
        
        <div class="log-search">
          <input type="text" 
                 id="sessionLogSearch" 
                 class="log-search-input"
                 placeholder="Search entries... (S)"
                 value="${this.escapeHtml(this.state.searchQuery)}">
        </div>
        
        <div class="log-filters">
          <div class="log-filter-row">
            <label class="filter-toggle">
              <input type="checkbox" id="currentSessionFilter" 
                     ${this.state.currentSessionOnly ? 'checked' : ''}>
              <span>Current session</span>
            </label>
            <select id="logTypeFilter" class="log-type-select">
              ${availableTypes.map(type => `
                <option value="${type}" ${this.state.typeFilter === type ? 'selected' : ''}>
                  ${type === 'all' ? 'All Types' : type}
                </option>
              `).join('')}
            </select>
          </div>
        </div>
        
        <div class="log-entries">
          ${displayEntries.length === 0 
            ? `<div class="log-empty">
                <p>${this.state.searchQuery || this.state.typeFilter !== 'all' ? 'No matching entries.' : 'No entries yet.'}</p>
                <p class="hint">${this.state.searchQuery || this.state.typeFilter !== 'all' ? 'Try adjusting your filters.' : 'Generate content to start tracking your session.'}</p>
               </div>`
            : displayEntries.map(entry => this.renderLogEntry(entry)).join('')
          }
        </div>
        
        ${filteredEntries.length > 25 ? `
          <div class="log-more">
            <a href="#/campaign-manager">View all ${filteredEntries.length} entries...</a>
          </div>
        ` : ''}
      </div>
    `;
  },

  renderLogEntry(entry) {
    const icon = CampaignManager.getEntryTypeIcon(entry.type);
    const time = CampaignManager.formatTime(entry.timestamp);
    const isPinned = entry.pinned;
    const typeColor = this.getTypeColor(entry.type);

    return `
      <div class="log-entry ${isPinned ? 'pinned' : ''} log-entry-type-${entry.type.toLowerCase()}" 
           data-entry-id="${entry.id}"
           style="--type-color: ${typeColor};">
        <div class="log-entry-type-stripe"></div>
        <div class="log-entry-main">
          <span class="log-entry-time">${time}</span>
          <span class="log-entry-icon">${icon}</span>
          <span class="log-entry-label">${this.escapeHtml(entry.label || 'Unnamed')}</span>
        </div>
        <div class="log-entry-actions">
          ${isPinned 
            ? `<button class="btn-icon btn-unpin" data-entry-id="${entry.id}" title="Unpin">📌</button>`
            : `<button class="btn-icon btn-pin" data-entry-id="${entry.id}" title="Pin & Focus">📍</button>`
          }
        </div>
      </div>
    `;
  },

  bindEvents() {
    document.getElementById('btnSetSessionLabel')?.addEventListener('click', () => {
      this.handleSetSessionLabel();
    });

    document.getElementById('btnClearSession')?.addEventListener('click', () => {
      this.handleClearSession();
    });

    document.getElementById('btnExportSession')?.addEventListener('click', () => {
      if (typeof GMGCampaignExport !== 'undefined') {
        this.openExportModal();
      } else {
        CampaignManager.copyCampaignAsMarkdown();
      }
    });

    document.getElementById('btnPrintSession')?.addEventListener('click', () => {
      if (typeof GMGCampaignExport !== 'undefined') {
        GMGCampaignExport.exportCampaignPrint({ pinnedOnly: true });
      } else {
        CampaignManager.openCampaignPrintView();
      }
    });

    document.getElementById('btnShareCampaign')?.addEventListener('click', () => {
      this.handleShareCampaign();
    });

    document.querySelectorAll('.pinned-item').forEach(item => {
      item.addEventListener('click', () => {
        const entryId = item.dataset.entryId;
        this.selectEntry(entryId);
      });
    });

    document.getElementById('btnShareEntry')?.addEventListener('click', (e) => {
      const entryId = e.target.dataset.entryId;
      const entryType = e.target.dataset.entryType;
      const entryLabel = e.target.dataset.entryLabel;
      this.handleShareEntry(entryId, entryType, entryLabel);
    });

    document.getElementById('btnCopyMarkdown')?.addEventListener('click', (e) => {
      const entryId = e.target.dataset.entryId;
      this.handleExportEntityMarkdown(entryId);
    });

    document.getElementById('btnPrintEntry')?.addEventListener('click', (e) => {
      const entryId = e.target.dataset.entryId;
      this.handleExportEntityPrint(entryId);
    });

    document.getElementById('btnDownloadJson')?.addEventListener('click', (e) => {
      const entryId = e.target.dataset.entryId;
      this.handleExportEntityJson(entryId);
    });

    document.getElementById('btnUnpinEntry')?.addEventListener('click', (e) => {
      const entryId = e.target.dataset.entryId;
      this.handleUnpinEntry(entryId);
    });

    document.getElementById('btnRegenEntry')?.addEventListener('click', async (e) => {
      const entryId = e.target.dataset.entryId;
      if (typeof SessionPrep !== 'undefined') {
        await SessionPrep.regenerateSessionPrepEntry(entryId);
      }
    });

    document.getElementById('gmNotesTextarea')?.addEventListener('input', (e) => {
      this.handleGmNotesChange(e);
    });

    document.getElementById('currentSessionFilter')?.addEventListener('change', (e) => {
      this.state.currentSessionOnly = e.target.checked;
      this.refresh();
    });

    document.getElementById('sessionLogSearch')?.addEventListener('input', (e) => {
      this.state.searchQuery = e.target.value;
      clearTimeout(this._searchDebounce);
      this._searchDebounce = setTimeout(() => this.refresh(), 200);
    });

    document.getElementById('logTypeFilter')?.addEventListener('change', (e) => {
      this.state.typeFilter = e.target.value;
      this.refresh();
    });

    document.querySelectorAll('.pinned-move-up').forEach(btn => {
      btn.addEventListener('click', (e) => {
        e.stopPropagation();
        const entryId = btn.dataset.entryId;
        this.handleMovePinned(entryId, -1);
      });
    });

    document.querySelectorAll('.pinned-move-down').forEach(btn => {
      btn.addEventListener('click', (e) => {
        e.stopPropagation();
        const entryId = btn.dataset.entryId;
        this.handleMovePinned(entryId, 1);
      });
    });

    document.querySelectorAll('.pinned-unpin-btn').forEach(btn => {
      btn.addEventListener('click', (e) => {
        e.stopPropagation();
        const entryId = btn.dataset.entryId;
        this.handleUnpinEntry(entryId);
      });
    });

    document.querySelectorAll('.ai-section-toggle').forEach(btn => {
      btn.addEventListener('click', (e) => {
        e.preventDefault();
        const entryId = btn.dataset.entryId;
        this.toggleAiSection(entryId);
      });
    });

    document.querySelectorAll('.btn-pin').forEach(btn => {
      btn.addEventListener('click', (e) => {
        e.stopPropagation();
        const entryId = btn.dataset.entryId;
        this.handlePinAndFocus(entryId);
      });
    });

    document.querySelectorAll('.btn-unpin').forEach(btn => {
      btn.addEventListener('click', (e) => {
        e.stopPropagation();
        const entryId = btn.dataset.entryId;
        this.handleUnpinEntry(entryId);
      });
    });

    document.querySelectorAll('.log-entry').forEach(entry => {
      entry.addEventListener('click', () => {
        const entryId = entry.dataset.entryId;
        this.selectEntry(entryId);
      });
    });

    document.querySelectorAll('.ai-enrich-btn').forEach(btn => {
      btn.addEventListener('click', async (e) => {
        e.preventDefault();
        const entryId = btn.dataset.entryId;
        const contentType = btn.dataset.contentType;
        await this.handleAiEnrichment(entryId, contentType);
      });
    });

    document.querySelectorAll('.ai-refine-btn').forEach(btn => {
      btn.addEventListener('click', async (e) => {
        e.preventDefault();
        const entryId = btn.dataset.entryId;
        const contentType = btn.dataset.contentType;
        const actionId = btn.dataset.actionId;
        await this.handleAiRefine(entryId, contentType, actionId);
      });
    });
  },

  async handleAiEnrichment(entryId, contentType) {
    if (typeof GMGAiEnrichment === 'undefined') return;
    
    const campaign = CampaignManager.getActiveCampaign();
    if (!campaign) return;
    
    const entries = CampaignManager.getSessionEntriesForCampaign(campaign.id);
    const entry = entries.find(e => e.id === entryId);
    if (!entry || !entry.result) return;
    
    const aiSection = document.querySelector(`.entry-detail-ai-section[data-entry-id="${entryId}"]`);
    if (aiSection) {
      aiSection.innerHTML = GMGAiEnrichment.renderEnrichingIndicator();
    }
    
    const result = await GMGAiEnrichment.enrichContent(contentType, entry.result);
    
    if (result.success && result.aiDetails) {
      const updatedResult = GMGAiEnrichment.mergeAiDetails(entry.result, contentType, result.aiDetails);
      CampaignManager.updateSessionEntry(entryId, { result: updatedResult });
      this.refresh();
    } else {
      if (aiSection) {
        aiSection.innerHTML = `<p style="color: var(--inferno, #F97316);">AI enrichment failed: ${result.error || 'Unknown error'}</p>`;
      }
    }
  },

  async handleAiRefine(entryId, contentType, actionId) {
    if (typeof GMGAiEnrichment === 'undefined') return;
    
    const refineActions = GMGAiEnrichment.getRefineActions(contentType);
    const action = refineActions.find(a => a.id === actionId);
    if (!action) return;
    
    const campaign = CampaignManager.getActiveCampaign();
    if (!campaign) return;
    
    const entries = CampaignManager.getSessionEntriesForCampaign(campaign.id);
    const entry = entries.find(e => e.id === entryId);
    if (!entry || !entry.result) return;
    
    const aiSection = document.querySelector(`.entry-detail-ai-section[data-entry-id="${entryId}"]`);
    if (aiSection) {
      aiSection.innerHTML = GMGAiEnrichment.renderEnrichingIndicator();
    }
    
    const result = await GMGAiEnrichment.enrichContent(contentType, entry.result, action.instruction);
    
    if (result.success && result.aiDetails) {
      const updatedResult = GMGAiEnrichment.mergeAiDetails(entry.result, contentType, result.aiDetails);
      CampaignManager.updateSessionEntry(entryId, { result: updatedResult });
      this.refresh();
    } else {
      if (aiSection) {
        aiSection.innerHTML = `<p style="color: var(--inferno, #F97316);">AI refinement failed: ${result.error || 'Unknown error'}</p>`;
      }
    }
  },

  handleSetSessionLabel() {
    const currentLabel = CampaignManager.getCurrentSessionLabel();
    const newLabel = prompt('Enter session label:', currentLabel || 'Session 1');
    if (newLabel && newLabel.trim()) {
      CampaignManager.setCurrentSessionLabel(newLabel.trim());
      this.refresh();
    }
  },

  handleClearSession() {
    if (confirm('End the current session? The session label will be cleared.')) {
      CampaignManager.setCurrentSessionLabel(null);
      this.stopTimer();
      this.state.elapsedSeconds = 0;
      this.refresh();
    }
  },

  handleUnpinEntry(entryId) {
    CampaignManager.updateSessionEntry(entryId, { pinned: false });
    if (this.state.selectedEntryId === entryId) {
      this.state.selectedEntryId = null;
    }
    this.refresh();
  },

  async handleShareEntry(entryId, entryType, entryLabel) {
    if (typeof SharingManager === 'undefined') {
      alert('Sharing is not available. Please try again later.');
      return;
    }
    
    if (typeof AuthManager !== 'undefined' && !AuthManager.isAuthenticated()) {
      alert('Please log in to share content.\n\nClick the Account button in the navigation bar to sign in.');
      return;
    }
    
    const campaign = CampaignManager.getActiveCampaign();
    if (!campaign) {
      alert('No active campaign.');
      return;
    }
    
    const entries = CampaignManager.getSessionEntriesForCampaign(campaign.id);
    const entry = entries.find(e => e.id === entryId);
    if (!entry) {
      alert('Entry not found.');
      return;
    }
    
    const btn = document.getElementById('btnShareEntry');
    if (btn) {
      btn.disabled = true;
      btn.textContent = 'Creating...';
    }
    
    try {
      const result = await SharingManager.createShareLink('session_entry', entryId, {
        campaignId: campaign.id,
        label: entryLabel
      });
      
      if (result.ok && result.shareUrl) {
        await SharingManager.copyShareLink(result.shareUrl);
        if (btn) {
          btn.textContent = 'Copied!';
          setTimeout(() => {
            btn.disabled = false;
            btn.textContent = '🔗 Share';
          }, 2000);
        }
        alert('Share link copied to clipboard!\n\n' + result.shareUrl);
      } else {
        if (btn) {
          btn.disabled = false;
          btn.textContent = '🔗 Share';
        }
        alert(result.error || 'Failed to create share link.');
      }
    } catch (err) {
      console.error('[SessionDashboard] Share error:', err);
      if (btn) {
        btn.disabled = false;
        btn.textContent = '🔗 Share';
      }
      alert('Failed to create share link.');
    }
  },

  async handleShareCampaign() {
    if (typeof SharingManager === 'undefined') {
      alert('Sharing is not available. Please try again later.');
      return;
    }
    
    if (typeof AuthManager !== 'undefined' && !AuthManager.isAuthenticated()) {
      alert('Please log in to share your campaign.\n\nClick the Account button in the navigation bar to sign in.');
      return;
    }
    
    const campaign = CampaignManager.getActiveCampaign();
    if (!campaign) {
      alert('No active campaign.');
      return;
    }
    
    const btn = document.getElementById('btnShareCampaign');
    if (btn) {
      btn.disabled = true;
      btn.textContent = '...';
    }
    
    try {
      const result = await SharingManager.createShareLink('campaign', campaign.id, {
        label: campaign.name
      });
      
      if (result.ok && result.shareUrl) {
        await SharingManager.copyShareLink(result.shareUrl);
        if (btn) {
          btn.textContent = '✓';
          setTimeout(() => {
            btn.disabled = false;
            btn.textContent = '🔗';
          }, 2000);
        }
        alert('Player View link copied to clipboard!\n\nShare this with your players to give them read-only access to your campaign.\n\n' + result.shareUrl);
      } else {
        if (btn) {
          btn.disabled = false;
          btn.textContent = '🔗';
        }
        alert(result.error || 'Failed to create share link.');
      }
    } catch (err) {
      console.error('[SessionDashboard] Share campaign error:', err);
      if (btn) {
        btn.disabled = false;
        btn.textContent = '🔗';
      }
      alert('Failed to create share link.');
    }
  },

  handlePinAndFocus(entryId) {
    CampaignManager.updateSessionEntry(entryId, { pinned: true });
    this.state.selectedEntryId = entryId;
    this.refresh();
  },

  handleGmNotesChange(e) {
    const entryId = e.target.dataset.entryId;
    const notes = e.target.value;
    const textarea = e.target;
    
    textarea.style.height = 'auto';
    textarea.style.height = textarea.scrollHeight + 'px';
    
    this.showNotesSaveStatus('saving');
    
    clearTimeout(this._notesDebounce);
    clearTimeout(this._notesStatusTimeout);
    
    this._notesDebounce = setTimeout(() => {
      CampaignManager.updateSessionEntry(entryId, { gmNotes: notes });
      this.showNotesSaveStatus('saved');
      this._notesStatusTimeout = setTimeout(() => {
        this.showNotesSaveStatus(null);
      }, 2000);
    }, 500);
  },

  showNotesSaveStatus(status) {
    const statusEl = document.getElementById('notesSaveStatus');
    if (!statusEl) return;
    
    if (status === 'saving') {
      statusEl.textContent = 'Saving...';
      statusEl.className = 'notes-save-status saving';
    } else if (status === 'saved') {
      statusEl.textContent = 'Saved';
      statusEl.className = 'notes-save-status saved';
    } else {
      statusEl.textContent = '';
      statusEl.className = 'notes-save-status';
    }
  },

  selectEntry(entryId) {
    this.state.selectedEntryId = entryId;
    this.refresh();
  },

  startTimer() {
    if (this.state.timerInterval) {
      clearInterval(this.state.timerInterval);
    }

    const currentLabel = CampaignManager.getCurrentSessionLabel();
    if (!currentLabel) {
      this.state.elapsedSeconds = 0;
      this.updateTimerDisplay();
      return;
    }

    const sessionStartedAt = CampaignManager.state.currentSessionStartedAt;
    if (sessionStartedAt) {
      this.state.timerStartTime = new Date(sessionStartedAt).getTime();
    } else {
      this.state.timerStartTime = Date.now();
    }

    this.state.timerInterval = setInterval(() => {
      this.state.elapsedSeconds = Math.floor((Date.now() - this.state.timerStartTime) / 1000);
      this.updateTimerDisplay();
    }, 1000);

    this.updateTimerDisplay();
  },

  stopTimer() {
    if (this.state.timerInterval) {
      clearInterval(this.state.timerInterval);
      this.state.timerInterval = null;
    }
    this.state.timerStartTime = null;
  },

  updateTimerDisplay() {
    const timerEl = document.querySelector('#sessionTimer .timer-value');
    if (timerEl) {
      timerEl.textContent = this.formatTimer(this.state.elapsedSeconds);
    }
  },

  formatTimer(seconds) {
    const hrs = Math.floor(seconds / 3600);
    const mins = Math.floor((seconds % 3600) / 60);
    const secs = seconds % 60;
    return `${hrs.toString().padStart(2, '0')}:${mins.toString().padStart(2, '0')}:${secs.toString().padStart(2, '0')}`;
  },

  groupEntriesByType(entries) {
    const grouped = {};
    entries.forEach(entry => {
      if (!grouped[entry.type]) {
        grouped[entry.type] = [];
      }
      grouped[entry.type].push(entry);
    });
    return grouped;
  },

  refresh() {
    const container = document.getElementById('sessionDashboardContainer');
    if (container) {
      this.renderUI(container);
    }
    
    if (typeof SessionPrep !== 'undefined') {
      SessionPrep.renderSessionKit('sessionKitContainer');
    }
  },

  escapeHtml(str) {
    if (!str) return '';
    const div = document.createElement('div');
    div.textContent = str;
    return div.innerHTML;
  },

  handleExportEntityMarkdown(entryId) {
    const campaign = CampaignManager.getActiveCampaign();
    if (!campaign) return;

    const entries = CampaignManager.getSessionEntriesForCampaign(campaign.id);
    const entry = entries.find(e => e.id === entryId);
    if (!entry) return;

    if (typeof GMGCampaignExport !== 'undefined') {
      GMGCampaignExport.exportEntityMarkdown(entry, campaign.name);
    } else {
      CampaignManager.copyEntryAsMarkdown(entryId);
    }
  },

  handleExportEntityPrint(entryId) {
    const campaign = CampaignManager.getActiveCampaign();
    if (!campaign) return;

    const entries = CampaignManager.getSessionEntriesForCampaign(campaign.id);
    const entry = entries.find(e => e.id === entryId);
    if (!entry) return;

    if (typeof GMGCampaignExport !== 'undefined') {
      GMGCampaignExport.exportEntityPrint(entry, campaign.name);
    } else {
      CampaignManager.openEntryPrintView(entryId);
    }
  },

  handleExportEntityJson(entryId) {
    const campaign = CampaignManager.getActiveCampaign();
    if (!campaign) return;

    const entries = CampaignManager.getSessionEntriesForCampaign(campaign.id);
    const entry = entries.find(e => e.id === entryId);
    if (!entry) return;

    if (typeof GMGCampaignExport !== 'undefined') {
      GMGCampaignExport.exportEntityJson(entry, campaign.name);
    }
  },

  openExportModal() {
    if (typeof GMGCampaignExport === 'undefined') return;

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

  destroy() {
    this.stopTimer();
    this.state.selectedEntryId = null;
  },

  showToast(message, type = 'info', duration = 3000) {
    const existingToasts = document.querySelectorAll('.gmg-toast');
    existingToasts.forEach((t, i) => {
      t.style.transform = `translateY(${(i + 1) * -50}px)`;
    });

    const toast = document.createElement('div');
    toast.className = `gmg-toast gmg-toast-${type}`;
    toast.innerHTML = `
      <span class="toast-icon">${this.getToastIcon(type)}</span>
      <span class="toast-message">${this.escapeHtml(message)}</span>
    `;
    
    document.body.appendChild(toast);
    
    setTimeout(() => toast.classList.add('visible'), 10);
    
    setTimeout(() => {
      toast.classList.remove('visible');
      setTimeout(() => toast.remove(), 300);
    }, duration);
  },

  getToastIcon(type) {
    const icons = {
      success: '✓',
      error: '✕',
      warning: '⚠',
      info: 'ℹ',
      saving: '💾',
      generated: '✨'
    };
    return icons[type] || icons.info;
  },

  showFeedback(action, success = true) {
    const messages = {
      saved: 'Notes saved',
      copied: 'Copied to clipboard',
      pinned: 'Item pinned',
      unpinned: 'Item unpinned',
      exported: 'Exported successfully',
      generated: 'Content generated',
      error: 'Something went wrong'
    };
    const message = messages[action] || action;
    this.showToast(message, success ? 'success' : 'error');
  }
};

window.SessionDashboard = SessionDashboard;
