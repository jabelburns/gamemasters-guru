import type { SystemMechanics, NPCOptions, CreatureOptions, ItemOptions } from './index';

function rollMod(): number {
  return Math.floor(Math.random() * 6) - 2;
}

export const pf2System: SystemMechanics = {
  systemId: 'PF2',
  displayName: 'Pathfinder 2nd Edition',
  statType: 'traditional',

  generateNPCStats(options: NPCOptions) {
    const level = options.level || Math.floor(Math.random() * 10) + 1;

    return {
      level,
      perception: level + 3 + rollMod(),
      languages: ['Common'],
      skills: {
        athletics: level + rollMod(),
        intimidation: level + rollMod(),
        stealth: level + rollMod(),
      },
      abilities: {
        STR: 10 + level + rollMod(),
        DEX: 10 + rollMod(),
        CON: 10 + Math.floor(level / 2) + rollMod(),
        INT: 10 + rollMod(),
        WIS: 10 + rollMod(),
        CHA: 10 + rollMod(),
      },
      armorClass: 10 + level + 2,
      hitPoints: level * 10 + 10,
      saves: {
        fortitude: level + 4,
        reflex: level + 2,
        will: level + 3,
      },
      speed: 25,
      strikes: [
        {
          name: 'Fist',
          modifier: level + 4,
          damage: `1d6+${Math.floor(level / 2)}`,
        },
      ],
    };
  },

  generateCreatureStats(options: CreatureOptions) {
    const level = options.level || Math.floor(Math.random() * 10) + 1;
    const size = options.size || 'Medium';
    const isBoss = options.isBoss || false;

    return {
      level: isBoss ? level + 2 : level,
      size,
      type: options.type || 'Animal',
      perception: level + 5 + (isBoss ? 2 : 0),
      armorClass: 10 + level + 3 + (isBoss ? 2 : 0),
      hitPoints: level * 12 + (isBoss ? 40 : 0),
      saves: {
        fortitude: level + 5 + (isBoss ? 2 : 0),
        reflex: level + 3,
        will: level + 4,
      },
      immunities: isBoss ? ['Fear'] : [],
      resistances: {},
      weaknesses: {},
      speed: 30,
      strikes: [
        {
          name: 'Jaws',
          modifier: level + 6 + (isBoss ? 2 : 0),
          damage: `2d8+${level}`,
          traits: ['Reach 10 ft.'],
        },
      ],
    };
  },

  generateItemStats(options: ItemOptions) {
    const level = options.level || Math.floor(Math.random() * 10) + 1;
    const rarities = ['Common', 'Uncommon', 'Rare', 'Unique'];
    const rarity = options.rarity || rarities[Math.min(Math.floor(level / 4), 3)];

    return {
      level,
      rarity,
      type: options.type || 'Equipment',
      traits: [],
      price: level * level * 10,
      bulk: Math.floor(Math.random() * 3),
      magical: options.magical !== undefined ? options.magical : level > 2,
    };
  },
};
