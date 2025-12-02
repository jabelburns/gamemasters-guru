"""
Genre Engine - Unified theming system for GameMasters.guru
Provides Themes, Tag Packs, and Genre Presets for all generators.
"""

from .themes import (
    GenreTheme, 
    GENRE_THEMES, 
    get_genre_theme, 
    get_themes_for_genre,
    get_all_theme_ids,
    PrimaryGenre
)
from .tag_packs import (
    TagPack,
    TagPackContent,
    TAG_PACKS, 
    get_tag_pack, 
    get_tag_packs_by_ids,
    get_all_tag_pack_ids
)
from .genre_presets import (
    GenrePreset, 
    GENRE_PRESETS, 
    get_genre_preset,
    get_presets_for_system,
    get_presets_for_theme,
    get_all_preset_ids
)
from .generator_integration import (
    get_flavor_context,
    build_prompt_injection,
    get_recommended_packs_for_theme,
    get_recommended_system_for_theme,
    apply_preset,
    pick_random,
    pick_one,
    generate_preview_samples,
    inject_flavor_into_prompt,
    get_genre_context_for_generation,
    GeneratorRequest,
    GeneratorResult,
    build_generator_result,
    generate_debug_info
)

__all__ = [
    "GenreTheme",
    "GENRE_THEMES", 
    "get_genre_theme",
    "get_themes_for_genre",
    "get_all_theme_ids",
    "PrimaryGenre",
    "TagPack",
    "TagPackContent",
    "TAG_PACKS",
    "get_tag_pack",
    "get_tag_packs_by_ids",
    "get_all_tag_pack_ids",
    "GenrePreset",
    "GENRE_PRESETS",
    "get_genre_preset",
    "get_presets_for_system",
    "get_presets_for_theme",
    "get_all_preset_ids",
    "get_flavor_context",
    "build_prompt_injection",
    "get_recommended_packs_for_theme",
    "get_recommended_system_for_theme",
    "apply_preset",
    "pick_random",
    "pick_one",
    "generate_preview_samples",
    "inject_flavor_into_prompt",
    "get_genre_context_for_generation",
    "GeneratorRequest",
    "GeneratorResult",
    "build_generator_result",
    "generate_debug_info",
]
