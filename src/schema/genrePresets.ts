// GENRE PRESETS registry for GMG Genre Engine.
// Presets combine a system, theme, and tag packs for one-click campaign setup.

import { GenrePreset } from "./gmgGenreEngine";

export const GENRE_PRESETS: GenrePreset[] = [
  {
    id: "DARK_SOULS_MODE",
    displayName: "Dark Souls Mode",
    description: "Punishing difficulty, bleak atmosphere, and cryptic lore. Death is a teacher, hope is scarce, and every victory is earned through suffering and perseverance.",
    systemId: "DOOM_ENGINE",
    themeId: "DARK_FANTASY",
    tagPackIds: ["ELDRITCH_CORRUPTION", "RUINED_LANDS", "DOOM_PROPHECIES", "MUTATION_SIGNS"]
  },
  {
    id: "CLASSIC_DUNGEON_CRAWL",
    displayName: "Classic Dungeon Crawl",
    description: "Delve into trap-filled depths, fight monsters, find treasure. Resource management matters, torches burn low, and fortune favors the prepared.",
    systemId: "OSR_ADVANCED",
    themeId: "SWORD_SORCERY",
    tagPackIds: ["CLASSIC_QUESTS", "MAGIC_GLORY"]
  },
  {
    id: "COZY_HIGH_FANTASY",
    displayName: "Cozy High Fantasy",
    description: "Warm adventures in a magical world where kindness matters. Help quirky villagers, make friends with fantastical creatures, and save the day without losing your soul.",
    systemId: "GENERIC_2D6_NARRATIVE",
    themeId: "HIGH_FANTASY",
    tagPackIds: ["QUIRKY_TOWNS", "MAGIC_GLORY"]
  },
  {
    id: "CYBERPUNK_HEIST",
    displayName: "Cyberpunk Heist",
    description: "Assemble a crew of specialists to pull off impossible jobs against megacorporations. High-tech tools, elaborate plans, and the ever-present question of trust.",
    systemId: "CYBERPUNK_TECH_OPS",
    themeId: "CYBERPUNK",
    tagPackIds: ["CORPORATE_ESPIONAGE", "NEON_STREETS"]
  },
  {
    id: "GALACTIC_CREW_STORY",
    displayName: "Galactic Crew Story",
    description: "A ship, a crew, and a galaxy of possibilities. Take odd jobs, explore strange worlds, and become a found family among the stars.",
    systemId: "SCIFI_SPACEFARING",
    themeId: "SCI_FI_FRONTIER",
    tagPackIds: ["ALIEN_WORLDS", "OUTPOST_COLONIES"]
  },
  {
    id: "SPACE_OPERA_EPIC",
    displayName: "Space Opera Epic",
    description: "Galaxy-spanning drama with empires, rebels, and legendary heroes. Romance blooms against impossible odds, and destiny calls across the stars.",
    systemId: "STARFARER_ADVENTURE",
    themeId: "SPACE_OPERA",
    tagPackIds: ["GALACTIC_EMPIRES", "ANCIENT_STAR_RELICS"]
  },
  {
    id: "OCCULT_INVESTIGATORS",
    displayName: "Occult Investigators",
    description: "Uncover dark secrets in fog-shrouded manors and moonlit graveyards. Vampires, curses, and things that should stay buried await the brave or foolish.",
    systemId: "GLOOM_LODGE_INVESTIGATION",
    themeId: "GOTHIC_HORROR",
    tagPackIds: ["CURSED_MANORS", "VAMPIRE_LEGENDS"]
  },
  {
    id: "MECHA_WARFRONT",
    displayName: "Mecha Warfront",
    description: "Pilot giant war machines in apocalyptic conflicts. Bond with your mech, face impossible odds, and discover what you're willing to sacrifice for victory.",
    systemId: "MECHA_ROBOTICS",
    themeId: "MECHA_WAR",
    tagPackIds: ["MECHA_MODS", "WARFRONT_THEATERS"]
  },
  {
    id: "WEIRD_WEST_GHOST_TOWNS",
    displayName: "Weird West Ghost Towns",
    description: "The frontier never sleeps, and neither do its dead. Gunslingers face demons, prospectors dig too deep, and every sunset brings new terrors.",
    systemId: "GENERIC_2D6_NARRATIVE",
    themeId: "WEIRD_WEST",
    tagPackIds: ["FRONTIER_GHOSTS", "CURSED_GUNS"]
  },
  {
    id: "PIRATE_SANDBOX",
    displayName: "Pirate Sandbox",
    description: "Hoist the colors and chart your own course! Build a crew, hunt for treasure, and carve a legend from wind and wave across tropical seas.",
    systemId: "GENERIC_FANTASY_SRD",
    themeId: "PIRATE_SWASHBUCKLE",
    tagPackIds: ["PIRATE_SEAS", "TREASURE_MAPS"]
  },
  {
    id: "POST_APOC_SURVIVORS",
    displayName: "Post-Apocalyptic Survivors",
    description: "Civilization fell, but humanity endures. Navigate irradiated wastes, scavenge the bones of the old world, and build something new from the ashes.",
    systemId: "NARRATIVE_TAG_SYSTEM",
    themeId: "POST_APOCALYPTIC",
    tagPackIds: ["RUINED_LANDS", "SCAVENGER_CLANS"]
  },
  {
    id: "LIGHTHEARTED_SILLY_QUEST",
    displayName: "Lighthearted Silly Quest",
    description: "Adventures that don't take themselves seriously! Bumbling heroes, incompetent villains, and the real treasure being the laughs along the way.",
    systemId: "CINEMATIC_DESCRIPTOR_SYSTEM",
    themeId: "LIGHTHEARTED_COMEDY",
    tagPackIds: ["SILLY_MISFORTUNES", "QUIRKY_TOWNS"]
  }
];
