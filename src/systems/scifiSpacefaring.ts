import type { SystemMechanics, NPCOptions, CreatureOptions, ItemOptions } from './index';

export const scifiSpacefaringSystem: SystemMechanics = {
  systemId: 'SCIFI_SPACEFARING',
  displayName: 'Sci-Fi Spacefaring',
  statType: 'hybrid',

  generateNPCStats(options: NPCOptions) {
    const rank = options.level ? Math.ceil(options.level / 2) : Math.floor(Math.random() * 5) + 1;

    return {
      rank,
      attributes: {
        physique: Math.floor(Math.random() * 4) + 1,
        coordination: Math.floor(Math.random() * 4) + 1,
        intellect: Math.floor(Math.random() * 4) + 1,
        presence: Math.floor(Math.random() * 4) + 1,
      },
      health: rank * 5 + 10,
      stress: 0,
      stressThreshold: rank + 5,
      skills: {
        piloting: Math.floor(Math.random() * rank),
        engineering: Math.floor(Math.random() * rank),
        combat: Math.floor(Math.random() * rank),
        science: Math.floor(Math.random() * rank),
        social: Math.floor(Math.random() * rank),
      },
      specializations: Math.ceil(rank / 2),
      equipment: rank + 2,
      credits: rank * 2000,
      role: options.role || 'Crew Member',
    };
  },

  generateCreatureStats(options: CreatureOptions) {
    const threat = options.level ? Math.ceil(options.level / 2) : Math.floor(Math.random() * 5) + 1;
    const isBoss = options.isBoss || false;

    return {
      threatClass: isBoss ? 'Apex' : ['Minor', 'Standard', 'Major', 'Extreme'][Math.min(threat - 1, 3)],
      type: options.type || 'Xenomorph',
      size: options.size || 'Medium',
      health: threat * 10 + (isBoss ? 40 : 0),
      armor: threat + (isBoss ? 3 : 0),
      attacks: {
        primary: threat + (isBoss ? 4 : 0),
        damage: `${threat}d8`,
        special: isBoss ? 'Acidic' : null,
      },
      abilities: isBoss ? ['Regeneration', 'Vacuum Immunity', 'Hive Mind'] : ['Adaptation'],
      environment: ['Any', 'Vacuum', 'Hostile Atmosphere', 'Aquatic'][Math.floor(Math.random() * 4)],
      intelligence: ['Mindless', 'Animalistic', 'Cunning', 'Sapient', 'Transcendent'][Math.min(threat - 1, 4)],
    };
  },

  generateItemStats(options: ItemOptions) {
    const techLevel = options.level || Math.floor(Math.random() * 5) + 1;

    return {
      type: options.type || 'Equipment',
      techLevel,
      cost: techLevel * 1000,
      mass: Math.floor(Math.random() * 5) + 1,
      power: options.magical ? 'Self-Powered' : Math.random() > 0.5 ? 'Battery' : 'None',
      rarity: ['Abundant', 'Common', 'Uncommon', 'Rare', 'Unique'][Math.min(techLevel - 1, 4)],
      origin: ['Human', 'Alien', 'Ancient', 'Precursor'][Math.floor(Math.random() * 4)],
    };
  },
};
