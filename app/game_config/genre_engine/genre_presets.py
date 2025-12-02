"""
Genre Engine - Genre Preset Registry
12 ready-to-play genre configurations combining systems, themes, and tag packs.
"""

from typing import List, Optional
from dataclasses import dataclass, field

@dataclass
class GenrePreset:
    id: str
    display_name: str
    description: str
    system_id: str
    theme_id: str
    tag_pack_ids: List[str]
    icon: str = ""

GENRE_PRESETS: List[GenrePreset] = [
    GenrePreset(
        id="DARK_SOULS_MODE",
        display_name="Dark Souls Mode",
        description="Unforgiving dark fantasy where death lurks around every corner. Brutal combat, cryptic lore, and hard-won victories.",
        system_id="DOOM_ENGINE",
        theme_id="DARK_FANTASY",
        tag_pack_ids=["ELDRITCH_CORRUPTION", "RUINED_LANDS", "DOOM_PROPHECIES", "MUTATION_SIGNS"],
        icon="💀"
    ),
    GenrePreset(
        id="CLASSIC_DUNGEON_CRAWL",
        display_name="Classic Dungeon Crawl",
        description="Old-school treasure hunting in deadly dungeons. Careful resource management, clever problem-solving, and classic adventure.",
        system_id="OSR_ADVANCED",
        theme_id="SWORD_SORCERY",
        tag_pack_ids=["CLASSIC_QUESTS", "TREASURE_MAPS"],
        icon="🏛️"
    ),
    GenrePreset(
        id="COZY_HIGH_FANTASY",
        display_name="Cozy High Fantasy",
        description="Lighthearted magical adventures in a wondrous world. Friendly NPCs, charming villages, and feel-good heroics.",
        system_id="GENERIC_2D6_NARRATIVE",
        theme_id="HIGH_FANTASY",
        tag_pack_ids=["QUIRKY_TOWNS", "MAGIC_GLORY"],
        icon="🌈"
    ),
    GenrePreset(
        id="CYBERPUNK_HEIST",
        display_name="Cyberpunk Heist",
        description="High-stakes corporate infiltration in a neon-lit dystopia. Hacking, chrome, and street-level survival.",
        system_id="CYBERPUNK_TECH_OPS",
        theme_id="CYBERPUNK",
        tag_pack_ids=["CORPORATE_ESPIONAGE", "NEON_STREETS"],
        icon="💻"
    ),
    GenrePreset(
        id="GALACTIC_CREW_STORY",
        display_name="Galactic Crew Story",
        description="Exploration and adventure on the space frontier. Diverse crews, strange new worlds, and the vastness of space.",
        system_id="SCIFI_SPACEFARING",
        theme_id="SCI_FI_FRONTIER",
        tag_pack_ids=["ALIEN_WORLDS", "OUTPOST_COLONIES"],
        icon="🛸"
    ),
    GenrePreset(
        id="SPACE_OPERA_EPIC",
        display_name="Space Opera Epic",
        description="Galaxy-spanning adventures with noble houses, ancient empires, and legendary heroes among the stars.",
        system_id="STARFARER_ADVENTURE",
        theme_id="SPACE_OPERA",
        tag_pack_ids=["GALACTIC_EMPIRES", "ANCIENT_STAR_RELICS"],
        icon="🚀"
    ),
    GenrePreset(
        id="OCCULT_INVESTIGATORS",
        display_name="Occult Investigators",
        description="Gothic horror investigation into dark mysteries. Haunted estates, cursed bloodlines, and creeping dread.",
        system_id="GLOOM_LODGE_INVESTIGATION",
        theme_id="GOTHIC_HORROR",
        tag_pack_ids=["CURSED_MANORS", "VAMPIRE_LEGENDS"],
        icon="🔍"
    ),
    GenrePreset(
        id="MECHA_WARFRONT",
        display_name="Mecha Warfront",
        description="Giant robot warfare with deep pilot drama. Customize your frame, form bonds with your squad, and fight for survival.",
        system_id="MECHA_ROBOTICS",
        theme_id="MECHA_WAR",
        tag_pack_ids=["MECHA_MODS", "WARFRONT_THEATERS"],
        icon="🤖"
    ),
    GenrePreset(
        id="WEIRD_WEST_GHOST_TOWNS",
        display_name="Weird West Ghost Towns",
        description="Supernatural frontier adventure where gunslingers face demons and ghost towns hide dark secrets.",
        system_id="GENERIC_2D6_NARRATIVE",
        theme_id="WEIRD_WEST",
        tag_pack_ids=["FRONTIER_GHOSTS", "CURSED_GUNS"],
        icon="🤠"
    ),
    GenrePreset(
        id="PIRATE_SANDBOX",
        display_name="Pirate Sandbox",
        description="High seas adventure with treasure hunting, naval battles, and swashbuckling freedom.",
        system_id="GENERIC_FANTASY_SRD",
        theme_id="PIRATE_SWASHBUCKLE",
        tag_pack_ids=["PIRATE_SEAS", "TREASURE_MAPS"],
        icon="🏴‍☠️"
    ),
    GenrePreset(
        id="POST_APOC_SURVIVORS",
        display_name="Post-Apocalyptic Survivors",
        description="Survival in a ruined world. Scavenge, build communities, and face the threats of the wasteland.",
        system_id="NARRATIVE_TAG_SYSTEM",
        theme_id="POST_APOCALYPTIC",
        tag_pack_ids=["RUINED_LANDS", "SCAVENGER_CLANS"],
        icon="☢️"
    ),
    GenrePreset(
        id="LIGHTHEARTED_SILLY_QUEST",
        display_name="Lighthearted Silly Quest",
        description="Comedy adventures where everything goes hilariously wrong. Bumbling heroes, absurd situations, and fun above all.",
        system_id="CINEMATIC_DESCRIPTOR_SYSTEM",
        theme_id="LIGHTHEARTED_COMEDY",
        tag_pack_ids=["SILLY_MISFORTUNES", "QUIRKY_TOWNS"],
        icon="😄"
    ),
]

def get_genre_preset(preset_id: str) -> Optional[GenrePreset]:
    """Get a preset by its ID."""
    for preset in GENRE_PRESETS:
        if preset.id == preset_id:
            return preset
    return None

def get_presets_for_system(system_id: str) -> List[GenrePreset]:
    """Get all presets that use a given system."""
    return [p for p in GENRE_PRESETS if p.system_id == system_id]

def get_presets_for_theme(theme_id: str) -> List[GenrePreset]:
    """Get all presets that use a given theme."""
    return [p for p in GENRE_PRESETS if p.theme_id == theme_id]

def get_all_preset_ids() -> List[str]:
    """Get all preset IDs."""
    return [p.id for p in GENRE_PRESETS]
