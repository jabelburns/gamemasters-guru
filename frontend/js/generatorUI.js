/**
 * Generator UI Module
 * Manages visibility of generator controls based on Simple/Advanced mode
 * Uses dynamic DOM wrapping to avoid modifying HTML
 */

window.GMGGeneratorUI = {
  CONTROL_MAPPING: {
    loot: {
      system: ['lootSystemSelect'],
      theme: ['lootThemeSelect'],
      danger: ['lootPartyLevel'],
      environment: [],
      role: [],
      taggroups: []
    },
    items: {
      system: ['itemSystemSelect'],
      theme: ['itemThemeSelect'],
      danger: ['itemRaritySelect'],
      environment: [],
      role: [],
      taggroups: []
    },
    boss: {
      system: ['bossSystem'],
      theme: ['bossThemeSelect'],
      danger: ['bossPartyLevel', 'bossTone', 'bossRole'],
      environment: [],
      role: [],
      taggroups: []
    },
    dungeons: {
      system: ['dungeonSystemSelect'],
      theme: ['dungeonThemeSelect'],
      danger: ['partyLevelSelect', 'dungeonDifficulty'],
      environment: ['dungeonBiomeSelect', 'dungeonEnvironment'],
      role: [],
      taggroups: []
    },
    quests: {
      system: [],
      theme: ['questTheme', 'questThemeSelect'],
      danger: ['questScope', 'questStakes'],
      environment: [],
      role: [],
      taggroups: []
    },
    encounters: {
      system: [],
      theme: ['encounterPackThemeSelect'],
      danger: ['encounterPackDifficulty', 'encounterPackLevel'],
      environment: ['encounterPackEnvironment'],
      role: [],
      taggroups: []
    },
    townHub: {
      system: [],
      theme: ['townHubThemeSelect'],
      danger: [],
      environment: ['townHubBiome', 'townHubSize'],
      role: [],
      taggroups: []
    },
    worldBuilder: {
      system: [],
      theme: ['worldThemeSelect'],
      danger: [],
      environment: [],
      role: [],
      taggroups: []
    },
    factions: {
      system: [],
      theme: ['factionThemeSelect'],
      danger: [],
      environment: [],
      role: [],
      taggroups: []
    },
    names: {
      system: [],
      theme: ['nameThemeSelect'],
      danger: [],
      environment: [],
      role: [],
      taggroups: []
    },
    puzzles: {
      system: [],
      theme: ['puzzleThemeSelect'],
      danger: [],
      environment: [],
      role: [],
      taggroups: []
    },
    mapSketch: {
      system: [],
      theme: ['mapSketchThemeSelect'],
      danger: [],
      environment: ['mapSketchBiome'],
      role: [],
      taggroups: []
    },
    npcWeb: {
      system: [],
      theme: ['npcWebThemeSelect'],
      danger: [],
      environment: [],
      role: [],
      taggroups: []
    },
    encounterPack: {
      system: [],
      theme: ['encounterPackThemeSelect'],
      danger: ['encounterPackDifficulty', 'encounterPackLevel'],
      environment: ['encounterPackEnvironment'],
      role: [],
      taggroups: []
    },
    characters: {
      system: ['characterSystemSelect'],
      theme: ['characterThemeSelect'],
      danger: [],
      environment: [],
      role: [],
      taggroups: []
    },
    creatures: {
      system: ['systemSelect'],
      theme: ['themeSelect'],
      danger: ['crSelect'],
      environment: ['environmentSelect', 'biomeSelect'],
      role: ['creatureRoleSelect', 'beastBossRole'],
      taggroups: ['creatureTagPacks']
    },
    spells: {
      system: ['spellSystemSelect'],
      theme: ['spellThemeSelect'],
      danger: ['spellLevel'],
      environment: [],
      role: [],
      taggroups: []
    }
  },

  wrappedControls: new Set(),

  ensureControlWrappers() {
    Object.entries(this.CONTROL_MAPPING).forEach(([generatorId, controls]) => {
      Object.entries(controls).forEach(([controlType, elementIds]) => {
        elementIds.forEach(elementId => {
          this.wrapControl(generatorId, controlType, elementId);
        });
      });
    });
    console.log(`[GMGGeneratorUI] Wrapped ${this.wrappedControls.size} controls`);
  },

  wrapControl(generatorId, controlType, elementId) {
    const element = document.getElementById(elementId);
    if (!element) return;

    const wrapperId = `wrapper-${elementId}`;
    if (this.wrappedControls.has(wrapperId)) return;

    const parent = element.parentElement;
    if (!parent) return;

    const existingWrapper = parent.closest('.generator-control');
    if (existingWrapper && existingWrapper.dataset.generator === generatorId) {
      existingWrapper.classList.add(`generator-control-${controlType}`);
      this.wrappedControls.add(wrapperId);
      return;
    }

    if (parent.tagName === 'DIV' && !parent.classList.contains('row')) {
      parent.classList.add('generator-control', `generator-control-${controlType}`);
      parent.dataset.generator = generatorId;
      this.wrappedControls.add(wrapperId);
    }
  },

  applyConfigForGenerator(generatorId, isAdvanced) {
    const cfg = window.GMGGeneratorConfig?.[generatorId];
    if (!cfg) return;

    const controls = this.CONTROL_MAPPING[generatorId];
    if (!controls) return;

    Object.entries(controls).forEach(([controlType, elementIds]) => {
      elementIds.forEach(elementId => {
        const element = document.getElementById(elementId);
        if (!element) return;

        const container = element.closest('.generator-control') || element.parentElement;
        if (!container) return;

        if (isAdvanced) {
          container.style.display = '';
          return;
        }

        let showControl = true;
        switch(controlType) {
          case 'system':
            showControl = cfg.showSystem;
            break;
          case 'theme':
            showControl = cfg.showTheme;
            break;
          case 'danger':
            showControl = cfg.showDanger;
            break;
          case 'environment':
            showControl = cfg.showEnvironment;
            break;
          case 'role':
            showControl = cfg.showRole;
            break;
          case 'taggroups':
            showControl = cfg.showTagPacks;
            break;
        }

        container.style.display = showControl ? '' : 'none';
      });
    });

    console.log(`[GMGGeneratorUI] Applied config for ${generatorId}, isAdvanced: ${isAdvanced}`);
  },

  applyAllConfigs() {
    if (!window.GMGGeneratorConfig) return;

    Object.keys(window.GMGGeneratorConfig).forEach(generatorId => {
      const isAdvanced = window.GeneratorModeToggle?.isAdvanced(generatorId) || false;
      this.applyConfigForGenerator(generatorId, isAdvanced);
    });
  },

  init() {
    this.ensureControlWrappers();
    console.log('[GMGGeneratorUI] Initialized');
  }
};

document.addEventListener('DOMContentLoaded', () => {
  if (window.GMGGeneratorUI) {
    window.GMGGeneratorUI.init();
  }
});

console.log('[GMGGeneratorUI] Loaded');
