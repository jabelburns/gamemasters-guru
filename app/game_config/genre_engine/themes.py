"""
Genre Engine - Theme Registry
15 comprehensive themes for GameMasters.guru generators.
"""

from typing import Literal, List, Optional
from dataclasses import dataclass, field

PrimaryGenre = Literal["Fantasy", "Sci-Fi", "Horror", "Modern", "Mixed"]

@dataclass
class GenreTheme:
    id: str
    display_name: str
    description: str
    primary_genre: PrimaryGenre
    suggested_systems: List[str]
    default_tag_packs: List[str]
    example_adjectives: List[str]
    environment_flavors: List[str]
    npc_archetypes: List[str]
    icon: str = ""

GENRE_THEMES: List[GenreTheme] = [
    GenreTheme(
        id="HIGH_FANTASY",
        display_name="High Fantasy",
        description="Epic adventures in magical kingdoms with noble heroes, ancient prophecies, and world-shaping conflicts between light and darkness.",
        primary_genre="Fantasy",
        suggested_systems=["DND5E", "PF2", "GENERIC_FANTASY_SRD", "DUAL_DICE_HEROIC"],
        default_tag_packs=["MAGIC_GLORY", "CLASSIC_QUESTS"],
        example_adjectives=["majestic", "legendary", "enchanted", "noble", "radiant", "heroic"],
        environment_flavors=[
            "gleaming marble citadels with soaring spires",
            "ancient forests where treants guard sacred groves",
            "floating islands connected by rainbow bridges",
            "crystal caverns pulsing with raw magical energy"
        ],
        npc_archetypes=[
            "wise archmage with centuries of knowledge",
            "noble knight bound by sacred oaths",
            "elven ambassador from the eternal courts",
            "prophetic oracle who speaks in riddles"
        ],
        icon="⚔️"
    ),
    GenreTheme(
        id="DARK_FANTASY",
        display_name="Dark Fantasy",
        description="Grim worlds where magic comes at terrible costs, monsters lurk in every shadow, and heroes struggle against overwhelming darkness.",
        primary_genre="Fantasy",
        suggested_systems=["GRIM_PERIL_FANTASY", "DOOM_ENGINE", "DARK_FANTASY_HORROR", "OSR_ADVANCED"],
        default_tag_packs=["ELDRITCH_CORRUPTION", "RUINED_LANDS"],
        example_adjectives=["blighted", "corrupted", "forsaken", "accursed", "withered", "dread"],
        environment_flavors=[
            "ash-choked wastelands where nothing grows",
            "crumbling keeps haunted by their former lords",
            "forests of petrified trees and whispering shadows",
            "plague-touched villages abandoned to the rot"
        ],
        npc_archetypes=[
            "scarred witch hunter seeking redemption",
            "plague doctor hiding terrible knowledge",
            "fallen noble driven mad by visions",
            "gravekeeper who speaks with the dead"
        ],
        icon="🌑"
    ),
    GenreTheme(
        id="GRIMDARK",
        display_name="Grimdark",
        description="Unrelentingly brutal settings where morality is grey, violence solves problems, and survival demands sacrifice.",
        primary_genre="Fantasy",
        suggested_systems=["DOOM_ENGINE", "GRIM_PERIL_FANTASY", "OSR_ADVANCED"],
        default_tag_packs=["DOOM_PROPHECIES", "MUTATION_SIGNS"],
        example_adjectives=["brutal", "merciless", "gore-splattered", "doomed", "visceral", "ruthless"],
        environment_flavors=[
            "bone-strewn battlefields still smoking with carnage",
            "festering swamps where bodies never fully sink",
            "iron citadels built on the skulls of enemies",
            "cursed lands where the sun never rises"
        ],
        npc_archetypes=[
            "blood-soaked mercenary who has seen too much",
            "cruel warlord collecting trophies from kills",
            "desperate survivor willing to do anything",
            "doom prophet who welcomes the end"
        ],
        icon="💀"
    ),
    GenreTheme(
        id="SWORD_SORCERY",
        display_name="Sword & Sorcery",
        description="Pulp adventure with cunning rogues, mysterious sorcerers, ancient treasures, and exotic locales full of danger and wonder.",
        primary_genre="Fantasy",
        suggested_systems=["OSR_BASIC", "OSR_ADVANCED", "GENERIC_FANTASY_SRD", "GENERIC_2D6_NARRATIVE"],
        default_tag_packs=["CLASSIC_QUESTS", "ANCIENT_STAR_RELICS"],
        example_adjectives=["exotic", "perilous", "cunning", "savage", "mysterious", "ancient"],
        environment_flavors=[
            "crumbling temples filled with deadly traps",
            "sultry port cities ruled by merchant princes",
            "forgotten tombs of serpent-worshipping kings",
            "jungle ruins reclaimed by nature and monsters"
        ],
        npc_archetypes=[
            "roguish thief with a heart of tarnished gold",
            "mysterious sorcerer from distant lands",
            "barbarian warrior from the frozen north",
            "scheming vizier with dark ambitions"
        ],
        icon="🗡️"
    ),
    GenreTheme(
        id="URBAN_FANTASY",
        display_name="Urban Fantasy",
        description="Magic and monsters hidden in modern cities, secret societies pulling strings, and supernatural threats lurking in familiar places.",
        primary_genre="Mixed",
        suggested_systems=["NARRATIVE_TAG_SYSTEM", "CINEMATIC_DESCRIPTOR_SYSTEM", "GENERIC_2D6_NARRATIVE"],
        default_tag_packs=["HIDDEN_MAGIC_CITY", "SUPERNATURAL_POLITICS"],
        example_adjectives=["clandestine", "nocturnal", "glamoured", "underground", "liminal", "warded"],
        environment_flavors=[
            "hidden speakeasies where fae cut deals",
            "abandoned subway stations converted to sanctuaries",
            "penthouse lairs protected by ancient wards",
            "neon-lit clubs where vampires hunt"
        ],
        npc_archetypes=[
            "hard-boiled detective who knows the truth",
            "werewolf pack leader maintaining territory",
            "witch running an occult bookshop front",
            "government agent from supernatural affairs"
        ],
        icon="🌃"
    ),
    GenreTheme(
        id="GOTHIC_HORROR",
        display_name="Gothic Horror",
        description="Haunted manors, cursed bloodlines, creeping dread, and ancient evils awakening in fog-shrouded landscapes.",
        primary_genre="Horror",
        suggested_systems=["GLOOM_LODGE_INVESTIGATION", "DARK_FANTASY_HORROR", "CINEMATIC_DESCRIPTOR_SYSTEM"],
        default_tag_packs=["CURSED_MANORS", "VAMPIRE_LEGENDS"],
        example_adjectives=["decrepit", "haunted", "bloodstained", "sepulchral", "mournful", "veiled"],
        environment_flavors=[
            "fog-shrouded graveyards with tilted headstones",
            "crumbling manor houses with too many rooms",
            "candlelit chapels where shadows move wrong",
            "mist-covered moors hiding ancient barrows"
        ],
        npc_archetypes=[
            "last heir of a cursed bloodline",
            "obsessive scholar of forbidden texts",
            "tragic vampire seeking release from existence",
            "silent servant who knows family secrets"
        ],
        icon="🦇"
    ),
    GenreTheme(
        id="COSMIC_HORROR",
        display_name="Cosmic Horror",
        description="Unknowable entities from beyond reality, sanity-shattering revelations, and the terrifying insignificance of humanity.",
        primary_genre="Horror",
        suggested_systems=["GLOOM_LODGE_INVESTIGATION", "MOVES_BASED_NARRATIVE", "NARRATIVE_TAG_SYSTEM"],
        default_tag_packs=["STARRY_VOID", "ELDRITCH_CORRUPTION"],
        example_adjectives=["unfathomable", "non-euclidean", "gibbering", "cyclopean", "blasphemous", "aberrant"],
        environment_flavors=[
            "coastal towns where the geometry feels wrong",
            "observatories receiving signals from the void",
            "sunken cities that should not exist",
            "libraries containing books that read you back"
        ],
        npc_archetypes=[
            "cultist who has glimpsed the truth",
            "professor researching dangerous translations",
            "fisherman who has seen things in the deep",
            "artist driven mad by their own visions"
        ],
        icon="👁️"
    ),
    GenreTheme(
        id="CYBERPUNK",
        display_name="Cyberpunk",
        description="Neon-lit megacities, corporate dystopia, street-level rebellion, chrome augmentations, and high-tech low-life.",
        primary_genre="Sci-Fi",
        suggested_systems=["CYBERPUNK_TECH_OPS", "NARRATIVE_TAG_SYSTEM", "MOVES_BASED_NARRATIVE"],
        default_tag_packs=["NEON_STREETS", "CORPORATE_ESPIONAGE"],
        example_adjectives=["chrome-plated", "neon-lit", "jacked-in", "corpo", "street-level", "wired"],
        environment_flavors=[
            "rain-slicked streets reflecting holographic ads",
            "cramped coffin hotels in towering arcologies",
            "black-market clinics in abandoned malls",
            "rooftop gardens owned by the mega-rich"
        ],
        npc_archetypes=[
            "street samurai with more chrome than flesh",
            "netrunner living more in VR than reality",
            "corpo fixer playing all sides",
            "ripperdoc with a conscience"
        ],
        icon="🔌"
    ),
    GenreTheme(
        id="SCI_FI_FRONTIER",
        display_name="Sci-Fi Frontier",
        description="Unexplored space, colony ships, first contact, and the pioneering spirit of humanity reaching for the stars.",
        primary_genre="Sci-Fi",
        suggested_systems=["SCIFI_SPACEFARING", "STARFARER_ADVENTURE", "GENERIC_2D6_NARRATIVE"],
        default_tag_packs=["ALIEN_WORLDS", "OUTPOST_COLONIES"],
        example_adjectives=["uncharted", "desolate", "pioneering", "resourceful", "isolated", "hardy"],
        environment_flavors=[
            "dusty colony domes on barren moons",
            "derelict ships drifting in asteroid fields",
            "alien ruins half-buried in red sand",
            "frontier stations at the edge of known space"
        ],
        npc_archetypes=[
            "grizzled prospector chasing mineral claims",
            "colony administrator stretched too thin",
            "xenobiologist studying dangerous specimens",
            "salvage captain with a checkered past"
        ],
        icon="🛸"
    ),
    GenreTheme(
        id="SPACE_OPERA",
        display_name="Space Opera",
        description="Galaxy-spanning empires, epic conflicts, legendary heroes, and adventures across the stars with romance and drama.",
        primary_genre="Sci-Fi",
        suggested_systems=["STARFARER_ADVENTURE", "SCIFI_SPACEFARING", "CINEMATIC_DESCRIPTOR_SYSTEM"],
        default_tag_packs=["GALACTIC_EMPIRES", "ANCIENT_STAR_RELICS"],
        example_adjectives=["imperial", "legendary", "star-crossed", "heroic", "galactic", "noble"],
        environment_flavors=[
            "glittering throne worlds of ancient dynasties",
            "space stations the size of small moons",
            "nebula battlefields strewn with wrecks",
            "hidden rebel bases in asteroid belts"
        ],
        npc_archetypes=[
            "dashing starship captain with a loyal crew",
            "exiled princess seeking to reclaim her throne",
            "ancient AI guardian of lost knowledge",
            "bounty hunter with a code of honor"
        ],
        icon="🚀"
    ),
    GenreTheme(
        id="MECHA_WAR",
        display_name="Mecha Warfare",
        description="Giant robot battles, pilot drama, military conflicts, and the bond between warrior and machine.",
        primary_genre="Sci-Fi",
        suggested_systems=["MECHA_ROBOTICS", "NARRATIVE_TAG_SYSTEM", "CINEMATIC_DESCRIPTOR_SYSTEM"],
        default_tag_packs=["MECHA_MODS", "WARFRONT_THEATERS"],
        example_adjectives=["armored", "devastating", "synchronized", "titanic", "battle-scarred", "legendary"],
        environment_flavors=[
            "war-torn cityscapes where mechs clash",
            "carrier hangars echoing with repair work",
            "scorched no-man's lands between territories",
            "underground bunkers hiding resistance cells"
        ],
        npc_archetypes=[
            "ace pilot with an unbroken kill record",
            "grizzled commander who has seen too many wars",
            "rookie pilot with natural talent and no fear",
            "mech technician who treats machines like family"
        ],
        icon="🤖"
    ),
    GenreTheme(
        id="WEIRD_WEST",
        display_name="Weird West",
        description="Supernatural frontier where gunslingers face demons, native spirits walk the land, and the railway brings both progress and doom.",
        primary_genre="Mixed",
        suggested_systems=["GENERIC_2D6_NARRATIVE", "NARRATIVE_TAG_SYSTEM", "MOVES_BASED_NARRATIVE"],
        default_tag_packs=["FRONTIER_GHOSTS", "CURSED_GUNS"],
        example_adjectives=["dusty", "haunted", "lawless", "sun-scorched", "cursed", "frontier"],
        environment_flavors=[
            "ghost towns where the dead still walk",
            "mining camps that dug too deep",
            "saloons where demons deal cards",
            "desert canyons echoing with spirit voices"
        ],
        npc_archetypes=[
            "gunslinger with a devil's bargain",
            "wandering preacher fighting true evil",
            "native shaman protecting ancestral lands",
            "railroad baron making dark deals"
        ],
        icon="🤠"
    ),
    GenreTheme(
        id="PIRATE_SWASHBUCKLE",
        display_name="Pirate & Swashbuckle",
        description="High seas adventure with daring rogues, buried treasure, naval battles, and exotic ports of call.",
        primary_genre="Fantasy",
        suggested_systems=["GENERIC_FANTASY_SRD", "CINEMATIC_DESCRIPTOR_SYSTEM", "GENERIC_2D6_NARRATIVE"],
        default_tag_packs=["PIRATE_SEAS", "TREASURE_MAPS"],
        example_adjectives=["swashbuckling", "treacherous", "sea-salted", "daring", "notorious", "wind-swept"],
        environment_flavors=[
            "tropical islands hiding legendary treasure",
            "bustling port cities of questionable legality",
            "ghost ships that sail without crew",
            "underwater grottos hiding pirate lairs"
        ],
        npc_archetypes=[
            "infamous captain with a fearsome reputation",
            "cunning first mate running the real show",
            "merchant prince who plays both sides",
            "legendary treasure hunter following ancient maps"
        ],
        icon="🏴‍☠️"
    ),
    GenreTheme(
        id="POST_APOCALYPTIC",
        display_name="Post-Apocalyptic",
        description="Ruined worlds after the fall, survivors scavenging to rebuild, mutant threats, and the struggle to preserve humanity.",
        primary_genre="Sci-Fi",
        suggested_systems=["NARRATIVE_TAG_SYSTEM", "DOOM_ENGINE", "MOVES_BASED_NARRATIVE"],
        default_tag_packs=["RUINED_LANDS", "SCAVENGER_CLANS"],
        example_adjectives=["irradiated", "rusted", "salvaged", "desperate", "tribal", "mutated"],
        environment_flavors=[
            "overgrown city ruins reclaimed by nature",
            "fortified settlements built from scraps",
            "toxic wastelands that glow at night",
            "pre-war bunkers hiding forgotten technology"
        ],
        npc_archetypes=[
            "hardened caravan guard protecting traders",
            "eccentric scavenger who knows the old world",
            "settlement leader making impossible choices",
            "mutant seeking acceptance among normals"
        ],
        icon="☢️"
    ),
    GenreTheme(
        id="LIGHTHEARTED_COMEDY",
        display_name="Lighthearted Comedy",
        description="Whimsical adventures where things go hilariously wrong, bumbling heroes save the day, and fun trumps drama.",
        primary_genre="Mixed",
        suggested_systems=["CINEMATIC_DESCRIPTOR_SYSTEM", "GENERIC_2D6_NARRATIVE", "NARRATIVE_TAG_SYSTEM"],
        default_tag_packs=["SILLY_MISFORTUNES", "QUIRKY_TOWNS"],
        example_adjectives=["bumbling", "chaotic", "absurd", "whimsical", "zany", "hapless"],
        environment_flavors=[
            "villages where everyone has a ridiculous quirk",
            "wizard towers where experiments always backfire",
            "taverns hosting increasingly wild competitions",
            "dungeons designed by an incompetent architect"
        ],
        npc_archetypes=[
            "overconfident hero who keeps failing upward",
            "put-upon innkeeper dealing with adventurer chaos",
            "villain who is actually quite reasonable",
            "quest-giver who keeps forgetting important details"
        ],
        icon="😄"
    ),
]

def get_genre_theme(theme_id: str) -> Optional[GenreTheme]:
    """Get a theme by its ID."""
    for theme in GENRE_THEMES:
        if theme.id == theme_id:
            return theme
    return None

def get_themes_for_genre(primary_genre: PrimaryGenre) -> List[GenreTheme]:
    """Get all themes for a given primary genre."""
    return [t for t in GENRE_THEMES if t.primary_genre == primary_genre]

def get_all_theme_ids() -> List[str]:
    """Get all theme IDs."""
    return [t.id for t in GENRE_THEMES]
