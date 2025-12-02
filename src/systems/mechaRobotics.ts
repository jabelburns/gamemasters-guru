import type { SystemMechanics, NPCOptions, CreatureOptions, ItemOptions } from './index';

export const mechaRoboticsSystem: SystemMechanics = {
  systemId: 'MECHA_ROBOTICS',
  displayName: 'Mecha & Robotics',
  statType: 'hybrid',

  generateNPCStats(options: NPCOptions) {
    const syncRatio = options.level ? Math.min(100, options.level * 10) : Math.floor(Math.random() * 60) + 40;

    return {
      syncRatio,
      pilotStats: {
        reflexes: Math.floor(Math.random() * 5) + 1,
        focus: Math.floor(Math.random() * 5) + 1,
        willpower: Math.floor(Math.random() * 5) + 1,
        tactics: Math.floor(Math.random() * 5) + 1,
      },
      stress: 0,
      stressThreshold: 10,
      pilotSkills: {
        mechaControl: Math.floor(syncRatio / 20),
        targeting: Math.floor(Math.random() * 5),
        evasion: Math.floor(Math.random() * 5),
        systems: Math.floor(Math.random() * 5),
      },
      mechaAffinity: syncRatio > 80 ? 'High' : syncRatio > 50 ? 'Medium' : 'Low',
      role: options.role || 'Mecha Pilot',
    };
  },

  generateCreatureStats(options: CreatureOptions) {
    const generation = options.level ? Math.ceil(options.level / 2) : Math.floor(Math.random() * 5) + 1;
    const isBoss = options.isBoss || false;

    return {
      generation: isBoss ? generation + 2 : generation,
      type: options.type || 'Mecha',
      size: options.size || ['Medium', 'Large', 'Huge', 'Colossal'][Math.min(generation - 1, 3)],
      frame: {
        armor: generation * 5 + (isBoss ? 20 : 0),
        structure: generation * 10 + (isBoss ? 30 : 0),
        speed: 6 - Math.floor(generation / 2),
      },
      weapons: {
        primary: {
          type: ['Beam Rifle', 'Plasma Cannon', 'Rail Gun', 'Particle Beam'][Math.floor(Math.random() * 4)],
          damage: `${generation + (isBoss ? 3 : 0)}d10`,
          range: 'Long',
        },
        secondary: isBoss ? {
          type: 'Missile Barrage',
          damage: `${generation}d6`,
          range: 'Extreme',
        } : null,
      },
      systems: isBoss ? ['Energy Shield', 'Overdrive', 'Emergency Repair', 'AI Assist'] : ['Basic Targeting'],
      energyCapacity: generation * 20 + (isBoss ? 50 : 0),
      pilotRequired: !isBoss || Math.random() > 0.3,
    };
  },

  generateItemStats(options: ItemOptions) {
    const techGen = options.level || Math.floor(Math.random() * 5) + 1;

    return {
      type: options.type || 'Mecha Component',
      generation: techGen,
      compatibility: ['Universal', 'Light Frame', 'Medium Frame', 'Heavy Frame'][Math.floor(Math.random() * 4)],
      powerDraw: techGen * 2,
      mass: techGen * 5,
      effect: options.magical ? 'Experimental Enhancement' : 'Standard Performance',
      rarity: ['Production', 'Limited', 'Prototype', 'Unique'][Math.min(techGen - 1, 3)],
      cost: techGen * 10000,
    };
  },
};
