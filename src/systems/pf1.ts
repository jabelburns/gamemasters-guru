import type { SystemMechanics, NPCOptions, CreatureOptions, ItemOptions } from './index';

function rollStat(): number {
  const rolls = [1, 2, 3, 4].map(() => Math.floor(Math.random() * 6) + 1);
  rolls.sort((a, b) => b - a);
  return rolls[0] + rolls[1] + rolls[2];
}

export const pf1System: SystemMechanics = {
  systemId: 'PF1',
  displayName: 'Pathfinder 1st Edition',
  statType: 'traditional',

  generateNPCStats(options: NPCOptions) {
    const level = options.level || Math.floor(Math.random() * 10) + 1;
    const cr = options.cr ? parseFloat(String(options.cr)) : level;

    return {
      level,
      cr,
      abilities: {
        STR: rollStat(),
        DEX: rollStat(),
        CON: rollStat(),
        INT: rollStat(),
        WIS: rollStat(),
        CHA: rollStat(),
      },
      armorClass: {
        total: 10 + Math.floor(level / 2),
        touch: 10,
        flatFooted: 10 + Math.floor(level / 2),
      },
      hitPoints: level * 8 + Math.floor(level / 2),
      baseAttackBonus: Math.floor(level * 0.75),
      saves: {
        fortitude: Math.floor(level / 2) + 2,
        reflex: Math.floor(level / 3) + 1,
        will: Math.floor(level / 2) + 2,
      },
      cmb: Math.floor(level * 0.75),
      cmd: 10 + Math.floor(level * 0.75),
      feats: Math.max(1, Math.floor((level + 1) / 2)),
      skillRanks: level * 4,
      alignment: options.alignment || 'Neutral',
      class: options.class || 'Warrior',
    };
  },

  generateCreatureStats(options: CreatureOptions) {
    const cr = options.cr ? parseFloat(String(options.cr)) : Math.floor(Math.random() * 10) + 1;
    const size = options.size || 'Medium';
    const isBoss = options.isBoss || false;

    const hitDice = Math.max(1, Math.floor(cr * 1.5));
    const baseHP = hitDice * 8;

    return {
      cr: isBoss ? cr + 2 : cr,
      size,
      type: options.type || 'Magical Beast',
      abilities: {
        STR: rollStat() + (isBoss ? 4 : 0),
        DEX: rollStat(),
        CON: rollStat() + (isBoss ? 4 : 0),
        INT: Math.floor(Math.random() * 10) + 1,
        WIS: rollStat(),
        CHA: rollStat(),
      },
      armorClass: {
        total: 10 + cr + (isBoss ? 4 : 0),
        touch: 10,
        flatFooted: 10 + cr + (isBoss ? 4 : 0),
      },
      hitPoints: isBoss ? baseHP * 2 : baseHP,
      hitDice: `${hitDice}d8`,
      baseAttackBonus: hitDice,
      saves: {
        fortitude: Math.floor(hitDice / 2) + 2,
        reflex: Math.floor(hitDice / 3) + 1,
        will: Math.floor(hitDice / 2) + 2,
      },
      specialAbilities: isBoss ? ['Improved Initiative', 'Power Attack'] : [],
    };
  },

  generateItemStats(options: ItemOptions) {
    const casterLevels = [1, 3, 5, 7, 9, 11, 13, 15, 17];
    const casterLevel = casterLevels[Math.floor(Math.random() * casterLevels.length)];

    return {
      type: options.type || 'Wondrous Item',
      casterLevel,
      aura: ['Faint', 'Moderate', 'Strong', 'Overwhelming'][Math.floor(casterLevel / 5)],
      magical: options.magical !== undefined ? options.magical : true,
      slot: 'None',
      price: casterLevel * 1000,
      weight: Math.floor(Math.random() * 5) + 1,
    };
  },
};
