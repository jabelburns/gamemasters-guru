import type { SystemMechanics, NPCOptions, CreatureOptions, ItemOptions } from './index';

export const dualDiceSystem: SystemMechanics = {
  systemId: 'DUAL_DICE_HEROIC',
  displayName: 'Dual Dice Heroic',
  statType: 'hybrid',

  generateNPCStats(options: NPCOptions) {
    const rank = options.level ? Math.ceil(options.level / 2) : Math.floor(Math.random() * 5) + 1;

    const dicePool = (stat: number) => `${stat}d6 + ${Math.floor(stat / 2)}d8`;

    return {
      rank,
      attributes: {
        might: Math.floor(Math.random() * 3) + 1,
        agility: Math.floor(Math.random() * 3) + 1,
        intellect: Math.floor(Math.random() * 3) + 1,
        presence: Math.floor(Math.random() * 3) + 1,
      },
      dicePool: dicePool(rank),
      heroPoints: rank,
      wounds: 0,
      woundThreshold: rank + 3,
      talents: Math.ceil(rank / 2),
      role: options.role || 'Hero',
    };
  },

  generateCreatureStats(options: CreatureOptions) {
    const threat = options.level ? Math.ceil(options.level / 2) : Math.floor(Math.random() * 5) + 1;
    const isBoss = options.isBoss || false;

    return {
      threatRating: isBoss ? threat + 3 : threat,
      type: options.type || 'Foe',
      size: options.size || 'Medium',
      dicePool: `${threat + (isBoss ? 3 : 0)}d6 + ${Math.floor(threat / 2)}d8`,
      defense: threat + 5 + (isBoss ? 3 : 0),
      wounds: 0,
      woundThreshold: threat * 2 + (isBoss ? 10 : 0),
      specialAbilities: isBoss ? [
        'Overwhelming Force',
        'Fearsome Presence',
        'Legendary Action',
      ] : [],
      villainPoints: isBoss ? 3 : 0,
    };
  },

  generateItemStats(options: ItemOptions) {
    const quality = options.magical ? 'Legendary' : ['Common', 'Fine', 'Superior'][Math.floor(Math.random() * 3)];

    return {
      type: options.type || 'Equipment',
      quality,
      bonusDice: options.magical ? Math.floor(Math.random() * 2) + 1 : 0,
      specialEffect: options.magical ? 'Grants +1d8 to specific actions' : null,
      durability: options.magical ? 'Indestructible' : 'Normal',
    };
  },
};
