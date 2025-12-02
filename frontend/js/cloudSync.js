/**
 * Cloud Sync Module
 * 
 * Provides cross-device state synchronization for GMG.
 * Uses anonymous userId for cloud storage without requiring login.
 * localStorage remains primary; cloud is an optional backup layer.
 */

const CloudSync = {
  USER_ID_KEY: 'GMG_USER_ID_V1',
  SYNC_STATUS_KEY: 'GMG_CLOUD_SYNC_STATUS_V1',
  LOCAL_UPDATED_KEY: 'GMG_LOCAL_UPDATED_V1',
  API_BASE: '/api',
  
  state: {
    status: 'idle',
    lastSyncAt: null,
    userId: null,
    errorMessage: null,
    isInitialized: false,
    saveTimeout: null,
    mergeInProgress: false,
    localUpdatedAt: null
  },

  init() {
    this.state.userId = this.getOrCreateUserId();
    this.loadSyncStatusFromStorage();
    this.state.isInitialized = true;
    console.log('[CloudSync] Initialized with userId:', this.state.userId.substring(0, 12) + '...');
    
    this.triggerInitialSync();
  },

  getOrCreateUserId() {
    if (typeof window === 'undefined') return 'server-anon';
    let id = window.localStorage.getItem(this.USER_ID_KEY);
    if (!id) {
      id = 'user-' + Date.now() + '-' + Math.random().toString(16).slice(2);
      window.localStorage.setItem(this.USER_ID_KEY, id);
      console.log('[CloudSync] Created new anonymous userId');
    }
    return id;
  },

  getExistingUserId() {
    if (typeof window === 'undefined') return null;
    return window.localStorage.getItem(this.USER_ID_KEY);
  },

  loadSyncStatusFromStorage() {
    try {
      const stored = localStorage.getItem(this.SYNC_STATUS_KEY);
      if (stored) {
        const data = JSON.parse(stored);
        this.state.lastSyncAt = data.lastSyncAt || null;
      }
      
      const localUpdated = localStorage.getItem(this.LOCAL_UPDATED_KEY);
      this.state.localUpdatedAt = localUpdated || null;
    } catch (e) {
      console.warn('[CloudSync] Failed to load sync status:', e);
    }
  },

  saveSyncStatusToStorage() {
    try {
      localStorage.setItem(this.SYNC_STATUS_KEY, JSON.stringify({
        lastSyncAt: this.state.lastSyncAt
      }));
    } catch (e) {
      console.warn('[CloudSync] Failed to save sync status:', e);
    }
  },
  
  markLocalModified() {
    this.state.localUpdatedAt = new Date().toISOString();
    try {
      localStorage.setItem(this.LOCAL_UPDATED_KEY, this.state.localUpdatedAt);
    } catch (e) {
      console.warn('[CloudSync] Failed to save local update time:', e);
    }
  },

  setStatus(status, errorMessage = null) {
    this.state.status = status;
    this.state.errorMessage = errorMessage;
    if (status === 'success') {
      this.state.lastSyncAt = new Date().toISOString();
      this.saveSyncStatusToStorage();
    }
    this.updateStatusIndicator();
  },

  getLocalAppState() {
    const dynamicContent = {
      worldSeeds: WorldSeedLab?.state?.worldSeeds || [],
      customTagPacks: WorldSeedLab?.state?.customTagPacks || []
    };
    
    const campaign = {
      campaigns: CampaignManager?.state?.campaigns || [],
      activeCampaignId: CampaignManager?.state?.activeCampaignId || null,
      sessionEntries: CampaignManager?.state?.sessionEntries || [],
      currentSessionLabel: CampaignManager?.state?.currentSessionLabel || null,
      currentSessionStartedAt: CampaignManager?.state?.currentSessionStartedAt || null,
      autoPinSettings: CampaignManager?.state?.autoPinSettings || null
    };

    const regionMaps = {
      maps: RegionMapManager?.state?.regionMaps || []
    };

    return {
      dynamicContent,
      campaign,
      regionMaps,
      lastUpdatedAt: this.state.localUpdatedAt || new Date().toISOString(),
      version: 1
    };
  },

  setLocalAppState(appState, skipCloudSaveHook = false) {
    if (!appState) return;
    
    const originalMergeState = this.state.mergeInProgress;
    this.state.mergeInProgress = true;
    
    try {
      if (appState.dynamicContent && typeof WorldSeedLab !== 'undefined') {
        if (appState.dynamicContent.worldSeeds) {
          WorldSeedLab.state.worldSeeds = appState.dynamicContent.worldSeeds;
        }
        if (appState.dynamicContent.customTagPacks) {
          WorldSeedLab.state.customTagPacks = appState.dynamicContent.customTagPacks;
        }
        
        const originalSave = WorldSeedLab.saveToStorage.bind(WorldSeedLab);
        const self = this;
        WorldSeedLab.saveToStorage = function() {
          try {
            localStorage.setItem(WorldSeedLab.STORAGE_KEY, JSON.stringify({
              worldSeeds: WorldSeedLab.state.worldSeeds,
              customTagPacks: WorldSeedLab.state.customTagPacks
            }));
          } catch (e) {
            console.error('[WorldSeedLab] Failed to save to storage:', e);
          }
        };
        WorldSeedLab.saveToStorage();
        WorldSeedLab.saveToStorage = originalSave;
        
        console.log('[CloudSync] Updated WorldSeedLab state from cloud');
      }
      
      if (appState.campaign && typeof CampaignManager !== 'undefined') {
        if (appState.campaign.campaigns) {
          CampaignManager.state.campaigns = appState.campaign.campaigns;
        }
        if (appState.campaign.activeCampaignId !== undefined) {
          CampaignManager.state.activeCampaignId = appState.campaign.activeCampaignId;
        }
        if (appState.campaign.sessionEntries) {
          CampaignManager.state.sessionEntries = appState.campaign.sessionEntries;
        }
        if (appState.campaign.currentSessionLabel !== undefined) {
          CampaignManager.state.currentSessionLabel = appState.campaign.currentSessionLabel;
        }
        if (appState.campaign.currentSessionStartedAt !== undefined) {
          CampaignManager.state.currentSessionStartedAt = appState.campaign.currentSessionStartedAt;
        }
        if (appState.campaign.autoPinSettings) {
          CampaignManager.state.autoPinSettings = appState.campaign.autoPinSettings;
        }
        
        const originalSave = CampaignManager.saveToStorage.bind(CampaignManager);
        CampaignManager.saveToStorage = function() {
          try {
            localStorage.setItem(CampaignManager.STORAGE_KEY, JSON.stringify({
              campaigns: CampaignManager.state.campaigns,
              activeCampaignId: CampaignManager.state.activeCampaignId,
              sessionEntries: CampaignManager.state.sessionEntries,
              currentSessionLabel: CampaignManager.state.currentSessionLabel,
              currentSessionStartedAt: CampaignManager.state.currentSessionStartedAt,
              autoPinSettings: CampaignManager.state.autoPinSettings
            }));
          } catch (e) {
            console.error('[CampaignManager] Failed to save to storage:', e);
          }
        };
        CampaignManager.saveToStorage();
        CampaignManager.saveToStorage = originalSave;
        
        console.log('[CloudSync] Updated CampaignManager state from cloud');
      }

      if (appState.regionMaps && typeof RegionMapManager !== 'undefined') {
        if (appState.regionMaps.maps) {
          RegionMapManager.state.regionMaps = appState.regionMaps.maps;
        }
        
        const originalSave = RegionMapManager.saveToStorage.bind(RegionMapManager);
        RegionMapManager.saveToStorage = function() {
          try {
            localStorage.setItem(RegionMapManager.STORAGE_KEY, JSON.stringify({
              regionMaps: RegionMapManager.state.regionMaps
            }));
          } catch (e) {
            console.error('[RegionMapManager] Failed to save to storage:', e);
          }
        };
        RegionMapManager.saveToStorage();
        RegionMapManager.saveToStorage = originalSave;
        
        console.log('[CloudSync] Updated RegionMapManager state from cloud');
      }
      
      if (appState.lastUpdatedAt) {
        this.state.localUpdatedAt = appState.lastUpdatedAt;
        try {
          localStorage.setItem(this.LOCAL_UPDATED_KEY, appState.lastUpdatedAt);
        } catch (e) {
          console.warn('[CloudSync] Failed to save cloud update time:', e);
        }
      }
    } finally {
      this.state.mergeInProgress = originalMergeState;
    }
  },

  async loadCloudState() {
    try {
      const userId = this.getOrCreateUserId();
      const res = await fetch(`${this.API_BASE}/state?userId=${encodeURIComponent(userId)}`);
      
      if (!res.ok) {
        console.warn('[CloudSync] Failed to load cloud state:', res.status);
        return null;
      }
      
      const data = await res.json();
      return (data && data.state) || null;
    } catch (e) {
      console.warn('[CloudSync] Error loading cloud state:', e);
      return null;
    }
  },

  async saveCloudState(appState) {
    try {
      this.setStatus('syncing');
      
      const userId = this.getOrCreateUserId();
      const res = await fetch(`${this.API_BASE}/state?userId=${encodeURIComponent(userId)}`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(appState)
      });
      
      if (!res.ok) {
        const errorText = await res.text();
        console.warn('[CloudSync] Failed to save cloud state:', res.status, errorText);
        this.setStatus('error', `Save failed: ${res.status}`);
        return false;
      }
      
      this.setStatus('success');
      console.log('[CloudSync] State saved to cloud successfully');
      return true;
    } catch (e) {
      console.warn('[CloudSync] Error saving cloud state:', e);
      this.setStatus('error', e.message);
      return false;
    }
  },

  async triggerInitialSync() {
    if (this.state.mergeInProgress) return;
    this.state.mergeInProgress = true;
    
    try {
      const local = this.getLocalAppState();
      const cloud = await this.loadCloudState();
      
      if (!cloud) {
        console.log('[CloudSync] No cloud state found, pushing local state to cloud');
        await this.saveCloudState(local);
        this.state.mergeInProgress = false;
        return;
      }
      
      const localTime = local.lastUpdatedAt ? Date.parse(local.lastUpdatedAt) : 0;
      const cloudTime = cloud.lastUpdatedAt ? Date.parse(cloud.lastUpdatedAt) : 0;
      
      const localHasData = (local.dynamicContent?.worldSeeds?.length > 0) || 
                          (local.dynamicContent?.customTagPacks?.length > 0) ||
                          (local.campaign?.campaigns?.length > 0) ||
                          (local.campaign?.sessionEntries?.length > 0);
      
      const cloudHasData = (cloud.dynamicContent?.worldSeeds?.length > 0) || 
                          (cloud.dynamicContent?.customTagPacks?.length > 0) ||
                          (cloud.campaign?.campaigns?.length > 0) ||
                          (cloud.campaign?.sessionEntries?.length > 0);
      
      if (!localHasData && cloudHasData) {
        console.log('[CloudSync] Local is empty, restoring from cloud');
        this.setLocalAppState(cloud);
        this.refreshUI();
      } else if (cloudTime > localTime && cloudHasData) {
        console.log('[CloudSync] Cloud is newer, updating local state');
        this.setLocalAppState(cloud);
        this.refreshUI();
      } else if (localHasData) {
        console.log('[CloudSync] Local is newer or has data, pushing to cloud');
        await this.saveCloudState(local);
      }
      
      this.setStatus('success');
    } catch (e) {
      console.error('[CloudSync] Initial sync failed:', e);
      this.setStatus('error', e.message);
    } finally {
      this.state.mergeInProgress = false;
    }
  },

  scheduleCloudSave(delayMs = 2000) {
    if (typeof window === 'undefined') return;
    
    this.markLocalModified();
    
    if (this.state.saveTimeout) {
      clearTimeout(this.state.saveTimeout);
    }
    
    this.state.saveTimeout = setTimeout(async () => {
      const appState = this.getLocalAppState();
      await this.saveCloudState(appState);
    }, delayMs);
  },

  async backupNow() {
    console.log('[CloudSync] Manual backup triggered');
    const appState = this.getLocalAppState();
    const success = await this.saveCloudState(appState);
    return success;
  },

  async restoreFromCloud() {
    console.log('[CloudSync] Manual restore triggered');
    const cloud = await this.loadCloudState();
    if (cloud) {
      this.setLocalAppState(cloud);
      this.refreshUI();
      this.setStatus('success');
      return true;
    }
    this.setStatus('error', 'No cloud backup found');
    return false;
  },

  refreshUI() {
    if (typeof WorldSeedLab !== 'undefined' && WorldSeedLab.renderUI) {
      try {
        WorldSeedLab.renderUI();
      } catch (e) {
        console.warn('[CloudSync] Failed to refresh WorldSeedLab UI:', e);
      }
    }
    
    if (typeof CampaignManager !== 'undefined' && CampaignManager.renderUI) {
      try {
        CampaignManager.renderUI();
      } catch (e) {
        console.warn('[CloudSync] Failed to refresh CampaignManager UI:', e);
      }
    }

    if (typeof SessionDashboard !== 'undefined' && SessionDashboard.refresh) {
      try {
        SessionDashboard.refresh();
      } catch (e) {
        console.warn('[CloudSync] Failed to refresh SessionDashboard:', e);
      }
    }
  },

  updateStatusIndicator() {
    const indicator = document.getElementById('cloudSyncIndicator');
    if (!indicator) return;
    
    const statusMap = {
      'idle': { icon: '☁️', text: 'Cloud', class: 'idle' },
      'syncing': { icon: '🔄', text: 'Syncing...', class: 'syncing' },
      'success': { icon: '✓', text: 'Synced', class: 'success' },
      'error': { icon: '⚠️', text: 'Offline', class: 'error' },
      'offline': { icon: '📴', text: 'Offline', class: 'offline' }
    };
    
    const config = statusMap[this.state.status] || statusMap.idle;
    
    indicator.innerHTML = `<span class="sync-icon">${config.icon}</span><span class="sync-text">${config.text}</span>`;
    indicator.className = `cloud-sync-indicator ${config.class}`;
    
    if (this.state.lastSyncAt) {
      const lastSync = new Date(this.state.lastSyncAt);
      const now = new Date();
      const diffMins = Math.floor((now - lastSync) / 60000);
      let timeText;
      if (diffMins < 1) timeText = 'just now';
      else if (diffMins < 60) timeText = `${diffMins}m ago`;
      else if (diffMins < 1440) timeText = `${Math.floor(diffMins / 60)}h ago`;
      else timeText = `${Math.floor(diffMins / 1440)}d ago`;
      
      indicator.title = `Last synced: ${timeText}\nUser ID: ${this.state.userId?.substring(0, 12)}...`;
    }
  },

  renderSyncControls(containerId = 'cloudSyncControls') {
    const container = document.getElementById(containerId);
    if (!container) return;
    
    container.innerHTML = `
      <div class="cloud-sync-controls">
        <h4>Cloud Sync</h4>
        <div class="sync-status-row">
          <div id="cloudSyncIndicator" class="cloud-sync-indicator idle">
            <span class="sync-icon">☁️</span>
            <span class="sync-text">Cloud</span>
          </div>
        </div>
        
        <div class="sync-info">
          <p class="sync-user-id">Device ID: <code>${this.state.userId?.substring(0, 16) || 'N/A'}...</code></p>
          ${this.state.lastSyncAt ? `<p class="sync-last">Last sync: ${new Date(this.state.lastSyncAt).toLocaleString()}</p>` : ''}
        </div>
        
        <div class="sync-actions">
          <button id="btnBackupNow" class="btn btn-secondary btn-sm">
            Backup Now
          </button>
          <button id="btnRestoreFromCloud" class="btn btn-secondary btn-sm">
            Restore from Cloud
          </button>
        </div>
        
        <p class="sync-note">Your data is automatically synced across devices. Use Backup/Restore for manual control.</p>
      </div>
    `;
    
    document.getElementById('btnBackupNow')?.addEventListener('click', async () => {
      const btn = document.getElementById('btnBackupNow');
      if (btn) {
        btn.disabled = true;
        btn.textContent = 'Backing up...';
      }
      const success = await this.backupNow();
      if (btn) {
        btn.disabled = false;
        btn.textContent = success ? 'Backed up!' : 'Backup failed';
        setTimeout(() => { btn.textContent = 'Backup Now'; }, 2000);
      }
    });
    
    document.getElementById('btnRestoreFromCloud')?.addEventListener('click', async () => {
      if (!confirm('This will replace your local data with the cloud backup. Continue?')) return;
      
      const btn = document.getElementById('btnRestoreFromCloud');
      if (btn) {
        btn.disabled = true;
        btn.textContent = 'Restoring...';
      }
      const success = await this.restoreFromCloud();
      if (btn) {
        btn.disabled = false;
        btn.textContent = success ? 'Restored!' : 'Restore failed';
        setTimeout(() => { btn.textContent = 'Restore from Cloud'; }, 2000);
      }
    });
    
    this.updateStatusIndicator();
  },

  async getCloudStatus() {
    try {
      const userId = this.getOrCreateUserId();
      const res = await fetch(`${this.API_BASE}/state/status?userId=${encodeURIComponent(userId)}`);
      if (!res.ok) return null;
      return await res.json();
    } catch (e) {
      return null;
    }
  },

  getStatus() {
    return {
      status: this.state.status,
      lastSyncAt: this.state.lastSyncAt,
      userId: this.state.userId,
      errorMessage: this.state.errorMessage
    };
  }
};

if (typeof window !== 'undefined') {
  window.CloudSync = CloudSync;
}
