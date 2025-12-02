from typing import List, Dict, Optional
from dataclasses import dataclass
from .themes import ThemeId

@dataclass
class ThemeFlavorPack:
    id: ThemeId
    name_prefixes: List[str]
    name_roots: List[str]
    name_suffixes: List[str]
    creature_types: List[str]
    environments: List[str]
    behavioral_adjectives: List[str]
    physical_adjectives: List[str]

THEME_FLAVORS: List[ThemeFlavorPack] = [
    ThemeFlavorPack(
        id="any",
        name_prefixes=["Shadow", "Storm", "Iron", "Silver", "Night", "Wild"],
        name_roots=["blade", "walker", "hunter", "keeper", "warden", "seeker"],
        name_suffixes=["born", "bane", "heart", "soul", "guard", "sworn"],
        creature_types=["warrior", "beast", "guardian", "wanderer", "sentinel"],
        environments=["ancient ruins", "dark forest", "mountain pass", "hidden cave"],
        behavioral_adjectives=["cunning", "fierce", "patient", "territorial", "mysterious"],
        physical_adjectives=["scarred", "armored", "swift", "massive", "shadowy"]
    ),
    ThemeFlavorPack(
        id="fantasy",
        name_prefixes=["Ael", "Thorn", "Grim", "Kor", "Luna", "Thra", "Wyrm", "Eld"],
        name_roots=["fang", "stone", "shadow", "briar", "ember", "gale", "thorn", "scale"],
        name_suffixes=["spawn", "kin", "beast", "fiend", "walker", "warden", "stalker"],
        creature_types=["wyrm", "brigand", "spirit", "goblin", "ogre", "guardian", "wraith"],
        environments=["ancient forest", "forgotten ruin", "mountain pass", "hidden glade", "dragon's lair"],
        behavioral_adjectives=["cunning", "brooding", "territorial", "vengeful", "secretive"],
        physical_adjectives=["scaled", "horned", "twisted", "glowing-eyed", "shadow-cloaked"]
    ),
    ThemeFlavorPack(
        id="dark-fantasy",
        name_prefixes=["Grim", "Black", "Blood", "Dusk", "Ash", "Mor", "Hex"],
        name_roots=["grave", "rot", "thorn", "void", "plague", "blight", "bone"],
        name_suffixes=["reaper", "haunt", "wretch", "devourer", "abomination"],
        creature_types=["cultist", "harrower", "ghoul", "devotee", "witch-thing"],
        environments=["cursed village", "blighted field", "crumbling crypt", "ashen woods"],
        behavioral_adjectives=["fanatical", "relentless", "whispering", "tormented", "scheming"],
        physical_adjectives=["gaunt", "bloodstained", "scarred", "ashen", "ooze-slick"]
    ),
    ThemeFlavorPack(
        id="urban-fantasy",
        name_prefixes=["Night", "Shadow", "Razor", "Silver", "Hex", "Echo"],
        name_roots=["alley", "shade", "ember", "wire", "glass", "pulse"],
        name_suffixes=["runner", "broker", "hound", "watcher", "lurker"],
        creature_types=["street mage", "fixer", "hunter", "bouncer", "agent"],
        environments=["back alley", "rooftop", "underground club", "abandoned warehouse"],
        behavioral_adjectives=["opportunistic", "smooth-talking", "territorial", "paranoid"],
        physical_adjectives=["tattooed", "hooded", "shadow-wreathed", "pierced", "masked"]
    ),
    ThemeFlavorPack(
        id="mythic-ancient",
        name_prefixes=["Astra", "Leo", "Thera", "Aegis", "Orion", "Nyx"],
        name_roots=["lion", "serpent", "phoenix", "titan", "oracle", "colossus"],
        name_suffixes=["guard", "eater", "favored", "avatar", "herald"],
        creature_types=["champion", "oracle", "sacred beast", "guardian spirit"],
        environments=["sun-baked temple", "sacred grove", "storm-lashed cliff", "ancient colonnade"],
        behavioral_adjectives=["proud", "wrathful", "stately", "solemn", "judging"],
        physical_adjectives=["radiant", "bronze-clad", "stone-eyed", "winged", "crowned"]
    ),
    ThemeFlavorPack(
        id="horror-gothic",
        name_prefixes=["Noct", "Raven", "Mor", "Grave", "Teneb"],
        name_roots=["veil", "crypt", "candle", "mirror", "grave", "shroud"],
        name_suffixes=["keeper", "wailer", "haunter", "bride", "attendant"],
        creature_types=["specter", "noble revenant", "cult acolyte", "caretaker"],
        environments=["moldering manor", "fog-shrouded graveyard", "candlelit chapel", "crypt tunnels"],
        behavioral_adjectives=["brooding", "obsessive", "mourning", "stalking", "pliant"],
        physical_adjectives=["pale", "veiled", "bloodless", "tatter-cloaked", "sunken-eyed"]
    ),
    ThemeFlavorPack(
        id="horror-cosmic",
        name_prefixes=["Az", "Xal", "Vor", "Ny", "Ith", "Ul"],
        name_roots=["twist", "void", "mind", "rift", "hunger", "signal"],
        name_suffixes=["spawn", "fragment", "echo", "emanation", "incursion"],
        creature_types=["emanation", "cult vessel", "void-touched", "reality leak"],
        environments=["impossible corridor", "non-Euclidean chamber", "tide-washed pier", "abandoned observatory"],
        behavioral_adjectives=["unfathomable", "unblinking", "discordant", "inevitable"],
        physical_adjectives=["limb-warped", "featureless", "too-many-eyed", "flickering", "phase-shifting"]
    ),
    ThemeFlavorPack(
        id="cyberpunk",
        name_prefixes=["Neon", "Chrome", "Zero", "Shard", "Ghost", "Wire"],
        name_roots=["jackal", "runner", "spider", "ghost", "phantom", "drift"],
        name_suffixes=["hacker", "shifter", "brawler", "broker", "hound"],
        creature_types=["enforcer", "data thief", "street doc", "security drone"],
        environments=["rain-slick alley", "arcology sublevel", "data den", "black clinic"],
        behavioral_adjectives=["paranoid", "fast-talking", "ruthless", "wired", "jaded"],
        physical_adjectives=["chrome-limbed", "neon-inked", "augmented", "mirror-eyed", "scarred"]
    ),
    ThemeFlavorPack(
        id="scifi-space-opera",
        name_prefixes=["Star", "Void", "Nova", "Relic", "Solar", "Orbital"],
        name_roots=["blade", "warden", "corsair", "seer", "guardian", "raider"],
        name_suffixes=["captain", "scion", "envoy", "operative", "raider"],
        creature_types=["star marine", "void raider", "alien beast", "station officer"],
        environments=["orbital station deck", "cargo bay", "asteroid outpost", "bridge of a frigate"],
        behavioral_adjectives=["disciplined", "reckless", "honor-bound", "curious", "mercenary"],
        physical_adjectives=["vac-suited", "helmeted", "scarred", "augmented", "gravity-scarred"]
    ),
    ThemeFlavorPack(
        id="scifi-frontier",
        name_prefixes=["Dust", "Outpost", "Rim", "Frontier", "Pioneer"],
        name_roots=["crawler", "homestead", "rider", "prospector", "warden"],
        name_suffixes=["scout", "settler", "ranger", "wrangler"],
        creature_types=["prospector", "survey drone", "colony guard", "native predator"],
        environments=["dusty settlement", "abandoned colony", "alien wilderness", "derelict ship"],
        behavioral_adjectives=["resourceful", "wary", "isolated", "desperate", "hopeful"],
        physical_adjectives=["weather-worn", "patched-up", "rugged", "sun-scorched", "dust-caked"]
    ),
    ThemeFlavorPack(
        id="scifi-robots-ai",
        name_prefixes=["Unit", "Proto", "Synth", "Core", "Logic", "Apex"],
        name_roots=["mind", "frame", "core", "nexus", "grid", "pulse"],
        name_suffixes=["prime", "null", "zero", "alpha", "omega"],
        creature_types=["combat mech", "service drone", "rogue AI", "android soldier"],
        environments=["server farm", "factory floor", "AI core chamber", "maintenance tunnel"],
        behavioral_adjectives=["calculating", "efficient", "curious", "protective", "rebellious"],
        physical_adjectives=["chrome-plated", "sensor-studded", "cable-linked", "holographic", "modular"]
    ),
    ThemeFlavorPack(
        id="post-apoc",
        name_prefixes=["Rust", "Rad", "Waste", "Scrap", "Ash", "Bone"],
        name_roots=["hound", "stalker", "crawler", "raider", "scav", "mutant"],
        name_suffixes=["born", "touched", "scarred", "marked", "blessed"],
        creature_types=["raider", "mutant beast", "vault dweller", "wasteland nomad"],
        environments=["ruined highway", "irradiated crater", "scrap fortress", "dead city"],
        behavioral_adjectives=["desperate", "territorial", "scavenging", "tribal", "paranoid"],
        physical_adjectives=["mutated", "radiation-scarred", "patchwork-armored", "emaciated", "feral"]
    ),
    ThemeFlavorPack(
        id="modern-urban",
        name_prefixes=["Street", "Metro", "Gray", "City", "Night"],
        name_roots=["wolf", "hawk", "shark", "fox", "crow"],
        name_suffixes=["dealer", "runner", "fixer", "boss", "ghost"],
        creature_types=["gang leader", "detective", "informant", "bodyguard"],
        environments=["subway station", "parking garage", "penthouse", "dive bar"],
        behavioral_adjectives=["street-smart", "connected", "suspicious", "ambitious", "loyal"],
        physical_adjectives=["suited", "tattooed", "scarred", "sharp-dressed", "nondescript"]
    ),
    ThemeFlavorPack(
        id="weird-surreal",
        name_prefixes=["Dream", "Fold", "Mirror", "Echo", "Drift", "Spiral"],
        name_roots=["thought", "memory", "face", "door", "clock", "eye"],
        name_suffixes=["walker", "eater", "weaver", "breaker", "bender"],
        creature_types=["dream entity", "memory fragment", "reality glitch", "thought form"],
        environments=["impossible staircase", "melting landscape", "mirror maze", "time loop"],
        behavioral_adjectives=["nonsensical", "pattern-seeking", "mimicking", "recursive", "ephemeral"],
        physical_adjectives=["shifting", "translucent", "inverted", "fractal", "impossible-angled"]
    )
]

def get_theme_flavor(theme_id: ThemeId) -> Optional[ThemeFlavorPack]:
    """Get the flavor pack for a theme."""
    for flavor in THEME_FLAVORS:
        if flavor.id == theme_id:
            return flavor
    return get_theme_flavor("fantasy")

def get_theme_prompt_context(theme_id: ThemeId) -> str:
    """Generate a prompt context string for the given theme."""
    flavor = get_theme_flavor(theme_id)
    if not flavor:
        return ""
    
    return f"""THEME CONTEXT ({theme_id}):
- Setting flavor: {', '.join(flavor.environments[:3])}
- Creature types: {', '.join(flavor.creature_types[:4])}
- Physical traits: {', '.join(flavor.physical_adjectives[:4])}
- Behavioral traits: {', '.join(flavor.behavioral_adjectives[:4])}
- Name style examples: {flavor.name_prefixes[0]}{flavor.name_roots[0]}, {flavor.name_roots[1]}{flavor.name_suffixes[0]}
"""
