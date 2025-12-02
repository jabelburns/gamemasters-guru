import type { SystemMechanics, NPCOptions, CreatureOptions, ItemOptions } from './index';

function rollStat(): number {
  return Math.floor(Math.random() * 6) + Math.floor(Math.random() * 6) + Math.floor(Math.random() * 6) + 3;
}

export const genericFantasySRDSystem: SystemMechanics = {
  systemId: 'GENERIC_FANTASY_SRD',
  displayName: 'Generic Fantasy SRD',
  statType: 'traditional',

  generateNPCStats(options: NPCOptions) {
    const level = options.level || Math.floor(Math.random() * 10) + 1;

    return {
      level,
      abilities: {
        Strength: rollStat(),
        Dexterity: rollStat(),
        Constitution: rollStat(),
        Intelligence: rollStat(),
        Wisdom: rollStat(),
        Charisma: rollStat(),
      },
      defense: 10 + Math.floor(level / 2),
      hitPoints: level * 6,
      attackBonus: Math.floor(level * 0.75),
      skills: ['Athletics', 'Perception', 'Survival'].slice(0, Math.ceil(level / 3)),
      role: options.role || 'Adventurer',
    };
  },

  generateCreatureStats(options: CreatureOptions) {
    const level = options.level || Math.floor(Math.random() * 10) + 1;
    const isBoss = options.isBoss || false;

    return {
      level: isBoss ? level + 2 : level,
      size: options.size || 'Medium',
      type: options.type || 'Beast',
      defense: 10 + level + (isBoss ? 3 : 0),
      hitPoints: level * 8 + (isBoss ? 30 : 0),
      attackBonus: level + (isBoss ? 2 : 0),
      damage: `${Math.ceil(level / 2)}d6`,
      specialAbilities: isBoss ? ['Multiattack', 'Resistance'] : [],
    };
  },

  generateItemStats(options: ItemOptions) {
    return {
      type: options.type || 'Equipment',
      rarity: options.rarity || 'Common',
      magical: options.magical || false,
      bonus: options.magical ? Math.floor(Math.random() * 3) + 1 : 0,
      value: Math.floor(Math.random() * 500) + 50,
    };
  },
};
