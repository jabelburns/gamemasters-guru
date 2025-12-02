import type { Theme, TagPack, ThemeID } from '../schema/gmgGenreEngine';

const NEUTRAL_FIRST_NAMES = [
  'Aldric', 'Brynn', 'Caden', 'Dara', 'Elric', 'Fiona', 'Gareth', 'Helena',
  'Ivar', 'Jade', 'Kellan', 'Lyra', 'Magnus', 'Nadia', 'Orion', 'Petra',
  'Quinn', 'Rowan', 'Silas', 'Thea', 'Ulric', 'Vera', 'Wren', 'Xavier',
  'Yara', 'Zephyr', 'Ashwin', 'Briar', 'Corvus', 'Dahlia'
];

const NEUTRAL_LAST_NAMES = [
  'Blackwood', 'Stormwind', 'Ironforge', 'Nightshade', 'Silvermoon', 'Thornwood',
  'Duskwalker', 'Flameheart', 'Frostborn', 'Grimshaw', 'Hawkridge', 'Ironclad',
  'Lightbringer', 'Moonshadow', 'Oakenshield', 'Ravencrest', 'Shadowmere', 'Starfall',
  'Stoneheart', 'Swiftblade', 'Thunderhorn', 'Voidwalker', 'Wildfire', 'Winterborn'
];

const THEME_NAME_PREFIXES: Record<ThemeID, string[]> = {
  HIGH_FANTASY: ['Sir', 'Lady', 'Lord', 'Dame', 'Prince', 'Princess'],
  DARK_FANTASY: ['Dread', 'Pale', 'Grave', 'Hollow', 'Ashen', 'Blighted'],
  GRIMDARK: ['Gore', 'Skull', 'Blood', 'Rot', 'Doom', 'Carrion'],
  SWORD_SORCERY: ['The', 'Crimson', 'Shadow', 'Iron', 'Silver', 'Golden'],
  URBAN_FANTASY: ['Agent', 'Detective', 'Mr.', 'Ms.', 'Dr.', 'Prof.'],
  GOTHIC_HORROR: ['Count', 'Countess', 'Baron', 'Baroness', 'Dr.', 'Madam'],
  COSMIC_HORROR: ['The', 'Unknown', 'Nameless', 'Void', 'Star', 'Deep'],
  CYBERPUNK: ['Zero', 'Neon', 'Chrome', 'Data', 'Razor', 'Ghost'],
  SCI_FI_FRONTIER: ['Captain', 'Commander', 'Pilot', 'Engineer', 'Scout', 'Dr.'],
  SPACE_OPERA: ['Admiral', 'Empress', 'Chancellor', 'Warlord', 'Ambassador', 'Archon'],
  MECHA_WAR: ['Pilot', 'Commander', 'Ace', 'Lieutenant', 'Captain', 'General'],
  WEIRD_WEST: ['Sheriff', 'Doc', 'Preacher', 'Widow', 'Judge', 'Marshal'],
  PIRATE_SWASHBUCKLE: ['Captain', 'First Mate', 'Quartermaster', 'Corsair', 'Admiral', 'Bosun'],
  POST_APOCALYPTIC: ['Survivor', 'Wanderer', 'Scav', 'Raider', 'Elder', 'Chief'],
  LIGHTHEARTED_COMEDY: ['Sir', 'Lady', 'The Magnificent', 'The Great', 'Professor', 'Master'],
};

const THEME_NAME_STYLES: Record<ThemeID, string[]> = {
  HIGH_FANTASY: ['Valorian', 'Brightblade', 'Goldenshield', 'Trueheart', 'Lightbringer', 'Dawnstar'],
  DARK_FANTASY: ['Shadowbane', 'Dreadmore', 'Blackthorn', 'Gravehallow', 'Nightfall', 'Blightborn'],
  GRIMDARK: ['Butcher', 'Flayer', 'Bonegnawer', 'Plaguebearer', 'Wormwood', 'Deathless'],
  SWORD_SORCERY: ['the Bold', 'the Cunning', 'Red Fang', 'Black Wolf', 'the Wanderer', 'Snake Eyes'],
  URBAN_FANTASY: ['Cross', 'Sterling', 'Blackwell', 'Ravenwood', 'Constantine', 'Dresden'],
  GOTHIC_HORROR: ['von Carstein', 'Ravenshollow', 'Bloodworth', 'Mortem', 'Darkmore', 'Gravesworth'],
  COSMIC_HORROR: ['Whisper', 'Void-touched', 'Dreamer', 'Stargazer', 'the Awakened', 'Mindseeker'],
  CYBERPUNK: ['Glitch', 'Crash', 'Byte', 'Sync', 'Proxy', 'Node'],
  SCI_FI_FRONTIER: ['Nova', 'Cosmos', 'Stellar', 'Orbit', 'Nebula', 'Parsec'],
  SPACE_OPERA: ['Starborne', 'Voidwalker', 'Galaxia', 'Celestine', 'Cosmira', 'Astraeus'],
  MECHA_WAR: ['Steelheart', 'Ironclad', 'Thunderstrike', 'Blazewing', 'Shockwave', 'Titanfall'],
  WEIRD_WEST: ['Colt', 'Tombstone', 'Dusty', 'Whiskey', 'Rattlesnake', 'Gunsmoke'],
  PIRATE_SWASHBUCKLE: ['Blackbeard', 'Silverhook', 'Stormrider', 'Tidehunter', 'Saltspray', 'Cutlass'],
  POST_APOCALYPTIC: ['Rust', 'Scrap', 'Ember', 'Ash', 'Wasteland', 'Fallout'],
  LIGHTHEARTED_COMEDY: ['Bumblebrook', 'Wobblethwaite', 'Snickerdoodle', 'Fizzlepop', 'Gigglesworth', 'Prattlemore'],
};

function pickRandom<T>(arr: T[]): T {
  return arr[Math.floor(Math.random() * arr.length)];
}

export function generateName(theme?: Theme | null, tagPacks?: TagPack[]): string {
  if (!theme) {
    const firstName = pickRandom(NEUTRAL_FIRST_NAMES);
    const lastName = pickRandom(NEUTRAL_LAST_NAMES);
    return `${firstName} ${lastName}`;
  }

  const themeId = theme.id;
  const usePrefix = Math.random() > 0.6;
  const useThemeStyle = Math.random() > 0.3;

  let name = '';

  if (usePrefix && THEME_NAME_PREFIXES[themeId]) {
    name += pickRandom(THEME_NAME_PREFIXES[themeId]) + ' ';
  }

  name += pickRandom(NEUTRAL_FIRST_NAMES);

  if (useThemeStyle && THEME_NAME_STYLES[themeId]) {
    name += ' ' + pickRandom(THEME_NAME_STYLES[themeId]);
  } else {
    name += ' ' + pickRandom(NEUTRAL_LAST_NAMES);
  }

  if (tagPacks && tagPacks.length > 0) {
    const adjective = getTagPackAdjective(tagPacks);
    if (adjective && Math.random() > 0.7) {
      name += ` the ${capitalize(adjective)}`;
    }
  }

  return name.trim();
}

function getTagPackAdjective(tagPacks: TagPack[]): string | null {
  for (const pack of tagPacks) {
    if (pack.tags?.adjectives && pack.tags.adjectives.length > 0) {
      return pickRandom(pack.tags.adjectives);
    }
  }
  return null;
}

function capitalize(str: string): string {
  return str.charAt(0).toUpperCase() + str.slice(1);
}

export function generateCreatureName(theme?: Theme | null, tagPacks?: TagPack[], creatureType?: string): string {
  const descriptors = [
    'Ancient', 'Cursed', 'Feral', 'Hungry', 'Lurking', 'Savage',
    'Twisted', 'Venomous', 'Wicked', 'Ravenous', 'Silent', 'Spectral'
  ];

  const creatureNames = [
    'Stalker', 'Devourer', 'Horror', 'Fiend', 'Beast', 'Abomination',
    'Crawler', 'Hunter', 'Ravager', 'Terror', 'Lurker', 'Shade'
  ];

  let descriptor = pickRandom(descriptors);

  if (theme && theme.exampleAdjectives && theme.exampleAdjectives.length > 0) {
    descriptor = pickRandom(theme.exampleAdjectives);
  }

  if (tagPacks && tagPacks.length > 0) {
    const adj = getTagPackAdjective(tagPacks);
    if (adj) {
      descriptor = adj;
    }
  }

  const baseName = creatureType || pickRandom(creatureNames);

  return `${capitalize(descriptor)} ${baseName}`;
}

export function generateItemName(theme?: Theme | null, tagPacks?: TagPack[], itemType?: string): string {
  const materials = [
    'Iron', 'Steel', 'Silver', 'Gold', 'Crystal', 'Bone',
    'Shadow', 'Storm', 'Frost', 'Flame', 'Thunder', 'Void'
  ];

  const itemBases = [
    'Blade', 'Shield', 'Ring', 'Amulet', 'Crown', 'Staff',
    'Orb', 'Tome', 'Gauntlet', 'Helm', 'Cloak', 'Pendant'
  ];

  let material = pickRandom(materials);

  if (theme && theme.exampleAdjectives && theme.exampleAdjectives.length > 0) {
    material = pickRandom(theme.exampleAdjectives);
  }

  const base = itemType || pickRandom(itemBases);
  const suffix = Math.random() > 0.6 ? ` of ${pickRandom(['Power', 'Doom', 'Wisdom', 'Protection', 'Fury', 'Secrets'])}` : '';

  return `${capitalize(material)} ${base}${suffix}`;
}

export function generateLocationName(theme?: Theme | null, tagPacks?: TagPack[]): string {
  const prefixes = [
    'The', 'Old', 'Ancient', 'Forgotten', 'Hidden', 'Cursed',
    'Sacred', 'Fallen', 'Lost', 'Dark', 'Silent', 'Burning'
  ];

  const locationTypes = [
    'Keep', 'Tower', 'Ruins', 'Temple', 'Fortress', 'Cavern',
    'Woods', 'Marsh', 'Citadel', 'Sanctum', 'Vault', 'Crypt'
  ];

  let prefix = pickRandom(prefixes);

  if (theme && theme.environmentFlavors && theme.environmentFlavors.length > 0) {
    const envFlavor = pickRandom(theme.environmentFlavors);
    const words = envFlavor.split(' ');
    if (words.length > 0) {
      prefix = capitalize(words[0]);
    }
  }

  const locationType = pickRandom(locationTypes);
  const suffix = Math.random() > 0.5 ? ` of ${pickRandom(NEUTRAL_LAST_NAMES)}` : '';

  return `${prefix} ${locationType}${suffix}`;
}
