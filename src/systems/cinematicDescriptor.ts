import type { SystemMechanics, NPCOptions, CreatureOptions, ItemOptions } from './index';

export const cinematicDescriptorSystem: SystemMechanics = {
  systemId: 'CINEMATIC_DESCRIPTOR_SYSTEM',
  displayName: 'Cinematic Descriptor System',
  statType: 'descriptive',

  generateNPCStats(options: NPCOptions) {
    const spotlight = options.level ? Math.ceil(options.level / 4) : Math.floor(Math.random() * 3) + 1;

    const descriptors = {
      physical: ['Athletic', 'Weathered', 'Imposing', 'Graceful', 'Scarred'][Math.floor(Math.random() * 5)],
      mental: ['Sharp', 'Intuitive', 'Methodical', 'Creative', 'Experienced'][Math.floor(Math.random() * 5)],
      social: ['Commanding', 'Approachable', 'Mysterious', 'Charismatic', 'Reserved'][Math.floor(Math.random() * 5)],
    };

    return {
      spotlight,
      descriptors,
      dramaticMoments: spotlight,
      plotArmor: spotlight > 2,
      motivation: ['Revenge', 'Protection', 'Discovery', 'Redemption', 'Power'][Math.floor(Math.random() * 5)],
      archetype: options.role || 'Supporting Cast',
      scenePresence: ['Background', 'Featured', 'Starring', 'Lead'][Math.min(spotlight, 3)],
    };
  },

  generateCreatureStats(options: CreatureOptions) {
    const menace = options.level ? Math.ceil(options.level / 2) : Math.floor(Math.random() * 5) + 1;
    const isBoss = options.isBoss || false;

    return {
      menaceLevel: isBoss ? menace + 3 : menace,
      type: options.type || 'Monster',
      size: options.size || 'Medium',
      cinematicTraits: [
        isBoss ? 'Scene-Stealing Presence' : 'Threatening Aura',
        menace > 3 ? 'Nightmare Fuel' : 'Unsettling',
      ],
      signature: isBoss ? 'Dramatic Entrance' : null,
      defeatedBy: ['Clever Trick', 'Heroic Sacrifice', 'Team Effort', 'Hidden Weakness'][Math.floor(Math.random() * 4)],
      screenTime: isBoss ? 'Extended Sequence' : 'Brief Encounter',
      tensionBuildup: isBoss ? 3 : 1,
    };
  },

  generateItemStats(options: ItemOptions) {
    const significance = options.magical ? 'Plot Device' : 'Prop';

    return {
      type: options.type || 'Object',
      significance,
      visualDescription: null,
      narrativeWeight: options.magical ? 'High' : 'Low',
      chekhov: options.magical,
      reveal: options.magical ? 'Third Act' : null,
    };
  },
};
