import type { SystemMechanics, NPCOptions, CreatureOptions, ItemOptions } from './index';

export const doomEngineSystem: SystemMechanics = {
  systemId: 'DOOM_ENGINE',
  displayName: 'Doom Engine (Ultra-Violence Mode)',
  statType: 'hybrid',

  generateNPCStats(options: NPCOptions) {
    const level = options.level || Math.floor(Math.random() * 10) + 1;

    return {
      level,
      vitals: {
        health: 100 + level * 20,
        armor: level * 10,
        maxArmor: 200,
      },
      stats: {
        speed: 100 + level * 5,
        accuracy: 50 + level * 5,
        damage: level * 10,
      },
      weapons: {
        primary: ['Shotgun', 'Chaingun', 'Rocket Launcher', 'Plasma Rifle', 'BFG'][Math.min(level - 1, 4)],
        melee: level > 5 ? 'Chainsaw' : 'Fists',
      },
      ammo: {
        bullets: 200,
        shells: 50,
        rockets: 50,
        cells: 300,
      },
      powerups: [],
      killCount: 0,
      role: options.role || 'Marine',
    };
  },

  generateCreatureStats(options: CreatureOptions) {
    const threat = options.level ? options.level : Math.floor(Math.random() * 10) + 1;
    const isBoss = options.isBoss || false;

    const demonTypes = {
      1: { name: 'Zombie', hp: 20, damage: '3d4', speed: 'Slow' },
      2: { name: 'Imp', hp: 60, damage: '3d8', speed: 'Normal' },
      3: { name: 'Demon', hp: 150, damage: '4d10', speed: 'Fast' },
      4: { name: 'Cacodemon', hp: 400, damage: '5d8', speed: 'Flying' },
      5: { name: 'Hell Knight', hp: 500, damage: '6d10', speed: 'Normal' },
      6: { name: 'Baron of Hell', hp: 1000, damage: '8d10', speed: 'Normal' },
      7: { name: 'Mancubus', hp: 600, damage: '6d8', speed: 'Slow' },
      8: { name: 'Arachnotron', hp: 500, damage: '5d10', speed: 'Normal' },
      9: { name: 'Arch-vile', hp: 700, damage: '10d10', speed: 'Fast' },
      10: { name: 'Cyberdemon', hp: 4000, damage: '12d10', speed: 'Normal' },
    };

    const demon = demonTypes[Math.min(threat, 10) as keyof typeof demonTypes];

    return {
      threat: isBoss ? threat + 3 : threat,
      type: isBoss ? 'Boss Demon' : demon.name,
      size: options.size || (threat > 7 ? 'Huge' : threat > 4 ? 'Large' : 'Medium'),
      hitPoints: isBoss ? demon.hp * 2 : demon.hp,
      damage: demon.damage,
      speed: demon.speed,
      attacks: {
        melee: isBoss ? 2 : 1,
        ranged: threat > 1 ? (isBoss ? 2 : 1) : 0,
        special: isBoss ? 'Area Attack' : null,
      },
      painChance: Math.max(0, 100 - threat * 10 - (isBoss ? 30 : 0)),
      abilities: isBoss ? ['Resurrection (Arch-vile)', 'Homing Missiles', 'Stomp'] : [],
      infighting: !isBoss,
      xpValue: demon.hp * (isBoss ? 3 : 1),
    };
  },

  generateItemStats(options: ItemOptions) {
    const tier = options.level || Math.floor(Math.random() * 5) + 1;

    const pickups = [
      { name: 'Stimpack', effect: '+10 Health' },
      { name: 'Medikit', effect: '+25 Health' },
      { name: 'Armor Bonus', effect: '+1 Armor' },
      { name: 'Green Armor', effect: '+100 Armor' },
      { name: 'Blue Armor', effect: '+200 Armor' },
      { name: 'Soul Sphere', effect: '+100 Health (up to 200)' },
      { name: 'Megasphere', effect: '200 Health, 200 Armor' },
      { name: 'Berserk', effect: '100 Health + 10x Punch Damage' },
      { name: 'Invulnerability', effect: '30 seconds immunity' },
      { name: 'Partial Invisibility', effect: 'Enemies miss more often' },
    ];

    const pickup = pickups[Math.min(tier - 1, 9)];

    return {
      type: options.type || 'Pickup',
      name: pickup.name,
      effect: pickup.effect,
      tier,
      respawns: true,
      secret: tier > 5,
      mapLocation: ['Open', 'Alcove', 'Secret', 'Boss Arena'][Math.floor(Math.random() * 4)],
    };
  },
};
