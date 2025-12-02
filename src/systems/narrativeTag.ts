import type { SystemMechanics, NPCOptions, CreatureOptions, ItemOptions } from './index';

export const narrativeTagSystem: SystemMechanics = {
  systemId: 'NARRATIVE_TAG_SYSTEM',
  displayName: 'Narrative Tag System',
  statType: 'descriptive',

  generateNPCStats(options: NPCOptions) {
    const powerLevel = options.level ? Math.ceil(options.level / 4) : Math.floor(Math.random() * 3) + 1;

    const allTags = [
      'Strong', 'Agile', 'Tough', 'Smart', 'Wise', 'Charming',
      'Stealthy', 'Perceptive', 'Brave', 'Cunning', 'Mysterious', 'Resourceful'
    ];

    const shuffled = [...allTags].sort(() => Math.random() - 0.5);
    const positiveTags = shuffled.slice(0, powerLevel + 2);
    const negativeTags = ['Vulnerable', 'Reckless', 'Prideful', 'Haunted'].slice(0, 1);

    return {
      powerLevel,
      positiveTags,
      negativeTags,
      bonds: Math.max(1, powerLevel),
      drives: ['Survival', 'Power', 'Knowledge', 'Justice', 'Freedom'][Math.floor(Math.random() * 5)],
      role: options.role || 'Character',
    };
  },

  generateCreatureStats(options: CreatureOptions) {
    const threatLevel = options.level ? Math.ceil(options.level / 3) : Math.floor(Math.random() * 4) + 1;
    const isBoss = options.isBoss || false;

    const creatureTags = [
      'Ferocious', 'Armored', 'Swift', 'Venomous', 'Regenerating',
      'Pack Hunter', 'Ambush Predator', 'Territorial', 'Ancient', 'Cursed'
    ];

    const shuffled = [...creatureTags].sort(() => Math.random() - 0.5);

    return {
      threatLevel: isBoss ? threatLevel + 2 : threatLevel,
      type: options.type || 'Beast',
      size: options.size || 'Medium',
      tags: shuffled.slice(0, threatLevel + (isBoss ? 3 : 1)),
      weaknesses: isBoss ? ['Specific Weakness'] : ['Common Weakness'],
      instincts: ['Hunt', 'Defend', 'Flee', 'Consume'][Math.floor(Math.random() * 4)],
      harmCapacity: threatLevel + (isBoss ? 3 : 0),
    };
  },

  generateItemStats(options: ItemOptions) {
    const itemTags = [
      'Sharp', 'Heavy', 'Balanced', 'Ancient', 'Enchanted',
      'Cursed', 'Blessed', 'Fragile', 'Durable', 'Ornate'
    ];

    const tagCount = options.magical ? 3 : 1;
    const shuffled = [...itemTags].sort(() => Math.random() - 0.5);

    return {
      type: options.type || 'Item',
      tags: shuffled.slice(0, tagCount),
      magical: options.magical || false,
      drawback: options.magical && Math.random() > 0.7 ? 'Has a cost' : null,
      bond: options.magical ? 'Requires attunement' : null,
    };
  },
};
