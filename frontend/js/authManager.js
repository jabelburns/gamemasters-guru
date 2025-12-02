/**
 * Authentication Manager for GameMasters.guru
 * 
 * Provides lightweight authentication via:
 * 1. Magic Links (email-based, 15-minute expiration)
 * 2. Secret GM Links (permanent, shareable login links)
 * 
 * Uses secure HttpOnly cookies managed by the server.
 */

const AuthManager = (function() {
  'use strict';

  const AUTH_STATE_KEY = 'gmg_auth_state';
  const AUTH_CHECK_INTERVAL = 5 * 60 * 1000;
  
  let authState = {
    authenticated: false,
    userId: null,
    email: null,
    displayName: null,
    authMethod: null,
    lastChecked: null
  };
  
  let listeners = [];
  let checkIntervalId = null;

  async function checkAuth() {
    try {
      const response = await fetch('/auth/me', {
        credentials: 'include'
      });
      
      if (!response.ok) {
        throw new Error('Auth check failed');
      }
      
      const data = await response.json();
      
      authState = {
        authenticated: data.authenticated,
        userId: data.user_id,
        email: data.email,
        displayName: data.display_name,
        authMethod: data.auth_method,
        createdAt: data.created_at,
        lastLoginAt: data.last_login_at,
        lastChecked: new Date().toISOString()
      };
      
      localStorage.setItem(AUTH_STATE_KEY, JSON.stringify(authState));
      notifyListeners();
      
      return authState;
    } catch (error) {
      console.warn('[Auth] Auth check failed:', error);
      authState = {
        authenticated: false,
        userId: null,
        email: null,
        displayName: null,
        authMethod: null,
        lastChecked: new Date().toISOString()
      };
      localStorage.setItem(AUTH_STATE_KEY, JSON.stringify(authState));
      notifyListeners();
      return authState;
    }
  }

  function getAuthState() {
    return { ...authState };
  }

  function isAuthenticated() {
    return authState.authenticated === true;
  }

  async function requestMagicLink(email) {
    try {
      const response = await fetch('/auth/request-magic-link', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json'
        },
        body: JSON.stringify({ email }),
        credentials: 'include'
      });
      
      const data = await response.json();
      
      if (!response.ok) {
        throw new Error(data.detail || 'Failed to request magic link');
      }
      
      return {
        ok: true,
        message: data.message,
        devLink: data.dev_link
      };
    } catch (error) {
      console.error('[Auth] Magic link request failed:', error);
      return {
        ok: false,
        error: error.message
      };
    }
  }

  async function createSecretGMLink() {
    try {
      const response = await fetch('/auth/create-secret-gm-link', {
        method: 'POST',
        credentials: 'include'
      });
      
      const data = await response.json();
      
      if (!response.ok) {
        throw new Error(data.detail || 'Failed to create secret GM link');
      }
      
      await checkAuth();
      
      return {
        ok: true,
        secretLink: data.secret_link,
        userId: data.user_id
      };
    } catch (error) {
      console.error('[Auth] Secret GM link creation failed:', error);
      return {
        ok: false,
        error: error.message
      };
    }
  }

  async function regenerateSecretGMLink() {
    try {
      const response = await fetch('/auth/regenerate-secret-gm-link', {
        method: 'POST',
        credentials: 'include'
      });
      
      const data = await response.json();
      
      if (!response.ok) {
        throw new Error(data.detail || 'Failed to regenerate secret GM link');
      }
      
      return {
        ok: true,
        secretLink: data.secret_link
      };
    } catch (error) {
      console.error('[Auth] Secret GM link regeneration failed:', error);
      return {
        ok: false,
        error: error.message
      };
    }
  }

  async function revokeSecretGMLink() {
    try {
      const response = await fetch('/auth/revoke-secret-gm-link', {
        method: 'POST',
        credentials: 'include'
      });
      
      const data = await response.json();
      
      if (!response.ok) {
        throw new Error(data.detail || 'Failed to revoke secret GM link');
      }
      
      return {
        ok: true,
        message: data.message
      };
    } catch (error) {
      console.error('[Auth] Secret GM link revocation failed:', error);
      return {
        ok: false,
        error: error.message
      };
    }
  }

  async function logout() {
    try {
      const response = await fetch('/auth/logout', {
        method: 'POST',
        credentials: 'include'
      });
      
      authState = {
        authenticated: false,
        userId: null,
        email: null,
        displayName: null,
        authMethod: null,
        lastChecked: new Date().toISOString()
      };
      
      localStorage.setItem(AUTH_STATE_KEY, JSON.stringify(authState));
      notifyListeners();
      
      return { ok: true };
    } catch (error) {
      console.error('[Auth] Logout failed:', error);
      return { ok: false, error: error.message };
    }
  }

  async function linkAnonymousState() {
    if (!isAuthenticated()) {
      return { ok: false, error: 'Not authenticated' };
    }
    
    const anonymousUserId = localStorage.getItem('gmg_userId');
    if (!anonymousUserId || anonymousUserId === authState.userId) {
      return { ok: true, message: 'No anonymous state to link', linked: false };
    }
    
    try {
      const response = await fetch(`/auth/link-anonymous-state?anonymous_user_id=${encodeURIComponent(anonymousUserId)}`, {
        method: 'POST',
        credentials: 'include'
      });
      
      const data = await response.json();
      
      if (!response.ok) {
        throw new Error(data.detail || 'Failed to link anonymous state');
      }
      
      if (data.linked) {
        localStorage.setItem('gmg_userId', authState.userId);
        
        if (window.CloudSync) {
          window.CloudSync.forcePull();
        }
      }
      
      return data;
    } catch (error) {
      console.error('[Auth] Link anonymous state failed:', error);
      return { ok: false, error: error.message };
    }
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
    const state = getAuthState();
    listeners.forEach(callback => {
      try {
        callback(state);
      } catch (error) {
        console.error('[Auth] Listener error:', error);
      }
    });
  }

  function startPeriodicCheck() {
    if (checkIntervalId) return;
    
    checkIntervalId = setInterval(() => {
      if (authState.authenticated) {
        checkAuth();
      }
    }, AUTH_CHECK_INTERVAL);
  }

  function stopPeriodicCheck() {
    if (checkIntervalId) {
      clearInterval(checkIntervalId);
      checkIntervalId = null;
    }
  }

  async function init() {
    const cached = localStorage.getItem(AUTH_STATE_KEY);
    if (cached) {
      try {
        authState = JSON.parse(cached);
      } catch (e) {
        console.warn('[Auth] Failed to parse cached auth state');
      }
    }
    
    await checkAuth();
    
    startPeriodicCheck();
    
    console.log('[Auth] AuthManager initialized, authenticated:', authState.authenticated);
    
    return authState;
  }

  return {
    init,
    checkAuth,
    getAuthState,
    isAuthenticated,
    requestMagicLink,
    createSecretGMLink,
    regenerateSecretGMLink,
    revokeSecretGMLink,
    logout,
    linkAnonymousState,
    addListener,
    removeListener,
    startPeriodicCheck,
    stopPeriodicCheck
  };
})();

if (typeof window !== 'undefined') {
  window.AuthManager = AuthManager;
}
