import type { SystemMechanics, NPCOptions, CreatureOptions, ItemOptions } from './index';

function roll3d6(): number {
  return Math.floor(Math.random() * 6) + Math.floor(Math.random() * 6) + Math.floor(Math.random() * 6) + 3;
}

export const darkFantasyHorrorSystem: SystemMechanics = {
  systemId: 'DARK_FANTASY_HORROR',
  displayName: 'Dark Fantasy Horror',
  statType: 'traditional',

  generateNPCStats(options: NPCOptions) {
    const level = options.level || Math.floor(Math.random() * 10) + 1;

    return {
      level,
      attributes: {
        vigor: roll3d6(),
        agility: roll3d6(),
        mind: roll3d6(),
        soul: roll3d6(),
      },
      health: level * 4 + 10,
      sanity: 10 + Math.floor(roll3d6() / 2),
      corruption: 0,
      corruptionThreshold: 10,
      bloodied: false,
      afflictions: [],
      skills: {
        combat: Math.floor(level / 2),
        survival: Math.floor(level / 3),
        occult: Math.floor(Math.random() * level),
        social: Math.floor(Math.random() * level),
      },
      virtue: ['Brave', 'Pious', 'Focused', 'Vigorous', 'Hopeful'][Math.floor(Math.random() * 5)],
      quirk: null,
      deathsDoor: false,
      role: options.role || 'Adventurer',
    };
  },

  generateCreatureStats(options: CreatureOptions) {
    const threat = options.level ? Math.ceil(options.level / 2) : Math.floor(Math.random() * 5) + 1;
    const isBoss = options.isBoss || false;

    return {
      threat: isBoss ? threat + 3 : threat,
      type: options.type || 'Eldritch Horror',
      size: options.size || 'Medium',
      health: threat * 12 + (isBoss ? 60 : 0),
      protection: threat + (isBoss ? 4 : 0),
      speed: threat > 3 ? 'Fast' : 'Normal',
      attacks: {
        damage: `${threat + (isBoss ? 3 : 0)}d6`,
        critEffect: isBoss ? 'Inflicts Affliction' : 'Extra Damage',
      },
      stressAttack: threat + (isBoss ? 4 : 0),
      abilities: isBoss ? [
        'Summon Minions',
        'Sanity Drain',
        'Corrupting Presence',
        'Death Blow',
      ] : ['Terrifying'],
      weaknesses: isBoss ? ['Holy Damage', 'Sunlight'] : ['Silver'],
      loot: {
        trinket: true,
        gem: Math.random() > 0.5,
        artifact: isBoss,
      },
    };
  },

  generateItemStats(options: ItemOptions) {
    const tier = options.level ? Math.ceil(options.level / 3) : Math.floor(Math.random() * 4) + 1;

    return {
      type: options.type || 'Trinket',
      tier,
      rarity: ['Common', 'Uncommon', 'Rare', 'Ancestral', 'Eldritch'][Math.min(tier, 4)],
      effect: options.magical ? 'Supernatural Enhancement' : 'Mundane',
      curse: options.magical && Math.random() > 0.6 ? 'Quirk or Curse' : null,
      stressRelief: options.magical ? Math.floor(Math.random() * 3) : 0,
      corruptionRisk: options.magical && tier > 2 ? tier - 2 : 0,
      value: tier * 250,
    };
  },
};
