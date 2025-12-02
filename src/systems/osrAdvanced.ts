import type { SystemMechanics, NPCOptions, CreatureOptions, ItemOptions } from './index';

function roll3d6(): number {
  return Math.floor(Math.random() * 6) + Math.floor(Math.random() * 6) + Math.floor(Math.random() * 6) + 3;
}

export const osrAdvancedSystem: SystemMechanics = {
  systemId: 'OSR_ADVANCED',
  displayName: 'OSR Advanced (AD&D Style)',
  statType: 'traditional',

  generateNPCStats(options: NPCOptions) {
    const level = options.level || Math.floor(Math.random() * 10) + 1;

    return {
      level,
      abilities: {
        STR: roll3d6(),
        INT: roll3d6(),
        WIS: roll3d6(),
        DEX: roll3d6(),
        CON: roll3d6(),
        CHA: roll3d6(),
      },
      armorClass: 10 - Math.floor(level / 2),
      hitPoints: level * 5 + Math.floor(Math.random() * (level * 5)),
      thac0: 20 - level,
      savingThrows: {
        paralyzation: 14 - Math.floor(level / 3),
        rod: 16 - Math.floor(level / 3),
        petrification: 15 - Math.floor(level / 3),
        breath: 17 - Math.floor(level / 3),
        spell: 17 - Math.floor(level / 3),
      },
      exceptionalStrength: roll3d6() > 16 ? Math.floor(Math.random() * 100) + 1 : null,
      class: options.class || 'Fighter',
      alignment: options.alignment || 'Neutral',
    };
  },

  generateCreatureStats(options: CreatureOptions) {
    const hitDice = options.cr ? parseFloat(String(options.cr)) : Math.floor(Math.random() * 10) + 1;
    const size = options.size || 'Medium';
    const isBoss = options.isBoss || false;

    const actualHD = isBoss ? hitDice + 3 : hitDice;

    return {
      hitDice: `${actualHD}d8`,
      size,
      type: options.type || 'Monster',
      armorClass: 10 - Math.floor(actualHD / 2) - (isBoss ? 2 : 0),
      hitPoints: actualHD * 5 + Math.floor(Math.random() * (actualHD * 4)),
      movement: {
        base: 12,
        fly: null,
        swim: null,
      },
      attacks: {
        number: isBoss ? 3 : Math.ceil(actualHD / 4),
        damage: `1d${6 + Math.floor(actualHD / 3) * 2}`,
      },
      specialAttacks: isBoss ? ['Breath Weapon', 'Spell-like Abilities'] : [],
      specialDefenses: isBoss ? ['Magic Resistance 25%'] : [],
      magicResistance: isBoss ? 25 : null,
      intelligence: ['Non', 'Animal', 'Low', 'Average', 'High', 'Exceptional'][Math.floor(Math.random() * 6)],
      alignment: 'Neutral',
      xpValue: actualHD * 100 * (isBoss ? 3 : 1),
    };
  },

  generateItemStats(options: ItemOptions) {
    const magical = options.magical !== undefined ? options.magical : Math.random() > 0.6;
    const bonus = magical ? Math.floor(Math.random() * 5) + 1 : 0;

    return {
      type: options.type || 'Miscellaneous Magic',
      magical,
      bonus,
      xpValue: magical ? bonus * 500 : 0,
      gpValue: magical ? bonus * 2500 : Math.floor(Math.random() * 200) + 20,
      specialAbility: magical && Math.random() > 0.7 ? 'Special' : null,
      curse: magical && Math.random() > 0.95,
      intelligence: magical && Math.random() > 0.9 ? Math.floor(Math.random() * 6) + 12 : null,
    };
  },
};
