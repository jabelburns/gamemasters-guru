import type { SystemMechanics, NPCOptions, CreatureOptions, ItemOptions } from './index';

export const movesBasedSystem: SystemMechanics = {
  systemId: 'MOVES_BASED_NARRATIVE',
  displayName: 'Moves-Based Narrative (PbtA Style)',
  statType: 'narrative',

  generateNPCStats(options: NPCOptions) {
    const tier = options.level ? Math.ceil(options.level / 4) : Math.floor(Math.random() * 3) + 1;

    return {
      tier,
      stats: {
        cool: Math.floor(Math.random() * 3) - 1,
        hard: Math.floor(Math.random() * 3) - 1,
        hot: Math.floor(Math.random() * 3) - 1,
        sharp: Math.floor(Math.random() * 3) - 1,
        weird: Math.floor(Math.random() * 3) - 1,
      },
      harm: 0,
      harmCapacity: 4 + tier,
      moves: [
        'Read a Situation',
        'Act Under Pressure',
        `Custom Move (Tier ${tier})`,
      ],
      gear: tier,
      bonds: Math.max(1, tier),
      role: options.role || 'NPC',
    };
  },

  generateCreatureStats(options: CreatureOptions) {
    const tier = options.level ? Math.ceil(options.level / 3) : Math.floor(Math.random() * 4) + 1;
    const isBoss = options.isBoss || false;

    const creatureMoves = [
      'Strike with deadly force',
      'Vanish into shadows',
      'Call for reinforcements',
      'Reveal a terrible truth',
      'Transform or evolve',
      'Drain essence or energy',
    ];

    const shuffled = [...creatureMoves].sort(() => Math.random() - 0.5);

    return {
      tier: isBoss ? tier + 2 : tier,
      type: options.type || 'Threat',
      size: options.size || 'Medium',
      impulse: ['To hunt', 'To consume', 'To corrupt', 'To destroy', 'To spread'][Math.floor(Math.random() * 5)],
      moves: shuffled.slice(0, tier + (isBoss ? 2 : 1)),
      harmCapacity: (tier * 2) + (isBoss ? 6 : 0),
      armor: isBoss ? 2 : Math.floor(tier / 2),
      countdown: isBoss ? { steps: 6, current: 0 } : null,
    };
  },

  generateItemStats(options: ItemOptions) {
    const tags = ['close', 'far', 'loud', 'messy', 'reload', 'ap', 'valuable'];
    const shuffled = [...tags].sort(() => Math.random() - 0.5);
    const itemTags = shuffled.slice(0, options.magical ? 3 : 2);

    return {
      type: options.type || 'Gear',
      tags: itemTags,
      harm: options.type?.includes('Weapon') ? Math.floor(Math.random() * 3) + 1 : 0,
      armor: options.type?.includes('Armor') ? Math.floor(Math.random() * 2) + 1 : 0,
      special: options.magical ? 'Has a move' : null,
    };
  },
};
