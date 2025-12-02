/**
 * Sharing Manager for GameMasters.guru
 * 
 * Manages public sharing of campaigns and entities.
 * Features:
 * - Create shareable links for campaigns and entities
 * - Player-safe content filtering (hides GM notes/secrets)
 * - Optional expiration dates
 * - View and manage existing shares
 */

const SharingManager = (function() {
  'use strict';

  let shares = [];
  let listeners = [];

  async function createShareLink(entityType, entityId, options = {}) {
    try {
      const payload = {
        entity_type: entityType,
        entity_id: entityId,
        campaign_id: options.campaignId || null,
        label: options.label || null,
        expires_in_days: options.expiresInDays || null
      };

      const response = await fetch('/api/share/create', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json'
        },
        body: JSON.stringify(payload),
        credentials: 'include'
      });

      const data = await response.json();

      if (!response.ok) {
        throw new Error(data.detail || 'Failed to create share link');
      }

      await refreshShares();

      return {
        ok: true,
        slug: data.slug,
        shareUrl: data.share_url,
        expiresAt: data.expires_at
      };
    } catch (error) {
      console.error('[Sharing] Create share link failed:', error);
      return {
        ok: false,
        error: error.message
      };
    }
  }

  async function getShares() {
    try {
      const response = await fetch('/api/share/list', {
        credentials: 'include'
      });

      const data = await response.json();

      if (!response.ok) {
        throw new Error(data.detail || 'Failed to get shares');
      }

      shares = data.shares || [];
      notifyListeners();

      return {
        ok: true,
        shares: shares
      };
    } catch (error) {
      console.error('[Sharing] Get shares failed:', error);
      return {
        ok: false,
        error: error.message,
        shares: []
      };
    }
  }

  async function refreshShares() {
    return await getShares();
  }

  async function deleteShare(slug) {
    try {
      const response = await fetch(`/api/share/${slug}`, {
        method: 'DELETE',
        credentials: 'include'
      });

      const data = await response.json();

      if (!response.ok) {
        throw new Error(data.detail || 'Failed to delete share');
      }

      await refreshShares();

      return {
        ok: true,
        message: data.message
      };
    } catch (error) {
      console.error('[Sharing] Delete share failed:', error);
      return {
        ok: false,
        error: error.message
      };
    }
  }

  async function getSharedContent(slug) {
    try {
      const response = await fetch(`/api/share/public/${slug}`, {
        credentials: 'include'
      });

      const data = await response.json();

      if (!response.ok) {
        if (response.status === 410) {
          throw new Error('This share link has expired');
        }
        throw new Error(data.detail || 'Failed to get shared content');
      }

      return {
        ok: true,
        entityType: data.entity_type,
        label: data.label,
        content: data.content,
        createdAt: data.created_at,
        isOwner: data.is_owner,
        ownerDisplayName: data.owner_display_name
      };
    } catch (error) {
      console.error('[Sharing] Get shared content failed:', error);
      return {
        ok: false,
        error: error.message
      };
    }
  }

  function getCachedShares() {
    return [...shares];
  }

  function getShareForEntity(entityType, entityId) {
    return shares.find(s => 
      s.entity_type === entityType && s.entity_id === entityId
    );
  }

  function addListener(callback) {
    if (typeof callback === 'function') {
      listeners.push(callback);
    }
  }

  function removeListener(callback) {
    listeners = listeners.filter(cb => cb !== callback);
  }

  function notifyListeners() {
    const currentShares = getCachedShares();
    listeners.forEach(callback => {
      try {
        callback(currentShares);
      } catch (error) {
        console.error('[Sharing] Listener error:', error);
      }
    });
  }

  async function copyShareLink(shareUrl) {
    try {
      await navigator.clipboard.writeText(shareUrl);
      return { ok: true };
    } catch (error) {
      console.warn('[Sharing] Clipboard API failed, using fallback');
      
      const textArea = document.createElement('textarea');
      textArea.value = shareUrl;
      textArea.style.position = 'fixed';
      textArea.style.left = '-9999px';
      document.body.appendChild(textArea);
      textArea.select();
      
      try {
        document.execCommand('copy');
        document.body.removeChild(textArea);
        return { ok: true };
      } catch (e) {
        document.body.removeChild(textArea);
        return { ok: false, error: 'Failed to copy to clipboard' };
      }
    }
  }

  function formatExpirationDate(expiresAt) {
    if (!expiresAt) return 'Never';
    
    const date = new Date(expiresAt);
    const now = new Date();
    const diffMs = date - now;
    const diffDays = Math.ceil(diffMs / (1000 * 60 * 60 * 24));
    
    if (diffDays <= 0) return 'Expired';
    if (diffDays === 1) return 'Expires tomorrow';
    if (diffDays <= 7) return `Expires in ${diffDays} days`;
    
    return `Expires ${date.toLocaleDateString()}`;
  }

  async function init() {
    if (window.AuthManager && window.AuthManager.isAuthenticated()) {
      await refreshShares();
    }
    
    console.log('[Sharing] SharingManager initialized');
  }

  return {
    init,
    createShareLink,
    getShares,
    refreshShares,
    deleteShare,
    getSharedContent,
    getCachedShares,
    getShareForEntity,
    addListener,
    removeListener,
    copyShareLink,
    formatExpirationDate
  };
})();

if (typeof window !== 'undefined') {
  window.SharingManager = SharingManager;
}
