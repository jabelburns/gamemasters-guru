/**
 * Character Systems Configuration
 * 
 * Per-system configuration for character generation wizard.
 * Uses generic, non-proprietary names for archetypes and ancestries.
 * Includes derived stat rules for HP, saves, and defense.
 */

const CharacterSystems = {
  CONFIGS: {
    'DND5E': {
      systemId: 'DND5E',
      label: 'Classic Fantasy',
      statKeys: ['STR', 'DEX', 'CON', 'INT', 'WIS', 'CHA'],
      defaultLevel: 1,
      archetypes: ['Warrior', 'Mystic', 'Sneak', 'Healer', 'Ranger', 'Champion', 'Performer', 'Scholar'],
      ancestries: ['Human', 'Elf-like', 'Dwarf-like', 'Halfling-like', 'Gnome-like', 'Half-Elf', 'Tiefling-like', 'Orc-like'],
      backgrounds: ['Soldier', 'Scholar', 'Criminal', 'Acolyte', 'Folk Hero', 'Noble', 'Outlander', 'Entertainer', 'Merchant', 'Artisan'],
      statMode: '4d6_drop_lowest',
      fixedArrays: [[15, 14, 13, 12, 10, 8]],
      hpBasePerLevel: 6,
      hpStatKey: 'CON',
      hpModifierPerPoint: 0.5,
      saveConfigs: {
        save1Label: 'Fortitude',
        save1StatKey: 'CON',
        save2Label: 'Reflex',
        save2StatKey: 'DEX',
        save3Label: 'Will',
        save3StatKey: 'WIS'
      },
      defenseConfig: {
        label: 'Armor Class',
        base: 10,
        statKey: 'DEX',
        perPoint: 0.5
      }
    },
    'PF2': {
      systemId: 'PF2',
      label: 'Pathfinder 2E Style',
      statKeys: ['STR', 'DEX', 'CON', 'INT', 'WIS', 'CHA'],
      defaultLevel: 1,
      archetypes: ['Warrior', 'Mystic', 'Sneak', 'Healer', 'Ranger', 'Champion', 'Alchemist', 'Summoner'],
      ancestries: ['Human', 'Elf-like', 'Dwarf-like', 'Halfling-like', 'Gnome-like', 'Goblin-like', 'Orc-like', 'Catfolk'],
      backgrounds: ['Warrior', 'Academic', 'Criminal', 'Farmhand', 'Noble', 'Hunter', 'Artisan', 'Sailor'],
      statMode: '4d6_drop_lowest',
      fixedArrays: [[18, 14, 12, 10, 10, 8], [16, 16, 12, 12, 10, 8]],
      hpBasePerLevel: 8,
      hpStatKey: 'CON',
      hpModifierPerPoint: 0.5,
      saveConfigs: {
        save1Label: 'Fortitude',
        save1StatKey: 'CON',
        save2Label: 'Reflex',
        save2StatKey: 'DEX',
        save3Label: 'Will',
        save3StatKey: 'WIS'
      },
      defenseConfig: {
        label: 'Armor Class',
        base: 10,
        statKey: 'DEX',
        perPoint: 0.5
      }
    },
    'GENERIC_2D6_NARRATIVE': {
      systemId: 'GENERIC_2D6_NARRATIVE',
      label: '2D6 Narrative',
      statKeys: ['MIGHT', 'FINESSE', 'MIND', 'SPIRIT'],
      defaultLevel: 1,
      archetypes: ['Fighter', 'Trickster', 'Sage', 'Mystic', 'Leader', 'Survivor'],
      ancestries: ['Human', 'Fey-touched', 'Stone-born', 'Wild-kin', 'Spirit-touched'],
      backgrounds: ['Mercenary', 'Wanderer', 'Scholar', 'Outcast', 'Craftsman', 'Healer'],
      statMode: '2d6_plus_mods',
      fixedArrays: [[2, 1, 0, -1], [2, 2, 0, -1], [1, 1, 1, 0]],
      hpBasePerLevel: 5,
      hpStatKey: 'MIGHT',
      hpModifierPerPoint: 2,
      saveConfigs: {
        save1Label: 'Physical',
        save1StatKey: 'MIGHT',
        save2Label: 'Mental',
        save2StatKey: 'MIND'
      },
      defenseConfig: {
        label: 'Defense',
        base: 7,
        statKey: 'FINESSE',
        perPoint: 1
      }
    },
    'NARRATIVE_TAG_SYSTEM': {
      systemId: 'NARRATIVE_TAG_SYSTEM',
      label: 'Narrative Tags',
      statKeys: ['ACTION', 'DRAMA', 'INSIGHT', 'CONNECTION'],
      defaultLevel: 1,
      archetypes: ['Action Hero', 'Mystery Solver', 'Smooth Talker', 'Survivor', 'Leader', 'Specialist'],
      ancestries: ['Human', 'Altered Human', 'Non-Human Ally', 'Construct', 'Hybrid'],
      backgrounds: ['Military', 'Academic', 'Street', 'Corporate', 'Underground', 'Frontier'],
      statMode: 'fixed_array',
      fixedArrays: [[3, 2, 1, 0], [2, 2, 2, 0]],
      hpBasePerLevel: 5,
      hpStatKey: 'ACTION',
      hpModifierPerPoint: 1,
      saveConfigs: {
        save1Label: 'Stress',
        save1StatKey: 'DRAMA',
        save2Label: 'Awareness',
        save2StatKey: 'INSIGHT'
      }
    },
    'CYBERPUNK_TECH_OPS': {
      systemId: 'CYBERPUNK_TECH_OPS',
      label: 'Cyberpunk Ops',
      statKeys: ['BODY', 'REFLEX', 'TECH', 'COOL', 'INTEL', 'EMP'],
      defaultLevel: 1,
      archetypes: ['Street Samurai', 'Netrunner', 'Tech Specialist', 'Face', 'Medic', 'Solo', 'Fixer'],
      ancestries: ['Human', 'Full Cyborg', 'Augmented Human', 'Clone', 'Biomod'],
      backgrounds: ['Corporate Exile', 'Street Kid', 'Nomad', 'Military Vet', 'Academic Dropout', 'Gang Member'],
      statMode: '3d6',
      fixedArrays: [[14, 12, 12, 10, 10, 8]],
      hpBasePerLevel: 10,
      hpStatKey: 'BODY',
      hpModifierPerPoint: 0.5,
      saveConfigs: {
        save1Label: 'Death Save',
        save1StatKey: 'BODY',
        save2Label: 'Humanity',
        save2StatKey: 'EMP',
        save3Label: 'Luck',
        save3StatKey: 'COOL'
      },
      defenseConfig: {
        label: 'Evasion',
        base: 10,
        statKey: 'REFLEX',
        perPoint: 0.5
      }
    },
    'SCIFI_SPACEFARING': {
      systemId: 'SCIFI_SPACEFARING',
      label: 'Space Frontier',
      statKeys: ['PHYSIQUE', 'AGILITY', 'TECH', 'SOCIAL', 'PERCEPTION', 'RESOLVE'],
      defaultLevel: 1,
      archetypes: ['Pilot', 'Engineer', 'Soldier', 'Scientist', 'Medic', 'Diplomat', 'Smuggler'],
      ancestries: ['Human', 'Humanoid Alien', 'Android', 'Uplifted Animal', 'Energy Being', 'Cybernetic'],
      backgrounds: ['Navy Veteran', 'Colony Born', 'Corporate Agent', 'Free Trader', 'Outworld Survivor', 'Academic'],
      statMode: '3d6',
      fixedArrays: [[14, 12, 12, 10, 10, 8], [16, 14, 10, 10, 8, 8]],
      hpBasePerLevel: 8,
      hpStatKey: 'PHYSIQUE',
      hpModifierPerPoint: 0.5,
      saveConfigs: {
        save1Label: 'Endurance',
        save1StatKey: 'PHYSIQUE',
        save2Label: 'Awareness',
        save2StatKey: 'PERCEPTION',
        save3Label: 'Willpower',
        save3StatKey: 'RESOLVE'
      },
      defenseConfig: {
        label: 'Defense Rating',
        base: 10,
        statKey: 'AGILITY',
        perPoint: 0.5
      }
    },
    'GRIM_PERIL_FANTASY': {
      systemId: 'GRIM_PERIL_FANTASY',
      label: 'Grim Peril',
      statKeys: ['COMBAT', 'BRAWN', 'AGILITY', 'PERCEPTION', 'INTELLIGENCE', 'WILLPOWER', 'FELLOWSHIP'],
      defaultLevel: 1,
      archetypes: ['Warrior', 'Hunter', 'Thief', 'Healer', 'Sage', 'Berserker', 'Witch Hunter'],
      ancestries: ['Human', 'Dwarf-like', 'Elf-like', 'Halfling-like', 'Ogre-kin'],
      backgrounds: ['Soldier', 'Peasant', 'Noble', 'Outlaw', 'Cultist Escapee', 'Plague Survivor', 'Gladiator'],
      statMode: '3d6',
      fixedArrays: [[14, 12, 12, 10, 10, 10, 8]],
      hpBasePerLevel: 4,
      hpStatKey: 'BRAWN',
      hpModifierPerPoint: 0.5,
      saveConfigs: {
        save1Label: 'Physical',
        save1StatKey: 'BRAWN',
        save2Label: 'Mental',
        save2StatKey: 'WILLPOWER',
        save3Label: 'Social',
        save3StatKey: 'FELLOWSHIP'
      },
      defenseConfig: {
        label: 'Initiative',
        base: 0,
        statKey: 'AGILITY',
        perPoint: 1
      }
    },
    'DARK_FANTASY_HORROR': {
      systemId: 'DARK_FANTASY_HORROR',
      label: 'Dark Horror',
      statKeys: ['VIGOR', 'CUNNING', 'LORE', 'SANITY'],
      defaultLevel: 1,
      archetypes: ['Hunter', 'Scholar', 'Healer', 'Warrior', 'Occultist', 'Survivor'],
      ancestries: ['Human', 'Cursed Blood', 'Fey-touched', 'Reborn', 'Half-Shade'],
      backgrounds: ['Investigator', 'Clergy', 'Outcast', 'Soldier', 'Academic', 'Asylum Survivor'],
      statMode: '3d6',
      fixedArrays: [[14, 12, 10, 8], [12, 12, 12, 8]],
      hpBasePerLevel: 6,
      hpStatKey: 'VIGOR',
      hpModifierPerPoint: 0.5,
      saveConfigs: {
        save1Label: 'Body',
        save1StatKey: 'VIGOR',
        save2Label: 'Mind',
        save2StatKey: 'LORE',
        save3Label: 'Sanity',
        save3StatKey: 'SANITY'
      }
    },
    'GLOOM_LODGE_INVESTIGATION': {
      systemId: 'GLOOM_LODGE_INVESTIGATION',
      label: 'Investigation',
      statKeys: ['PHYSICAL', 'MENTAL', 'SOCIAL', 'SANITY'],
      defaultLevel: 1,
      archetypes: ['Detective', 'Academic', 'Occultist', 'Journalist', 'Doctor', 'Dilettante'],
      ancestries: ['Human'],
      backgrounds: ['Police', 'Medical', 'Academic', 'Journalist', 'Veteran', 'Criminal', 'Clergy'],
      statMode: 'fixed_array',
      fixedArrays: [[80, 60, 50, 70], [70, 70, 50, 60]],
      hpBasePerLevel: 10,
      hpStatKey: 'PHYSICAL',
      hpModifierPerPoint: 0.1,
      saveConfigs: {
        save1Label: 'Health',
        save1StatKey: 'PHYSICAL',
        save2Label: 'Stability',
        save2StatKey: 'SANITY'
      }
    },
    'MECHA_ROBOTICS': {
      systemId: 'MECHA_ROBOTICS',
      label: 'Mecha Pilot',
      statKeys: ['PILOT', 'GUNNERY', 'TECH', 'TACTICS', 'PHYSIQUE'],
      defaultLevel: 1,
      archetypes: ['Ace Pilot', 'Gunner', 'Engineer', 'Commander', 'Recon Specialist'],
      ancestries: ['Human', 'Enhanced Human', 'Clone Pilot', 'AI Partner', 'Alien Ally'],
      backgrounds: ['Military Academy', 'Colony Militia', 'Corporate Security', 'Rebel Fighter', 'Test Pilot'],
      statMode: '3d6',
      fixedArrays: [[14, 12, 12, 10, 10]],
      hpBasePerLevel: 8,
      hpStatKey: 'PHYSIQUE',
      hpModifierPerPoint: 0.5,
      saveConfigs: {
        save1Label: 'Pilot Save',
        save1StatKey: 'PILOT',
        save2Label: 'Tech Save',
        save2StatKey: 'TECH'
      },
      defenseConfig: {
        label: 'Evasion',
        base: 10,
        statKey: 'PILOT',
        perPoint: 0.5
      }
    }
  },

  getConfig(systemId) {
    return this.CONFIGS[systemId] || this.CONFIGS['DND5E'];
  },

  getAllConfigs() {
    return Object.values(this.CONFIGS);
  },

  getSystemIds() {
    return Object.keys(this.CONFIGS);
  },

  rollDice(count, sides) {
    const results = [];
    for (let i = 0; i < count; i++) {
      results.push(Math.floor(Math.random() * sides) + 1);
    }
    return results;
  },

  rollStat(statMode) {
    switch (statMode) {
      case '4d6_drop_lowest': {
        const rolls = this.rollDice(4, 6);
        const sorted = [...rolls].sort((a, b) => a - b);
        const dropped = sorted.slice(1);
        return {
          rolls: rolls,
          dropped: sorted[0],
          total: dropped.reduce((a, b) => a + b, 0)
        };
      }
      case '3d6': {
        const rolls = this.rollDice(3, 6);
        return {
          rolls: rolls,
          total: rolls.reduce((a, b) => a + b, 0)
        };
      }
      case '2d6_plus_mods': {
        const rolls = this.rollDice(2, 6);
        const total = rolls.reduce((a, b) => a + b, 0);
        const modifier = total <= 6 ? -1 : (total >= 10 ? 1 : 0);
        return {
          rolls: rolls,
          total: total,
          modifier: modifier
        };
      }
      case 'fixed_array':
        return { rolls: [], total: 10 };
      default:
        return { rolls: [], total: 10 };
    }
  },

  rollSingleStat(systemId) {
    const config = this.getConfig(systemId);
    return this.rollStat(config.statMode);
  },

  rollAllStats(systemId) {
    const config = this.getConfig(systemId);
    const stats = {};
    const rollDetails = {};

    config.statKeys.forEach(key => {
      const result = this.rollStat(config.statMode);
      stats[key] = result.total;
      rollDetails[key] = result;
    });

    return { stats, rollDetails };
  },

  getFixedArrayOptions(systemId) {
    const config = this.getConfig(systemId);
    return config.fixedArrays || [];
  },

  assignFixedArray(systemId, arrayIndex) {
    const config = this.getConfig(systemId);
    const array = config.fixedArrays?.[arrayIndex] || config.fixedArrays?.[0];
    if (!array) return {};

    const stats = {};
    config.statKeys.forEach((key, i) => {
      stats[key] = array[i] || 10;
    });
    return stats;
  },

  computeDerivedStats(systemId, stats, level = 1) {
    const config = this.getConfig(systemId);
    const derived = {};

    if (config.hpBasePerLevel && config.hpStatKey) {
      const base = config.hpBasePerLevel * level;
      const statValue = stats[config.hpStatKey] || 10;
      const baseline = config.statMode === 'fixed_array' ? 
        (config.fixedArrays?.[0]?.[0] || 50) : 10;
      const delta = statValue - baseline;
      const perPoint = config.hpModifierPerPoint ?? 0;
      const hpBonus = delta * perPoint;
      const maxHP = Math.max(1, Math.round(base + hpBonus));
      derived.maxHP = maxHP;
      derived.currentHP = maxHP;
    }

    if (config.saveConfigs) {
      const sc = config.saveConfigs;
      if (sc.save1Label) {
        derived.save1Label = sc.save1Label;
        const statVal = sc.save1StatKey ? (stats[sc.save1StatKey] || 0) : 0;
        derived.save1Value = this.computeModifier(statVal, config.statMode);
      }
      if (sc.save2Label) {
        derived.save2Label = sc.save2Label;
        const statVal = sc.save2StatKey ? (stats[sc.save2StatKey] || 0) : 0;
        derived.save2Value = this.computeModifier(statVal, config.statMode);
      }
      if (sc.save3Label) {
        derived.save3Label = sc.save3Label;
        const statVal = sc.save3StatKey ? (stats[sc.save3StatKey] || 0) : 0;
        derived.save3Value = this.computeModifier(statVal, config.statMode);
      }
    }

    if (config.defenseConfig) {
      const dc = config.defenseConfig;
      const statValue = dc.statKey ? (stats[dc.statKey] || 10) : 10;
      const baseline = config.statMode === 'fixed_array' ? 50 : 10;
      const delta = statValue - baseline;
      const perPoint = dc.perPoint ?? 0;
      const def = dc.base + (delta * perPoint);
      derived.defenseLabel = dc.label;
      derived.defenseValue = Math.round(def);
    }

    return derived;
  },

  computeModifier(statValue, statMode) {
    switch (statMode) {
      case '4d6_drop_lowest':
      case '3d6':
        return Math.floor((statValue - 10) / 2);
      case '2d6_plus_mods':
        return statValue;
      case 'fixed_array':
        return Math.floor((statValue - 50) / 10);
      default:
        return 0;
    }
  },

  formatStatModifier(modifier) {
    if (modifier >= 0) return `+${modifier}`;
    return `${modifier}`;
  }
};

if (typeof window !== 'undefined') {
  window.CharacterSystems = CharacterSystems;
}
