import type { SystemMechanics, NPCOptions, CreatureOptions, ItemOptions } from './index';

function roll3d6(): number {
  return Math.floor(Math.random() * 6) + Math.floor(Math.random() * 6) + Math.floor(Math.random() * 6) + 3;
}

export const osrBasicSystem: SystemMechanics = {
  systemId: 'OSR_BASIC',
  displayName: 'OSR Basic (B/X Style)',
  statType: 'traditional',

  generateNPCStats(options: NPCOptions) {
    const level = options.level || Math.floor(Math.random() * 6) + 1;
    const hitDice = level;

    return {
      level,
      hitDice,
      abilities: {
        STR: roll3d6(),
        INT: roll3d6(),
        WIS: roll3d6(),
        DEX: roll3d6(),
        CON: roll3d6(),
        CHA: roll3d6(),
      },
      armorClass: 9 - Math.floor(level / 2),
      hitPoints: hitDice * 4 + Math.floor(Math.random() * (hitDice * 4)),
      thac0: 20 - level,
      savingThrows: {
        deathRay: 14 - Math.floor(level / 3),
        wands: 15 - Math.floor(level / 3),
        paralysis: 16 - Math.floor(level / 3),
        breath: 17 - Math.floor(level / 3),
        spells: 17 - Math.floor(level / 3),
      },
      morale: 7 + Math.floor(level / 2),
      alignment: options.alignment || 'Neutral',
    };
  },

  generateCreatureStats(options: CreatureOptions) {
    const hitDice = options.cr ? parseFloat(String(options.cr)) : Math.floor(Math.random() * 8) + 1;
    const size = options.size || 'Medium';
    const isBoss = options.isBoss || false;

    const actualHD = isBoss ? hitDice + 2 : hitDice;

    return {
      hitDice: `${actualHD}d8`,
      size,
      type: options.type || 'Monster',
      armorClass: 9 - Math.floor(actualHD / 2),
      hitPoints: actualHD * 4 + Math.floor(Math.random() * (actualHD * 4)),
      move: 120,
      attacks: isBoss ? 2 : 1,
      damage: `1d${4 + Math.floor(actualHD / 2) * 2}`,
      noAppearing: isBoss ? 1 : `1d${Math.max(2, 8 - actualHD)}`,
      saveAs: `Fighter ${actualHD}`,
      morale: 7 + Math.floor(actualHD / 2) + (isBoss ? 2 : 0),
      treasureType: ['None', 'A', 'B', 'C', 'D', 'E', 'F'][Math.min(actualHD, 6)],
      xp: actualHD * 50 * (isBoss ? 2 : 1),
    };
  },

  generateItemStats(options: ItemOptions) {
    const magical = options.magical !== undefined ? options.magical : Math.random() > 0.7;
    const bonus = magical ? Math.floor(Math.random() * 3) + 1 : 0;

    return {
      type: options.type || 'Miscellaneous',
      magical,
      bonus,
      curse: magical && Math.random() > 0.9,
      charges: magical && Math.random() > 0.5 ? Math.floor(Math.random() * 20) + 1 : null,
      gpValue: magical ? bonus * 1000 : Math.floor(Math.random() * 100) + 10,
    };
  },
};
