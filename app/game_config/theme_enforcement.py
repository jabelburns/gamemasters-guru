"""
Theme Enforcement Module - Prevents cross-genre content bleed in generators.

This module provides STRICT creature and room/environment pools for each genre,
plus enforcement strings to embed in AI prompts to prevent fantasy creatures
appearing in sci-fi contexts and vice versa.
"""

from typing import List, Dict, Set
from dataclasses import dataclass

@dataclass
class GenreContentPool:
    """Defines allowed and forbidden content for a specific genre."""
    genre_id: str
    allowed_creatures: List[str]
    forbidden_creatures: List[str]
    allowed_environments: List[str]
    forbidden_environments: List[str]
    tech_level: str
    weapon_types: List[str]
    treasure_types: List[str]

GENRE_CONTENT_POOLS: Dict[str, GenreContentPool] = {
    "fantasy": GenreContentPool(
        genre_id="fantasy",
        allowed_creatures=[
            "goblin", "orc", "troll", "ogre", "giant", "dragon", "wyrm",
            "skeleton", "zombie", "ghoul", "wraith", "specter", "lich",
            "demon", "devil", "imp", "elemental", "golem", "construct",
            "wolf", "bear", "spider", "snake", "rat", "bat", "boar",
            "bandit", "cultist", "knight", "mage", "priest", "assassin",
            "mimic", "gelatinous cube", "owlbear", "griffon", "manticore",
            "basilisk", "cockatrice", "harpy", "medusa", "hydra",
            "treant", "dryad", "satyr", "centaur", "gnoll", "kobold",
            "vampire", "werewolf", "wight", "ghast", "mummy",
            "beholder", "mind flayer", "aboleth", "chimera", "naga"
        ],
        forbidden_creatures=[
            "robot", "android", "cyborg", "drone", "mech", "AI",
            "alien", "xenomorph", "space marine", "hacker", "netrunner",
            "mutant", "raider", "vault dweller", "synth", "replicant",
            "security bot", "turret", "combat drone", "nanite swarm"
        ],
        allowed_environments=[
            "dungeon", "castle", "tower", "crypt", "cave", "cavern",
            "forest", "swamp", "mountain", "ruins", "temple", "shrine",
            "village", "town", "city", "fortress", "keep", "palace",
            "mine", "labyrinth", "catacomb", "tomb", "graveyard",
            "library", "wizard tower", "dragon lair", "thieves den"
        ],
        forbidden_environments=[
            "space station", "starship", "orbital", "asteroid base",
            "server room", "data center", "arcology", "megacity",
            "factory", "laboratory", "bunker", "vault", "wasteland"
        ],
        tech_level="medieval with magic - swords, bows, crossbows, siege weapons",
        weapon_types=["sword", "axe", "mace", "bow", "crossbow", "dagger", "staff", "wand"],
        treasure_types=["gold coins", "silver", "gems", "jewelry", "magic scrolls", "potions", "enchanted items"]
    ),
    
    "dark-fantasy": GenreContentPool(
        genre_id="dark-fantasy",
        allowed_creatures=[
            "cultist", "witch", "warlock", "necromancer", "plague doctor",
            "ghoul", "wight", "wraith", "banshee", "revenant", "draugr",
            "demon", "devil", "nightmare", "hag", "flesh golem",
            "werewolf", "vampire", "dhampir", "ghast", "specter",
            "corrupted knight", "fallen paladin", "dark priest",
            "blood elemental", "shadow beast", "doom herald",
            "abomination", "monstrosity", "horror", "thing",
            "plague bearer", "rot walker", "bone construct"
        ],
        forbidden_creatures=[
            "robot", "android", "cyborg", "drone", "mech", "AI",
            "alien", "space marine", "hacker", "netrunner",
            "synth", "replicant", "security bot", "turret"
        ],
        allowed_environments=[
            "blighted forest", "cursed ruins", "blood-soaked temple",
            "plague village", "haunted manor", "charnel house",
            "bone cathedral", "witch's hut", "sacrificial altar",
            "mass grave", "torture chamber", "asylum", "leper colony",
            "corpse pit", "nightmare realm", "shadow domain"
        ],
        forbidden_environments=[
            "space station", "starship", "server room", "data center",
            "arcology", "megacity", "factory", "laboratory"
        ],
        tech_level="dark medieval with corrupted magic - cruel weapons, torture devices",
        weapon_types=["cursed blade", "flail", "spiked chain", "sacrificial dagger", "bone staff"],
        treasure_types=["blood-stained coins", "cursed relics", "dark tomes", "soul gems", "forbidden artifacts"]
    ),
    
    "cyberpunk": GenreContentPool(
        genre_id="cyberpunk",
        allowed_creatures=[
            "corporate enforcer", "street samurai", "netrunner", "hacker",
            "gang member", "fixer", "smuggler", "bounty hunter",
            "security guard", "corporate assassin", "data thief",
            "combat drone", "security bot", "turret", "spider drone",
            "cyborg soldier", "augmented human", "chrome warrior",
            "AI construct", "rogue program", "digital ghost",
            "gene-spliced beast", "bioweapon", "lab experiment",
            "synth agent", "android operative", "replicant"
        ],
        forbidden_creatures=[
            "goblin", "orc", "troll", "dragon", "wizard", "knight",
            "skeleton", "zombie", "demon", "devil", "elemental",
            "elf", "dwarf", "halfling", "gnome", "fairy",
            "griffin", "unicorn", "phoenix", "centaur", "minotaur"
        ],
        allowed_environments=[
            "neon-lit alley", "rain-slicked street", "arcology sublevel",
            "corporate tower", "data haven", "black market",
            "underground club", "chop shop", "illegal clinic",
            "server farm", "megacorp office", "slum block",
            "nightmarket", "abandoned factory", "smuggler's den"
        ],
        forbidden_environments=[
            "medieval castle", "dungeon", "dragon lair", "wizard tower",
            "enchanted forest", "fairy glade", "dwarven mine",
            "elven city", "temple of light", "sacred grove"
        ],
        tech_level="high-tech dystopia - cybernetics, hacking, advanced weapons",
        weapon_types=["smartgun", "monofilament blade", "EMP grenade", "laser pistol", "cyberdeck"],
        treasure_types=["credits", "crypto", "data chips", "cyberware", "black ICE", "corporate secrets"]
    ),
    
    "space": GenreContentPool(
        genre_id="space",
        allowed_creatures=[
            "space marine", "starship captain", "void corsair", "smuggler",
            "alien predator", "xenomorph", "space beast", "void creature",
            "android", "synthetic", "AI construct", "robot sentry",
            "security drone", "combat mech", "mining drone",
            "alien warrior", "insectoid", "reptilian", "grey",
            "pirate raider", "bounty hunter", "mercenary",
            "station guard", "engineer", "scientist gone mad"
        ],
        forbidden_creatures=[
            "goblin", "orc", "troll", "dragon", "wizard", "knight",
            "skeleton", "zombie", "demon", "devil", "elemental",
            "elf", "dwarf", "halfling", "gnome", "fairy",
            "werewolf", "vampire", "cultist", "bandit"
        ],
        allowed_environments=[
            "space station", "starship bridge", "cargo bay", "airlock",
            "asteroid base", "orbital platform", "colony dome",
            "alien ruins", "derelict ship", "escape pod",
            "hangar bay", "engineering deck", "med bay",
            "alien world surface", "moon base", "space elevator"
        ],
        forbidden_environments=[
            "medieval castle", "dungeon", "dragon lair", "wizard tower",
            "enchanted forest", "fairy glade", "dwarven mine",
            "village inn", "temple", "crypt", "catacomb"
        ],
        tech_level="space-age - starships, energy weapons, FTL travel",
        weapon_types=["plasma rifle", "laser pistol", "pulse cannon", "stun baton", "force blade"],
        treasure_types=["credits", "fuel cells", "rare minerals", "alien artifacts", "ship parts", "data cores"]
    ),
    
    "robots_ai": GenreContentPool(
        genre_id="robots_ai",
        allowed_creatures=[
            "combat mech", "security drone", "service robot", "android",
            "rogue AI", "corrupted program", "viral construct",
            "maintenance bot", "factory automaton", "cleaning drone",
            "assassin droid", "medical bot", "construction mech",
            "swarm nanites", "holographic entity", "digital ghost",
            "synthetic soldier", "cyborg hybrid", "brain-in-jar"
        ],
        forbidden_creatures=[
            "goblin", "orc", "troll", "dragon", "wizard", "knight",
            "skeleton", "zombie", "demon", "devil", "elemental",
            "elf", "dwarf", "halfling", "gnome", "fairy",
            "werewolf", "vampire", "cultist", "wild animal"
        ],
        allowed_environments=[
            "server farm", "AI core chamber", "factory floor",
            "assembly line", "maintenance tunnel", "data center",
            "research lab", "testing facility", "robotic depot",
            "synthetic hive", "drone bay", "processing plant"
        ],
        forbidden_environments=[
            "medieval castle", "dungeon", "dragon lair", "wizard tower",
            "enchanted forest", "fairy glade", "dwarven mine",
            "village inn", "temple", "crypt", "natural cave"
        ],
        tech_level="advanced robotics and AI - automated systems, synthetic beings",
        weapon_types=["built-in laser", "plasma cutter", "shock prod", "crushing grip", "nanite injector"],
        treasure_types=["processing cores", "memory banks", "rare components", "power cells", "schematics"]
    ),
    
    "horror": GenreContentPool(
        genre_id="horror",
        allowed_creatures=[
            "specter", "ghost", "poltergeist", "haunting presence",
            "vampire", "nosferatu", "blood drinker", "revenant",
            "werewolf", "beast", "thing in the dark", "stalker",
            "cultist", "mad priest", "possessed victim", "witch",
            "deep one", "eldritch horror", "thing from beyond",
            "serial killer", "monster", "abomination", "it"
        ],
        forbidden_creatures=[
            "goblin", "orc", "troll", "friendly dragon", "wizard",
            "robot", "android", "alien", "space marine",
            "elf", "dwarf", "halfling", "gnome", "fairy"
        ],
        allowed_environments=[
            "haunted house", "abandoned asylum", "decrepit manor",
            "fog-shrouded graveyard", "cursed village", "dark cellar",
            "bloody chamber", "torture room", "cultist lair",
            "hidden shrine", "nightmare realm", "isolation ward"
        ],
        forbidden_environments=[
            "space station", "starship", "medieval castle keep",
            "sunny meadow", "cheerful village", "bright city"
        ],
        tech_level="varies - Victorian to modern, mundane with occult elements",
        weapon_types=["ritual knife", "silver weapon", "holy water", "crucifix", "improvised weapon"],
        treasure_types=["occult tomes", "cursed objects", "forbidden knowledge", "evidence", "survivors"]
    ),
    
    "post_apoc": GenreContentPool(
        genre_id="post_apoc",
        allowed_creatures=[
            "raider", "scavenger", "mutant", "ghoul", "feral human",
            "wasteland beast", "irradiated creature", "giant insect",
            "cannibal", "tribal warrior", "vault dweller", "survivor",
            "warlord", "cult leader", "trade caravan guard",
            "mutant hound", "death claw", "rad scorpion"
        ],
        forbidden_creatures=[
            "goblin", "orc", "troll", "dragon", "wizard", "knight",
            "elf", "dwarf", "halfling", "gnome", "fairy",
            "clean android", "pristine robot", "alien diplomat"
        ],
        allowed_environments=[
            "ruined city", "wasteland", "bunker", "vault",
            "scrap fortress", "irradiated zone", "dead forest",
            "toxic swamp", "collapsed highway", "abandoned mall",
            "raider camp", "survivor settlement", "trading post"
        ],
        forbidden_environments=[
            "medieval castle", "wizard tower", "enchanted forest",
            "pristine space station", "clean laboratory"
        ],
        tech_level="scavenged and improvised - jury-rigged weapons, salvaged tech",
        weapon_types=["pipe rifle", "machete", "nail bat", "salvaged pistol", "makeshift bomb"],
        treasure_types=["clean water", "canned food", "ammunition", "fuel", "medicine", "pre-war tech"]
    ),
    
    "urban_fantasy": GenreContentPool(
        genre_id="urban_fantasy",
        allowed_creatures=[
            "street mage", "urban witch", "supernatural fixer",
            "vampire (modern)", "werewolf (modern)", "ghost",
            "demon (disguised)", "fey (hidden)", "changeling",
            "occult detective", "monster hunter", "cursed human",
            "shadow creature", "spirit", "possessing entity"
        ],
        forbidden_creatures=[
            "overt dragon", "goblin army", "orc warband",
            "space marine", "alien", "robot", "cyborg",
            "medieval knight", "classical wizard in robes"
        ],
        allowed_environments=[
            "back alley", "underground club", "penthouse",
            "abandoned warehouse", "subway tunnels", "rooftop",
            "occult bookshop", "hidden sanctum", "dive bar",
            "corporate office (with secrets)", "cemetery at night"
        ],
        forbidden_environments=[
            "medieval castle", "dungeon", "dragon lair",
            "space station", "starship", "alien world",
            "post-apocalyptic wasteland"
        ],
        tech_level="modern with hidden magic - phones, cars, guns mixed with spells",
        weapon_types=["enchanted gun", "silver knife", "magical focus", "cold iron weapon"],
        treasure_types=["cash", "magical artifacts", "occult knowledge", "supernatural favors", "cursed items"]
    ),
    
    "modern": GenreContentPool(
        genre_id="modern",
        allowed_creatures=[
            "criminal", "gang member", "corrupt cop", "hitman",
            "corporate executive", "hacker", "smuggler", "spy",
            "guard dog", "attack animal", "trained beast",
            "mercenary", "bodyguard", "thug", "assassin"
        ],
        forbidden_creatures=[
            "goblin", "orc", "dragon", "wizard", "demon", "angel",
            "robot", "android", "alien", "mutant",
            "skeleton", "zombie", "vampire", "werewolf"
        ],
        allowed_environments=[
            "office building", "warehouse", "parking garage",
            "apartment", "nightclub", "restaurant back room",
            "docks", "airport", "subway", "hotel", "bank"
        ],
        forbidden_environments=[
            "medieval castle", "dungeon", "wizard tower",
            "space station", "alien world", "enchanted forest"
        ],
        tech_level="contemporary - modern weapons, vehicles, electronics",
        weapon_types=["pistol", "rifle", "knife", "taser", "baton"],
        treasure_types=["cash", "drugs", "weapons", "intel", "blackmail material", "valuables"]
    ),
    
    "weird": GenreContentPool(
        genre_id="weird",
        allowed_creatures=[
            "reality glitch", "dream entity", "thought form",
            "memory fragment", "paradox", "time echo",
            "impossible geometry", "living concept", "abstract horror",
            "reflection that moved wrong", "the other you"
        ],
        forbidden_creatures=[
            "standard goblin", "normal orc", "typical dragon",
            "regular robot", "mundane criminal"
        ],
        allowed_environments=[
            "impossible staircase", "room that shouldn't exist",
            "mirror dimension", "dream logic space", "time loop",
            "folded reality", "place between places",
            "memory palace", "conceptual void"
        ],
        forbidden_environments=[
            "normal medieval castle", "standard spaceship",
            "ordinary office building", "typical dungeon"
        ],
        tech_level="reality-defying - impossible physics, dream logic",
        weapon_types=["concept", "memory", "paradox", "impossible object"],
        treasure_types=["impossible object", "stolen memory", "crystallized time", "bottled dream"]
    )
}

THEME_ID_TO_GENRE_MAP = {
    "HIGH_FANTASY": "fantasy",
    "DARK_FANTASY": "dark-fantasy",
    "GRIMDARK": "dark-fantasy",
    "SWORD_SORCERY": "fantasy",
    "URBAN_FANTASY": "urban_fantasy",
    "GOTHIC_HORROR": "horror",
    "COSMIC_HORROR": "horror",
    "CYBERPUNK": "cyberpunk",
    "SCI_FI_FRONTIER": "space",
    "SPACE_OPERA": "space",
    "MECHA_WAR": "robots_ai",
    "WEIRD_WEST": "weird",
    "PIRATE_SWASHBUCKLE": "fantasy",
    "POST_APOCALYPTIC": "post_apoc",
    "LIGHTHEARTED_COMEDY": "fantasy",
}

def get_genre_from_theme(theme_string: str) -> str:
    """
    Map a theme string to its base genre for content pool lookup.
    Handles both THEME_ID format (e.g., 'CYBERPUNK', 'SPACE_OPERA') and 
    descriptive strings (e.g., 'cyberpunk heist', 'space frontier').
    """
    if not theme_string:
        return "fantasy"
    
    if theme_string.upper() in THEME_ID_TO_GENRE_MAP:
        return THEME_ID_TO_GENRE_MAP[theme_string.upper()]
    
    t = theme_string.lower().replace("-", " ").replace("_", " ")
    
    if "cyber" in t or "punk" in t or "neon" in t or "corporate" in t:
        return "cyberpunk"
    if "space" in t or "space opera" in t or "sci fi" in t or "scifi" in t or "frontier" in t or "galactic" in t or "starfarer" in t or "alien" in t:
        return "space"
    if "robot" in t or " ai" in t or "android" in t or "mech" in t:
        return "robots_ai"
    if "urban fantasy" in t or "hidden magic" in t:
        return "urban_fantasy"
    if "modern" in t:
        return "modern"
    if "gothic" in t or "cosmic" in t or "horror" in t or "eldritch" in t or "cursed" in t:
        return "horror"
    if "apocal" in t or "post apoc" in t or "wasteland" in t or "scavenger" in t or "mutation" in t:
        return "post_apoc"
    if ("dark" in t and "fantasy" in t) or "grimdark" in t or "doom" in t or "ruined" in t:
        return "dark-fantasy"
    if "weird" in t or "surreal" in t or "dream" in t or "west" in t:
        return "weird"
    if "pirate" in t or "swashbuckle" in t or "sea" in t:
        return "fantasy"
    
    return "fantasy"

def get_content_pool(theme_string: str) -> GenreContentPool:
    """Get the content pool for a given theme string."""
    genre = get_genre_from_theme(theme_string)
    return GENRE_CONTENT_POOLS.get(genre, GENRE_CONTENT_POOLS["fantasy"])

def get_enforcement_prompt(theme_string: str) -> str:
    """
    Generate a STRICT enforcement block for AI prompts.
    This ensures the AI understands what content is ALLOWED and FORBIDDEN.
    """
    pool = get_content_pool(theme_string)
    
    allowed_creatures_str = ", ".join(pool.allowed_creatures[:15])
    forbidden_creatures_str = ", ".join(pool.forbidden_creatures[:10])
    allowed_environments_str = ", ".join(pool.allowed_environments[:10])
    
    return f"""
=== STRICT GENRE ENFORCEMENT ({pool.genre_id.upper()}) ===
CRITICAL: All content MUST match this genre. Cross-genre content is FORBIDDEN.

TECH LEVEL: {pool.tech_level}

ALLOWED CREATURE TYPES (USE THESE):
{allowed_creatures_str}

FORBIDDEN CREATURE TYPES (NEVER USE):
{forbidden_creatures_str}

ALLOWED ENVIRONMENT TYPES:
{allowed_environments_str}

WEAPON TYPES: {', '.join(pool.weapon_types)}
TREASURE TYPES: {', '.join(pool.treasure_types)}

RULES:
1. ALL creatures MUST fit the {pool.genre_id} genre
2. NO cross-genre creatures (e.g., no goblins in space, no robots in fantasy)
3. ALL environments MUST fit the genre aesthetic
4. ALL treasure/loot MUST be genre-appropriate
5. ALL names MUST sound appropriate for the genre
=== END ENFORCEMENT ===
"""

def get_dungeon_enforcement_prompt(theme_string: str, biome_theme: str) -> str:
    """
    Generate dungeon-specific enforcement for AI prompts.
    Combines genre enforcement with biome theming.
    """
    pool = get_content_pool(theme_string)
    genre = get_genre_from_theme(theme_string)
    
    biome_to_genre_rooms = {
        "fantasy": {
            "Cavern": ["natural cave", "underground pool", "stalactite chamber", "crystal grotto", "beast den"],
            "Ruins": ["crumbling hall", "collapsed gallery", "overgrown courtyard", "ancient vault", "trapped corridor"],
            "Forest": ["hollow tree", "root network", "druid grove", "spider nest", "hidden glade"],
            "Infernal": ["lava chamber", "obsidian throne room", "soul prison", "demon pit", "hellfire forge"],
            "Undead": ["crypt", "bone ossuary", "sarcophagus chamber", "necromancer study", "haunted chapel"],
            "Arcane": ["spell library", "summoning circle", "crystal repository", "time-frozen room", "portal hub"],
            "Underwater": ["flooded chamber", "air pocket grotto", "coral hall", "sunken temple", "kelp maze"]
        },
        "cyberpunk": {
            "Server": ["data core", "cooling chamber", "backup vault", "firewall room", "processing hub"],
            "Corporate": ["executive suite", "security checkpoint", "server room", "R&D lab", "black site"],
            "Underground": ["smuggler tunnel", "black market", "chop shop", "illegal clinic", "gang hideout"],
            "Industrial": ["factory floor", "loading dock", "maintenance shaft", "power station", "waste processing"]
        },
        "space": {
            "Station": ["command bridge", "cargo bay", "airlock chamber", "life support", "crew quarters"],
            "Ship": ["engineering deck", "weapons bay", "med bay", "cryo storage", "shuttle bay"],
            "Alien": ["hive chamber", "breeding pit", "queen's lair", "spore room", "cocoon hall"],
            "Derelict": ["damaged hull section", "flooded deck", "zero-g chamber", "reactor leak", "ghost bridge"]
        },
        "horror": {
            "Manor": ["dusty parlor", "locked study", "blood-stained bedroom", "hidden passage", "ritual cellar"],
            "Asylum": ["isolation ward", "shock therapy room", "morgue", "patient cells", "director's office"],
            "Cult": ["sacrificial altar", "initiation chamber", "library of forbidden texts", "prison", "summoning pit"]
        },
        "post_apoc": {
            "Bunker": ["blast door", "generator room", "supply cache", "living quarters", "command center"],
            "Ruins": ["collapsed store", "subway tunnel", "parking garage", "office ruins", "hospital wing"],
            "Settlement": ["guard post", "market square", "leader's quarters", "armory", "water purifier"]
        }
    }
    
    genre_rooms = biome_to_genre_rooms.get(genre, biome_to_genre_rooms["fantasy"])
    biome_rooms = genre_rooms.get(biome_theme, list(genre_rooms.values())[0] if genre_rooms else ["chamber", "corridor", "vault"])
    
    rooms_str = ", ".join(biome_rooms) if isinstance(biome_rooms, list) else ", ".join(biome_rooms)
    
    return f"""
=== DUNGEON GENERATION ENFORCEMENT ({pool.genre_id.upper()} - {biome_theme}) ===
CRITICAL: This is a {pool.genre_id.upper()} dungeon. NO cross-genre content allowed.

TECH LEVEL: {pool.tech_level}

ROOM TYPES TO USE: {rooms_str}

ALLOWED CREATURES FOR THIS DUNGEON:
{', '.join(pool.allowed_creatures[:12])}

FORBIDDEN (DO NOT USE):
{', '.join(pool.forbidden_creatures[:8])}

TREASURE/LOOT TYPES: {', '.join(pool.treasure_types)}
WEAPON REFERENCES: {', '.join(pool.weapon_types)}

STRICT RULES:
1. Room names MUST fit {pool.genre_id} aesthetic
2. Creatures MUST be from the ALLOWED list or similar genre-appropriate types
3. NEVER include: {', '.join(pool.forbidden_creatures[:5])}
4. Traps and hazards MUST use {pool.tech_level}
5. All descriptions MUST maintain {pool.genre_id} atmosphere
=== END ENFORCEMENT ===
"""

def filter_creatures_by_genre(creatures: List[str], theme_string: str) -> List[str]:
    """
    Filter a list of creature names to only include genre-appropriate ones.
    Used for fallback functions and validation.
    """
    pool = get_content_pool(theme_string)
    forbidden_lower = set(c.lower() for c in pool.forbidden_creatures)
    
    filtered = []
    for creature in creatures:
        creature_lower = creature.lower()
        is_forbidden = any(
            forbidden in creature_lower 
            for forbidden in forbidden_lower
        )
        if not is_forbidden:
            filtered.append(creature)
    
    return filtered if filtered else pool.allowed_creatures[:5]

def get_fallback_creatures(theme_string: str, count: int = 5) -> List[str]:
    """Get genre-appropriate fallback creatures for when AI is unavailable."""
    import random
    pool = get_content_pool(theme_string)
    return random.sample(pool.allowed_creatures, min(count, len(pool.allowed_creatures)))

def get_fallback_environments(theme_string: str, count: int = 3) -> List[str]:
    """Get genre-appropriate fallback environments for when AI is unavailable."""
    import random
    pool = get_content_pool(theme_string)
    return random.sample(pool.allowed_environments, min(count, len(pool.allowed_environments)))

def get_fallback_treasures(theme_string: str, count: int = 3) -> List[str]:
    """Get genre-appropriate fallback treasures for when AI is unavailable."""
    import random
    pool = get_content_pool(theme_string)
    return random.sample(pool.treasure_types, min(count, len(pool.treasure_types)))
