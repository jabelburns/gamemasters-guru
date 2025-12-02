/**
 * GMG Genre Theme Provider
 * Manages genre/world theme switching with localStorage persistence
 * Separate from light/dark ThemeProvider - this handles fantasy/scifi/etc themes
 */

const GenreThemeProvider = {
  STORAGE_KEY: 'gmg_theme',
  DEFAULT_THEME: 'fantasy',
  
  THEMES: {
    'fantasy': {
      name: 'Fantasy',
      mascot: '/mascots/mascot-fantasy.png',
      accent: '#6ef0d5',
      accentRgb: '110, 240, 213',
      secondary: '#8c4bff',
      background: 'linear-gradient(135deg, #1a1a2e 0%, #16213e 100%)'
    },
    'dark-fantasy': {
      name: 'Dark Fantasy',
      mascot: '/mascots/mascot-dark-fantasy.png',
      accent: '#9b59b6',
      accentRgb: '155, 89, 182',
      secondary: '#e74c3c',
      background: 'linear-gradient(135deg, #0d0d0d 0%, #1a0a1a 100%)'
    },
    'mythic-ancient': {
      name: 'Mythic / Ancient',
      mascot: '/mascots/mascot-mythic-ancient.png',
      accent: '#f1c40f',
      accentRgb: '241, 196, 15',
      secondary: '#e67e22',
      background: 'linear-gradient(135deg, #2c2416 0%, #3d2e1f 100%)'
    },
    'horror-gothic': {
      name: 'Gothic Horror',
      mascot: '/mascots/mascot-horror-gothic.png',
      accent: '#c0392b',
      accentRgb: '192, 57, 43',
      secondary: '#8e44ad',
      background: 'linear-gradient(135deg, #0a0a0a 0%, #1a0f0f 100%)'
    },
    'horror-cosmic': {
      name: 'Cosmic Horror',
      mascot: '/mascots/mascot-horror-cosmic.png',
      accent: '#1abc9c',
      accentRgb: '26, 188, 156',
      secondary: '#3498db',
      background: 'linear-gradient(135deg, #0a0f1a 0%, #0d1520 100%)'
    },
    'urban-fantasy': {
      name: 'Urban Fantasy',
      mascot: '/mascots/mascot-urban-fantasy.png',
      accent: '#e91e63',
      accentRgb: '233, 30, 99',
      secondary: '#9c27b0',
      background: 'linear-gradient(135deg, #1a1a2e 0%, #2d1b4e 100%)'
    },
    'modern-urban': {
      name: 'Modern / Urban',
      mascot: '/mascots/mascot-modern-urban.png',
      accent: '#2196f3',
      accentRgb: '33, 150, 243',
      secondary: '#ff9800',
      background: 'linear-gradient(135deg, #1a1a1a 0%, #2a2a2a 100%)'
    },
    'cyberpunk': {
      name: 'Cyberpunk',
      mascot: '/mascots/mascot-cyberpunk.png',
      accent: '#00ffff',
      accentRgb: '0, 255, 255',
      secondary: '#ff00ff',
      background: 'linear-gradient(135deg, #0a0a1a 0%, #1a0a2a 100%)'
    },
    'scifi-space-opera': {
      name: 'Space Opera',
      mascot: '/mascots/mascot-scifi-space-opera.png',
      accent: '#3498db',
      accentRgb: '52, 152, 219',
      secondary: '#9b59b6',
      background: 'linear-gradient(135deg, #0a0a20 0%, #1a1a40 100%)'
    },
    'scifi-frontier': {
      name: 'Sci-Fi Frontier',
      mascot: '/mascots/mascot-scifi-frontier.png',
      accent: '#27ae60',
      accentRgb: '39, 174, 96',
      secondary: '#f39c12',
      background: 'linear-gradient(135deg, #0d1a0d 0%, #1a2a1a 100%)'
    },
    'scifi-robots-ai': {
      name: 'Robots & AI',
      mascot: '/mascots/mascot-scifi-robots-ai.png',
      accent: '#00bcd4',
      accentRgb: '0, 188, 212',
      secondary: '#ff5722',
      background: 'linear-gradient(135deg, #0d1518 0%, #1a2528 100%)'
    },
    'post-apoc': {
      name: 'Post-Apocalyptic',
      mascot: '/mascots/mascot-post-apoc.png',
      accent: '#ff9800',
      accentRgb: '255, 152, 0',
      secondary: '#795548',
      background: 'linear-gradient(135deg, #1a1510 0%, #2a2015 100%)'
    },
    'weird-surreal': {
      name: 'Weird / Surreal',
      mascot: '/mascots/mascot-weird-surreal.png',
      accent: '#e91e63',
      accentRgb: '233, 30, 99',
      secondary: '#00bcd4',
      background: 'linear-gradient(135deg, #1a0a1a 0%, #0a1a2a 100%)'
    },
    'any': {
      name: 'Any / Generic',
      mascot: '/mascots/mascot-any.png',
      accent: '#6ef0d5',
      accentRgb: '110, 240, 213',
      secondary: '#8c4bff',
      background: 'linear-gradient(135deg, #1a1a2e 0%, #16213e 100%)'
    }
  },
  
  currentTheme: null,
  listeners: [],
  
  init() {
    const savedTheme = localStorage.getItem(this.STORAGE_KEY);
    
    if (savedTheme && this.THEMES[savedTheme]) {
      this.currentTheme = savedTheme;
    } else {
      this.currentTheme = this.DEFAULT_THEME;
    }
    
    this.applyTheme(this.currentTheme, false);
    this.syncDropdown();
    
    console.log('[GenreThemeProvider] Initialized:', { theme: this.currentTheme });
    
    return this;
  },
  
  applyTheme(themeId, animate = true) {
    const theme = this.THEMES[themeId];
    if (!theme) {
      console.warn('[GenreThemeProvider] Unknown theme:', themeId);
      return;
    }
    
    const body = document.body;
    
    Object.keys(this.THEMES).forEach(t => {
      body.classList.remove(`genre-${t}`);
    });
    
    body.classList.add(`genre-${themeId}`);
    
    document.documentElement.style.setProperty('--genre-accent', theme.accent);
    document.documentElement.style.setProperty('--genre-accent-rgb', theme.accentRgb);
    document.documentElement.style.setProperty('--genre-secondary', theme.secondary);
    document.documentElement.style.setProperty('--genre-background', theme.background);
    
    this.updateMascot(theme.mascot, animate);
    
    this.notifyListeners(themeId, theme);
  },
  
  updateMascot(src, animate = true) {
    const mascotImg = document.getElementById('heroMascotImg');
    if (!mascotImg) return;
    
    if (animate) {
      mascotImg.classList.add('mascot-fade-out');
      
      setTimeout(() => {
        mascotImg.src = src;
        mascotImg.classList.remove('mascot-fade-out');
        mascotImg.classList.add('mascot-fade-in');
        
        setTimeout(() => {
          mascotImg.classList.remove('mascot-fade-in');
        }, 200);
      }, 150);
    } else {
      mascotImg.src = src;
    }
  },
  
  setTheme(themeId) {
    if (!this.THEMES[themeId]) {
      console.warn('[GenreThemeProvider] Invalid theme:', themeId);
      return;
    }
    
    this.currentTheme = themeId;
    localStorage.setItem(this.STORAGE_KEY, themeId);
    this.applyTheme(themeId, true);
    this.syncDropdown();
    
    console.log('[GenreThemeProvider] Theme changed:', themeId);
  },
  
  syncDropdown() {
    const dropdown = document.getElementById('heroThemeSelect');
    if (dropdown && dropdown.value !== this.currentTheme) {
      dropdown.value = this.currentTheme;
    }
  },
  
  getTheme() {
    return this.currentTheme;
  },
  
  getThemeConfig(themeId) {
    return this.THEMES[themeId || this.currentTheme];
  },
  
  onThemeChange(callback) {
    if (typeof callback === 'function') {
      this.listeners.push(callback);
      return () => {
        this.listeners = this.listeners.filter(cb => cb !== callback);
      };
    }
  },
  
  notifyListeners(themeId, themeConfig) {
    this.listeners.forEach(callback => {
      try {
        callback(themeId, themeConfig);
      } catch (e) {
        console.error('[GenreThemeProvider] Listener error:', e);
      }
    });
  },
  
  getMascotPath(themeId) {
    const theme = this.THEMES[themeId];
    return theme ? theme.mascot : this.THEMES[this.DEFAULT_THEME].mascot;
  },
  
  getAllThemes() {
    return Object.entries(this.THEMES).map(([id, config]) => ({
      id,
      ...config
    }));
  }
};

function initGenreThemeDropdown() {
  const dropdown = document.getElementById('heroThemeSelect');
  if (dropdown) {
    dropdown.addEventListener('change', (e) => {
      GenreThemeProvider.setTheme(e.target.value);
    });
  }
}

if (typeof module !== 'undefined' && module.exports) {
  module.exports = GenreThemeProvider;
}
