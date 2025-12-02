"""
Genre Engine API Router
Provides endpoints for themes, tag packs, and genre presets.
"""

from typing import List, Optional
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from app.game_config.genre_engine import (
    GENRE_THEMES, GENRE_PRESETS, TAG_PACKS,
    get_genre_theme, get_tag_pack, get_genre_preset,
    get_themes_for_genre, get_presets_for_system, get_presets_for_theme,
    get_tag_packs_by_ids, get_flavor_context, generate_preview_samples
)

router = APIRouter(prefix="/api/genre-engine", tags=["genre-engine"])

class ThemeResponse(BaseModel):
    id: str
    display_name: str
    description: str
    primary_genre: str
    suggested_systems: List[str]
    default_tag_packs: List[str]
    example_adjectives: List[str]
    environment_flavors: List[str]
    npc_archetypes: List[str]
    icon: str

class TagPackContentResponse(BaseModel):
    npc_traits: List[str]
    creature_traits: List[str]
    item_flavors: List[str]
    location_flavors: List[str]
    quest_hooks: List[str]
    events: List[str]
    adjectives: List[str]

class TagPackResponse(BaseModel):
    id: str
    display_name: str
    description: str
    tags: TagPackContentResponse

class TagPackSummary(BaseModel):
    id: str
    display_name: str
    description: str

class PresetResponse(BaseModel):
    id: str
    display_name: str
    description: str
    system_id: str
    theme_id: str
    tag_pack_ids: List[str]
    icon: str

class FlavorInjectionRequest(BaseModel):
    theme_id: Optional[str] = None
    tag_pack_ids: Optional[List[str]] = None
    preset_id: Optional[str] = None
    count: int = 3

class FlavorInjectionResponse(BaseModel):
    theme: Optional[str] = None
    theme_adjectives: List[str]
    theme_environments: List[str]
    theme_archetypes: List[str]
    npc_traits: List[str]
    creature_traits: List[str]
    item_flavors: List[str]
    location_flavors: List[str]
    quest_hooks: List[str]
    events: List[str]
    adjectives: List[str]
    prompt_injection: str = ""

@router.get("/themes", response_model=List[ThemeResponse])
async def list_themes(primary_genre: Optional[str] = None):
    """Get all themes, optionally filtered by primary genre."""
    if primary_genre:
        valid_genres = ["Fantasy", "Sci-Fi", "Horror", "Modern", "Mixed"]
        if primary_genre in valid_genres:
            themes = get_themes_for_genre(primary_genre)  # type: ignore
        else:
            themes = GENRE_THEMES
    else:
        themes = GENRE_THEMES
    
    return [
        ThemeResponse(
            id=t.id,
            display_name=t.display_name,
            description=t.description,
            primary_genre=t.primary_genre,
            suggested_systems=t.suggested_systems,
            default_tag_packs=t.default_tag_packs,
            example_adjectives=t.example_adjectives,
            environment_flavors=t.environment_flavors,
            npc_archetypes=t.npc_archetypes,
            icon=t.icon
        )
        for t in themes
    ]

@router.get("/themes/{theme_id}", response_model=ThemeResponse)
async def get_theme(theme_id: str):
    """Get a specific theme by ID."""
    theme = get_genre_theme(theme_id)
    if not theme:
        raise HTTPException(status_code=404, detail=f"Theme not found: {theme_id}")
    
    return ThemeResponse(
        id=theme.id,
        display_name=theme.display_name,
        description=theme.description,
        primary_genre=theme.primary_genre,
        suggested_systems=theme.suggested_systems,
        default_tag_packs=theme.default_tag_packs,
        example_adjectives=theme.example_adjectives,
        environment_flavors=theme.environment_flavors,
        npc_archetypes=theme.npc_archetypes,
        icon=theme.icon
    )

@router.get("/tag-packs", response_model=List[TagPackSummary])
async def list_tag_packs():
    """Get all tag packs (summaries only for performance)."""
    return [
        TagPackSummary(
            id=p.id,
            display_name=p.display_name,
            description=p.description
        )
        for p in TAG_PACKS
    ]

@router.get("/tag-packs/{pack_id}", response_model=TagPackResponse)
async def get_tag_pack_detail(pack_id: str):
    """Get a specific tag pack with full content."""
    pack = get_tag_pack(pack_id)
    if not pack:
        raise HTTPException(status_code=404, detail=f"Tag pack not found: {pack_id}")
    
    return TagPackResponse(
        id=pack.id,
        display_name=pack.display_name,
        description=pack.description,
        tags=TagPackContentResponse(
            npc_traits=pack.tags.npc_traits,
            creature_traits=pack.tags.creature_traits,
            item_flavors=pack.tags.item_flavors,
            location_flavors=pack.tags.location_flavors,
            quest_hooks=pack.tags.quest_hooks,
            events=pack.tags.events,
            adjectives=pack.tags.adjectives
        )
    )

@router.get("/presets", response_model=List[PresetResponse])
async def list_presets(system_id: Optional[str] = None, theme_id: Optional[str] = None):
    """Get all presets, optionally filtered by system or theme."""
    if system_id:
        presets = get_presets_for_system(system_id)
    elif theme_id:
        presets = get_presets_for_theme(theme_id)
    else:
        presets = GENRE_PRESETS
    
    return [
        PresetResponse(
            id=p.id,
            display_name=p.display_name,
            description=p.description,
            system_id=p.system_id,
            theme_id=p.theme_id,
            tag_pack_ids=p.tag_pack_ids,
            icon=p.icon
        )
        for p in presets
    ]

@router.get("/presets/{preset_id}", response_model=PresetResponse)
async def get_preset(preset_id: str):
    """Get a specific preset by ID."""
    preset = get_genre_preset(preset_id)
    if not preset:
        raise HTTPException(status_code=404, detail=f"Preset not found: {preset_id}")
    
    return PresetResponse(
        id=preset.id,
        display_name=preset.display_name,
        description=preset.description,
        system_id=preset.system_id,
        theme_id=preset.theme_id,
        tag_pack_ids=preset.tag_pack_ids,
        icon=preset.icon
    )

@router.post("/flavor-injection", response_model=FlavorInjectionResponse)
async def get_flavor_injection_endpoint(request: FlavorInjectionRequest):
    """
    Get random flavor elements from theme and tag packs for generator injection.
    Returns a randomized sample of flavor content plus a prompt_injection string
    for use in content generation. Accepts preset_id for one-click configuration.
    """
    context = get_flavor_context(
        theme_id=request.theme_id,
        tag_pack_ids=request.tag_pack_ids,
        preset_id=request.preset_id,
        count=request.count
    )
    
    return FlavorInjectionResponse(
        theme=context.get("theme"),
        theme_adjectives=context.get("theme_adjectives", []),
        theme_environments=context.get("theme_environments", []),
        theme_archetypes=context.get("theme_archetypes", []),
        npc_traits=context.get("npc_traits", []),
        creature_traits=context.get("creature_traits", []),
        item_flavors=context.get("item_flavors", []),
        location_flavors=context.get("location_flavors", []),
        quest_hooks=context.get("quest_hooks", []),
        events=context.get("events", []),
        adjectives=context.get("adjectives", []),
        prompt_injection=context.get("prompt_injection", "")
    )

@router.get("/recommended")
async def get_recommended_configuration(system_id: Optional[str] = None, theme_id: Optional[str] = None):
    """
    Get recommended theme and tag packs based on system or theme selection.
    Useful for auto-filling configuration when user selects a system or theme.
    """
    recommended = {
        "system_id": system_id,
        "theme_id": theme_id,
        "tag_pack_ids": [],
        "matching_presets": []
    }
    
    if system_id:
        presets = get_presets_for_system(system_id)
        if presets:
            recommended["matching_presets"] = [p.id for p in presets]
            if not theme_id:
                recommended["theme_id"] = presets[0].theme_id
                recommended["tag_pack_ids"] = presets[0].tag_pack_ids
    
    if theme_id:
        theme = get_genre_theme(theme_id)
        if theme:
            if not system_id and theme.suggested_systems:
                recommended["system_id"] = theme.suggested_systems[0]
            if not recommended["tag_pack_ids"]:
                recommended["tag_pack_ids"] = theme.default_tag_packs
    
    return recommended


class PreviewRequest(BaseModel):
    theme_id: Optional[str] = None
    tag_pack_ids: Optional[List[str]] = None
    preset_id: Optional[str] = None


class PreviewResponse(BaseModel):
    theme_name: Optional[str] = None
    npc_quirk: Optional[str] = None
    creature_trait: Optional[str] = None
    location_description: Optional[str] = None
    quest_hook: Optional[str] = None
    atmospheric_event: Optional[str] = None
    combined_adjectives: List[str] = []
    sample_item_flavor: Optional[str] = None


@router.post("/preview", response_model=PreviewResponse)
async def get_live_preview(request: PreviewRequest):
    """
    Generate live preview samples showing how current theme/tag pack selections
    will flavor generated content. Returns randomized samples each call.
    """
    samples = generate_preview_samples(
        theme_id=request.theme_id,
        tag_pack_ids=request.tag_pack_ids,
        preset_id=request.preset_id
    )
    
    return PreviewResponse(
        theme_name=samples.get("theme_name"),
        npc_quirk=samples.get("npc_quirk"),
        creature_trait=samples.get("creature_trait"),
        location_description=samples.get("location_description"),
        quest_hook=samples.get("quest_hook"),
        atmospheric_event=samples.get("atmospheric_event"),
        combined_adjectives=samples.get("combined_adjectives", []),
        sample_item_flavor=samples.get("sample_item_flavor")
    )


@router.get("/preview")
async def get_live_preview_get(
    theme_id: Optional[str] = None,
    tag_pack_ids: Optional[str] = None,
    preset_id: Optional[str] = None
):
    """
    GET version of preview endpoint for easy testing.
    tag_pack_ids should be comma-separated.
    """
    pack_ids = tag_pack_ids.split(",") if tag_pack_ids else None
    
    samples = generate_preview_samples(
        theme_id=theme_id,
        tag_pack_ids=pack_ids,
        preset_id=preset_id
    )
    
    return samples
