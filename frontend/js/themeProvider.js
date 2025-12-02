/**
 * GMG Theme Provider
 * Manages light/dark theme switching with localStorage persistence
 */

const ThemeProvider = {
  STORAGE_KEY: 'GMG_THEME',
  THEMES: {
    LIGHT: 'light',
    DARK: 'dark'
  },
  
  currentTheme: null,
  listeners: [],
  
  /**
   * Initialize the theme provider
   * Reads from localStorage or system preference
   */
  init() {
    const savedTheme = localStorage.getItem(this.STORAGE_KEY);
    
    if (savedTheme && Object.values(this.THEMES).includes(savedTheme)) {
      this.currentTheme = savedTheme;
    } else {
      this.currentTheme = this.getSystemPreference();
    }
    
    this.applyTheme(this.currentTheme);
    this.setupSystemPreferenceListener();
    
    console.log('[ThemeProvider] Initialized:', { theme: this.currentTheme });
    
    return this;
  },
  
  /**
   * Get system color scheme preference
   */
  getSystemPreference() {
    if (window.matchMedia && window.matchMedia('(prefers-color-scheme: dark)').matches) {
      return this.THEMES.DARK;
    }
    return this.THEMES.LIGHT;
  },
  
  /**
   * Listen for system preference changes
   */
  setupSystemPreferenceListener() {
    if (window.matchMedia) {
      window.matchMedia('(prefers-color-scheme: dark)').addEventListener('change', (e) => {
        if (!localStorage.getItem(this.STORAGE_KEY)) {
          this.setTheme(e.matches ? this.THEMES.DARK : this.THEMES.LIGHT);
        }
      });
    }
  },
  
  /**
   * Apply theme to document
   */
  applyTheme(theme) {
    document.documentElement.setAttribute('data-theme', theme);
    
    // Add mode classes to body for theme-aware dark mode
    document.body.classList.remove('mode-light', 'mode-dark');
    document.body.classList.add(theme === this.THEMES.DARK ? 'mode-dark' : 'mode-light');
    
    const metaThemeColor = document.querySelector('meta[name="theme-color"]');
    if (metaThemeColor) {
      metaThemeColor.content = theme === this.THEMES.DARK ? '#0e0f16' : '#fafafa';
    }
    
    // Update all toggle buttons
    this.updateToggleButton('themeToggleDesktop');
    this.updateToggleButton('themeToggleMobile');
    
    this.notifyListeners(theme);
  },
  
  /**
   * Set theme and persist to localStorage
   */
  setTheme(theme) {
    if (!Object.values(this.THEMES).includes(theme)) {
      console.warn('[ThemeProvider] Invalid theme:', theme);
      return;
    }
    
    this.currentTheme = theme;
    localStorage.setItem(this.STORAGE_KEY, theme);
    this.applyTheme(theme);
    
    console.log('[ThemeProvider] Theme changed:', theme);
  },
  
  /**
   * Toggle between light and dark themes
   */
  toggle() {
    const newTheme = this.currentTheme === this.THEMES.DARK 
      ? this.THEMES.LIGHT 
      : this.THEMES.DARK;
    this.setTheme(newTheme);
    return newTheme;
  },
  
  /**
   * Get current theme
   */
  getTheme() {
    return this.currentTheme;
  },
  
  /**
   * Check if current theme is dark
   */
  isDark() {
    return this.currentTheme === this.THEMES.DARK;
  },
  
  /**
   * Check if current theme is light
   */
  isLight() {
    return this.currentTheme === this.THEMES.LIGHT;
  },
  
  /**
   * Subscribe to theme changes
   */
  onThemeChange(callback) {
    if (typeof callback === 'function') {
      this.listeners.push(callback);
      return () => {
        this.listeners = this.listeners.filter(cb => cb !== callback);
      };
    }
  },
  
  /**
   * Notify all listeners of theme change
   */
  notifyListeners(theme) {
    this.listeners.forEach(callback => {
      try {
        callback(theme);
      } catch (e) {
        console.error('[ThemeProvider] Listener error:', e);
      }
    });
  },
  
  /**
   * Reset to system preference
   */
  resetToSystem() {
    localStorage.removeItem(this.STORAGE_KEY);
    this.setTheme(this.getSystemPreference());
  },
  
  /**
   * Create theme toggle button HTML
   */
  createToggleButton(options = {}) {
    const {
      id = 'theme-toggle',
      className = 'theme-toggle-btn',
      showLabel = false
    } = options;
    
    const isDark = this.isDark();
    const icon = isDark ? '☀️' : '🌙';
    const label = isDark ? 'Light Mode' : 'Dark Mode';
    const ariaLabel = isDark ? 'Switch to light mode' : 'Switch to dark mode';
    
    return `
      <button 
        id="${id}" 
        class="${className}" 
        onclick="ThemeProvider.toggle()" 
        aria-label="${ariaLabel}"
        title="${ariaLabel}"
      >
        <span class="theme-toggle-icon">${icon}</span>
        ${showLabel ? `<span class="theme-toggle-label">${label}</span>` : ''}
      </button>
    `;
  },
  
  /**
   * Update toggle button after theme change
   */
  updateToggleButton(buttonId = 'theme-toggle') {
    const button = document.getElementById(buttonId);
    if (!button) return;
    
    const isDark = this.isDark();
    const icon = button.querySelector('.theme-toggle-icon');
    const label = button.querySelector('.theme-toggle-label');
    
    if (icon) {
      icon.textContent = isDark ? '☀️' : '🌙';
    }
    
    if (label) {
      label.textContent = isDark ? 'Light Mode' : 'Dark Mode';
    }
    
    button.setAttribute('aria-label', isDark ? 'Switch to light mode' : 'Switch to dark mode');
    button.setAttribute('title', isDark ? 'Switch to light mode' : 'Switch to dark mode');
  }
};

if (typeof module !== 'undefined' && module.exports) {
  module.exports = ThemeProvider;
}
