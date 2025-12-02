// THEMES registry for GMG Genre Engine.
// Themes define the overall atmospheric feel and genre of your campaign.

import { Theme } from "./gmgGenreEngine";

export const THEMES: Theme[] = [
  {
    id: "HIGH_FANTASY",
    displayName: "High Fantasy",
    description: "A world of powerful magic, noble heroes, and epic quests where good and evil clash in grand conflicts. Dragons soar, wizards wield reality-bending spells, and legendary artifacts await discovery.",
    primaryGenre: "Fantasy",
    suggestedSystems: ["DND5E", "PF2", "GENERIC_FANTASY_SRD", "DUAL_DICE_HEROIC"],
    defaultTagPacks: ["MAGIC_GLORY", "CLASSIC_QUESTS", "QUIRKY_TOWNS"],
    exampleAdjectives: ["magnificent", "enchanted", "legendary", "radiant", "heroic", "mystical"],
    environmentFlavors: ["crystal spires rising from misty valleys", "ancient forests where trees whisper secrets", "floating citadels above cloudbanks", "shimmering portals to distant realms"],
    npcArchetypes: ["Wandering Archmage", "Noble Knight-Errant", "Elven Sage", "Dwarven Runesmith", "Celestial Emissary"]
  },
  {
    id: "DARK_FANTASY",
    displayName: "Dark Fantasy",
    description: "A grim world where magic comes at terrible cost, heroes are flawed, and victory often demands sacrifice. Shadow lurks in every corner, and even triumph carries the weight of loss.",
    primaryGenre: "Fantasy",
    suggestedSystems: ["GRIM_PERIL_FANTASY", "DOOM_ENGINE", "DARK_FANTASY_HORROR", "OSR_ADVANCED"],
    defaultTagPacks: ["ELDRITCH_CORRUPTION", "RUINED_LANDS", "DOOM_PROPHECIES"],
    exampleAdjectives: ["blighted", "forsaken", "ominous", "hollow", "corrupted", "ashen"],
    environmentFlavors: ["crumbling keeps overtaken by thorned vines", "battlefields where restless spirits wander", "villages where no children laugh", "towers that cast shadows against the moon"],
    npcArchetypes: ["Scarred Witch Hunter", "Fallen Paladin", "Plague Doctor", "Hollow-Eyed Oracle", "Cursed Nobleman"]
  },
  {
    id: "GRIMDARK",
    displayName: "Grimdark",
    description: "A brutal, unforgiving world where hope is a luxury and survival demands moral compromise. There are no true heroes, only survivors clinging to purpose in a universe that cares nothing for them.",
    primaryGenre: "Fantasy",
    suggestedSystems: ["DOOM_ENGINE", "GRIM_PERIL_FANTASY", "OSR_ADVANCED"],
    defaultTagPacks: ["DOOM_PROPHECIES", "RUINED_LANDS", "MUTATION_SIGNS", "ELDRITCH_CORRUPTION"],
    exampleAdjectives: ["merciless", "rotting", "brutal", "hopeless", "visceral", "unclean"],
    environmentFlavors: ["mass graves marked only by crows", "fortresses built from the bones of the conquered", "markets where flesh is currency", "temples to forgotten gods stained with old blood"],
    npcArchetypes: ["Remorseless Mercenary", "Mad Cultist", "Broken Veteran", "Ruthless Warlord", "Desperate Scavenger"]
  },
  {
    id: "SWORD_SORCERY",
    displayName: "Sword & Sorcery",
    description: "Pulp adventure where cunning rogues and mighty warriors clash with dark sorcerers over ancient treasures. Magic is rare and dangerous, civilization is a thin veneer, and fortune favors the bold.",
    primaryGenre: "Fantasy",
    suggestedSystems: ["OSR_BASIC", "OSR_ADVANCED", "GENERIC_FANTASY_SRD", "NARRATIVE_TAG_SYSTEM"],
    defaultTagPacks: ["CLASSIC_QUESTS", "RUINED_LANDS", "TREASURE_MAPS"],
    exampleAdjectives: ["savage", "cunning", "primal", "exotic", "treacherous", "ancient"],
    environmentFlavors: ["jungle-choked ruins of fallen empires", "smoky taverns where assassins drink beside kings", "serpent-haunted tombs beneath sand dunes", "slave markets in decadent city-states"],
    npcArchetypes: ["Barbarian Chieftain", "Scheming Vizier", "Masked Sorcerer", "Jeweled Courtesan", "Grizzled Tomb Robber"]
  },
  {
    id: "URBAN_FANTASY",
    displayName: "Urban Fantasy",
    description: "Magic hides in plain sight within modern cities. Vampires run nightclubs, fae broker deals in corporate boardrooms, and ancient powers wage secret wars behind the facade of ordinary life.",
    primaryGenre: "Modern",
    suggestedSystems: ["NARRATIVE_TAG_SYSTEM", "CINEMATIC_DESCRIPTOR_SYSTEM", "GENERIC_2D6_NARRATIVE"],
    defaultTagPacks: ["HIDDEN_MAGIC_CITY", "SUPERNATURAL_POLITICS", "VAMPIRE_LEGENDS"],
    exampleAdjectives: ["hidden", "glamoured", "nocturnal", "contemporary", "veiled", "liminal"],
    environmentFlavors: ["speakeasies accessible only to those with the Sight", "subway tunnels leading to underground markets", "penthouse apartments warded against scrying", "abandoned churches converted to neutral ground"],
    npcArchetypes: ["Vampire Nightclub Owner", "Werewolf Pack Alpha", "Fae Court Ambassador", "Paranormal Detective", "Hexed Hacker"]
  },
  {
    id: "GOTHIC_HORROR",
    displayName: "Gothic Horror",
    description: "Atmosphere drips with dread in fog-shrouded manors and moonlit graveyards. Ancestral curses, tragic monsters, and dark family secrets await those brave or foolish enough to investigate.",
    primaryGenre: "Horror",
    suggestedSystems: ["GLOOM_LODGE_INVESTIGATION", "DARK_FANTASY_HORROR", "NARRATIVE_TAG_SYSTEM"],
    defaultTagPacks: ["CURSED_MANORS", "VAMPIRE_LEGENDS", "DOOM_PROPHECIES"],
    exampleAdjectives: ["brooding", "melancholic", "decayed", "haunted", "aristocratic", "tragic"],
    environmentFlavors: ["candlelit ballrooms where portraits watch", "mist-shrouded moors concealing ancient barrows", "crumbling abbeys echoing with phantom hymns", "hedge mazes that rearrange under moonlight"],
    npcArchetypes: ["Tormented Lord", "Grief-Stricken Widow", "Obsessed Occultist", "Loyal But Sinister Butler", "Tragic Revenant"]
  },
  {
    id: "COSMIC_HORROR",
    displayName: "Cosmic Horror",
    description: "Humanity is insignificant before vast, incomprehensible entities that dwell beyond the stars. Knowledge itself is dangerous, sanity is fragile, and the truth of existence brings only madness.",
    primaryGenre: "Horror",
    suggestedSystems: ["GLOOM_LODGE_INVESTIGATION", "DARK_FANTASY_HORROR", "NARRATIVE_TAG_SYSTEM"],
    defaultTagPacks: ["STARRY_VOID", "ELDRITCH_CORRUPTION", "DOOM_PROPHECIES"],
    exampleAdjectives: ["unknowable", "cyclopean", "non-euclidean", "antediluvian", "blasphemous", "gibbering"],
    environmentFlavors: ["observatories tracking stars that should not exist", "coastal towns where fishermen speak in dead languages", "libraries containing books that read themselves", "geometry that hurts to perceive"],
    npcArchetypes: ["Unhinged Professor", "Deep One Hybrid", "Doomed Cultist", "Maddened Astronomer", "Hollow-Eyed Survivor"]
  },
  {
    id: "CYBERPUNK",
    displayName: "Cyberpunk",
    description: "High tech and low life collide in neon-drenched megacities ruled by corporations. Chrome-limbed street samurai clash with netrunners in a world where humanity itself is for sale.",
    primaryGenre: "Sci-Fi",
    suggestedSystems: ["CYBERPUNK_TECH_OPS", "NARRATIVE_TAG_SYSTEM", "CINEMATIC_DESCRIPTOR_SYSTEM"],
    defaultTagPacks: ["NEON_STREETS", "CORPORATE_ESPIONAGE"],
    exampleAdjectives: ["chrome", "neon", "synthetic", "wired", "augmented", "underground"],
    environmentFlavors: ["rain-slicked streets reflecting holographic advertisements", "black-market clinics in shipping containers", "corporate arcologies piercing smog-choked skies", "data havens hidden in abandoned malls"],
    npcArchetypes: ["Street Samurai", "Corporate Fixer", "Rogue AI", "Back-Alley Surgeon", "Burned Netrunner"]
  },
  {
    id: "SCI_FI_FRONTIER",
    displayName: "Sci-Fi Frontier",
    description: "Humanity has reached for the stars but finds the void unforgiving. Colonists struggle on hostile worlds, explorers chart unknown systems, and the frontier tests everyone who ventures beyond.",
    primaryGenre: "Sci-Fi",
    suggestedSystems: ["SCIFI_SPACEFARING", "STARFARER_ADVENTURE", "GENERIC_2D6_NARRATIVE"],
    defaultTagPacks: ["OUTPOST_COLONIES", "ALIEN_WORLDS"],
    exampleAdjectives: ["rugged", "isolated", "pioneering", "terraformed", "resourceful", "hardscrabble"],
    environmentFlavors: ["domed settlements on airless moons", "mining rigs drilling into asteroid cores", "biodomes struggling against alien ecosystems", "supply stations weeks from the nearest help"],
    npcArchetypes: ["Grizzled Colony Administrator", "Xeno-Botanist", "Company Scout", "Salvage Crew Captain", "Frontier Marshal"]
  },
  {
    id: "SPACE_OPERA",
    displayName: "Space Opera",
    description: "Grand adventures span galaxies as bold heroes face tyrannical empires, mysterious ancient civilizations, and cosmic threats. Romance, drama, and spectacle unfold against a backdrop of star-spanning civilization.",
    primaryGenre: "Sci-Fi",
    suggestedSystems: ["STARFARER_ADVENTURE", "SCIFI_SPACEFARING", "DUAL_DICE_HEROIC", "MOVES_BASED_NARRATIVE"],
    defaultTagPacks: ["GALACTIC_EMPIRES", "ANCIENT_STAR_RELICS"],
    exampleAdjectives: ["galactic", "dashing", "imperial", "legendary", "sweeping", "dramatic"],
    environmentFlavors: ["throne worlds orbiting ancient suns", "rebel bases hidden in nebula clouds", "pleasure barges cruising between systems", "diplomatic stations at contested hyperspace junctions"],
    npcArchetypes: ["Exiled Prince", "Cunning Smuggler", "Imperial Admiral", "Rebel Spy", "Enigmatic Ancient"]
  },
  {
    id: "MECHA_WAR",
    displayName: "Mecha War",
    description: "Giant mechanized warriors clash in apocalyptic conflicts. Pilots bond with their machines, military hierarchies demand sacrifice, and the line between soldier and weapon blurs.",
    primaryGenre: "Sci-Fi",
    suggestedSystems: ["MECHA_ROBOTICS", "CINEMATIC_DESCRIPTOR_SYSTEM", "NARRATIVE_TAG_SYSTEM"],
    defaultTagPacks: ["MECHA_MODS", "WARFRONT_THEATERS"],
    exampleAdjectives: ["armored", "military", "tactical", "devastating", "synchronized", "deployed"],
    environmentFlavors: ["mecha hangars echoing with maintenance crews", "devastated cities rebuilt into fortress-lines", "orbital drop zones scarred by re-entry", "bunker complexes designed for giant-scale warfare"],
    npcArchetypes: ["Ace Pilot", "Hardened Commander", "Mech Technician", "War Correspondent", "Enemy Rival Pilot"]
  },
  {
    id: "WEIRD_WEST",
    displayName: "Weird West",
    description: "The frontier never sleeps, and neither do its ghosts. Gunslingers face down demons, prospectors unearth cursed gold, and the setting sun reveals things that shouldn't walk the earth.",
    primaryGenre: "Mixed",
    suggestedSystems: ["GENERIC_2D6_NARRATIVE", "NARRATIVE_TAG_SYSTEM", "CINEMATIC_DESCRIPTOR_SYSTEM"],
    defaultTagPacks: ["FRONTIER_GHOSTS", "CURSED_GUNS"],
    exampleAdjectives: ["dusty", "haunted", "lawless", "supernatural", "weathered", "vengeful"],
    environmentFlavors: ["ghost towns where the dead still drink", "mine shafts leading to underworlds", "crossroads where devils make deals", "graveyards that empty at midnight"],
    npcArchetypes: ["Cursed Gunslinger", "Frontier Preacher", "Native Spirit Walker", "Railroad Baron with Dark Deals", "Undead Outlaw"]
  },
  {
    id: "PIRATE_SWASHBUCKLE",
    displayName: "Pirate Swashbuckle",
    description: "Hoist the colors and set sail for adventure! Sea shanties echo across turquoise waters as rogues chase treasure, defy empires, and carve legends from wind and wave.",
    primaryGenre: "Fantasy",
    suggestedSystems: ["GENERIC_FANTASY_SRD", "MOVES_BASED_NARRATIVE", "CINEMATIC_DESCRIPTOR_SYSTEM"],
    defaultTagPacks: ["PIRATE_SEAS", "TREASURE_MAPS"],
    exampleAdjectives: ["swashbuckling", "seafaring", "roguish", "tropical", "daring", "salt-crusted"],
    environmentFlavors: ["hidden coves protected by treacherous reefs", "port towns where every flag flies at half-mast", "volcanic islands rumored to hold lost gold", "naval fortresses blockading trade routes"],
    npcArchetypes: ["Notorious Captain", "Vengeful Naval Officer", "Mysterious Map-Maker", "Voodoo Practitioner", "Marooned Noble"]
  },
  {
    id: "POST_APOCALYPTIC",
    displayName: "Post-Apocalyptic",
    description: "Civilization has fallen, but humanity endures. Survivors navigate irradiated wastes, scavenge the bones of the old world, and build new societies from the ashes of the old.",
    primaryGenre: "Mixed",
    suggestedSystems: ["NARRATIVE_TAG_SYSTEM", "GENERIC_2D6_NARRATIVE", "DOOM_ENGINE"],
    defaultTagPacks: ["RUINED_LANDS", "SCAVENGER_CLANS"],
    exampleAdjectives: ["blasted", "resourceful", "tribal", "irradiated", "salvaged", "desperate"],
    environmentFlavors: ["rusted highway graveyards stretching to the horizon", "fortified settlements built from shipping containers", "overgrown shopping malls now serving as marketplaces", "poisoned rivers that glow at night"],
    npcArchetypes: ["Wasteland Warlord", "Settlement Elder", "Tech-Scavenger", "Mutant Outcast", "Wandering Healer"]
  },
  {
    id: "LIGHTHEARTED_COMEDY",
    displayName: "Lighthearted Comedy",
    description: "Adventures that don't take themselves too seriously! Bumbling heroes stumble into success, villains are more annoying than threatening, and the real treasure is the laughs along the way.",
    primaryGenre: "Mixed",
    suggestedSystems: ["CINEMATIC_DESCRIPTOR_SYSTEM", "GENERIC_2D6_NARRATIVE", "MOVES_BASED_NARRATIVE"],
    defaultTagPacks: ["SILLY_MISFORTUNES", "QUIRKY_TOWNS"],
    exampleAdjectives: ["whimsical", "absurd", "bumbling", "cheerful", "ridiculous", "zany"],
    environmentFlavors: ["villages where every resident has an unusual hobby", "dungeons designed by incompetent architects", "castles where the furniture has opinions", "forests where trees offer unsolicited advice"],
    npcArchetypes: ["Hapless Chosen One", "Overly Dramatic Villain", "Sarcastic Sidekick", "Oblivious Monarch", "Conspiracy-Theorist Innkeeper"]
  }
];
