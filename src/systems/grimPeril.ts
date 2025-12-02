import type { SystemMechanics, NPCOptions, CreatureOptions, ItemOptions } from './index';

function rollD100(): number {
  return Math.floor(Math.random() * 100) + 1;
}

export const grimPerilSystem: SystemMechanics = {
  systemId: 'GRIM_PERIL_FANTASY',
  displayName: 'Grim Peril Fantasy (WFRP Style)',
  statType: 'traditional',

  generateNPCStats(options: NPCOptions) {
    const tier = options.level ? Math.ceil(options.level / 5) : Math.floor(Math.random() * 4) + 1;

    return {
      tier,
      characteristics: {
        weaponSkill: 20 + rollD100() % 40 + tier * 5,
        ballisticSkill: 20 + rollD100() % 40 + tier * 5,
        strength: 20 + rollD100() % 40,
        toughness: 20 + rollD100() % 40,
        agility: 20 + rollD100() % 40,
        intelligence: 20 + rollD100() % 40,
        willpower: 20 + rollD100() % 40,
        fellowship: 20 + rollD100() % 40,
      },
      wounds: 8 + tier * 2,
      fatePoints: Math.max(1, tier - 1),
      corruption: 0,
      insanity: 0,
      career: options.class || 'Soldier',
      skills: tier * 3,
      talents: tier,
      trappings: tier + 2,
    };
  },

  generateCreatureStats(options: CreatureOptions) {
    const tier = options.level ? Math.ceil(options.level / 4) : Math.floor(Math.random() * 4) + 1;
    const isBoss = options.isBoss || false;

    return {
      tier: isBoss ? tier + 2 : tier,
      type: options.type || 'Beast',
      size: options.size || 'Average',
      characteristics: {
        weaponSkill: 30 + tier * 10 + (isBoss ? 15 : 0),
        strength: 30 + tier * 5,
        toughness: 30 + tier * 5 + (isBoss ? 10 : 0),
        agility: 25 + tier * 5,
      },
      wounds: tier * 4 + (isBoss ? 20 : 0),
      armor: isBoss ? 4 : tier,
      traits: isBoss ? ['Fearsome', 'Bestial', 'Weapon +9', 'Armor 4'] : ['Bestial', `Weapon +${tier * 2}`],
      mutations: isBoss ? ['Corrupted', 'Twisted Form'] : [],
      corruptionInflicted: isBoss ? 2 : 0,
    };
  },

  generateItemStats(options: ItemOptions) {
    const qualities = ['Common', 'Good', 'Best', 'Exceptional'];
    const quality = options.rarity ? qualities[Math.min(qualities.indexOf(options.rarity), 3)] : qualities[Math.floor(Math.random() * 3)];

    return {
      type: options.type || 'Trapping',
      quality,
      encumbrance: Math.floor(Math.random() * 3) + 1,
      cost: quality === 'Best' ? '5gc+' : quality === 'Good' ? '1-5gc' : '1-20s',
      magical: options.magical || false,
      corruption: options.magical && Math.random() > 0.8 ? 1 : 0,
      rarity: options.magical ? 'Rare' : 'Common',
    };
  },
};
