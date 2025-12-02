from typing import Literal, List, Optional
from dataclasses import dataclass

ThemeId = Literal[
    "any",
    "fantasy",
    "dark-fantasy",
    "urban-fantasy",
    "mythic-ancient",
    "horror-gothic",
    "horror-cosmic",
    "cyberpunk",
    "scifi-space-opera",
    "scifi-frontier",
    "scifi-robots-ai",
    "post-apoc",
    "modern-urban",
    "weird-surreal"
]

@dataclass
class Theme:
    id: ThemeId
    label: str
    description: str
    icon: str

THEMES: List[Theme] = [
    Theme(
        id="any",
        label="Any / Generic",
        description="Broad, flexible flavor that fits into most settings.",
        icon="🎲"
    ),
    Theme(
        id="fantasy",
        label="Fantasy",
        description="Classic swords, sorcery, monsters, dungeons, and wild lands.",
        icon="🏰"
    ),
    Theme(
        id="dark-fantasy",
        label="Dark Fantasy",
        description="Curses, bleak realms, grim magic, and dangerous bargains.",
        icon="🌑"
    ),
    Theme(
        id="urban-fantasy",
        label="Urban Fantasy",
        description="Magic, monsters, and secret societies in modern cities.",
        icon="🌃"
    ),
    Theme(
        id="mythic-ancient",
        label="Mythic / Ancient",
        description="Heroic legends, old gods, sacred beasts, and ancient empires.",
        icon="⚡"
    ),
    Theme(
        id="horror-gothic",
        label="Gothic Horror",
        description="Haunted places, cults, cursed bloodlines, and creeping dread.",
        icon="🦇"
    ),
    Theme(
        id="horror-cosmic",
        label="Cosmic Horror",
        description="Unknowable entities, warped reality, and mind-shattering truths.",
        icon="👁️"
    ),
    Theme(
        id="cyberpunk",
        label="Cyberpunk",
        description="Neon sprawl, megacorps, hackers, chrome, and street-level survival.",
        icon="🔌"
    ),
    Theme(
        id="scifi-space-opera",
        label="Sci-Fi: Space Opera",
        description="Starships, empires, alien worlds, and high-adventure in space.",
        icon="🚀"
    ),
    Theme(
        id="scifi-frontier",
        label="Sci-Fi: Frontier",
        description="Lonely outposts, derelicts, strange worlds, and exploration.",
        icon="🛸"
    ),
    Theme(
        id="scifi-robots-ai",
        label="Sci-Fi: Robots & AI",
        description="Androids, mechs, synthetic minds, and machine uprisings.",
        icon="🤖"
    ),
    Theme(
        id="post-apoc",
        label="Post-Apocalyptic",
        description="Ruined worlds, scarce resources, scavengers, and mutated threats.",
        icon="☢️"
    ),
    Theme(
        id="modern-urban",
        label="Modern / Urban",
        description="Present-day cities, streets, and everyday or slightly uncanny life.",
        icon="🏙️"
    ),
    Theme(
        id="weird-surreal",
        label="Weird / Surreal",
        description="Dreamlike, uncanny, or reality-bending places and creatures.",
        icon="🌀"
    )
]

DEFAULT_THEME_ID: ThemeId = "fantasy"

def get_theme(theme_id: ThemeId) -> Optional[Theme]:
    """Get a theme by its ID."""
    for theme in THEMES:
        if theme.id == theme_id:
            return theme
    return None

def get_theme_label(theme_id: ThemeId) -> str:
    """Get the display label for a theme."""
    theme = get_theme(theme_id)
    return theme.label if theme else "Fantasy"


WorldMode = Literal[
    "fantasy",
    "horror",
    "urban_fantasy",
    "modern",
    "cyberpunk",
    "space",
    "robots_ai",
    "post_apoc",
    "weird"
]

def classify_theme(theme_string: str) -> WorldMode:
    """
    Classify a theme string into a simplified 'world mode' for content generation.
    Used to adjust descriptions, environments, and technology levels in generated content.
    
    Returns one of: fantasy, horror, urban_fantasy, modern, cyberpunk, space, robots_ai, post_apoc, weird
    """
    t = theme_string.lower().replace("-", " ").replace("_", " ")
    
    if "cyber" in t or "punk" in t:
        return "cyberpunk"
    if "space" in t or "space opera" in t or "sci fi" in t or "scifi" in t or "frontier" in t:
        return "space"
    if "robot" in t or " ai" in t or "android" in t or "mech" in t:
        return "robots_ai"
    if "urban fantasy" in t:
        return "urban_fantasy"
    if "modern" in t or "urban" in t:
        return "modern"
    if "gothic" in t or "cosmic" in t or "horror" in t:
        return "horror"
    if "apocal" in t or "post apoc" in t or "wasteland" in t:
        return "post_apoc"
    if "weird" in t or "surreal" in t or "dream" in t:
        return "weird"
    
    return "fantasy"


WORLD_MODE_CONTEXTS = {
    "fantasy": {
        "setting": "medieval or mythic kingdoms with castles, dungeons, and magical forests",
        "settlements": ["town", "city", "fortress", "village", "hamlet", "keep", "citadel"],
        "factions": ["noble houses", "guilds", "cults", "adventurer companies", "knightly orders"],
        "npcs": ["nobles", "merchants", "adventurers", "priests", "mages", "knights"],
        "tech_level": "swords, bows, and magic",
        "currency": "gold, silver, copper coins"
    },
    "horror": {
        "setting": "creepy manors, haunted towns, cults, and eldritch places",
        "settlements": ["hamlet", "village", "manor", "asylum", "monastery", "mist-shrouded town"],
        "factions": ["cults", "secret societies", "monster hunters", "cursed bloodlines", "occult orders"],
        "npcs": ["cultists", "victims", "hunters", "authorities", "mad scholars", "doomed inheritors"],
        "tech_level": "Victorian or pre-modern with occult elements",
        "currency": "coins, favors, forbidden knowledge"
    },
    "urban_fantasy": {
        "setting": "modern cities with hidden magic, secret societies, and supernatural elements",
        "settlements": ["city block", "neighborhood", "district", "underground club", "hidden sanctum"],
        "factions": ["covens", "supernatural councils", "hunter cells", "crime families", "occult agencies"],
        "npcs": ["street mages", "fixers", "agents", "supernatural beings", "occult detectives"],
        "tech_level": "modern technology mixed with magic",
        "currency": "dollars, favors, magical debts"
    },
    "modern": {
        "setting": "present-day cities, streets, and everyday or slightly uncanny life",
        "settlements": ["city block", "neighborhood", "small town", "suburb", "downtown district"],
        "factions": ["gangs", "corporations", "police precincts", "political parties", "unions"],
        "npcs": ["detectives", "criminals", "professionals", "activists", "officials"],
        "tech_level": "modern technology (phones, cars, computers)",
        "currency": "dollars, crypto, favors"
    },
    "cyberpunk": {
        "setting": "neon-lit megacities with megacorps, hackers, and chrome augmentations",
        "settlements": ["arcology", "district", "corporate sector", "slum block", "data haven", "nightmarket"],
        "factions": ["megacorps", "gangs", "hacktivist cells", "syndicates", "black clinics"],
        "npcs": ["runners", "corpos", "hackers", "street samurai", "fixers", "netrunners"],
        "tech_level": "cybernetic augmentations, hacking, advanced weapons",
        "currency": "credits, crypto, data"
    },
    "space": {
        "setting": "starships, space stations, alien worlds, and orbital platforms",
        "settlements": ["space station", "orbital", "colony", "starport", "ship hub", "asteroid base"],
        "factions": ["empires", "corporations", "pirate fleets", "alien councils", "colonial governments"],
        "npcs": ["captains", "smugglers", "marines", "diplomats", "engineers", "alien contacts"],
        "tech_level": "starships, energy weapons, FTL travel",
        "currency": "credits, trade goods, fuel cells"
    },
    "robots_ai": {
        "setting": "factories, labs, AI cores, and synthetic civilizations",
        "settlements": ["factory complex", "data center", "AI core facility", "assembly plant", "server farm"],
        "factions": ["AI collectives", "human resistance", "corporations", "rogue machine cults"],
        "npcs": ["androids", "AI personalities", "technicians", "rebels", "cyborg hybrids"],
        "tech_level": "advanced robotics, AI systems, synthetic beings",
        "currency": "processing power, energy, data rights"
    },
    "post_apoc": {
        "setting": "ruined worlds, scarce resources, scavenger settlements, and mutated threats",
        "settlements": ["settlement", "bunker", "enclave", "shanty town", "fortress", "trading post"],
        "factions": ["raider gangs", "survivor communities", "cults", "warlords", "trade caravans"],
        "npcs": ["scavengers", "raiders", "traders", "mutants", "survivors", "tribal elders"],
        "tech_level": "scavenged technology, improvised weapons, rare pre-war tech",
        "currency": "barter, caps, clean water, ammo"
    },
    "weird": {
        "setting": "surreal, impossible spaces, dream-logic structures, and reality-bending places",
        "settlements": ["impossible structure", "dream city", "folded space", "mirror realm", "time loop"],
        "factions": ["reality shapers", "dream courts", "memory keepers", "pattern seekers"],
        "npcs": ["thought forms", "dream entities", "reality glitches", "memory fragments"],
        "tech_level": "reality-defying, dream-logic, impossible physics",
        "currency": "memories, concepts, impossible objects"
    }
}


def get_world_mode_context(theme_string: str) -> dict:
    """Get the full context dictionary for a theme's world mode."""
    mode = classify_theme(theme_string)
    return WORLD_MODE_CONTEXTS.get(mode, WORLD_MODE_CONTEXTS["fantasy"])
