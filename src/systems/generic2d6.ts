import type { SystemMechanics, NPCOptions, CreatureOptions, ItemOptions } from './index';

export const generic2d6System: SystemMechanics = {
  systemId: 'GENERIC_2D6_NARRATIVE',
  displayName: 'Generic 2d6 Narrative',
  statType: 'narrative',

  generateNPCStats(options: NPCOptions) {
    const tier = options.level ? Math.ceil(options.level / 3) : Math.floor(Math.random() * 3) + 1;

    return {
      tier,
      approach: {
        forceful: Math.floor(Math.random() * 3),
        clever: Math.floor(Math.random() * 3),
        quick: Math.floor(Math.random() * 3),
        careful: Math.floor(Math.random() * 3),
        flashy: Math.floor(Math.random() * 3),
        sneaky: Math.floor(Math.random() * 3),
      },
      stressBoxes: tier + 2,
      consequences: {
        mild: null,
        moderate: null,
        severe: null,
      },
      stunts: tier,
      aspects: [],
      role: options.role || 'Supporting Character',
    };
  },

  generateCreatureStats(options: CreatureOptions) {
    const tier = options.level ? Math.ceil(options.level / 3) : Math.floor(Math.random() * 3) + 1;
    const isBoss = options.isBoss || false;

    return {
      tier: isBoss ? tier + 1 : tier,
      type: options.type || 'Creature',
      size: options.size || 'Medium',
      threat: isBoss ? 'Major' : tier > 2 ? 'Significant' : 'Minor',
      approaches: {
        attack: tier + (isBoss ? 2 : 0),
        defend: tier + (isBoss ? 1 : 0),
      },
      stressCapacity: (tier * 2) + (isBoss ? 4 : 0),
      aspects: isBoss ? ['Terrifying Presence', 'Ancient Power'] : [],
      specialMoves: isBoss ? 2 : 1,
    };
  },

  generateItemStats(options: ItemOptions) {
    return {
      type: options.type || 'Gear',
      aspect: options.magical ? 'Mystical' : 'Mundane',
      bonus: options.magical ? '+2 to related rolls' : null,
      invokes: options.magical ? 2 : 0,
      narrativeEffect: null,
    };
  },
};
