"""
Genre Engine Generator Integration
Helper functions for injecting theme, tag pack, and region flavor into generator prompts.
Includes result validation and template-based generation for consistent, table-ready output.
"""

import random
from typing import List, Optional, Dict, Any
from dataclasses import dataclass

from .themes import get_genre_theme, GenreTheme
from .tag_packs import get_tag_pack, get_tag_packs_by_ids, TagPack
from .genre_presets import get_genre_preset, GenrePreset


BIOME_DESCRIPTORS: Dict[str, List[str]] = {
    "forest": ["shadowed", "ancient", "dense", "verdant", "moss-covered", "primeval"],
    "mountain": ["craggy", "snow-capped", "windswept", "rocky", "towering", "treacherous"],
    "desert": ["sun-scorched", "arid", "sandy", "barren", "wind-worn", "dune-swept"],
    "swamp": ["murky", "fetid", "fog-shrouded", "boggy", "vine-choked", "stagnant"],
    "tundra": ["frozen", "desolate", "ice-bound", "bleak", "snow-swept", "bitter"],
    "plains": ["rolling", "wind-swept", "golden", "vast", "sun-drenched", "endless"],
    "jungle": ["steaming", "overgrown", "lush", "tangled", "humid", "primordial"],
    "coast": ["salt-sprayed", "rocky", "wave-battered", "sandy", "windswept", "tidal"],
    "volcanic": ["ash-covered", "smoldering", "sulfurous", "scorched", "magma-veined"],
    "cavern": ["echoing", "dripping", "crystalline", "shadowy", "winding", "depths"],
    "urban": ["crowded", "bustling", "grimy", "towering", "neon-lit", "maze-like"],
    "ruins": ["crumbling", "overgrown", "ancient", "haunted", "forgotten", "vine-covered"],
}

BIOME_ROLES: Dict[str, List[str]] = {
    "forest": ["ranger", "druid", "woodcutter", "hermit", "hunter", "herbalist"],
    "mountain": ["miner", "goatherd", "hermit", "scout", "smith", "guide"],
    "desert": ["nomad", "trader", "scavenger", "water-seeker", "caravan guard", "oracle"],
    "swamp": ["herbalist", "hermit", "tracker", "witch", "fisherman", "smuggler"],
    "tundra": ["hunter", "trapper", "shaman", "trader", "scout", "herder"],
    "jungle": ["guide", "hunter", "herbalist", "shaman", "explorer", "tracker"],
    "coast": ["sailor", "fisherman", "trader", "shipwright", "smuggler", "dockhand"],
    "volcanic": ["smith", "miner", "fire-keeper", "oracle", "survivor", "cultist"],
    "cavern": ["miner", "explorer", "hermit", "cultist", "smuggler", "monster hunter"],
    "urban": ["merchant", "guard", "artisan", "noble", "beggar", "thief"],
    "ruins": ["explorer", "scavenger", "archaeologist", "treasure hunter", "tomb robber"],
}


@dataclass
class RegionContext:
    """Context from a specific region on the map."""
    name: str = ""
    biome: str = ""
    theme_tags: List[str] = None
    danger_level: int = 0
    description: str = ""
    connected_regions: List[str] = None
    
    def __post_init__(self):
        if self.theme_tags is None:
            self.theme_tags = []
        if self.connected_regions is None:
            self.connected_regions = []


def get_biome_descriptors(biome: str, count: int = 3) -> List[str]:
    """Get random descriptors for a biome type."""
    biome_key = biome.lower() if biome else "plains"
    descriptors = BIOME_DESCRIPTORS.get(biome_key, BIOME_DESCRIPTORS["plains"])
    return random.sample(descriptors, min(count, len(descriptors)))


def get_biome_roles(biome: str, count: int = 3) -> List[str]:
    """Get contextually-appropriate NPC roles for a biome."""
    biome_key = biome.lower() if biome else "urban"
    roles = BIOME_ROLES.get(biome_key, BIOME_ROLES["urban"])
    return random.sample(roles, min(count, len(roles)))


def build_region_flavor(region: Optional[RegionContext]) -> Dict[str, Any]:
    """Build flavor context from a region's biome and theme tags."""
    if not region:
        return {}
    
    flavor = {
        "region_name": region.name,
        "biome": region.biome,
        "biome_descriptors": get_biome_descriptors(region.biome, 4),
        "biome_roles": get_biome_roles(region.biome, 4),
        "danger_level": region.danger_level,
        "region_tags": region.theme_tags[:5] if region.theme_tags else [],
        "connected_regions": region.connected_regions[:3] if region.connected_regions else [],
    }
    
    if region.description:
        flavor["region_description"] = region.description[:200]
    
    return flavor


def get_flavor_context(
    theme_id: Optional[str] = None,
    tag_pack_ids: Optional[List[str]] = None,
    preset_id: Optional[str] = None,
    region_context: Optional[RegionContext] = None,
    count: int = 3
) -> Dict[str, Any]:
    """
    Get a comprehensive flavor context dictionary for generator prompts.
    
    Args:
        theme_id: The genre theme ID (e.g., "DARK_FANTASY")
        tag_pack_ids: List of tag pack IDs to include
        preset_id: If provided, uses preset's theme and tag packs
        count: Number of random samples to include per category
    
    Returns:
        Dictionary with flavor elements for prompt injection
    """
    if preset_id:
        preset = get_genre_preset(preset_id)
        if preset:
            theme_id = preset.theme_id
            tag_pack_ids = preset.tag_pack_ids
    
    context = {
        "theme": None,
        "theme_adjectives": [],
        "theme_environments": [],
        "theme_archetypes": [],
        "npc_traits": [],
        "creature_traits": [],
        "item_flavors": [],
        "location_flavors": [],
        "quest_hooks": [],
        "events": [],
        "adjectives": [],
        "prompt_injection": ""
    }
    
    theme = None
    if theme_id:
        theme = get_genre_theme(theme_id)
        if theme:
            context["theme"] = theme.display_name
            context["theme_adjectives"] = random.sample(
                theme.example_adjectives,
                min(count, len(theme.example_adjectives))
            )
            context["theme_environments"] = random.sample(
                theme.environment_flavors,
                min(count, len(theme.environment_flavors))
            )
            context["theme_archetypes"] = random.sample(
                theme.npc_archetypes,
                min(count, len(theme.npc_archetypes))
            )
    
    if tag_pack_ids:
        packs = get_tag_packs_by_ids(tag_pack_ids)
        
        all_npc_traits = []
        all_creature_traits = []
        all_item_flavors = []
        all_location_flavors = []
        all_quest_hooks = []
        all_events = []
        all_adjectives = []
        
        for pack in packs:
            all_npc_traits.extend(pack.tags.npc_traits)
            all_creature_traits.extend(pack.tags.creature_traits)
            all_item_flavors.extend(pack.tags.item_flavors)
            all_location_flavors.extend(pack.tags.location_flavors)
            all_quest_hooks.extend(pack.tags.quest_hooks)
            all_events.extend(pack.tags.events)
            all_adjectives.extend(pack.tags.adjectives)
        
        if all_npc_traits:
            context["npc_traits"] = random.sample(all_npc_traits, min(count, len(all_npc_traits)))
        if all_creature_traits:
            context["creature_traits"] = random.sample(all_creature_traits, min(count, len(all_creature_traits)))
        if all_item_flavors:
            context["item_flavors"] = random.sample(all_item_flavors, min(count, len(all_item_flavors)))
        if all_location_flavors:
            context["location_flavors"] = random.sample(all_location_flavors, min(count, len(all_location_flavors)))
        if all_quest_hooks:
            context["quest_hooks"] = random.sample(all_quest_hooks, min(count, len(all_quest_hooks)))
        if all_events:
            context["events"] = random.sample(all_events, min(count, len(all_events)))
        if all_adjectives:
            context["adjectives"] = random.sample(all_adjectives, min(count, len(all_adjectives)))
    
    if region_context:
        region_flavor = build_region_flavor(region_context)
        context["region"] = region_flavor
        
        if region_flavor.get("biome_descriptors"):
            context["adjectives"].extend(region_flavor["biome_descriptors"][:2])
        if region_flavor.get("biome_roles"):
            context["theme_archetypes"].extend(region_flavor["biome_roles"][:2])
        if region_flavor.get("region_tags"):
            context["location_flavors"].extend(region_flavor["region_tags"][:2])
    
    context["prompt_injection"] = build_prompt_injection(context, theme, region_context)
    
    return context


def build_prompt_injection(
    context: Dict[str, Any],
    theme: Optional[GenreTheme] = None,
    region_context: Optional[RegionContext] = None
) -> str:
    """
    Build a prompt injection string from the flavor context.
    This can be appended to any generator prompt for thematic consistency.
    Includes region context if available.
    """
    lines = []
    
    if theme:
        lines.append(f"\n=== GENRE FLAVOR: {theme.display_name} ===")
        lines.append(f"Theme Description: {theme.description}")
    
    if region_context and region_context.name:
        lines.append(f"\n=== REGION CONTEXT ===")
        lines.append(f"Region: {region_context.name}")
        if region_context.biome:
            lines.append(f"Biome: {region_context.biome}")
            biome_desc = get_biome_descriptors(region_context.biome, 3)
            lines.append(f"Setting: {', '.join(biome_desc)}")
        if region_context.danger_level:
            danger_labels = {1: "Safe", 2: "Low", 3: "Moderate", 4: "High", 5: "Deadly"}
            lines.append(f"Danger Level: {danger_labels.get(region_context.danger_level, 'Unknown')}")
        if region_context.theme_tags:
            lines.append(f"Region Tags: {', '.join(region_context.theme_tags[:4])}")
    
    if context.get("theme_adjectives"):
        lines.append(f"Atmospheric Adjectives: {', '.join(context['theme_adjectives'])}")
    
    if context.get("theme_environments"):
        lines.append(f"Environment Inspirations:")
        for env in context["theme_environments"]:
            lines.append(f"  - {env}")
    
    if context.get("theme_archetypes"):
        lines.append(f"NPC Archetype Inspirations:")
        for arch in context["theme_archetypes"]:
            lines.append(f"  - {arch}")
    
    if context.get("npc_traits"):
        lines.append(f"Suggested NPC Traits (pick 1-2):")
        for trait in context["npc_traits"]:
            lines.append(f"  - {trait}")
    
    if context.get("creature_traits"):
        lines.append(f"Suggested Creature Traits (pick 1-2):")
        for trait in context["creature_traits"]:
            lines.append(f"  - {trait}")
    
    if context.get("item_flavors"):
        lines.append(f"Item Flavor Inspirations:")
        for flavor in context["item_flavors"]:
            lines.append(f"  - {flavor}")
    
    if context.get("location_flavors"):
        lines.append(f"Location Atmosphere:")
        for loc in context["location_flavors"]:
            lines.append(f"  - {loc}")
    
    if context.get("quest_hooks"):
        lines.append(f"Quest Hook Inspirations:")
        for hook in context["quest_hooks"]:
            lines.append(f"  - {hook}")
    
    if context.get("adjectives"):
        lines.append(f"Tone Adjectives: {', '.join(context['adjectives'])}")
    
    if lines:
        lines.append("\nUse these flavor elements to enhance the generated content while maintaining mechanical accuracy.")
        lines.append("=== END GENRE FLAVOR ===\n")
    
    return "\n".join(lines) if lines else ""


def get_recommended_packs_for_theme(theme_id: str) -> List[str]:
    """Get the recommended tag pack IDs for a given theme."""
    theme = get_genre_theme(theme_id)
    if theme:
        return theme.default_tag_packs
    return []


def get_recommended_system_for_theme(theme_id: str) -> Optional[str]:
    """Get the first recommended system ID for a given theme."""
    theme = get_genre_theme(theme_id)
    if theme and theme.suggested_systems:
        return theme.suggested_systems[0]
    return None


def apply_preset(preset_id: str) -> Dict[str, Any]:
    """
    Get the full configuration from a preset.
    Returns system_id, theme_id, tag_pack_ids, and flavor context.
    """
    preset = get_genre_preset(preset_id)
    if not preset:
        return {}
    
    return {
        "system_id": preset.system_id,
        "theme_id": preset.theme_id,
        "tag_pack_ids": preset.tag_pack_ids,
        "display_name": preset.display_name,
        "description": preset.description,
        "flavor_context": get_flavor_context(
            theme_id=preset.theme_id,
            tag_pack_ids=preset.tag_pack_ids
        )
    }


def pick_random(arr: List[str], count: int = 1) -> List[str]:
    """
    Pick random items from a list.
    Returns empty list if array is empty or None.
    """
    if not arr:
        return []
    if count >= len(arr):
        return arr.copy()
    return random.sample(arr, count)


def pick_one(arr: List[str]) -> Optional[str]:
    """
    Pick a single random item from a list.
    Returns None if array is empty or None.
    """
    if not arr:
        return None
    return random.choice(arr)


def generate_preview_samples(
    theme_id: Optional[str] = None,
    tag_pack_ids: Optional[List[str]] = None,
    preset_id: Optional[str] = None
) -> Dict[str, Any]:
    """
    Generate preview samples showing what content will look like with current settings.
    Used by the live preview panel in the UI.
    
    Returns:
        Dictionary with sample flavor snippets for each category
    """
    context = get_flavor_context(
        theme_id=theme_id,
        tag_pack_ids=tag_pack_ids,
        preset_id=preset_id,
        count=5
    )
    
    samples = {
        "theme_name": context.get("theme", "No theme selected"),
        "npc_quirk": None,
        "creature_trait": None,
        "location_description": None,
        "quest_hook": None,
        "atmospheric_event": None,
        "combined_adjectives": [],
        "sample_item_flavor": None
    }
    
    if context.get("npc_traits"):
        samples["npc_quirk"] = pick_one(context["npc_traits"])
    elif context.get("theme_archetypes"):
        samples["npc_quirk"] = f"Inspired by: {pick_one(context['theme_archetypes'])}"
    
    if context.get("creature_traits"):
        samples["creature_trait"] = pick_one(context["creature_traits"])
    
    env_sources = context.get("location_flavors", []) + context.get("theme_environments", [])
    if env_sources:
        samples["location_description"] = pick_one(env_sources)
    
    if context.get("quest_hooks"):
        samples["quest_hook"] = pick_one(context["quest_hooks"])
    
    if context.get("events"):
        samples["atmospheric_event"] = pick_one(context["events"])
    
    all_adjectives = context.get("adjectives", []) + context.get("theme_adjectives", [])
    if all_adjectives:
        samples["combined_adjectives"] = pick_random(list(set(all_adjectives)), 4)
    
    if context.get("item_flavors"):
        samples["sample_item_flavor"] = pick_one(context["item_flavors"])
    
    return samples


def inject_flavor_into_prompt(
    base_prompt: str,
    theme_id: Optional[str] = None,
    tag_pack_ids: Optional[List[str]] = None,
    preset_id: Optional[str] = None,
    generator_type: str = "general"
) -> str:
    """
    Inject genre engine flavor into a generator prompt.
    
    Args:
        base_prompt: The original generator prompt
        theme_id: Optional theme ID
        tag_pack_ids: Optional list of tag pack IDs
        preset_id: Optional preset ID (overrides theme and tag packs)
        generator_type: Type of content being generated (npc, creature, item, quest, dungeon, encounter)
    
    Returns:
        Enhanced prompt with flavor injection
    """
    context = get_flavor_context(
        theme_id=theme_id,
        tag_pack_ids=tag_pack_ids,
        preset_id=preset_id,
        count=4
    )
    
    flavor_section = context.get("prompt_injection", "")
    
    if not flavor_section:
        return base_prompt
    
    type_specific_hints = {
        "npc": "Focus on incorporating the NPC traits and archetypes into personality and background.",
        "creature": "Use creature traits to enhance the monster's description and behavior.",
        "item": "Apply item flavors to the object's description, history, and magical properties.",
        "quest": "Weave quest hooks and events into the adventure structure.",
        "dungeon": "Use location flavors to enhance room descriptions and atmosphere.",
        "encounter": "Incorporate events and environmental details into the encounter setup.",
        "general": "Use these flavor elements naturally throughout the generated content."
    }
    
    hint = type_specific_hints.get(generator_type, type_specific_hints["general"])
    
    enhanced_prompt = f"{base_prompt}\n\n{flavor_section}\n{hint}"
    
    return enhanced_prompt


def get_genre_context_for_generation(
    genre_engine_context: Optional[Dict[str, Any]] = None
) -> Dict[str, Any]:
    """
    Extract and prepare genre engine context from a request payload.
    
    This is a helper function to parse the genre_engine_context that comes
    from frontend requests and prepare it for use in generation.
    
    Args:
        genre_engine_context: The context dict from the frontend, may contain:
            - themeId: str
            - tagPackIds: list[str]
            - presetId: str
            - systemId: str
    
    Returns:
        Dictionary with parsed values and flavor context
    """
    if not genre_engine_context:
        return {
            "theme_id": None,
            "tag_pack_ids": [],
            "preset_id": None,
            "system_id": None,
            "flavor_context": get_flavor_context(),
            "prompt_injection": ""
        }
    
    theme_id = genre_engine_context.get("themeId") or genre_engine_context.get("theme_id")
    tag_pack_ids = genre_engine_context.get("tagPackIds") or genre_engine_context.get("tag_pack_ids") or []
    preset_id = genre_engine_context.get("presetId") or genre_engine_context.get("preset_id")
    system_id = genre_engine_context.get("systemId") or genre_engine_context.get("system_id")
    
    flavor_context = get_flavor_context(
        theme_id=theme_id,
        tag_pack_ids=tag_pack_ids,
        preset_id=preset_id
    )
    
    return {
        "theme_id": theme_id,
        "tag_pack_ids": tag_pack_ids,
        "preset_id": preset_id,
        "system_id": system_id,
        "flavor_context": flavor_context,
        "prompt_injection": flavor_context.get("prompt_injection", "")
    }


class GeneratorRequest:
    """
    Unified generator request object matching the TypeScript interface.
    """
    def __init__(
        self,
        system_id: str,
        theme_id: Optional[str] = None,
        tag_pack_ids: Optional[List[str]] = None,
        preset_id: Optional[str] = None,
        options: Optional[Dict[str, Any]] = None
    ):
        self.system_id = system_id
        self.theme_id = theme_id
        self.tag_pack_ids = tag_pack_ids or []
        self.preset_id = preset_id
        self.options = options or {}
        
        if preset_id:
            preset = get_genre_preset(preset_id)
            if preset:
                self.theme_id = preset.theme_id
                self.tag_pack_ids = preset.tag_pack_ids
                if not self.system_id:
                    self.system_id = preset.system_id
    
    def get_flavor_context(self, count: int = 3) -> Dict[str, Any]:
        """Get the flavor context for this request."""
        return get_flavor_context(
            theme_id=self.theme_id,
            tag_pack_ids=self.tag_pack_ids,
            preset_id=self.preset_id,
            count=count
        )
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for serialization."""
        return {
            "system_id": self.system_id,
            "theme_id": self.theme_id,
            "tag_pack_ids": self.tag_pack_ids,
            "preset_id": self.preset_id,
            "options": self.options
        }


class GeneratorResult:
    """
    Unified generator result object matching the TypeScript interface.
    Extended with optional AI detail fields for enriched content.
    """
    def __init__(
        self,
        name: Optional[str] = None,
        description: Optional[str] = None,
        stats: Optional[Dict[str, Any]] = None,
        tags: Optional[List[str]] = None,
        flavor: Optional[Dict[str, Any]] = None,
        system_block: Optional[Any] = None,
        extra: Optional[Any] = None,
        ai_npc_details: Optional[Dict[str, Any]] = None,
        ai_quest_details: Optional[Dict[str, Any]] = None,
        ai_encounter_details: Optional[Dict[str, Any]] = None,
        ai_location_details: Optional[Dict[str, Any]] = None,
        ai_item_details: Optional[Dict[str, Any]] = None,
        ai_creature_details: Optional[Dict[str, Any]] = None,
        ai_enrichment_meta: Optional[Dict[str, Any]] = None
    ):
        self.name = name or "Unnamed"
        self.description = description or ""
        self.stats = stats or {}
        self.tags = tags or []
        self.flavor = flavor or {
            "adjectives": [],
            "details": [],
            "origin": None,
            "environment": None
        }
        self.system_block = system_block
        self.extra = extra
        self.ai_npc_details = ai_npc_details
        self.ai_quest_details = ai_quest_details
        self.ai_encounter_details = ai_encounter_details
        self.ai_location_details = ai_location_details
        self.ai_item_details = ai_item_details
        self.ai_creature_details = ai_creature_details
        self.ai_enrichment_meta = ai_enrichment_meta
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for serialization."""
        result = {
            "name": self.name,
            "description": self.description,
            "stats": self.stats,
            "tags": self.tags,
            "flavor": self.flavor,
            "system_block": self.system_block,
            "extra": self.extra
        }
        if self.ai_npc_details:
            result["aiNpcDetails"] = self.ai_npc_details
        if self.ai_quest_details:
            result["aiQuestDetails"] = self.ai_quest_details
        if self.ai_encounter_details:
            result["aiEncounterDetails"] = self.ai_encounter_details
        if self.ai_location_details:
            result["aiLocationDetails"] = self.ai_location_details
        if self.ai_item_details:
            result["aiItemDetails"] = self.ai_item_details
        if self.ai_creature_details:
            result["aiCreatureDetails"] = self.ai_creature_details
        if self.ai_enrichment_meta:
            result["aiEnrichmentMeta"] = self.ai_enrichment_meta
        return result


def build_generator_result(
    base: Dict[str, Any],
    flavor_context: Dict[str, Any]
) -> GeneratorResult:
    """
    Build a unified generator result by merging base stats with flavor context.
    
    Args:
        base: Base result with name, stats, etc.
        flavor_context: Flavor context from get_flavor_context()
    
    Returns:
        GeneratorResult with merged data
    """
    safe_adjectives = flavor_context.get("adjectives", []) + flavor_context.get("theme_adjectives", [])
    safe_details = []
    
    if flavor_context.get("npc_traits"):
        safe_details.extend(pick_random(flavor_context["npc_traits"], 1))
    if flavor_context.get("creature_traits"):
        safe_details.extend(pick_random(flavor_context["creature_traits"], 1))
    if flavor_context.get("location_flavors"):
        safe_details.extend(pick_random(flavor_context["location_flavors"], 1))
    if flavor_context.get("quest_hooks"):
        safe_details.extend(pick_random(flavor_context["quest_hooks"], 1))
    
    location_sources = flavor_context.get("location_flavors", []) + flavor_context.get("theme_environments", [])
    
    flavor = {
        "adjectives": pick_random(list(set(safe_adjectives)), 4),
        "details": safe_details[:4],
        "origin": pick_one(location_sources),
        "environment": pick_one(flavor_context.get("events", []))
    }
    
    return GeneratorResult(
        name=base.get("name", "Unnamed"),
        description=base.get("description", ""),
        stats=base.get("stats", {}),
        tags=base.get("tags", []),
        flavor=flavor,
        system_block=base.get("system_block"),
        extra=base.get("extra")
    )


def generate_debug_info(
    request: GeneratorRequest,
    result: GeneratorResult
) -> Dict[str, Any]:
    """
    Generate debug information for the Global Generation Debugger Panel.
    """
    flavor_context = request.get_flavor_context()
    
    return {
        "request": request.to_dict(),
        "system_id": request.system_id,
        "theme_id": request.theme_id,
        "tag_pack_ids": request.tag_pack_ids,
        "flavor_context": flavor_context,
        "system_block": result.system_block,
        "final_result": result.to_dict()
    }
