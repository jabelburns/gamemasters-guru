import type { SystemMechanics, NPCOptions, CreatureOptions, ItemOptions } from './index';

export const gloomLodgeSystem: SystemMechanics = {
  systemId: 'GLOOM_LODGE_INVESTIGATION',
  displayName: 'Gloom Lodge Investigation',
  statType: 'narrative',

  generateNPCStats(options: NPCOptions) {
    const experience = options.level ? Math.ceil(options.level / 3) : Math.floor(Math.random() * 4) + 1;

    return {
      experience,
      investigativeAbilities: {
        notice: Math.floor(Math.random() * 3) + 1,
        research: Math.floor(Math.random() * 3) + 1,
        interrogate: Math.floor(Math.random() * 3) + 1,
        occultKnowledge: Math.floor(Math.random() * 3),
      },
      generalAbilities: {
        athletics: Math.floor(Math.random() * 8),
        fighting: Math.floor(Math.random() * 8),
        stealth: Math.floor(Math.random() * 8),
        sanity: 4 + experience,
      },
      stability: 8,
      health: 6 + experience,
      sources: experience,
      drives: ['Truth', 'Justice', 'Redemption', 'Knowledge', 'Protection'][Math.floor(Math.random() * 5)],
      role: options.role || 'Investigator',
    };
  },

  generateCreatureStats(options: CreatureOptions) {
    const horrorRating = options.level ? Math.ceil(options.level / 2) : Math.floor(Math.random() * 5) + 1;
    const isBoss = options.isBoss || false;

    return {
      horrorRating: isBoss ? horrorRating + 3 : horrorRating,
      type: options.type || 'Horror',
      size: options.size || 'Medium',
      alertness: horrorRating + 2,
      stealth: horrorRating + 1,
      health: horrorRating * 3 + (isBoss ? 15 : 0),
      armor: isBoss ? 2 : Math.floor(horrorRating / 3),
      attacks: {
        damage: `+${horrorRating + (isBoss ? 3 : 0)}`,
        special: isBoss ? 'Sanity-draining' : null,
      },
      stabilityTest: horrorRating + (isBoss ? 2 : 0),
      weakness: isBoss ? 'Requires specific ritual' : 'Vulnerable to specific element',
      abilities: isBoss ? ['Unnatural Speed', 'Mind Control', 'Reality Warp'] : [],
    };
  },

  generateItemStats(options: ItemOptions) {
    return {
      type: options.type || 'Artifact',
      occult: options.magical || false,
      clueValue: options.magical ? 'Major' : 'Minor',
      stabilityEffect: options.magical ? -1 : 0,
      ability: options.magical ? 'Provides investigative insight' : null,
      curse: options.magical && Math.random() > 0.7 ? 'Corrupting influence' : null,
    };
  },
};
