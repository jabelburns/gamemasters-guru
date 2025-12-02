import type { SystemMechanics, NPCOptions, CreatureOptions, ItemOptions } from './index';

export const cyberpunkTechOpsSystem: SystemMechanics = {
  systemId: 'CYBERPUNK_TECH_OPS',
  displayName: 'Cyberpunk Tech Ops',
  statType: 'traditional',

  generateNPCStats(options: NPCOptions) {
    const rank = options.level ? Math.ceil(options.level / 2) : Math.floor(Math.random() * 5) + 1;

    return {
      rank,
      stats: {
        intelligence: Math.floor(Math.random() * 5) + 3,
        reflexes: Math.floor(Math.random() * 5) + 3,
        cool: Math.floor(Math.random() * 5) + 3,
        technical: Math.floor(Math.random() * 5) + 3,
        luck: Math.floor(Math.random() * 5) + 3,
        move: Math.floor(Math.random() * 5) + 3,
        body: Math.floor(Math.random() * 5) + 3,
        empathy: Math.floor(Math.random() * 5) + 1,
      },
      hitPoints: 20 + rank * 5,
      humanity: 40 + Math.floor(Math.random() * 20),
      cyberware: rank,
      netrunning: rank > 2 ? rank - 1 : 0,
      reputation: rank * 5,
      eurobucks: rank * 1000,
      role: options.role || 'Solo',
    };
  },

  generateCreatureStats(options: CreatureOptions) {
    const threat = options.level ? Math.ceil(options.level / 2) : Math.floor(Math.random() * 5) + 1;
    const isBoss = options.isBoss || false;

    return {
      threatLevel: isBoss ? threat + 3 : threat,
      type: options.type || 'Cyborg',
      size: options.size || 'Medium',
      hitPoints: threat * 15 + (isBoss ? 50 : 0),
      armorSP: threat * 2 + (isBoss ? 10 : 0),
      attacks: {
        primary: `+${threat + (isBoss ? 5 : 0)}`,
        damage: `${threat + 1}d6`,
      },
      cyberware: isBoss ? ['Sandevistan', 'Mantis Blades', 'Subdermal Armor'] : ['Basic Optics'],
      netActions: isBoss ? 3 : 0,
      weakness: isBoss ? 'EMP Vulnerability' : null,
      loot: isBoss ? 'Rare Cyberware' : 'Standard Components',
    };
  },

  generateItemStats(options: ItemOptions) {
    const techLevel = options.level || Math.floor(Math.random() * 5) + 1;

    return {
      type: options.type || 'Cyberware',
      techLevel,
      cost: techLevel * 500,
      humanity: options.type?.includes('Cyber') ? -(techLevel) : 0,
      availability: ['Common', 'Uncommon', 'Rare', 'Exotic', 'Military'][Math.min(techLevel - 1, 4)],
      reliability: options.magical ? 'Excellent' : ['Poor', 'Standard', 'Good', 'Excellent'][Math.floor(Math.random() * 4)],
      concealability: ['Pocket', 'Jacket', 'Long Coat', 'Cannot Hide'][Math.floor(Math.random() * 4)],
    };
  },
};
