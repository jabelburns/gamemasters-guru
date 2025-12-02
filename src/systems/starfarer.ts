import type { SystemMechanics, NPCOptions, CreatureOptions, ItemOptions } from './index';

export const starfarerSystem: SystemMechanics = {
  systemId: 'STARFARER_ADVENTURE',
  displayName: 'Starfarer Adventure',
  statType: 'hybrid',

  generateNPCStats(options: NPCOptions) {
    const level = options.level || Math.floor(Math.random() * 10) + 1;

    return {
      level,
      abilities: {
        STR: 10 + Math.floor(Math.random() * 8) - 4,
        DEX: 10 + Math.floor(Math.random() * 8) - 4,
        CON: 10 + Math.floor(Math.random() * 8) - 4,
        INT: 10 + Math.floor(Math.random() * 8) - 4,
        WIS: 10 + Math.floor(Math.random() * 8) - 4,
        CHA: 10 + Math.floor(Math.random() * 8) - 4,
      },
      stamina: level * 6,
      hitPoints: level * 4,
      eac: 10 + level,
      kac: 11 + level,
      fort: Math.floor(level / 2) + 2,
      ref: Math.floor(level / 2) + 1,
      will: Math.floor(level / 2) + 2,
      baseAttack: level,
      skills: {
        computers: Math.floor(Math.random() * level),
        engineering: Math.floor(Math.random() * level),
        piloting: Math.floor(Math.random() * level),
      },
      credits: level * 500,
      role: options.role || 'Spacer',
    };
  },

  generateCreatureStats(options: CreatureOptions) {
    const cr = options.cr ? parseFloat(String(options.cr)) : Math.floor(Math.random() * 10) + 1;
    const isBoss = options.isBoss || false;

    return {
      cr: isBoss ? cr + 3 : cr,
      type: options.type || 'Aberration',
      size: options.size || 'Medium',
      eac: 10 + cr + (isBoss ? 3 : 0),
      kac: 12 + cr + (isBoss ? 3 : 0),
      hitPoints: cr * 15 + (isBoss ? 50 : 0),
      fort: Math.floor(cr / 2) + 3,
      ref: Math.floor(cr / 2) + 1,
      will: Math.floor(cr / 2) + 2,
      speed: '30 ft.',
      attacks: {
        melee: `+${cr + (isBoss ? 4 : 0)}`,
        ranged: `+${cr + (isBoss ? 3 : 0)}`,
        damage: `${Math.ceil(cr / 2)}d6+${cr}`,
      },
      specialAbilities: isBoss ? ['Regeneration', 'Frightful Presence', 'Multiattack'] : [],
      environment: 'Any',
    };
  },

  generateItemStats(options: ItemOptions) {
    const levels = [1, 3, 5, 7, 10, 13, 16, 19];
    const itemLevel = options.level || levels[Math.floor(Math.random() * levels.length)];

    return {
      type: options.type || 'Technological',
      level: itemLevel,
      price: itemLevel * itemLevel * 100,
      bulk: Math.floor(Math.random() * 3),
      capacity: Math.random() > 0.5 ? 20 : null,
      usage: Math.random() > 0.5 ? 1 : null,
      magical: options.magical || false,
      hybrid: options.magical && Math.random() > 0.5,
    };
  },
};
