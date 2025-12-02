import type { SystemMechanics, NPCOptions, CreatureOptions, ItemOptions } from './index';

function rollStat(): number {
  const rolls = [1, 2, 3, 4].map(() => Math.floor(Math.random() * 6) + 1);
  rolls.sort((a, b) => b - a);
  return rolls[0] + rolls[1] + rolls[2];
}

function getCRProficiency(cr: number): number {
  if (cr < 5) return 2;
  if (cr < 9) return 3;
  if (cr < 13) return 4;
  if (cr < 17) return 5;
  if (cr < 21) return 6;
  if (cr < 25) return 7;
  if (cr < 29) return 8;
  return 9;
}

function getHPByCR(cr: number): { average: number; dice: string } {
  const baseHP = Math.max(1, Math.floor(cr * 15));
  const hitDice = Math.max(1, Math.floor(cr * 2));
  const dieSize = 8;
  return {
    average: baseHP,
    dice: `${hitDice}d${dieSize}+${Math.floor(baseHP / 3)}`
  };
}

export const dnd5eSystem: SystemMechanics = {
  systemId: 'DND5E',
  displayName: 'D&D 5th Edition',
  statType: 'traditional',

  generateNPCStats(options: NPCOptions) {
    const level = options.level || Math.floor(Math.random() * 10) + 1;
    const cr = options.cr ? parseFloat(String(options.cr)) : Math.max(0.25, level / 4);

    return {
      level,
      cr,
      proficiencyBonus: getCRProficiency(cr),
      abilities: {
        STR: rollStat(),
        DEX: rollStat(),
        CON: rollStat(),
        INT: rollStat(),
        WIS: rollStat(),
        CHA: rollStat(),
      },
      armorClass: 10 + Math.floor(cr / 2),
      hitPoints: getHPByCR(cr),
      speed: '30 ft.',
      alignment: options.alignment || 'Neutral',
      class: options.class || 'Commoner',
    };
  },

  generateCreatureStats(options: CreatureOptions) {
    const cr = options.cr ? parseFloat(String(options.cr)) : Math.floor(Math.random() * 10) + 1;
    const size = options.size || ['Tiny', 'Small', 'Medium', 'Large', 'Huge'][Math.floor(Math.random() * 5)];
    const isBoss = options.isBoss || false;

    const baseCR = isBoss ? cr * 1.5 : cr;
    const hp = getHPByCR(baseCR);

    return {
      cr: baseCR,
      size,
      type: options.type || 'Beast',
      proficiencyBonus: getCRProficiency(baseCR),
      abilities: {
        STR: rollStat() + (isBoss ? 2 : 0),
        DEX: rollStat(),
        CON: rollStat() + (isBoss ? 2 : 0),
        INT: rollStat(),
        WIS: rollStat(),
        CHA: rollStat(),
      },
      armorClass: 10 + Math.floor(baseCR / 2) + (isBoss ? 2 : 0),
      hitPoints: {
        average: isBoss ? hp.average * 2 : hp.average,
        dice: hp.dice,
      },
      speed: '30 ft.',
      legendaryActions: isBoss ? 3 : 0,
      legendaryResistances: isBoss ? 3 : 0,
    };
  },

  generateItemStats(options: ItemOptions) {
    const rarities = ['Common', 'Uncommon', 'Rare', 'Very Rare', 'Legendary'];
    const rarity = options.rarity || rarities[Math.floor(Math.random() * rarities.length)];
    const magical = options.magical !== undefined ? options.magical : Math.random() > 0.5;

    const bonusByRarity: Record<string, number> = {
      'Common': 0,
      'Uncommon': 1,
      'Rare': 2,
      'Very Rare': 3,
      'Legendary': 4,
    };

    return {
      type: options.type || 'Wondrous Item',
      rarity,
      magical,
      attunement: magical && Math.random() > 0.5,
      bonus: magical ? bonusByRarity[rarity] || 0 : 0,
      properties: [],
    };
  },
};
