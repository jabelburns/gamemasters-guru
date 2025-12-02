/**
 * Side Panel Manager
 * Handles universal panel open/close behavior with keyboard and overlay support
 */

const SidePanelManager = (function() {
  'use strict';

  const state = {
    activePanels: new Set(),
    modalEscapeHandlers: new Map()
  };

  function init() {
    console.log('[SidePanelManager] Initialized');
  }

  function createPanel(options = {}) {
    const {
      id,
      title,
      subtitle = null,
      content = '',
      position = 'right',
      onClose = null,
      showOverlay = true,
      closeOnOverlayClick = true
    } = options;

    if (!id) {
      console.error('[SidePanelManager] Panel ID is required');
      return null;
    }

    let existingPanel = document.getElementById(id);
    if (existingPanel) {
      existingPanel.remove();
    }

    if (showOverlay) {
      let overlay = document.getElementById(`${id}-overlay`);
      if (!overlay) {
        overlay = document.createElement('div');
        overlay.id = `${id}-overlay`;
        overlay.className = 'gmg-panel-overlay';
        if (closeOnOverlayClick) {
          overlay.addEventListener('click', () => closePanel(id));
        }
        document.body.appendChild(overlay);
      }
    }

    const panel = document.createElement('div');
    panel.id = id;
    panel.className = `gmg-side-panel ${position === 'left' ? 'panel-left' : ''}`;
    panel.setAttribute('role', 'dialog');
    panel.setAttribute('aria-modal', 'true');
    panel.setAttribute('aria-labelledby', `${id}-title`);

    panel.innerHTML = `
      <div class="gmg-panel-header">
        <div class="gmg-panel-title-wrapper">
          <h2 id="${id}-title" class="gmg-panel-title">${title}</h2>
          ${subtitle ? `<p class="gmg-panel-subtitle">${subtitle}</p>` : ''}
        </div>
        <button class="gmg-panel-close" type="button" aria-label="Close panel" title="Close (Esc)">
          ✕
        </button>
      </div>
      <div class="gmg-panel-content">
        ${content}
      </div>
    `;

    const closeBtn = panel.querySelector('.gmg-panel-close');
    closeBtn.addEventListener('click', () => {
      closePanel(id);
      if (typeof onClose === 'function') {
        onClose();
      }
    });

    document.body.appendChild(panel);
    
    panel._onClose = onClose;

    return panel;
  }

  function openPanel(id) {
    const panel = document.getElementById(id);
    const overlay = document.getElementById(`${id}-overlay`);

    if (!panel) {
      console.error(`[SidePanelManager] Panel not found: ${id}`);
      return;
    }

    requestAnimationFrame(() => {
      if (overlay) {
        overlay.classList.add('active');
      }
      panel.classList.add('active');
      document.body.classList.add('panel-open');
      state.activePanels.add(id);

      const closeBtn = panel.querySelector('.gmg-panel-close');
      if (closeBtn) {
        closeBtn.focus();
      }
    });
  }

  function closePanel(id) {
    const panel = document.getElementById(id);
    const overlay = document.getElementById(`${id}-overlay`);

    if (!panel) return;

    panel.classList.remove('active');
    if (overlay) {
      overlay.classList.remove('active');
    }

    state.activePanels.delete(id);

    if (state.activePanels.size === 0) {
      document.body.classList.remove('panel-open');
    }

    if (panel._onClose && typeof panel._onClose === 'function') {
      panel._onClose();
    }
  }

  function destroyPanel(id) {
    closePanel(id);
    
    const panel = document.getElementById(id);
    const overlay = document.getElementById(`${id}-overlay`);
    
    if (panel) panel.remove();
    if (overlay) overlay.remove();
  }

  function updatePanelContent(id, content) {
    const panel = document.getElementById(id);
    if (!panel) return;

    const contentEl = panel.querySelector('.gmg-panel-content');
    if (contentEl) {
      contentEl.innerHTML = content;
    }
  }

  function updatePanelTitle(id, title, subtitle = null) {
    const panel = document.getElementById(id);
    if (!panel) return;

    const titleEl = panel.querySelector('.gmg-panel-title');
    if (titleEl) {
      titleEl.textContent = title;
    }

    const subtitleEl = panel.querySelector('.gmg-panel-subtitle');
    if (subtitle && subtitleEl) {
      subtitleEl.textContent = subtitle;
    }
  }

  function isPanelOpen(id) {
    return state.activePanels.has(id);
  }

  function getActivePanels() {
    return Array.from(state.activePanels);
  }

  function wrapExistingPanel(element, options = {}) {
    const {
      title = 'Panel',
      subtitle = null,
      onClose = null
    } = options;

    if (!element) return null;

    const existingContent = element.innerHTML;
    const id = element.id || `panel-${Date.now()}`;
    element.id = id;

    if (!element.classList.contains('gmg-side-panel')) {
      element.classList.add('gmg-side-panel');
    }

    const hasHeader = element.querySelector('.gmg-panel-header');
    if (!hasHeader) {
      const headerHtml = `
        <div class="gmg-panel-header">
          <div class="gmg-panel-title-wrapper">
            <h2 id="${id}-title" class="gmg-panel-title">${title}</h2>
            ${subtitle ? `<p class="gmg-panel-subtitle">${subtitle}</p>` : ''}
          </div>
          <button class="gmg-panel-close" type="button" aria-label="Close panel" title="Close (Esc)">
            ✕
          </button>
        </div>
        <div class="gmg-panel-content">
          ${existingContent}
        </div>
      `;
      element.innerHTML = headerHtml;

      const closeBtn = element.querySelector('.gmg-panel-close');
      closeBtn.addEventListener('click', () => {
        closePanel(id);
        if (typeof onClose === 'function') {
          onClose();
        }
      });
    }

    element.setAttribute('role', 'dialog');
    element.setAttribute('aria-modal', 'true');
    element.setAttribute('aria-labelledby', `${id}-title`);

    element._onClose = onClose;

    return element;
  }

  function addCloseBtnToModal(modalElement, onCloseCallback) {
    if (!modalElement) return;

    const header = modalElement.querySelector('.cm-modal-header, .modal-header, [class*="header"]');
    if (!header) return;

    let closeBtn = header.querySelector('.gmg-panel-close, .cm-close-btn, .modal-close, [class*="close"]');
    
    if (!closeBtn) {
      closeBtn = document.createElement('button');
      closeBtn.className = 'gmg-panel-close';
      closeBtn.type = 'button';
      closeBtn.setAttribute('aria-label', 'Close');
      closeBtn.setAttribute('title', 'Close (Esc)');
      closeBtn.innerHTML = '✕';
      header.appendChild(closeBtn);
    }

    closeBtn.style.cssText = `
      display: flex;
      align-items: center;
      justify-content: center;
      width: 44px;
      height: 44px;
      min-width: 44px;
      border: none;
      background: transparent;
      font-size: 1.5rem;
      line-height: 1;
      color: var(--steel, var(--text-muted, #8899a6));
      cursor: pointer;
      border-radius: 8px;
      transition: all 0.2s ease;
    `;

    closeBtn.addEventListener('click', (e) => {
      e.stopPropagation();
      if (typeof onCloseCallback === 'function') {
        onCloseCallback();
      }
    });

    closeBtn.addEventListener('mouseenter', function() {
      this.style.background = 'rgba(139, 92, 246, 0.15)';
      this.style.color = 'var(--arcane, var(--primary-color, #8B5CF6))';
    });

    closeBtn.addEventListener('mouseleave', function() {
      this.style.background = 'transparent';
      this.style.color = 'var(--steel, var(--text-muted, #8899a6))';
    });

    return closeBtn;
  }

  function isModalVisible(modalElement) {
    if (!modalElement) return false;
    
    const computedStyle = window.getComputedStyle(modalElement);
    const isDisplayed = computedStyle.display !== 'none';
    const isVisible = computedStyle.visibility !== 'hidden';
    const hasActiveClass = modalElement.classList.contains('active');
    const hasShowClass = modalElement.classList.contains('show');
    
    return (isDisplayed && isVisible) || hasActiveClass || hasShowClass;
  }

  function setupModalEscapeClose(modalElement, closeCallback) {
    if (!modalElement) return null;

    const modalId = modalElement.id || `modal-${Date.now()}`;
    
    if (state.modalEscapeHandlers.has(modalId)) {
      return state.modalEscapeHandlers.get(modalId);
    }

    const handler = function(e) {
      if (e.key === 'Escape' && isModalVisible(modalElement)) {
        e.preventDefault();
        e.stopPropagation();
        if (typeof closeCallback === 'function') {
          closeCallback();
        }
      }
    };

    state.modalEscapeHandlers.set(modalId, handler);
    document.addEventListener('keydown', handler);

    return handler;
  }

  function cleanupModalEscapeClose(modalElement) {
    if (!modalElement) return;
    
    const modalId = modalElement.id;
    if (modalId && state.modalEscapeHandlers.has(modalId)) {
      const handler = state.modalEscapeHandlers.get(modalId);
      document.removeEventListener('keydown', handler);
      state.modalEscapeHandlers.delete(modalId);
    }
  }

  function setupOverlayClose(modalElement, closeCallback, backdropSelector = null) {
    if (!modalElement) return;

    if (backdropSelector) {
      const backdrop = modalElement.querySelector(backdropSelector);
      if (backdrop) {
        backdrop.addEventListener('click', function(e) {
          if (e.target === backdrop) {
            if (typeof closeCallback === 'function') {
              closeCallback();
            }
          }
        });
      }
    } else {
      modalElement.addEventListener('click', function(e) {
        if (e.target === modalElement) {
          if (typeof closeCallback === 'function') {
            closeCallback();
          }
        }
      });
    }
  }

  function cleanupAllHandlers() {
    state.modalEscapeHandlers.forEach((handler, modalId) => {
      document.removeEventListener('keydown', handler);
    });
    state.modalEscapeHandlers.clear();
  }

  return {
    init,
    createPanel,
    openPanel,
    closePanel,
    destroyPanel,
    updatePanelContent,
    updatePanelTitle,
    isPanelOpen,
    getActivePanels,
    wrapExistingPanel,
    addCloseBtnToModal,
    setupModalEscapeClose,
    cleanupModalEscapeClose,
    setupOverlayClose,
    cleanupAllHandlers,
    isModalVisible
  };
})();

if (typeof window !== 'undefined') {
  window.SidePanelManager = SidePanelManager;
}
