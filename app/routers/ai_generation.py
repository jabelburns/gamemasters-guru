"""
AI-Powered Dynamic Content Generation Router
Generates custom tag packs and world-flavored content using LLM.
"""

import os
import json
import re
from typing import List, Optional
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

router = APIRouter(prefix="/api/ai", tags=["ai-generation"])

class WorldSeedInput(BaseModel):
    id: str
    name: str
    summary: str
    themes: List[str] = []
    systemHints: List[str] = []
    notes: Optional[str] = None

class GenerateTagPacksRequest(BaseModel):
    worldSeed: WorldSeedInput
    count: int = 1

class TagPackTags(BaseModel):
    npcTraits: List[str]
    creatureTraits: List[str]
    itemFlavors: List[str]
    locationFlavors: List[str]
    questHooks: List[str]
    events: List[str]
    adjectives: List[str]

class GeneratedTagPack(BaseModel):
    id: str
    displayName: str
    description: str
    tags: TagPackTags

class GenerateTagPacksResponse(BaseModel):
    packs: List[GeneratedTagPack]
    success: bool = True
    message: Optional[str] = None

CONTENT_SAFETY_PROMPT = """
CRITICAL CONTENT RULES - YOU MUST FOLLOW THESE:
1. Do NOT use any names or terms from published RPGs, books, movies, TV, comics, or video games.
2. Do NOT use real-world trademarks, copyrighted factions, planets, or organizations.
3. All text must be ORIGINAL, GENERIC fantasy/sci-fi/horror content.
4. No explicit adult content, hate speech, or slurs.
5. Keep content PG-13 adventure/horror/fantasy tone.
6. Avoid any recognizable IP terms (no "Cthulhu", "Hogwarts", "Jedi", etc.).
"""

TAG_PACK_SYSTEM_PROMPT = """You are a creative content generator for tabletop roleplaying games. You create thematic "Tag Packs" - collections of flavor elements that Game Masters use to enhance their worldbuilding.

A Tag Pack contains these categories (each with 10 entries):
- npcTraits: Personality quirks, physical descriptions, or behaviors for NPCs
- creatureTraits: Physical or behavioral traits for monsters and creatures  
- itemFlavors: Descriptions or properties of equipment, artifacts, and treasures
- locationFlavors: Atmospheric descriptions of places and environments
- questHooks: Adventure hooks and mission starters
- events: Random occurrences and world events
- adjectives: Evocative words that capture the pack's essence

""" + CONTENT_SAFETY_PROMPT + """

You will be given a "World Seed" describing a campaign setting. Generate Tag Packs that fit this world perfectly.

RESPOND ONLY WITH VALID JSON matching this exact structure:
{
  "packs": [
    {
      "id": "unique-id-here",
      "displayName": "Pack Display Name",
      "description": "A one-sentence description of this pack's theme",
      "tags": {
        "npcTraits": ["trait1", "trait2", ... (10 items)],
        "creatureTraits": ["trait1", "trait2", ... (10 items)],
        "itemFlavors": ["flavor1", "flavor2", ... (10 items)],
        "locationFlavors": ["flavor1", "flavor2", ... (10 items)],
        "questHooks": ["hook1", "hook2", ... (10 items)],
        "events": ["event1", "event2", ... (10 items)],
        "adjectives": ["adj1", "adj2", ... (10 items)]
      }
    }
  ]
}
"""

BANNED_TERMS = [
    "cthulhu", "lovecraft", "hogwarts", "jedi", "sith", "star wars", "tolkien",
    "mordor", "gandalf", "frodo", "middle-earth", "dungeons & dragons", "d&d",
    "forgotten realms", "wizards of the coast", "warhammer", "games workshop",
    "disney", "marvel", "dc comics", "pokemon", "zelda", "nintendo", "warcraft",
    "blizzard", "bethesda", "elder scrolls", "skyrim", "fallout", "vault-tec"
]

def sanitize_content(content: str) -> str:
    """Remove or flag potentially problematic content."""
    lower_content = content.lower()
    for term in BANNED_TERMS:
        if term in lower_content:
            content = re.sub(re.escape(term), "[redacted]", content, flags=re.IGNORECASE)
    return content

def validate_tag_pack(pack: dict) -> dict | None:
    """Validate and normalize a generated tag pack. Returns normalized pack or None if invalid."""
    required_keys = ["id", "displayName", "description", "tags"]
    tag_keys = ["npcTraits", "creatureTraits", "itemFlavors", "locationFlavors", "questHooks", "events", "adjectives"]
    
    if not all(k in pack for k in required_keys):
        return None
    
    if not isinstance(pack.get("tags"), dict):
        return None
    
    tags = pack["tags"]
    normalized_tags = {}
    
    for key in tag_keys:
        if key not in tags or not isinstance(tags[key], list):
            normalized_tags[key] = []
        else:
            items = [str(item) for item in tags[key] if item]
            if len(items) < 5:
                return None
            normalized_tags[key] = items[:10]
    
    return {
        "id": str(pack.get("id", f"pack-{id(pack)}")),
        "displayName": str(pack.get("displayName", "Unnamed Pack")),
        "description": str(pack.get("description", "")),
        "tags": normalized_tags
    }

def contains_banned_content(text: str) -> bool:
    """Check if text contains banned terms."""
    lower_text = text.lower()
    return any(term in lower_text for term in BANNED_TERMS)

async def generate_with_openai(world_seed: WorldSeedInput, count: int) -> List[dict]:
    """Generate tag packs using OpenAI API."""
    from openai import OpenAI
    
    api_key = os.environ.get("OPENAI_API_KEY") or os.environ.get("AI_INTEGRATIONS_OPENAI_API_KEY")
    if not api_key:
        raise HTTPException(status_code=500, detail="OpenAI API key not configured")
    
    client = OpenAI(api_key=api_key)
    
    theme_desc = ", ".join(world_seed.themes) if world_seed.themes else "general fantasy"
    system_desc = ", ".join(world_seed.systemHints) if world_seed.systemHints else "any TTRPG"
    
    user_prompt = f"""Generate {count} Tag Pack(s) for this world:

WORLD SEED: {world_seed.name}
SUMMARY: {world_seed.summary}
THEMES: {theme_desc}
COMPATIBLE SYSTEMS: {system_desc}
ADDITIONAL NOTES: {world_seed.notes or 'None'}

Create unique, flavorful content that captures this world's essence. Each tag pack should focus on a different aspect of this world (e.g., one for its creatures, one for its locations, one for its factions).

Remember: Generate EXACTLY {count} pack(s) with 10 items per category. Return ONLY valid JSON."""

    try:
        response = client.chat.completions.create(
            model="gpt-4o",
            messages=[
                {"role": "system", "content": TAG_PACK_SYSTEM_PROMPT},
                {"role": "user", "content": user_prompt}
            ],
            temperature=0.8,
            max_tokens=4000,
            response_format={"type": "json_object"}
        )
        
        content = response.choices[0].message.content
        if not content:
            raise HTTPException(status_code=500, detail="Empty response from AI")
        
        result = json.loads(content)
        packs = result.get("packs", [])
        
        validated_packs = []
        for pack in packs:
            normalized = validate_tag_pack(pack)
            if normalized:
                if contains_banned_content(normalized["displayName"]) or contains_banned_content(normalized["description"]):
                    continue
                
                normalized["displayName"] = sanitize_content(normalized["displayName"])
                normalized["description"] = sanitize_content(normalized["description"])
                
                has_banned = False
                for key in normalized["tags"]:
                    sanitized_items = []
                    for item in normalized["tags"][key]:
                        if contains_banned_content(item):
                            has_banned = True
                            break
                        sanitized_items.append(sanitize_content(item))
                    if has_banned:
                        break
                    normalized["tags"][key] = sanitized_items
                
                if not has_banned:
                    validated_packs.append(normalized)
        
        return validated_packs
        
    except json.JSONDecodeError as e:
        raise HTTPException(status_code=500, detail=f"Failed to parse AI response as JSON: {str(e)}")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"AI generation failed: {str(e)}")


@router.post("/generate_tag_packs", response_model=GenerateTagPacksResponse)
async def generate_tag_packs(request: GenerateTagPacksRequest):
    """
    Generate custom tag packs for a world seed using AI.
    
    Takes a WorldSeed (name, summary, themes, system hints) and generates
    1-3 custom tag packs with flavorful content matching that world.
    """
    if request.count < 1 or request.count > 3:
        raise HTTPException(status_code=400, detail="Count must be between 1 and 3")
    
    if not request.worldSeed.name or not request.worldSeed.summary:
        raise HTTPException(status_code=400, detail="World seed must have name and summary")
    
    generated_packs = await generate_with_openai(request.worldSeed, request.count)
    
    if not generated_packs:
        return GenerateTagPacksResponse(
            packs=[],
            success=False,
            message="Failed to generate valid tag packs. Please try again."
        )
    
    response_packs = []
    for pack in generated_packs:
        response_packs.append(GeneratedTagPack(
            id=pack["id"],
            displayName=pack["displayName"],
            description=pack["description"],
            tags=TagPackTags(
                npcTraits=pack["tags"]["npcTraits"],
                creatureTraits=pack["tags"]["creatureTraits"],
                itemFlavors=pack["tags"]["itemFlavors"],
                locationFlavors=pack["tags"]["locationFlavors"],
                questHooks=pack["tags"]["questHooks"],
                events=pack["tags"]["events"],
                adjectives=pack["tags"]["adjectives"]
            )
        ))
    
    return GenerateTagPacksResponse(packs=response_packs)


class WorldSeedSuggestionRequest(BaseModel):
    partial_name: Optional[str] = None
    themes: List[str] = []
    systemHints: List[str] = []

class WorldSeedSuggestion(BaseModel):
    name: str
    summary: str
    suggested_themes: List[str]
    suggested_notes: str

@router.post("/suggest_world_seed", response_model=WorldSeedSuggestion)
async def suggest_world_seed(request: WorldSeedSuggestionRequest):
    """
    Get AI suggestions for expanding a world seed concept.
    """
    from openai import OpenAI
    
    api_key = os.environ.get("OPENAI_API_KEY") or os.environ.get("AI_INTEGRATIONS_OPENAI_API_KEY")
    if not api_key:
        raise HTTPException(status_code=500, detail="OpenAI API key not configured")
    
    client = OpenAI(api_key=api_key)
    
    prompt = f"""Create a unique TTRPG world concept based on:
Name hint: {request.partial_name or 'Any creative name'}
Desired themes: {', '.join(request.themes) if request.themes else 'Any fantasy/sci-fi themes'}
Systems: {', '.join(request.systemHints) if request.systemHints else 'Any TTRPG'}

Respond with JSON:
{{
  "name": "Creative World Name",
  "summary": "2-3 sentence world description",
  "suggested_themes": ["THEME_ID_1", "THEME_ID_2"],
  "suggested_notes": "Additional flavor notes"
}}

Valid theme IDs: HIGH_FANTASY, DARK_FANTASY, GRIMDARK, SWORD_SORCERY, URBAN_FANTASY, GOTHIC_HORROR, COSMIC_HORROR, CYBERPUNK, SCI_FI_FRONTIER, SPACE_OPERA, MECHA_WAR, WEIRD_WEST, PIRATE_SWASHBUCKLE, POST_APOCALYPTIC, LIGHTHEARTED_COMEDY

{CONTENT_SAFETY_PROMPT}"""

    try:
        response = client.chat.completions.create(
            model="gpt-4o",
            messages=[{"role": "user", "content": prompt}],
            temperature=0.9,
            max_tokens=500,
            response_format={"type": "json_object"}
        )
        
        content = response.choices[0].message.content
        if not content:
            raise HTTPException(status_code=500, detail="Empty response from AI")
        result = json.loads(content)
        return WorldSeedSuggestion(
            name=sanitize_content(result.get("name", "Unnamed World")),
            summary=sanitize_content(result.get("summary", "A mysterious realm awaits exploration.")),
            suggested_themes=result.get("suggested_themes", [])[:3],
            suggested_notes=sanitize_content(result.get("suggested_notes", ""))
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Suggestion generation failed: {str(e)}")


# ============================================================================
# AI ENRICHMENT ENDPOINTS
# ============================================================================

class CampaignContext(BaseModel):
    id: str
    name: str
    primarySystemId: Optional[str] = None
    primaryThemeId: Optional[str] = None
    notes: Optional[str] = None

class WorldSeedContext(BaseModel):
    id: str
    name: str
    summary: Optional[str] = None
    themes: List[str] = []
    notes: Optional[str] = None

class PinnedEntryContext(BaseModel):
    id: str
    type: str
    label: Optional[str] = None
    result: Optional[dict] = None

class RegionContext(BaseModel):
    id: Optional[str] = None
    name: Optional[str] = None
    biome: Optional[str] = None
    dangerLevel: Optional[int] = None
    tags: List[str] = []

class AiEnrichRequest(BaseModel):
    generatorResult: dict
    campaign: Optional[CampaignContext] = None
    worldSeed: Optional[WorldSeedContext] = None
    pinnedEntries: Optional[List[PinnedEntryContext]] = None
    region: Optional[RegionContext] = None
    refineInstruction: Optional[str] = None

class AiEnrichResponse(BaseModel):
    aiDetails: Optional[dict] = None
    success: bool = True
    error: Optional[str] = None


async def _perform_enrichment(
    content_type: str,
    request: AiEnrichRequest
) -> AiEnrichResponse:
    """Common enrichment logic for all content types."""
    from app.services.ai_enrichment import enrich_content, RegionContext as RegionCtx
    
    try:
        campaign_dict = request.campaign.dict() if request.campaign else None
        world_seed_dict = request.worldSeed.dict() if request.worldSeed else None
        pinned_list = [e.dict() for e in request.pinnedEntries] if request.pinnedEntries else None
        
        region_ctx = None
        if request.region:
            region_ctx = RegionCtx(
                id=request.region.id,
                name=request.region.name,
                biome=request.region.biome,
                danger_level=request.region.dangerLevel,
                tags=request.region.tags
            )
        
        ai_details = await enrich_content(
            content_type=content_type,
            generator_result=request.generatorResult,
            campaign=campaign_dict,
            world_seed=world_seed_dict,
            pinned_entries=pinned_list,
            region=region_ctx,
            refine_instruction=request.refineInstruction
        )
        
        if ai_details:
            return AiEnrichResponse(aiDetails=ai_details, success=True)
        else:
            return AiEnrichResponse(
                aiDetails=None,
                success=False,
                error="AI enrichment returned no content"
            )
            
    except Exception as e:
        print(f"[AI Enrichment] Error: {str(e)}")
        return AiEnrichResponse(
            aiDetails=None,
            success=False,
            error=str(e)
        )


@router.post("/enrich/npc", response_model=AiEnrichResponse)
async def enrich_npc_endpoint(request: AiEnrichRequest):
    """
    Enrich an NPC with AI-generated details based on campaign context.
    Returns structured AiNpcDetails with role, personality, appearance, motivation, etc.
    """
    return await _perform_enrichment("npc", request)


@router.post("/enrich/quest", response_model=AiEnrichResponse)
async def enrich_quest_endpoint(request: AiEnrichRequest):
    """
    Enrich a quest with AI-generated details based on campaign context.
    Returns structured AiQuestDetails with hook, objective, complication, twist, etc.
    """
    return await _perform_enrichment("quest", request)


@router.post("/enrich/encounter", response_model=AiEnrichResponse)
async def enrich_encounter_endpoint(request: AiEnrichRequest):
    """
    Enrich an encounter with AI-generated details based on campaign context.
    Returns structured AiEncounterDetails with situation, stakes, environment, etc.
    """
    return await _perform_enrichment("encounter", request)


@router.post("/enrich/location", response_model=AiEnrichResponse)
async def enrich_location_endpoint(request: AiEnrichRequest):
    """
    Enrich a location with AI-generated details based on campaign context.
    Returns structured AiLocationDetails with overview, sensory details, features, etc.
    """
    return await _perform_enrichment("location", request)


@router.post("/enrich/item", response_model=AiEnrichResponse)
async def enrich_item_endpoint(request: AiEnrichRequest):
    """
    Enrich an item with AI-generated details based on campaign context.
    Returns structured AiItemDetails with origin, appearance, powers, history, etc.
    """
    return await _perform_enrichment("item", request)


@router.post("/enrich/creature", response_model=AiEnrichResponse)
async def enrich_creature_endpoint(request: AiEnrichRequest):
    """
    Enrich a creature with AI-generated details based on campaign context.
    Returns structured AiCreatureDetails with behavior, habitat, tactics, legends, etc.
    """
    return await _perform_enrichment("creature", request)
