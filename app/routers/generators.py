"""
Theme-Aware Generators API Router
Provides 9 new generator tools that flavor output based on Theme/Genre.
All generators are SRD-safe and use the existing TTRPG System selection.
Now with persistence, image generation, and library support.
"""
from fastapi import APIRouter, HTTPException, Depends, Request
from pydantic import BaseModel, Field
from typing import Optional, List
from sqlalchemy.orm import Session
import json
import os

from app.database import get_db
from app.models import (
    NPCWeb, EncounterPack, TownHub, FullQuestOutline, CreatureTemplate,
    D100Table, Faction, MagicShop, DungeonRoom, User,
    Boss, MapSketch, Spell, Calendar, Tavern
)
from app.services.ai import AIService, get_system_display_name
from app.game_config.themes import classify_theme, get_world_mode_context
from app.game_config.game_systems import VALID_SYSTEM_IDS
from app.game_config.theme_enforcement import (
    get_enforcement_prompt,
    get_content_pool,
    get_fallback_creatures,
    get_fallback_environments
)
from app.utils.object_storage import ObjectStorageService, OBJECT_STORAGE_AVAILABLE
from app.services.pdfs import (
    npc_web_pdf, encounter_pack_pdf, town_hub_pdf, full_quest_pdf,
    creature_template_pdf, d100_table_pdf, faction_pdf, magic_shop_pdf, dungeon_room_pdf
)

router = APIRouter(prefix="/api", tags=["generators"])

GENERATED_DIR = "generated"
os.makedirs(GENERATED_DIR, exist_ok=True)

DEFAULT_USER_ID = "default_user"


def ensure_default_user_exists(db: Session) -> str:
    """Ensure the default user exists in the users table, create if needed."""
    user = db.query(User).filter(User.id == DEFAULT_USER_ID).first()
    if not user:
        user = User(id=DEFAULT_USER_ID)
        db.add(user)
        db.commit()
        print(f"[GENERATORS] Created default_user in users table")
    return DEFAULT_USER_ID


def get_user_id(request: Request) -> str:
    """Get user ID from cookie or generate anonymous ID."""
    return request.cookies.get("user_id", "anonymous")


def upload_image_to_storage(local_path: str, storage_prefix: str) -> str:
    """Upload image to object storage if available, otherwise return local path."""
    if not local_path or not os.path.exists(local_path):
        return None
    
    try:
        if OBJECT_STORAGE_AVAILABLE:
            storage = ObjectStorageService()
            storage_key = storage.upload_image(local_path, f"{storage_prefix}/{os.path.basename(local_path)}")
            if storage_key:
                return f"/storage/{storage_key}"
        return f"/generated/{os.path.basename(local_path)}"
    except Exception as e:
        print(f"[GENERATORS] Image upload error: {e}")
        return f"/generated/{os.path.basename(local_path)}"


def upload_pdf_to_storage(local_path: str, storage_prefix: str) -> str:
    """Upload PDF to object storage if available, otherwise return local path."""
    if not local_path or not os.path.exists(local_path):
        return None
    
    try:
        if OBJECT_STORAGE_AVAILABLE:
            storage = ObjectStorageService()
            storage_key = storage.upload_image(local_path, f"{storage_prefix}/{os.path.basename(local_path)}")
            if storage_key:
                return f"/storage/{storage_key}"
        return f"/{local_path}"
    except Exception as e:
        print(f"[GENERATORS] PDF upload error: {e}")
        return f"/{local_path}"


class NPCWebRequest(BaseModel):
    system: str = "DND_5E"
    theme: str = "fantasy"
    focus: Optional[str] = None
    npc_count: int = Field(default=5, ge=3, le=10)
    campaign_id: Optional[str] = None


class NPCWebResponse(BaseModel):
    id: str
    npcs: List[dict]
    relationships: List[dict]
    hooks: List[str]
    image_path: Optional[str] = None
    pdf_path: Optional[str] = None


class EncounterPackRequest(BaseModel):
    system: str = "DND_5E"
    theme: str = "fantasy"
    party_level: int = Field(default=5, ge=1, le=20)
    party_size: int = Field(default=4, ge=1, le=8)
    difficulty: str = "Medium"
    campaign_id: Optional[str] = None


class EncounterPackResponse(BaseModel):
    id: str
    title: str
    encounters: List[dict]
    image_path: Optional[str] = None
    pdf_path: Optional[str] = None


class TownHubRequest(BaseModel):
    system: str = "DND_5E"
    theme: str = "fantasy"
    size: str = "Town"
    special_feature: Optional[str] = None
    campaign_id: Optional[str] = None


class TownHubResponse(BaseModel):
    id: str
    name: str
    settlement_type: str
    description: str
    districts: List[dict]
    locations: List[dict]
    npcs: List[dict]
    problems: List[str]
    rumors: List[str]
    image_path: Optional[str] = None
    pdf_path: Optional[str] = None


class FullQuestRequest(BaseModel):
    system: str = "DND_5E"
    theme: str = "fantasy"
    length: str = "Standard"
    focus: str = "Mixed"
    campaign_id: Optional[str] = None


class FullQuestResponse(BaseModel):
    id: str
    title: str
    hook: str
    act1: dict
    act2: dict
    act3: dict
    locations: List[str]
    npcs: List[dict]
    opponents: List[dict]
    rewards: str
    cliffhanger: str
    image_path: Optional[str] = None
    pdf_path: Optional[str] = None


class CreatureTemplateRequest(BaseModel):
    system: str = "DND_5E"
    theme: str = "fantasy"
    base_concept: str
    template_type: str = "Theme-Warped"
    campaign_id: Optional[str] = None


class CreatureTemplateResponse(BaseModel):
    id: str
    template_name: str
    description: str
    visuals: str
    behaviors: str
    resistances: str
    vulnerabilities: str
    lair_ideas: str
    image_path: Optional[str] = None
    pdf_path: Optional[str] = None


class D100TableRequest(BaseModel):
    system: str = "DND_5E"
    theme: str = "fantasy"
    table_category: str = "Loot"
    campaign_id: Optional[str] = None


class D100TableResponse(BaseModel):
    id: str
    title: str
    entries: List[dict]
    image_path: Optional[str] = None
    pdf_path: Optional[str] = None


class FactionRequest(BaseModel):
    system: str = "DND_5E"
    theme: str = "fantasy"
    scale: str = "Local"
    role: str = "Criminal"
    campaign_id: Optional[str] = None


class FactionResponse(BaseModel):
    id: str
    name: str
    emblem: str
    public_face: str
    hidden_agenda: str
    leadership: str
    internal_conflict: str
    resources: str
    weaknesses: str
    plots: List[str]
    image_path: Optional[str] = None
    pdf_path: Optional[str] = None


class MagicShopRequest(BaseModel):
    system: str = "DND_5E"
    theme: str = "fantasy"
    size: str = "Standard"
    legality: str = "Legal"
    campaign_id: Optional[str] = None


class MagicShopResponse(BaseModel):
    id: str
    name: str
    description: str
    owner: dict
    inventory: List[dict]
    hooks: List[str]
    image_path: Optional[str] = None
    pdf_path: Optional[str] = None


class DungeonRoomRequest(BaseModel):
    system: str = "DND_5E"
    theme: str = "fantasy"
    location_type: str = "Dungeon Room"
    campaign_id: Optional[str] = None


class DungeonRoomResponse(BaseModel):
    id: str
    title: str
    description: str
    features: List[str]
    hazards: str
    inhabitants: str
    secret: str
    hook: str
    image_path: Optional[str] = None
    pdf_path: Optional[str] = None


def build_theme_context(theme: str) -> str:
    """Build a STRICT theme context string for AI prompts with genre enforcement."""
    world_mode = classify_theme(theme)
    ctx = get_world_mode_context(theme)
    content_pool = get_content_pool(theme)
    
    return f"""=== STRICT GENRE ENFORCEMENT ({world_mode.upper()}) ===
CRITICAL: All generated content MUST match this genre. Cross-genre content is FORBIDDEN.

WORLD MODE: {world_mode.upper()}
Setting: {ctx['setting']}
Technology Level: {ctx['tech_level']}
Typical Factions: {', '.join(ctx['factions'][:3])}
Typical NPCs: {', '.join(ctx['npcs'][:4])}
Settlement Types: {', '.join(ctx['settlements'][:4])}
Currency/Trade: {ctx['currency']}

ALLOWED CREATURE/ENEMY TYPES:
{', '.join(content_pool.allowed_creatures[:12])}

FORBIDDEN (NEVER USE):
{', '.join(content_pool.forbidden_creatures[:8])}

ENVIRONMENT TYPES TO USE:
{', '.join(content_pool.allowed_environments[:8])}

TREASURE/LOOT TYPES:
{', '.join(content_pool.treasure_types)}

STRICT RULES:
1. ALL creatures/enemies MUST be from the ALLOWED list or similar genre-appropriate types
2. NEVER include creatures from the FORBIDDEN list
3. ALL locations and environments MUST fit the {world_mode} aesthetic
4. ALL treasure and rewards MUST be genre-appropriate
5. Technology references MUST match: {ctx['tech_level']}
=== END ENFORCEMENT ==="""


@router.post("/npc-web", response_model=NPCWebResponse)
def generate_npc_web(request: NPCWebRequest, req: Request, db: Session = Depends(get_db)):
    """Generate an NPC relationship web with interconnected characters and plot hooks."""
    if request.system not in VALID_SYSTEM_IDS:
        raise HTTPException(status_code=400, detail=f"Invalid system: {request.system}")
    
    user_id = ensure_default_user_exists(db)
    theme_context = build_theme_context(request.theme)
    system_name = get_system_display_name(request.system)
    world_ctx = get_world_mode_context(request.theme)
    
    focus_text = f'Focus on: "{request.focus}"' if request.focus else "Create a diverse network of connected NPCs"
    
    prompt = f"""You are a master Game Master creating an NPC relationship web for {system_name}.

{theme_context}

{focus_text}

Generate EXACTLY {request.npc_count} interconnected NPCs. Return ONLY valid JSON matching this structure:
{{
  "npcs": [
    {{
      "name": "NPC Name",
      "role": "Their role/profession",
      "description": "2-3 sentences describing appearance, personality, motivation"
    }}
  ],
  "relationships": [
    {{
      "from": "NPC Name 1",
      "to": "NPC Name 2",
      "type": "ally/rival/secret/debt/family/business/romantic",
      "description": "Brief description of the relationship"
    }}
  ],
  "hooks": [
    "Plot hook 1 derived from these relationships",
    "Plot hook 2 derived from these relationships",
    "Plot hook 3 derived from these relationships"
  ]
}}

Requirements:
- NPCs should have appropriate roles for the {world_ctx['setting']} setting
- Include at least {request.npc_count + 2} relationships connecting the NPCs
- Each NPC should be connected to at least 2 others
- Hooks should create dramatic tension and adventure opportunities
- Keep all content SRD-safe (no copyrighted names or settings)"""

    ai = AIService()
    result = ai.generate_json_completion(prompt, max_tokens=2000)
    
    try:
        data = json.loads(result)
        npcs = data.get("npcs", [])
        relationships = data.get("relationships", [])
        hooks = data.get("hooks", [])
        title = f"NPC Web: {npcs[0]['name'] if npcs else 'Unknown'} and associates"
    except (json.JSONDecodeError, KeyError, IndexError):
        npcs = [{"name": "Error", "role": "Unknown", "description": "Failed to parse AI response"}]
        relationships = []
        hooks = ["Please try again"]
        title = "NPC Web"
    
    local_image = ai.generate_generator_image(
        "npc_web", title, f"A network of {len(npcs)} interconnected NPCs",
        request.theme, GENERATED_DIR
    )
    final_image = upload_image_to_storage(local_image, "npc_webs") if local_image else None
    
    pdf_data = {
        "title": title,
        "system": request.system,
        "theme": request.theme,
        "npcs": npcs,
        "relationships": relationships,
        "hooks": hooks,
        "image_path": local_image
    }
    local_pdf = npc_web_pdf(pdf_data, GENERATED_DIR)
    final_pdf = upload_pdf_to_storage(local_pdf, "npc_webs") if local_pdf else None
    
    db_item = NPCWeb(
        user_id=user_id,
        campaign_id=request.campaign_id,
        title=title,
        system=request.system,
        genre_theme=request.theme,
        focus=request.focus,
        npcs=json.dumps(npcs),
        relationships=json.dumps(relationships),
        hooks=json.dumps(hooks),
        image_path=final_image,
        pdf_path=final_pdf,
        image_prompt=f"NPC relationship web for {request.theme} setting"
    )
    db.add(db_item)
    db.commit()
    db.refresh(db_item)
    
    return NPCWebResponse(
        id=db_item.id,
        npcs=npcs,
        relationships=relationships,
        hooks=hooks,
        image_path=final_image,
        pdf_path=final_pdf
    )


@router.post("/encounter-pack", response_model=EncounterPackResponse)
def generate_encounter_pack(request: EncounterPackRequest, req: Request, db: Session = Depends(get_db)):
    """Generate a 3-scene encounter pack (combat, social, exploration)."""
    if request.system not in VALID_SYSTEM_IDS:
        raise HTTPException(status_code=400, detail=f"Invalid system: {request.system}")
    
    user_id = ensure_default_user_exists(db)
    theme_context = build_theme_context(request.theme)
    system_name = get_system_display_name(request.system)
    world_ctx = get_world_mode_context(request.theme)
    
    prompt = f"""You are a master Game Master creating a 3-scene encounter pack for {system_name}.

{theme_context}

Party: {request.party_size} characters at level {request.party_level}
Difficulty Target: {request.difficulty}

Generate 3 interconnected encounters. Return ONLY valid JSON matching this structure:
{{
  "title": "Encounter Pack Title",
  "encounters": [
    {{
      "type": "Combat",
      "title": "Encounter title",
      "setup": "How the encounter begins, 2-3 sentences",
      "environment": "Description of the terrain/location",
      "participants": ["List of opponents/creatures - describe without stat blocks"],
      "rewards": "Treasure, information, or other rewards",
      "twist": "Optional complication or surprise"
    }},
    {{
      "type": "Social",
      "title": "Encounter title",
      "setup": "How the encounter begins",
      "environment": "Location description",
      "participants": ["Key NPCs involved"],
      "rewards": "What can be gained",
      "twist": "Hidden agenda or complication"
    }},
    {{
      "type": "Exploration",
      "title": "Encounter title",
      "setup": "What the party discovers",
      "environment": "Environmental features and hazards",
      "participants": ["Any creatures or NPCs present"],
      "rewards": "Discoveries or treasure",
      "twist": "Mystery or danger to uncover"
    }}
  ]
}}

Requirements:
- Combat: Appropriate challenge for level {request.party_level} party ({request.difficulty} difficulty)
- Social: Opportunity for roleplay, negotiation, or deception
- Exploration: Environmental challenges, puzzles, or discoveries
- All encounters should fit {world_ctx['setting']} setting
- Encounters should feel connected (same region/storyline)
- Keep all content SRD-safe

CRITICAL GENRE REMINDERS:
- ALL creatures/participants MUST match the genre in the enforcement block above
- NEVER use creatures from the FORBIDDEN list
- Environments MUST fit the {classify_theme(request.theme)} aesthetic
- Technology and weapons MUST match: {world_ctx['tech_level']}"""

    ai = AIService()
    result = ai.generate_json_completion(prompt, max_tokens=2000)
    
    try:
        data = json.loads(result)
        title = data.get("title", f"Encounter Pack - Level {request.party_level}")
        encounters = data.get("encounters", [])
    except (json.JSONDecodeError, KeyError):
        title = f"Encounter Pack - Level {request.party_level}"
        encounters = []
    
    local_image = ai.generate_generator_image(
        "encounter_pack", title, f"Three encounters for a level {request.party_level} party",
        request.theme, GENERATED_DIR
    )
    final_image = upload_image_to_storage(local_image, "encounter_packs") if local_image else None
    
    pdf_data = {
        "title": title,
        "system": request.system,
        "theme": request.theme,
        "party_level": request.party_level,
        "party_size": request.party_size,
        "difficulty": request.difficulty,
        "encounters": encounters,
        "image_path": local_image
    }
    local_pdf = encounter_pack_pdf(pdf_data, GENERATED_DIR)
    final_pdf = upload_pdf_to_storage(local_pdf, "encounter_packs") if local_pdf else None
    
    db_item = EncounterPack(
        user_id=user_id,
        campaign_id=request.campaign_id,
        title=title,
        system=request.system,
        genre_theme=request.theme,
        party_level=request.party_level,
        party_size=request.party_size,
        difficulty=request.difficulty,
        encounters=json.dumps(encounters),
        image_path=final_image,
        pdf_path=final_pdf,
        image_prompt=f"Encounter pack for {request.theme} setting"
    )
    db.add(db_item)
    db.commit()
    db.refresh(db_item)
    
    return EncounterPackResponse(
        id=db_item.id,
        title=title,
        encounters=encounters,
        image_path=final_image,
        pdf_path=final_pdf
    )


@router.post("/town-hub", response_model=TownHubResponse)
def generate_town_hub(request: TownHubRequest, req: Request, db: Session = Depends(get_db)):
    """Generate a town, settlement, or hub location with NPCs and plot hooks."""
    if request.system not in VALID_SYSTEM_IDS:
        raise HTTPException(status_code=400, detail=f"Invalid system: {request.system}")
    
    user_id = ensure_default_user_exists(db)
    theme_context = build_theme_context(request.theme)
    system_name = get_system_display_name(request.system)
    world_ctx = get_world_mode_context(request.theme)
    
    world_mode = classify_theme(request.theme)
    settlement_types = {
        "Hamlet": {"fantasy": "hamlet", "cyberpunk": "slum block", "space": "outpost", "post_apoc": "camp", "horror": "isolated hamlet", "modern": "small community", "weird": "pocket dimension"},
        "Village": {"fantasy": "village", "cyberpunk": "district", "space": "colony module", "post_apoc": "settlement", "horror": "village", "modern": "neighborhood", "weird": "dream village"},
        "Town": {"fantasy": "town", "cyberpunk": "sector", "space": "station", "post_apoc": "fortified town", "horror": "mist-shrouded town", "modern": "small town", "weird": "folded town"},
        "City": {"fantasy": "city", "cyberpunk": "arcology", "space": "orbital station", "post_apoc": "fortress city", "horror": "ancient city", "modern": "city district", "weird": "impossible city"},
        "Mega-Hub": {"fantasy": "citadel", "cyberpunk": "megaplex", "space": "starport", "post_apoc": "mega-bunker", "horror": "cursed metropolis", "modern": "metropolitan hub", "weird": "reality nexus"}
    }
    
    base_mode = world_mode if world_mode in ["fantasy", "cyberpunk", "space", "post_apoc", "horror", "modern", "weird"] else "fantasy"
    settlement_type = settlement_types.get(request.size, settlement_types["Town"]).get(base_mode, "settlement")
    
    feature_text = f'Special Feature: "{request.special_feature}"' if request.special_feature else ""
    
    prompt = f"""You are a master Game Master creating a {settlement_type} for {system_name}.

{theme_context}

Settlement Size: {request.size}
{feature_text}

Generate a complete {settlement_type}. Return ONLY valid JSON matching this structure:
{{
  "name": "Settlement name",
  "settlement_type": "{settlement_type}",
  "description": "2-3 sentences describing the settlement's appearance and atmosphere",
  "districts": [
    {{"name": "District name", "description": "Brief description"}}
  ],
  "locations": [
    {{"name": "Location name", "type": "tavern/shop/temple/etc", "description": "Brief description"}}
  ],
  "npcs": [
    {{"name": "NPC name", "role": "role/profession", "description": "Brief description and personality"}}
  ],
  "problems": [
    "Current problem or conflict 1",
    "Current problem or conflict 2",
    "Current problem or conflict 3"
  ],
  "rumors": [
    "Rumor or hook 1",
    "Rumor or hook 2",
    "Rumor or hook 3"
  ]
}}

Requirements:
- 2-4 districts appropriate for a {request.size}
- 3-6 notable locations with unique characteristics
- 3-6 memorable NPCs with clear roles
- 3 current problems creating tension
- 3 rumors/hooks for adventure opportunities
- All content must fit {world_ctx['setting']} setting
- Keep all content SRD-safe"""

    ai = AIService()
    result = ai.generate_json_completion(prompt, max_tokens=2500)
    
    try:
        data = json.loads(result)
        name = data.get("name", "Generated Settlement")
        description = data.get("description", "A mysterious place waiting to be explored.")
        districts = data.get("districts", [])
        locations = data.get("locations", [])
        npcs = data.get("npcs", [])
        problems = data.get("problems", ["Something is amiss"])
        rumors = data.get("rumors", ["Strange tales circulate"])
    except (json.JSONDecodeError, KeyError):
        name = "Generated Settlement"
        description = "A mysterious place waiting to be explored."
        districts = []
        locations = []
        npcs = []
        problems = ["Something is amiss"]
        rumors = ["Strange tales circulate"]
    
    local_image = ai.generate_generator_image(
        "town_hub", name, description,
        request.theme, GENERATED_DIR
    )
    final_image = upload_image_to_storage(local_image, "town_hubs") if local_image else None
    
    pdf_data = {
        "name": name,
        "system": request.system,
        "theme": request.theme,
        "settlement_type": settlement_type,
        "description": description,
        "districts": districts,
        "locations": locations,
        "npcs": npcs,
        "problems": problems,
        "rumors": rumors,
        "image_path": local_image
    }
    local_pdf = town_hub_pdf(pdf_data, GENERATED_DIR)
    final_pdf = upload_pdf_to_storage(local_pdf, "town_hubs") if local_pdf else None
    
    db_item = TownHub(
        user_id=user_id,
        campaign_id=request.campaign_id,
        name=name,
        system=request.system,
        genre_theme=request.theme,
        settlement_type=settlement_type,
        size=request.size,
        special_feature=request.special_feature,
        description=description,
        districts=json.dumps(districts),
        locations=json.dumps(locations),
        npcs=json.dumps(npcs),
        problems=json.dumps(problems),
        rumors=json.dumps(rumors),
        image_path=final_image,
        pdf_path=final_pdf,
        image_prompt=f"Settlement in {request.theme} setting"
    )
    db.add(db_item)
    db.commit()
    db.refresh(db_item)
    
    return TownHubResponse(
        id=db_item.id,
        name=name,
        settlement_type=settlement_type,
        description=description,
        districts=districts,
        locations=locations,
        npcs=npcs,
        problems=problems,
        rumors=rumors,
        image_path=final_image,
        pdf_path=final_pdf
    )


@router.post("/full-quest", response_model=FullQuestResponse)
def generate_full_quest(request: FullQuestRequest, req: Request, db: Session = Depends(get_db)):
    """Generate a complete one-session adventure outline."""
    if request.system not in VALID_SYSTEM_IDS:
        raise HTTPException(status_code=400, detail=f"Invalid system: {request.system}")
    
    user_id = ensure_default_user_exists(db)
    theme_context = build_theme_context(request.theme)
    system_name = get_system_display_name(request.system)
    world_ctx = get_world_mode_context(request.theme)
    
    length_guide = {
        "Short": "2-3 hours, streamlined with fewer locations",
        "Standard": "3-4 hours, balanced pacing with good variety",
        "Long": "4-6 hours, epic scope with multiple locations and encounters"
    }
    
    focus_guide = {
        "Combat-heavy": "Focus on tactical encounters and action sequences",
        "Social": "Focus on roleplay, negotiation, and intrigue",
        "Exploration": "Focus on discovery, puzzles, and environmental challenges",
        "Mixed": "Balance of combat, social, and exploration elements"
    }
    
    prompt = f"""You are a master Game Master creating a complete one-session adventure for {system_name}.

{theme_context}

Session Length: {request.length} ({length_guide.get(request.length, length_guide['Standard'])})
Focus: {request.focus} ({focus_guide.get(request.focus, focus_guide['Mixed'])})

Generate a complete adventure outline. Return ONLY valid JSON matching this structure:
{{
  "title": "Adventure title",
  "hook": "The inciting incident that draws the party in",
  "act1": {{
    "summary": "Act 1 overview",
    "first_obstacle": "The initial challenge"
  }},
  "act2": {{
    "summary": "Act 2 overview - complications arise",
    "midpoint_twist": "The revelation or setback that changes everything"
  }},
  "act3": {{
    "summary": "Act 3 overview - climax and resolution",
    "climax": "The final confrontation or challenge"
  }},
  "locations": ["Location 1", "Location 2", "Location 3"],
  "npcs": [
    {{"name": "NPC name", "role": "ally/enemy/neutral", "description": "Brief description"}}
  ],
  "opponents": [
    {{"name": "Opponent name", "type": "creature/organization/force", "description": "Brief description - no stat blocks"}}
  ],
  "rewards": "Treasure, favors, or other rewards the party can earn",
  "cliffhanger": "A hook for the next session or future adventures"
}}

Requirements:
- Adventure should be completable in the specified time frame
- Match the {request.focus} focus with appropriate scene types
- All elements must fit {world_ctx['setting']} setting
- Include moral complexity or interesting choices
- Keep all content SRD-safe (no copyrighted names)"""

    ai = AIService()
    result = ai.generate_json_completion(prompt, max_tokens=2500)
    
    try:
        data = json.loads(result)
        title = data.get("title", "The Adventure Awaits")
        hook = data.get("hook", "An urgent call for help arrives...")
        act1 = data.get("act1", {"summary": "The journey begins", "first_obstacle": "Unknown"})
        act2 = data.get("act2", {"summary": "Complications arise", "midpoint_twist": "A revelation"})
        act3 = data.get("act3", {"summary": "The finale", "climax": "The final battle"})
        locations = data.get("locations", [])
        npcs = data.get("npcs", [])
        opponents = data.get("opponents", [])
        rewards = data.get("rewards", "Glory and treasure")
        cliffhanger = data.get("cliffhanger", "But the danger is not over...")
    except (json.JSONDecodeError, KeyError):
        title = "The Adventure Awaits"
        hook = "An urgent call for help arrives..."
        act1 = {"summary": "The journey begins", "first_obstacle": "Unknown"}
        act2 = {"summary": "Complications arise", "midpoint_twist": "A revelation"}
        act3 = {"summary": "The finale", "climax": "The final battle"}
        locations = []
        npcs = []
        opponents = []
        rewards = "Glory and treasure"
        cliffhanger = "But the danger is not over..."
    
    local_image = ai.generate_generator_image(
        "full_quest", title, hook,
        request.theme, GENERATED_DIR
    )
    final_image = upload_image_to_storage(local_image, "full_quests") if local_image else None
    
    pdf_data = {
        "title": title,
        "system": request.system,
        "theme": request.theme,
        "hook": hook,
        "act1": act1,
        "act2": act2,
        "act3": act3,
        "locations": locations,
        "npcs": npcs,
        "opponents": opponents,
        "rewards": rewards,
        "cliffhanger": cliffhanger,
        "image_path": local_image
    }
    local_pdf = full_quest_pdf(pdf_data, GENERATED_DIR)
    final_pdf = upload_pdf_to_storage(local_pdf, "full_quests") if local_pdf else None
    
    db_item = FullQuestOutline(
        user_id=user_id,
        campaign_id=request.campaign_id,
        title=title,
        system=request.system,
        genre_theme=request.theme,
        length=request.length,
        focus=request.focus,
        hook=hook,
        act1=json.dumps(act1),
        act2=json.dumps(act2),
        act3=json.dumps(act3),
        locations=json.dumps(locations),
        npcs=json.dumps(npcs),
        opponents=json.dumps(opponents),
        rewards=rewards,
        cliffhanger=cliffhanger,
        image_path=final_image,
        pdf_path=final_pdf,
        image_prompt=f"Quest adventure in {request.theme} setting"
    )
    db.add(db_item)
    db.commit()
    db.refresh(db_item)
    
    return FullQuestResponse(
        id=db_item.id,
        title=title,
        hook=hook,
        act1=act1,
        act2=act2,
        act3=act3,
        locations=locations,
        npcs=npcs,
        opponents=opponents,
        rewards=rewards,
        cliffhanger=cliffhanger,
        image_path=final_image,
        pdf_path=final_pdf
    )


@router.post("/creature-template", response_model=CreatureTemplateResponse)
def generate_creature_template(request: CreatureTemplateRequest, req: Request, db: Session = Depends(get_db)):
    """Generate a creature template that can be applied to any base creature."""
    if request.system not in VALID_SYSTEM_IDS:
        raise HTTPException(status_code=400, detail=f"Invalid system: {request.system}")
    
    user_id = ensure_default_user_exists(db)
    theme_context = build_theme_context(request.theme)
    system_name = get_system_display_name(request.system)
    world_mode = classify_theme(request.theme)
    
    template_flavors = {
        "cyberpunk": {"Undead": "cyberzombie", "Construct": "combat drone", "Aberration": "malware entity", "Mutated": "chrome-augmented"},
        "space": {"Undead": "void-touched", "Construct": "synthetic", "Aberration": "xenoform", "Mutated": "radiation-warped"},
        "horror": {"Undead": "revenant", "Construct": "flesh golem", "Aberration": "eldritch spawn", "Mutated": "body horror"},
        "post_apoc": {"Undead": "ghoul", "Construct": "salvage-bot", "Aberration": "wasteland mutant", "Mutated": "irradiated"},
        "weird": {"Undead": "dream-echo", "Construct": "thought-form", "Aberration": "reality glitch", "Mutated": "impossible-angled"},
        "fantasy": {"Undead": "undead", "Construct": "golem", "Aberration": "aberration", "Mutated": "corrupted"}
    }
    
    mode_key = world_mode if world_mode in template_flavors else "fantasy"
    flavor = template_flavors[mode_key].get(request.template_type, request.template_type.lower())
    
    prompt = f"""You are a master Game Master creating a creature template for {system_name}.

{theme_context}

Base Creature Concept: {request.base_concept}
Template Type: {request.template_type} (flavored as: {flavor})

Generate a template that transforms the base creature. Return ONLY valid JSON matching this structure:
{{
  "template_name": "{request.template_type} {request.base_concept}",
  "description": "2-3 sentences describing what this template does to a creature",
  "visuals": "Detailed visual changes when template is applied",
  "behaviors": "How the creature's behavior and intelligence changes",
  "resistances": "SRD-safe resistances and immunities gained (e.g., 'resistance to necrotic damage')",
  "vulnerabilities": "Weaknesses introduced by the template",
  "lair_ideas": "Ideas for a lair or habitat for boss versions"
}}

Requirements:
- Template should be applicable to ANY base creature
- Include 2-3 new abilities or traits
- Resistances/vulnerabilities should use SRD damage types
- Lair ideas should fit the {world_mode} setting
- Keep all content SRD-safe"""

    ai = AIService()
    result = ai.generate_json_completion(prompt, max_tokens=1500)
    
    try:
        data = json.loads(result)
        template_name = data.get("template_name", f"{request.template_type} {request.base_concept}")
        description = data.get("description", "A twisted version of the original creature.")
        visuals = data.get("visuals", "Warped and changed by dark forces.")
        behaviors = data.get("behaviors", "Aggressive and territorial.")
        resistances = data.get("resistances", "Varies by template type")
        vulnerabilities = data.get("vulnerabilities", "Varies by template type")
        lair_ideas = data.get("lair_ideas", "A dark, twisted version of its normal habitat.")
    except (json.JSONDecodeError, KeyError):
        template_name = f"{request.template_type} {request.base_concept}"
        description = "A twisted version of the original creature."
        visuals = "Warped and changed by dark forces."
        behaviors = "Aggressive and territorial."
        resistances = "Varies by template type"
        vulnerabilities = "Varies by template type"
        lair_ideas = "A dark, twisted version of its normal habitat."
    
    local_image = ai.generate_generator_image(
        "creature_template", template_name, description,
        request.theme, GENERATED_DIR
    )
    final_image = upload_image_to_storage(local_image, "creature_templates") if local_image else None
    
    pdf_data = {
        "template_name": template_name,
        "system": request.system,
        "theme": request.theme,
        "base_concept": request.base_concept,
        "template_type": request.template_type,
        "description": description,
        "visuals": visuals,
        "behaviors": behaviors,
        "resistances": resistances,
        "vulnerabilities": vulnerabilities,
        "lair_ideas": lair_ideas,
        "image_path": local_image
    }
    local_pdf = creature_template_pdf(pdf_data, GENERATED_DIR)
    final_pdf = upload_pdf_to_storage(local_pdf, "creature_templates") if local_pdf else None
    
    db_item = CreatureTemplate(
        user_id=user_id,
        campaign_id=request.campaign_id,
        template_name=template_name,
        system=request.system,
        genre_theme=request.theme,
        base_concept=request.base_concept,
        template_type=request.template_type,
        description=description,
        visuals=visuals,
        behaviors=behaviors,
        resistances=resistances,
        vulnerabilities=vulnerabilities,
        lair_ideas=lair_ideas,
        image_path=final_image,
        pdf_path=final_pdf,
        image_prompt=f"Creature template: {template_name}"
    )
    db.add(db_item)
    db.commit()
    db.refresh(db_item)
    
    return CreatureTemplateResponse(
        id=db_item.id,
        template_name=template_name,
        description=description,
        visuals=visuals,
        behaviors=behaviors,
        resistances=resistances,
        vulnerabilities=vulnerabilities,
        lair_ideas=lair_ideas,
        image_path=final_image,
        pdf_path=final_pdf
    )


@router.post("/d100-table", response_model=D100TableResponse)
def generate_d100_table(request: D100TableRequest, req: Request, db: Session = Depends(get_db)):
    """Generate a d100 random table themed to the setting."""
    if request.system not in VALID_SYSTEM_IDS:
        raise HTTPException(status_code=400, detail=f"Invalid system: {request.system}")
    
    user_id = ensure_default_user_exists(db)
    theme_context = build_theme_context(request.theme)
    world_ctx = get_world_mode_context(request.theme)
    
    prompt = f"""You are a master Game Master creating a d100 random table.

{theme_context}

Table Category: {request.table_category}

Generate a complete d100 table with 20 entries (representing ranges 1-5, 6-10, etc.). Return ONLY valid JSON:
{{
  "title": "d100 {request.table_category} Table",
  "entries": [
    {{"roll": "1-5", "text": "Result description"}},
    {{"roll": "6-10", "text": "Result description"}},
    {{"roll": "11-15", "text": "Result description"}},
    {{"roll": "16-20", "text": "Result description"}},
    {{"roll": "21-25", "text": "Result description"}},
    {{"roll": "26-30", "text": "Result description"}},
    {{"roll": "31-35", "text": "Result description"}},
    {{"roll": "36-40", "text": "Result description"}},
    {{"roll": "41-45", "text": "Result description"}},
    {{"roll": "46-50", "text": "Result description"}},
    {{"roll": "51-55", "text": "Result description"}},
    {{"roll": "56-60", "text": "Result description"}},
    {{"roll": "61-65", "text": "Result description"}},
    {{"roll": "66-70", "text": "Result description"}},
    {{"roll": "71-75", "text": "Result description"}},
    {{"roll": "76-80", "text": "Result description"}},
    {{"roll": "81-85", "text": "Result description"}},
    {{"roll": "86-90", "text": "Result description"}},
    {{"roll": "91-95", "text": "Result description"}},
    {{"roll": "96-100", "text": "Result description"}}
  ]
}}

Requirements:
- All entries must fit {world_ctx['setting']} setting
- Range from mundane (low rolls) to extraordinary (high rolls)
- Each entry should be 1-2 sentences, evocative and game-ready
- Mix positive, negative, and neutral outcomes
- Keep all content SRD-safe"""

    ai = AIService()
    result = ai.generate_json_completion(prompt, max_tokens=2500)
    
    try:
        data = json.loads(result)
        title = data.get("title", f"d100 {request.table_category} Table")
        entries = data.get("entries", [])
    except (json.JSONDecodeError, KeyError):
        title = f"d100 {request.table_category} Table"
        entries = []
    
    local_image = ai.generate_generator_image(
        "d100_table", title, f"Random table for {request.table_category}",
        request.theme, GENERATED_DIR
    )
    final_image = upload_image_to_storage(local_image, "d100_tables") if local_image else None
    
    pdf_data = {
        "title": title,
        "system": request.system,
        "theme": request.theme,
        "table_category": request.table_category,
        "entries": entries,
        "image_path": local_image
    }
    local_pdf = d100_table_pdf(pdf_data, GENERATED_DIR)
    final_pdf = upload_pdf_to_storage(local_pdf, "d100_tables") if local_pdf else None
    
    db_item = D100Table(
        user_id=user_id,
        campaign_id=request.campaign_id,
        title=title,
        system=request.system,
        genre_theme=request.theme,
        table_category=request.table_category,
        entries=json.dumps(entries),
        image_path=final_image,
        pdf_path=final_pdf,
        image_prompt=f"d100 table for {request.table_category}"
    )
    db.add(db_item)
    db.commit()
    db.refresh(db_item)
    
    return D100TableResponse(
        id=db_item.id,
        title=title,
        entries=entries,
        image_path=final_image,
        pdf_path=final_pdf
    )


@router.post("/faction", response_model=FactionResponse)
def generate_faction(request: FactionRequest, req: Request, db: Session = Depends(get_db)):
    """Generate a faction with leadership, goals, and plot hooks."""
    if request.system not in VALID_SYSTEM_IDS:
        raise HTTPException(status_code=400, detail=f"Invalid system: {request.system}")
    
    user_id = ensure_default_user_exists(db)
    theme_context = build_theme_context(request.theme)
    world_ctx = get_world_mode_context(request.theme)
    
    prompt = f"""You are a master Game Master creating a faction for a TTRPG.

{theme_context}

Faction Scale: {request.scale}
Faction Role: {request.role}

Generate a complete faction. Return ONLY valid JSON matching this structure:
{{
  "name": "Faction name",
  "emblem": "Description of their symbol/emblem",
  "public_face": "What they claim to be / public reputation",
  "hidden_agenda": "Their secret goals or true nature",
  "leadership": "Description of key leaders",
  "internal_conflict": "Tensions within the organization",
  "resources": "Assets, soldiers, wealth, connections",
  "weaknesses": "Exploitable vulnerabilities",
  "plots": [
    "Active plot or mission 1",
    "Active plot or mission 2",
    "Active plot or mission 3"
  ]
}}

Requirements:
- Faction must fit {world_ctx['setting']} setting
- Include moral complexity (not purely good or evil)
- Plots should create adventure opportunities
- Keep all content SRD-safe"""

    ai = AIService()
    result = ai.generate_json_completion(prompt, max_tokens=1800)
    
    try:
        data = json.loads(result)
        name = data.get("name", "Unknown Faction")
        emblem = data.get("emblem", "A mysterious symbol")
        public_face = data.get("public_face", "Unknown")
        hidden_agenda = data.get("hidden_agenda", "Unknown")
        leadership = data.get("leadership", "Unknown")
        internal_conflict = data.get("internal_conflict", "Unknown")
        resources = data.get("resources", "Unknown")
        weaknesses = data.get("weaknesses", "Unknown")
        plots = data.get("plots", [])
    except (json.JSONDecodeError, KeyError):
        name = "Unknown Faction"
        emblem = "A mysterious symbol"
        public_face = "Unknown"
        hidden_agenda = "Unknown"
        leadership = "Unknown"
        internal_conflict = "Unknown"
        resources = "Unknown"
        weaknesses = "Unknown"
        plots = []
    
    local_image = ai.generate_generator_image(
        "faction", name, public_face,
        request.theme, GENERATED_DIR
    )
    final_image = upload_image_to_storage(local_image, "factions") if local_image else None
    
    pdf_data = {
        "name": name,
        "system": request.system,
        "theme": request.theme,
        "emblem": emblem,
        "public_face": public_face,
        "hidden_agenda": hidden_agenda,
        "leadership": leadership,
        "internal_conflict": internal_conflict,
        "resources": resources,
        "weaknesses": weaknesses,
        "plots": plots,
        "image_path": local_image
    }
    local_pdf = faction_pdf(pdf_data, GENERATED_DIR)
    final_pdf = upload_pdf_to_storage(local_pdf, "factions") if local_pdf else None
    
    db_item = Faction(
        user_id=user_id,
        campaign_id=request.campaign_id,
        name=name,
        system=request.system,
        genre_theme=request.theme,
        scale=request.scale,
        role=request.role,
        emblem=emblem,
        public_face=public_face,
        hidden_agenda=hidden_agenda,
        leadership=leadership,
        internal_conflict=internal_conflict,
        resources=resources,
        weaknesses=weaknesses,
        plots=json.dumps(plots),
        image_path=final_image,
        pdf_path=final_pdf,
        image_prompt=f"Faction: {name}"
    )
    db.add(db_item)
    db.commit()
    db.refresh(db_item)
    
    return FactionResponse(
        id=db_item.id,
        name=name,
        emblem=emblem,
        public_face=public_face,
        hidden_agenda=hidden_agenda,
        leadership=leadership,
        internal_conflict=internal_conflict,
        resources=resources,
        weaknesses=weaknesses,
        plots=plots,
        image_path=final_image,
        pdf_path=final_pdf
    )


@router.post("/magic-shop", response_model=MagicShopResponse)
def generate_magic_shop(request: MagicShopRequest, req: Request, db: Session = Depends(get_db)):
    """Generate a magic/gear shop with inventory and plot hooks."""
    if request.system not in VALID_SYSTEM_IDS:
        raise HTTPException(status_code=400, detail=f"Invalid system: {request.system}")
    
    user_id = ensure_default_user_exists(db)
    theme_context = build_theme_context(request.theme)
    world_ctx = get_world_mode_context(request.theme)
    
    item_counts = {"Small": "6-8", "Standard": "10-14", "Major": "15-20"}
    
    prompt = f"""You are a master Game Master creating a magic/gear shop for a TTRPG.

{theme_context}

Shop Size: {request.size} ({item_counts.get(request.size, '10-14')} items)
Legality: {request.legality}

Generate a complete shop. Return ONLY valid JSON matching this structure:
{{
  "name": "Shop name",
  "description": "2-3 sentences describing the shop's appearance and atmosphere",
  "owner": {{
    "name": "Owner name",
    "description": "Brief description of appearance and personality",
    "quirks": "Memorable quirks or habits"
  }},
  "inventory": [
    {{"name": "Item name", "type": "Weapon/Armor/Consumable/etc", "rarity": "Common/Uncommon/Rare/etc", "price_hint": "approximate price"}},
    ...
  ],
  "hooks": [
    "Plot hook involving the shop or owner",
    "Plot hook involving a mysterious item",
    "Plot hook involving a customer or rival"
  ]
}}

Requirements:
- Shop must fit {world_ctx['setting']} setting
- Include {item_counts.get(request.size, '10-14')} items in inventory
- Items should range from mundane to rare (with rarity distribution)
- Hooks should create adventure opportunities
- Keep all content SRD-safe (generic item names, not copyrighted)"""

    ai = AIService()
    result = ai.generate_json_completion(prompt, max_tokens=2500)
    print(f"[MAGIC_SHOP] Raw AI response: {result[:500] if result else 'None'}...")
    
    try:
        data = json.loads(result) if result else {}
        name = data.get("name", "Mysterious Shop")
        description = data.get("description", "A shop filled with wonders.")
        owner = data.get("owner", {"name": "Unknown", "description": "A mysterious figure", "quirks": "None apparent"})
        inventory = data.get("inventory", [])
        hooks = data.get("hooks", [])
        print(f"[MAGIC_SHOP] Parsed data - Name: {name}, Inventory items: {len(inventory)}, Hooks: {len(hooks)}")
    except (json.JSONDecodeError, KeyError) as e:
        print(f"[MAGIC_SHOP] JSON parse error: {e}")
        name = "Mysterious Shop"
        description = "A shop filled with wonders."
        owner = {"name": "Unknown", "description": "A mysterious figure", "quirks": "None apparent"}
        inventory = []
        hooks = []
    
    local_image = ai.generate_generator_image(
        "magic_shop", name, description,
        request.theme, GENERATED_DIR
    )
    final_image = upload_image_to_storage(local_image, "magic_shops") if local_image else None
    
    pdf_data = {
        "name": name,
        "system": request.system,
        "theme": request.theme,
        "description": description,
        "owner": owner,
        "inventory": inventory,
        "hooks": hooks,
        "image_path": local_image
    }
    local_pdf = magic_shop_pdf(pdf_data, GENERATED_DIR)
    final_pdf = upload_pdf_to_storage(local_pdf, "magic_shops") if local_pdf else None
    
    db_item = MagicShop(
        user_id=user_id,
        campaign_id=request.campaign_id,
        name=name,
        system=request.system,
        genre_theme=request.theme,
        size=request.size,
        legality=request.legality,
        description=description,
        owner_data=json.dumps(owner),
        inventory=json.dumps(inventory),
        hooks=json.dumps(hooks),
        image_path=final_image,
        pdf_path=final_pdf,
        image_prompt=f"Magic shop: {name}"
    )
    db.add(db_item)
    db.commit()
    db.refresh(db_item)
    
    return MagicShopResponse(
        id=db_item.id,
        name=name,
        description=description,
        owner=owner,
        inventory=inventory,
        hooks=hooks,
        image_path=final_image,
        pdf_path=final_pdf
    )


@router.post("/dungeon-room", response_model=DungeonRoomResponse)
def generate_dungeon_room(request: DungeonRoomRequest, req: Request, db: Session = Depends(get_db)):
    """Generate a single dungeon room or location with details."""
    if request.system not in VALID_SYSTEM_IDS:
        raise HTTPException(status_code=400, detail=f"Invalid system: {request.system}")
    
    user_id = ensure_default_user_exists(db)
    theme_context = build_theme_context(request.theme)
    world_ctx = get_world_mode_context(request.theme)
    
    prompt = f"""You are a master Game Master creating a {request.location_type} for a TTRPG.

{theme_context}

Location Type: {request.location_type}

Generate a detailed location. Return ONLY valid JSON matching this structure:
{{
  "title": "Location title/name",
  "description": "2-3 sentences describing the location's appearance and atmosphere",
  "features": [
    "Notable feature 1",
    "Notable feature 2",
    "Notable feature 3"
  ],
  "hazards": "Environmental hazards, traps, or dangers",
  "inhabitants": "Creatures or NPCs present (describe without stat blocks)",
  "secret": "A hidden element, secret door, or mystery",
  "hook": "An adventure hook derived from this location"
}}

Requirements:
- Location must fit {world_ctx['setting']} setting
- Include 3-5 notable features that can be interacted with
- Hazards should be appropriate for exploration gameplay
- Secret should reward thorough investigation
- Keep all content SRD-safe"""

    ai = AIService()
    result = ai.generate_json_completion(prompt, max_tokens=1500)
    
    try:
        data = json.loads(result)
        title = data.get("title", "Unknown Location")
        description = data.get("description", "A mysterious place.")
        features = data.get("features", [])
        hazards = data.get("hazards", "None apparent")
        inhabitants = data.get("inhabitants", "Empty")
        secret = data.get("secret", "None discovered")
        hook = data.get("hook", "Further exploration needed")
    except (json.JSONDecodeError, KeyError):
        title = "Unknown Location"
        description = "A mysterious place."
        features = []
        hazards = "None apparent"
        inhabitants = "Empty"
        secret = "None discovered"
        hook = "Further exploration needed"
    
    local_image = ai.generate_generator_image(
        "dungeon_room", title, description,
        request.theme, GENERATED_DIR
    )
    final_image = upload_image_to_storage(local_image, "dungeon_rooms") if local_image else None
    
    pdf_data = {
        "title": title,
        "system": request.system,
        "theme": request.theme,
        "description": description,
        "features": features,
        "hazards": hazards,
        "inhabitants": inhabitants,
        "secret": secret,
        "hook": hook,
        "image_path": local_image
    }
    local_pdf = dungeon_room_pdf(pdf_data, GENERATED_DIR)
    final_pdf = upload_pdf_to_storage(local_pdf, "dungeon_rooms") if local_pdf else None
    
    db_item = DungeonRoom(
        user_id=user_id,
        campaign_id=request.campaign_id,
        title=title,
        system=request.system,
        genre_theme=request.theme,
        location_type=request.location_type,
        description=description,
        features=json.dumps(features),
        hazards=hazards,
        inhabitants=inhabitants,
        secret=secret,
        hook=hook,
        image_path=final_image,
        pdf_path=final_pdf,
        image_prompt=f"Dungeon room: {title}"
    )
    db.add(db_item)
    db.commit()
    db.refresh(db_item)
    
    return DungeonRoomResponse(
        id=db_item.id,
        title=title,
        description=description,
        features=features,
        hazards=hazards,
        inhabitants=inhabitants,
        secret=secret,
        hook=hook,
        image_path=final_image,
        pdf_path=final_pdf
    )


# ===== GALLERY ENDPOINTS =====

@router.get("/npc-webs")
def list_npc_webs(req: Request, system: str = None, db: Session = Depends(get_db)):
    """List all saved NPC webs for the user."""
    user_id = ensure_default_user_exists(db)
    query = db.query(NPCWeb).filter(NPCWeb.user_id == user_id)
    if system:
        query = query.filter(NPCWeb.system == system)
    items = query.order_by(NPCWeb.created_at.desc()).all()
    return [{"id": i.id, "title": i.title, "system": i.system, "genre_theme": i.genre_theme, 
             "image_path": i.image_path, "created_at": i.created_at.isoformat()} for i in items]


@router.get("/npc-webs/{item_id}")
def get_npc_web(item_id: str, db: Session = Depends(get_db)):
    """Get a specific NPC web by ID."""
    item = db.query(NPCWeb).filter(NPCWeb.id == item_id).first()
    if not item:
        raise HTTPException(status_code=404, detail="NPC Web not found")
    return {
        "id": item.id, "title": item.title, "system": item.system, "genre_theme": item.genre_theme,
        "focus": item.focus, "npcs": json.loads(item.npcs), "relationships": json.loads(item.relationships),
        "hooks": json.loads(item.hooks), "image_path": item.image_path, "created_at": item.created_at.isoformat()
    }


@router.get("/encounter-packs")
def list_encounter_packs(req: Request, system: str = None, db: Session = Depends(get_db)):
    """List all saved encounter packs for the user."""
    user_id = ensure_default_user_exists(db)
    query = db.query(EncounterPack).filter(EncounterPack.user_id == user_id)
    if system:
        query = query.filter(EncounterPack.system == system)
    items = query.order_by(EncounterPack.created_at.desc()).all()
    return [{"id": i.id, "title": i.title, "system": i.system, "genre_theme": i.genre_theme,
             "party_level": i.party_level, "image_path": i.image_path, "created_at": i.created_at.isoformat()} for i in items]


@router.get("/encounter-packs/{item_id}")
def get_encounter_pack(item_id: str, db: Session = Depends(get_db)):
    """Get a specific encounter pack by ID."""
    item = db.query(EncounterPack).filter(EncounterPack.id == item_id).first()
    if not item:
        raise HTTPException(status_code=404, detail="Encounter Pack not found")
    return {
        "id": item.id, "title": item.title, "system": item.system, "genre_theme": item.genre_theme,
        "party_level": item.party_level, "party_size": item.party_size, "difficulty": item.difficulty,
        "encounters": json.loads(item.encounters), "image_path": item.image_path, "created_at": item.created_at.isoformat()
    }


@router.get("/town-hubs")
def list_town_hubs(req: Request, system: str = None, db: Session = Depends(get_db)):
    """List all saved settlements for the user."""
    user_id = ensure_default_user_exists(db)
    query = db.query(TownHub).filter(TownHub.user_id == user_id)
    if system:
        query = query.filter(TownHub.system == system)
    items = query.order_by(TownHub.created_at.desc()).all()
    return [{"id": i.id, "name": i.name, "system": i.system, "genre_theme": i.genre_theme,
             "size": i.size, "image_path": i.image_path, "created_at": i.created_at.isoformat()} for i in items]


@router.get("/town-hubs/{item_id}")
def get_town_hub(item_id: str, db: Session = Depends(get_db)):
    """Get a specific settlement by ID."""
    item = db.query(TownHub).filter(TownHub.id == item_id).first()
    if not item:
        raise HTTPException(status_code=404, detail="Settlement not found")
    return {
        "id": item.id, "name": item.name, "system": item.system, "genre_theme": item.genre_theme,
        "settlement_type": item.settlement_type, "size": item.size, "description": item.description,
        "districts": json.loads(item.districts), "locations": json.loads(item.locations),
        "npcs": json.loads(item.npcs), "problems": json.loads(item.problems), "rumors": json.loads(item.rumors),
        "image_path": item.image_path, "created_at": item.created_at.isoformat()
    }


@router.get("/full-quests")
def list_full_quests(req: Request, system: str = None, db: Session = Depends(get_db)):
    """List all saved adventure outlines for the user."""
    user_id = ensure_default_user_exists(db)
    query = db.query(FullQuestOutline).filter(FullQuestOutline.user_id == user_id)
    if system:
        query = query.filter(FullQuestOutline.system == system)
    items = query.order_by(FullQuestOutline.created_at.desc()).all()
    return [{"id": i.id, "title": i.title, "system": i.system, "genre_theme": i.genre_theme,
             "length": i.length, "image_path": i.image_path, "created_at": i.created_at.isoformat()} for i in items]


@router.get("/full-quests/{item_id}")
def get_full_quest(item_id: str, db: Session = Depends(get_db)):
    """Get a specific adventure outline by ID."""
    item = db.query(FullQuestOutline).filter(FullQuestOutline.id == item_id).first()
    if not item:
        raise HTTPException(status_code=404, detail="Adventure not found")
    return {
        "id": item.id, "title": item.title, "system": item.system, "genre_theme": item.genre_theme,
        "length": item.length, "focus": item.focus, "hook": item.hook,
        "act1": json.loads(item.act1), "act2": json.loads(item.act2), "act3": json.loads(item.act3),
        "locations": json.loads(item.locations) if item.locations else [],
        "npcs": json.loads(item.npcs), "opponents": json.loads(item.opponents),
        "rewards": item.rewards, "cliffhanger": item.cliffhanger,
        "image_path": item.image_path, "created_at": item.created_at.isoformat()
    }


@router.get("/creature-templates")
def list_creature_templates(req: Request, system: str = None, db: Session = Depends(get_db)):
    """List all saved creature templates for the user."""
    user_id = ensure_default_user_exists(db)
    query = db.query(CreatureTemplate).filter(CreatureTemplate.user_id == user_id)
    if system:
        query = query.filter(CreatureTemplate.system == system)
    items = query.order_by(CreatureTemplate.created_at.desc()).all()
    return [{"id": i.id, "template_name": i.template_name, "system": i.system, "genre_theme": i.genre_theme,
             "template_type": i.template_type, "image_path": i.image_path, "created_at": i.created_at.isoformat()} for i in items]


@router.get("/creature-templates/{item_id}")
def get_creature_template(item_id: str, db: Session = Depends(get_db)):
    """Get a specific creature template by ID."""
    item = db.query(CreatureTemplate).filter(CreatureTemplate.id == item_id).first()
    if not item:
        raise HTTPException(status_code=404, detail="Creature Template not found")
    return {
        "id": item.id, "template_name": item.template_name, "system": item.system, "genre_theme": item.genre_theme,
        "base_concept": item.base_concept, "template_type": item.template_type, "description": item.description,
        "visuals": item.visuals, "behaviors": item.behaviors, "resistances": item.resistances,
        "vulnerabilities": item.vulnerabilities, "lair_ideas": item.lair_ideas,
        "image_path": item.image_path, "created_at": item.created_at.isoformat()
    }


@router.get("/d100-tables")
def list_d100_tables(req: Request, system: str = None, db: Session = Depends(get_db)):
    """List all saved d100 tables for the user."""
    user_id = ensure_default_user_exists(db)
    query = db.query(D100Table).filter(D100Table.user_id == user_id)
    if system:
        query = query.filter(D100Table.system == system)
    items = query.order_by(D100Table.created_at.desc()).all()
    return [{"id": i.id, "title": i.title, "system": i.system, "genre_theme": i.genre_theme,
             "table_category": i.table_category, "image_path": i.image_path, "created_at": i.created_at.isoformat()} for i in items]


@router.get("/d100-tables/{item_id}")
def get_d100_table(item_id: str, db: Session = Depends(get_db)):
    """Get a specific d100 table by ID."""
    item = db.query(D100Table).filter(D100Table.id == item_id).first()
    if not item:
        raise HTTPException(status_code=404, detail="d100 Table not found")
    return {
        "id": item.id, "title": item.title, "system": item.system, "genre_theme": item.genre_theme,
        "table_category": item.table_category, "entries": json.loads(item.entries),
        "image_path": item.image_path, "created_at": item.created_at.isoformat()
    }


@router.get("/factions")
def list_factions(req: Request, system: str = None, db: Session = Depends(get_db)):
    """List all saved factions for the user."""
    user_id = ensure_default_user_exists(db)
    query = db.query(Faction).filter(Faction.user_id == user_id)
    if system:
        query = query.filter(Faction.system == system)
    items = query.order_by(Faction.created_at.desc()).all()
    return [{"id": i.id, "name": i.name, "system": i.system, "genre_theme": i.genre_theme,
             "scale": i.scale, "role": i.role, "image_path": i.image_path, "created_at": i.created_at.isoformat()} for i in items]


@router.get("/factions/{item_id}")
def get_faction(item_id: str, db: Session = Depends(get_db)):
    """Get a specific faction by ID."""
    item = db.query(Faction).filter(Faction.id == item_id).first()
    if not item:
        raise HTTPException(status_code=404, detail="Faction not found")
    return {
        "id": item.id, "name": item.name, "system": item.system, "genre_theme": item.genre_theme,
        "scale": item.scale, "role": item.role, "emblem": item.emblem, "public_face": item.public_face,
        "hidden_agenda": item.hidden_agenda, "leadership": item.leadership, "internal_conflict": item.internal_conflict,
        "resources": item.resources, "weaknesses": item.weaknesses, "plots": json.loads(item.plots),
        "image_path": item.image_path, "created_at": item.created_at.isoformat()
    }


@router.get("/magic-shops")
def list_magic_shops(req: Request, system: str = None, db: Session = Depends(get_db)):
    """List all saved magic shops for the user."""
    user_id = ensure_default_user_exists(db)
    query = db.query(MagicShop).filter(MagicShop.user_id == user_id)
    if system:
        query = query.filter(MagicShop.system == system)
    items = query.order_by(MagicShop.created_at.desc()).all()
    return [{"id": i.id, "name": i.name, "system": i.system, "genre_theme": i.genre_theme,
             "size": i.size, "legality": i.legality, "image_path": i.image_path, "created_at": i.created_at.isoformat()} for i in items]


@router.get("/magic-shops/{item_id}")
def get_magic_shop(item_id: str, db: Session = Depends(get_db)):
    """Get a specific magic shop by ID."""
    item = db.query(MagicShop).filter(MagicShop.id == item_id).first()
    if not item:
        raise HTTPException(status_code=404, detail="Magic Shop not found")
    return {
        "id": item.id, "name": item.name, "system": item.system, "genre_theme": item.genre_theme,
        "size": item.size, "legality": item.legality, "description": item.description,
        "owner": json.loads(item.owner_data), "inventory": json.loads(item.inventory), "hooks": json.loads(item.hooks),
        "image_path": item.image_path, "created_at": item.created_at.isoformat()
    }


@router.get("/dungeon-rooms")
def list_dungeon_rooms(req: Request, system: str = None, db: Session = Depends(get_db)):
    """List all saved dungeon rooms for the user."""
    user_id = ensure_default_user_exists(db)
    query = db.query(DungeonRoom).filter(DungeonRoom.user_id == user_id)
    if system:
        query = query.filter(DungeonRoom.system == system)
    items = query.order_by(DungeonRoom.created_at.desc()).all()
    return [{"id": i.id, "title": i.title, "system": i.system, "genre_theme": i.genre_theme,
             "location_type": i.location_type, "image_path": i.image_path, "created_at": i.created_at.isoformat()} for i in items]


@router.get("/dungeon-rooms/{item_id}")
def get_dungeon_room(item_id: str, db: Session = Depends(get_db)):
    """Get a specific dungeon room by ID."""
    item = db.query(DungeonRoom).filter(DungeonRoom.id == item_id).first()
    if not item:
        raise HTTPException(status_code=404, detail="Dungeon Room not found")
    return {
        "id": item.id, "title": item.title, "system": item.system, "genre_theme": item.genre_theme,
        "location_type": item.location_type, "description": item.description, "features": json.loads(item.features),
        "hazards": item.hazards, "inhabitants": item.inhabitants, "secret": item.secret, "hook": item.hook,
        "image_path": item.image_path, "created_at": item.created_at.isoformat()
    }


# ===== TIER 3 + 4 GENERATORS =====

class BossRequest(BaseModel):
    system: str = "DND_5E"
    theme: str = "fantasy"
    boss_role: str = "warlord"
    party_level: int = Field(default=5, ge=1, le=20)
    tone: str = "standard"
    campaign_id: Optional[str] = None


class BossResponse(BaseModel):
    id: str
    name: str
    title: str
    theme_notes: str
    lair: dict
    phases: List[dict]
    minions: List[dict]
    weaknesses: List[str]
    story_hooks: List[str]
    image_path: Optional[str] = None
    pdf_path: Optional[str] = None


class MapSketchRequest(BaseModel):
    system: str = "DND_5E"
    theme: str = "fantasy"
    map_type: str = "dungeon"
    complexity: str = "medium"
    campaign_id: Optional[str] = None


class MapSketchResponse(BaseModel):
    id: str
    title: str
    overview: str
    ascii_diagram: str
    nodes: List[dict]
    image_path: Optional[str] = None
    pdf_path: Optional[str] = None


class SpellRequest(BaseModel):
    system: str = "DND_5E"
    theme: str = "fantasy"
    school: str = "attack"
    tier: str = "mid"
    concept: Optional[str] = None
    campaign_id: Optional[str] = None


class SpellResponse(BaseModel):
    id: str
    name: str
    level_hint: str
    school_description: str
    casting_details: dict
    effect: str
    flavor: str
    upgrade_notes: str
    image_path: Optional[str] = None
    pdf_path: Optional[str] = None


class CalendarRequest(BaseModel):
    system: str = "DND_5E"
    theme: str = "fantasy"
    scope: str = "local"
    span: str = "month"
    campaign_id: Optional[str] = None


class CalendarResponse(BaseModel):
    id: str
    calendar_name: str
    timeframe_label: str
    structure_notes: str
    events: List[dict]
    long_term_threads: List[str]
    image_path: Optional[str] = None
    pdf_path: Optional[str] = None


class TavernRequest(BaseModel):
    system: str = "DND_5E"
    theme: str = "fantasy"
    tavern_type: str = "tavern"
    reputation: str = "friendly"
    campaign_id: Optional[str] = None


class TavernResponse(BaseModel):
    id: str
    name: str
    establishment_type: str
    exterior: str
    interior: str
    staff: List[dict]
    regulars: List[dict]
    menu: dict
    events: List[str]
    adventure_hooks: List[str]
    image_path: Optional[str] = None
    pdf_path: Optional[str] = None


def get_boss_theme_flavor(theme_class: str) -> str:
    """Get boss flavor text based on theme classification."""
    flavors = {
        "fantasy": "dragons, liches, demon lords, warlords, vampire lords, ancient evils",
        "horror": "eldritch entities, serial killers, nightmare spirits, possessed horrors, cosmic abominations",
        "modern": "crime bosses, occult masterminds, corporate overlords, corrupt officials",
        "urban_fantasy": "vampire elders, werewolf alphas, fae lords, occult crime lords",
        "cyberpunk": "megacorp executives, rogue AIs, chrome warlords, netrunner legends, gang bosses",
        "space": "alien overlords, rogue admirals, station AIs, hive minds, pirate kings",
        "robots_ai": "machine overlords, rogue swarms, corrupted networks, singularity entities",
        "post_apoc": "warlords, mutant queens, bunker AIs, raider kings, cult leaders",
        "weird": "reality-breaking entities, dream lords, paradox beings, pattern disruptors"
    }
    return flavors.get(theme_class, flavors["fantasy"])


@router.post("/boss", response_model=BossResponse)
def generate_boss(request: BossRequest, db: Session = Depends(get_db)):
    """Generate a multi-phase boss encounter with lair, minions, and mechanics."""
    if request.system not in VALID_SYSTEM_IDS:
        raise HTTPException(status_code=400, detail=f"Invalid system: {request.system}")
    
    user_id = ensure_default_user_exists(db)
    theme_class = classify_theme(request.theme)
    theme_context = build_theme_context(request.theme)
    world_ctx = get_world_mode_context(request.theme)
    boss_flavor = get_boss_theme_flavor(theme_class)
    
    role_descriptions = {
        "warlord": "a military leader who commands troops and uses tactical abilities",
        "sorcerer": "a powerful spellcaster with devastating magical abilities",
        "monster": "a monstrous creature of pure terror and destruction",
        "trickster": "a cunning mastermind who uses deception and traps",
        "machine": "a mechanical construct with technological powers",
        "other": "a unique threat that defies categorization"
    }
    role_desc = role_descriptions.get(request.boss_role, role_descriptions["other"])
    
    tone_notes = {
        "standard": "balanced challenge with varied mechanics",
        "brutal": "extremely deadly with punishing abilities",
        "puzzle": "mechanics requiring clever solutions, weak to specific tactics",
        "cinematic": "dramatic phases with story-driven transformations"
    }
    tone_guidance = tone_notes.get(request.tone, tone_notes["standard"])
    
    prompt = f"""You are a master Game Master designing a memorable boss encounter.

{theme_context}

Boss Role: {request.boss_role} - {role_desc}
Party Level: {request.party_level}
Tone: {request.tone} - {tone_guidance}
Boss Types for this theme: {boss_flavor}

Generate a multi-phase boss. Return ONLY valid JSON:
{{
  "name": "Boss's name",
  "title": "Epithet or title (e.g., 'The Undying King')",
  "theme_notes": "How this boss fits the {world_ctx['setting']} setting",
  "lair": {{
    "description": "2-3 sentences describing the boss's lair",
    "hazards": ["Environmental hazard 1", "Environmental hazard 2"],
    "features": ["Interactive feature 1", "Interactive feature 2", "Interactive feature 3"]
  }},
  "phases": [
    {{
      "name": "Phase 1: Initial Form",
      "description": "Boss behavior and appearance",
      "tactics": "Combat tactics used",
      "abilities": "SRD-safe mechanical abilities"
    }},
    {{
      "name": "Phase 2: Transformed/Enraged",
      "description": "How the boss changes",
      "tactics": "Changed tactics",
      "abilities": "New or enhanced abilities"
    }}
  ],
  "minions": [
    {{"concept": "Minion type description", "role": "Combat role"}},
    {{"concept": "Another minion type", "role": "Combat role"}}
  ],
  "weaknesses": ["Tactical weakness 1", "Tactical weakness 2"],
  "story_hooks": ["Plot hook 1", "Plot hook 2", "Plot hook 3"]
}}

Requirements:
- Boss must be appropriate for party level {request.party_level}
- Include 2-3 distinct combat phases
- Lair should have interactive elements
- Weaknesses should reward clever play
- All content must be SRD-safe and generic (no copyrighted names)"""

    ai = AIService()
    result = ai.generate_json_completion(prompt, max_tokens=2000)
    
    try:
        data = json.loads(result)
        name = data.get("name", "Unknown Boss")
        title = data.get("title", "The Terrible")
        theme_notes = data.get("theme_notes", "")
        lair = data.get("lair", {"description": "A dark place", "hazards": [], "features": []})
        phases = data.get("phases", [])
        minions = data.get("minions", [])
        weaknesses = data.get("weaknesses", [])
        story_hooks = data.get("story_hooks", [])
    except (json.JSONDecodeError, KeyError):
        name = "Unknown Boss"
        title = "The Terrible"
        theme_notes = ""
        lair = {"description": "A dark place", "hazards": [], "features": []}
        phases = []
        minions = []
        weaknesses = []
        story_hooks = []
    
    local_image = ai.generate_generator_image(
        "boss", f"{name}, {title}", lair.get("description", ""),
        request.theme, GENERATED_DIR
    )
    final_image = upload_image_to_storage(local_image, "bosses") if local_image else None
    
    db_item = Boss(
        user_id=user_id,
        campaign_id=request.campaign_id,
        name=name,
        title=title,
        system=request.system,
        genre_theme=request.theme,
        boss_role=request.boss_role,
        party_level=request.party_level,
        tone=request.tone,
        theme_notes=theme_notes,
        lair=json.dumps(lair),
        phases=json.dumps(phases),
        minions=json.dumps(minions),
        weaknesses=json.dumps(weaknesses),
        story_hooks=json.dumps(story_hooks),
        image_path=final_image,
        image_prompt=f"Boss creature: {name}, {title}"
    )
    db.add(db_item)
    db.commit()
    db.refresh(db_item)
    
    return BossResponse(
        id=db_item.id,
        name=name,
        title=title,
        theme_notes=theme_notes,
        lair=lair,
        phases=phases,
        minions=minions,
        weaknesses=weaknesses,
        story_hooks=story_hooks,
        image_path=final_image
    )


@router.post("/map-sketch", response_model=MapSketchResponse)
def generate_map_sketch(request: MapSketchRequest, db: Session = Depends(get_db)):
    """Generate a text-only adventure map sketch with nodes and connections."""
    if request.system not in VALID_SYSTEM_IDS:
        raise HTTPException(status_code=400, detail=f"Invalid system: {request.system}")
    
    user_id = ensure_default_user_exists(db)
    theme_context = build_theme_context(request.theme)
    world_ctx = get_world_mode_context(request.theme)
    
    node_counts = {"small": "4-6", "medium": "7-10", "large": "11-15"}
    node_range = node_counts.get(request.complexity, "7-10")
    
    map_type_descs = {
        "dungeon": "an underground dungeon or lair with rooms and corridors",
        "wilderness": "an outdoor region with natural features and paths",
        "city": "an urban district or city section with buildings and streets",
        "station": "a ship, space station, or facility with compartments",
        "weird": "a surreal or impossible space that defies normal geometry"
    }
    map_desc = map_type_descs.get(request.map_type, map_type_descs["dungeon"])
    
    prompt = f"""You are a Game Master creating a map sketch for adventure planning.

{theme_context}

Map Type: {request.map_type} - {map_desc}
Complexity: {request.complexity} ({node_range} locations)

Generate a text-based map. Return ONLY valid JSON:
{{
  "title": "Name of this map/location",
  "overview": "2-3 sentences describing the overall area",
  "ascii_diagram": "Simple ASCII diagram showing node connections (use letters A-O for nodes, lines for connections)",
  "nodes": [
    {{"label": "A", "name": "Entry Point", "description": "Brief description", "connections": ["B", "C"]}},
    {{"label": "B", "name": "Location Name", "description": "Brief description", "connections": ["A", "D"]}},
    ...
  ]
}}

ASCII Diagram Example (keep simple, 10-15 lines max):
```
     [A]---[B]---[C]
      |         / 
     [D]---[E]
      |
     [F]
```

Requirements:
- Include exactly {node_range} nodes
- Every node must connect to at least one other
- ASCII diagram should be compact and readable
- Nodes should fit the {world_ctx['setting']} setting
- Include varied location types appropriate to map type
- All content must be SRD-safe"""

    ai = AIService()
    result = ai.generate_json_completion(prompt, max_tokens=2000)
    
    try:
        data = json.loads(result)
        title = data.get("title", "Unknown Map")
        overview = data.get("overview", "An unexplored area.")
        ascii_diagram = data.get("ascii_diagram", "")
        nodes = data.get("nodes", [])
    except (json.JSONDecodeError, KeyError):
        title = "Unknown Map"
        overview = "An unexplored area."
        ascii_diagram = ""
        nodes = []
    
    local_image = ai.generate_generator_image(
        "map_sketch", title, f"{request.map_type} map: {overview}",
        request.theme, GENERATED_DIR
    )
    final_image = upload_image_to_storage(local_image, "map_sketches") if local_image else None
    
    db_item = MapSketch(
        user_id=user_id,
        campaign_id=request.campaign_id,
        title=title,
        system=request.system,
        genre_theme=request.theme,
        map_type=request.map_type,
        complexity=request.complexity,
        overview=overview,
        ascii_diagram=ascii_diagram,
        nodes=json.dumps(nodes),
        image_path=final_image
    )
    db.add(db_item)
    db.commit()
    db.refresh(db_item)
    
    return MapSketchResponse(
        id=db_item.id,
        title=title,
        overview=overview,
        ascii_diagram=ascii_diagram,
        nodes=nodes,
        image_path=final_image
    )


@router.post("/spell", response_model=SpellResponse)
def generate_spell(request: SpellRequest, db: Session = Depends(get_db)):
    """Generate a custom SRD-safe spell with full details."""
    if request.system not in VALID_SYSTEM_IDS:
        raise HTTPException(status_code=400, detail=f"Invalid system: {request.system}")
    
    user_id = ensure_default_user_exists(db)
    theme_context = build_theme_context(request.theme)
    world_ctx = get_world_mode_context(request.theme)
    
    tier_levels = {
        "low": "cantrip or 1st-2nd level",
        "mid": "3rd-5th level", 
        "high": "6th-9th level"
    }
    level_hint = tier_levels.get(request.tier, tier_levels["mid"])
    
    school_descs = {
        "attack": "offensive spell dealing damage or harming enemies",
        "control": "spell that debuffs, restrains, or manipulates enemies",
        "defense": "protective spell that shields, wards, or armors",
        "healing": "restorative spell that heals or removes conditions",
        "utility": "versatile spell for exploration, travel, or problem-solving",
        "illusion": "deceptive spell creating false images or sensations"
    }
    school_desc = school_descs.get(request.school, school_descs["utility"])
    
    concept_note = f"Concept hint: {request.concept}" if request.concept else "Create an original concept"
    
    prompt = f"""You are a spell designer creating SRD-safe spells for tabletop RPGs.

{theme_context}

Spell Type: {request.school} - {school_desc}
Power Level: {request.tier} ({level_hint})
{concept_note}

Generate an original spell. Return ONLY valid JSON:
{{
  "name": "Evocative spell name",
  "level_hint": "{level_hint}",
  "school_description": "One-line description of spell school/type",
  "casting_details": {{
    "time": "1 action / 1 minute / etc",
    "range": "Self / Touch / 60 feet / etc",
    "components": "V, S, M (component description)",
    "duration": "Instantaneous / Concentration, up to 1 minute / etc"
  }},
  "effect": "Detailed mechanical effect description (SRD-style, 2-4 sentences)",
  "flavor": "Visual and thematic description of how the spell appears (2-3 sentences)",
  "upgrade_notes": "How to scale the spell up or down for different power levels"
}}

Requirements:
- Spell must fit {world_ctx['setting']} setting aesthetically
- Effect must be mechanically clear and balanced for {level_hint}
- Do NOT copy any existing copyrighted spell names or effects
- Use generic SRD-style language (no specific game-specific terms)
- Include visual/thematic elements matching the theme"""

    ai = AIService()
    result = ai.generate_json_completion(prompt, max_tokens=1500)
    
    try:
        data = json.loads(result)
        name = data.get("name", "Unknown Spell")
        level_hint_result = data.get("level_hint", level_hint)
        school_description = data.get("school_description", school_desc)
        casting_details = data.get("casting_details", {})
        effect = data.get("effect", "No effect specified.")
        flavor = data.get("flavor", "")
        upgrade_notes = data.get("upgrade_notes", "")
    except (json.JSONDecodeError, KeyError):
        name = "Unknown Spell"
        level_hint_result = level_hint
        school_description = school_desc
        casting_details = {}
        effect = "No effect specified."
        flavor = ""
        upgrade_notes = ""
    
    local_image = ai.generate_generator_image(
        "spell", name, flavor,
        request.theme, GENERATED_DIR
    )
    final_image = upload_image_to_storage(local_image, "spells") if local_image else None
    
    db_item = Spell(
        user_id=user_id,
        campaign_id=request.campaign_id,
        name=name,
        system=request.system,
        genre_theme=request.theme,
        school=request.school,
        tier=request.tier,
        concept=request.concept,
        level_hint=level_hint_result,
        school_description=school_description,
        casting_time=casting_details.get("time", ""),
        spell_range=casting_details.get("range", ""),
        components=casting_details.get("components", ""),
        duration=casting_details.get("duration", ""),
        effect=effect,
        flavor=flavor,
        upgrade_notes=upgrade_notes,
        image_path=final_image,
        image_prompt=f"Spell: {name}"
    )
    db.add(db_item)
    db.commit()
    db.refresh(db_item)
    
    return SpellResponse(
        id=db_item.id,
        name=name,
        level_hint=level_hint_result,
        school_description=school_description,
        casting_details=casting_details,
        effect=effect,
        flavor=flavor,
        upgrade_notes=upgrade_notes,
        image_path=final_image
    )


@router.post("/calendar", response_model=CalendarResponse)
def generate_calendar(request: CalendarRequest, db: Session = Depends(get_db)):
    """Generate an in-world calendar or timeline segment."""
    if request.system not in VALID_SYSTEM_IDS:
        raise HTTPException(status_code=400, detail=f"Invalid system: {request.system}")
    
    user_id = ensure_default_user_exists(db)
    theme_context = build_theme_context(request.theme)
    world_ctx = get_world_mode_context(request.theme)
    
    scope_descs = {
        "local": "a local region, town, or small area",
        "kingdom": "a kingdom, nation, faction, or large organization",
        "world": "world-spanning or galaxy-scale events"
    }
    scope_desc = scope_descs.get(request.scope, scope_descs["local"])
    
    span_details = {
        "month": ("one month", "4-6 events"),
        "season": ("one season/quarter", "6-8 events"),
        "year": ("one full year", "10-12 events")
    }
    span_info = span_details.get(request.span, span_details["month"])
    
    prompt = f"""You are a worldbuilder creating a calendar/timeline for a TTRPG campaign.

{theme_context}

Scope: {request.scope} - {scope_desc}
Time Span: {request.span} - covering {span_info[0]} with {span_info[1]}

Generate a calendar segment. Return ONLY valid JSON:
{{
  "calendar_name": "Name of this calendar system or timeline",
  "timeframe_label": "e.g., 'The Month of Frost' or 'Q3, Year 2387'",
  "structure_notes": "Brief notes on calendar structure (e.g., '12 months of 30 days', '3 moons influence tides')",
  "events": [
    {{
      "day_or_period": "Day 3" or "Days 10-15" or "Week 2",
      "name": "Event name",
      "description": "What happens during this event",
      "story_impact": "How this affects adventures or characters"
    }},
    ...
  ],
  "long_term_threads": [
    "Ongoing plot thread or threat 1",
    "Ongoing plot thread or threat 2",
    "Ongoing plot thread or threat 3"
  ]
}}

Requirements:
- Include {span_info[1]} spread across the timeframe
- Events should fit {world_ctx['setting']} setting
- Mix festivals, threats, natural events, and political happenings
- Long-term threads should hint at future adventures
- All content must be SRD-safe"""

    ai = AIService()
    result = ai.generate_json_completion(prompt, max_tokens=2000)
    
    try:
        data = json.loads(result)
        calendar_name = data.get("calendar_name", "Unknown Calendar")
        timeframe_label = data.get("timeframe_label", "Unknown Period")
        structure_notes = data.get("structure_notes", "")
        events = data.get("events", [])
        long_term_threads = data.get("long_term_threads", [])
    except (json.JSONDecodeError, KeyError):
        calendar_name = "Unknown Calendar"
        timeframe_label = "Unknown Period"
        structure_notes = ""
        events = []
        long_term_threads = []
    
    local_image = ai.generate_generator_image(
        "calendar", calendar_name, f"Timeline of {timeframe_label}",
        request.theme, GENERATED_DIR
    )
    final_image = upload_image_to_storage(local_image, "calendars") if local_image else None
    
    db_item = Calendar(
        user_id=user_id,
        campaign_id=request.campaign_id,
        calendar_name=calendar_name,
        system=request.system,
        genre_theme=request.theme,
        scope=request.scope,
        span=request.span,
        timeframe_label=timeframe_label,
        structure_notes=structure_notes,
        events=json.dumps(events),
        long_term_threads=json.dumps(long_term_threads),
        image_path=final_image,
        image_prompt=f"Calendar: {calendar_name}"
    )
    db.add(db_item)
    db.commit()
    db.refresh(db_item)
    
    return CalendarResponse(
        id=db_item.id,
        calendar_name=calendar_name,
        timeframe_label=timeframe_label,
        structure_notes=structure_notes,
        events=events,
        long_term_threads=long_term_threads,
        image_path=final_image
    )


@router.post("/tavern", response_model=TavernResponse)
def generate_tavern(request: TavernRequest, db: Session = Depends(get_db)):
    """Generate a tavern, inn, or social hub with full details."""
    if request.system not in VALID_SYSTEM_IDS:
        raise HTTPException(status_code=400, detail=f"Invalid system: {request.system}")
    
    user_id = ensure_default_user_exists(db)
    theme_context = build_theme_context(request.theme)
    world_ctx = get_world_mode_context(request.theme)
    theme_class = classify_theme(request.theme)
    
    type_descs = {
        "tavern": "a traditional tavern or inn with rooms and common area",
        "bar": "a neighborhood bar or pub focused on drinks",
        "cantina": "an eclectic cantina, club, or gathering spot",
        "weird": "a strange or surreal establishment that defies expectations"
    }
    type_desc = type_descs.get(request.tavern_type, type_descs["tavern"])
    
    theme_establishment = {
        "fantasy": "medieval inn, roadside tavern, mead hall",
        "horror": "gloomy inn, candlelit parlor, haunted establishment",
        "cyberpunk": "neon bar, VR club, underground speakeasy",
        "space": "starport cantina, station bar, orbital lounge",
        "post_apoc": "mutant bar, scrap den, bunker tavern",
        "weird": "impossible lounge, dream bar, non-euclidean pub"
    }
    estab_flavor = theme_establishment.get(theme_class, theme_establishment["fantasy"])
    
    rep_descs = {
        "friendly": "welcoming, safe, popular with travelers",
        "rough": "dangerous, frequented by criminals and outcasts",
        "elite": "upscale, exclusive, caters to the wealthy",
        "secretive": "hidden, requires passwords or connections to enter"
    }
    rep_desc = rep_descs.get(request.reputation, rep_descs["friendly"])
    
    prompt = f"""You are creating a memorable social hub for a TTRPG.

{theme_context}

Establishment Type: {request.tavern_type} - {type_desc}
Setting Style: {estab_flavor}
Reputation: {request.reputation} - {rep_desc}

Generate a complete establishment. Return ONLY valid JSON:
{{
  "name": "Establishment name",
  "establishment_type": "{request.tavern_type}",
  "exterior": "2-3 sentences describing the outside appearance",
  "interior": "2-3 sentences describing the inside atmosphere and decor",
  "staff": [
    {{"role": "owner", "name": "Name", "personality": "Brief personality", "secret": "Hidden motivation or secret"}},
    {{"role": "bartender", "name": "Name", "personality": "Brief personality", "secret": "Hidden secret"}},
    {{"role": "server/bouncer/cook", "name": "Name", "personality": "Brief personality", "secret": "Hidden secret"}}
  ],
  "regulars": [
    {{"name": "Regular's name", "description": "Brief appearance and behavior", "hook": "Potential quest hook"}},
    {{"name": "Another regular", "description": "Brief description", "hook": "Quest hook"}}
  ],
  "menu": {{
    "drinks": ["Drink name – brief description", "Another drink – description"],
    "food": ["Food item – brief description", "Another item – description"],
    "specials": ["House special – unique offering"]
  }},
  "events": ["Weekly event like 'Brawl Night'", "Another recurring event"],
  "adventure_hooks": ["Plot hook 1", "Plot hook 2", "Plot hook 3"]
}}

Requirements:
- Name should be evocative and memorable
- Staff should have distinct personalities and secrets
- Menu items should fit {world_ctx['setting']} setting
- Include at least 2 regulars with adventure potential
- Events should create roleplay opportunities
- All content must be SRD-safe"""

    ai = AIService()
    result = ai.generate_json_completion(prompt, max_tokens=2000)
    
    try:
        data = json.loads(result)
        name = data.get("name", "Unknown Establishment")
        establishment_type = data.get("establishment_type", request.tavern_type)
        exterior = data.get("exterior", "A nondescript building.")
        interior = data.get("interior", "A plain interior.")
        staff = data.get("staff", [])
        regulars = data.get("regulars", [])
        menu = data.get("menu", {"drinks": [], "food": [], "specials": []})
        events = data.get("events", [])
        adventure_hooks = data.get("adventure_hooks", [])
    except (json.JSONDecodeError, KeyError):
        name = "Unknown Establishment"
        establishment_type = request.tavern_type
        exterior = "A nondescript building."
        interior = "A plain interior."
        staff = []
        regulars = []
        menu = {"drinks": [], "food": [], "specials": []}
        events = []
        adventure_hooks = []
    
    local_image = ai.generate_generator_image(
        "tavern", name, f"{exterior} {interior}",
        request.theme, GENERATED_DIR
    )
    final_image = upload_image_to_storage(local_image, "taverns") if local_image else None
    
    db_item = Tavern(
        user_id=user_id,
        campaign_id=request.campaign_id,
        name=name,
        system=request.system,
        genre_theme=request.theme,
        establishment_type=establishment_type,
        reputation=request.reputation,
        exterior=exterior,
        interior=interior,
        staff=json.dumps(staff),
        regulars=json.dumps(regulars),
        menu=json.dumps(menu),
        events=json.dumps(events),
        adventure_hooks=json.dumps(adventure_hooks),
        image_path=final_image,
        image_prompt=f"Tavern: {name}"
    )
    db.add(db_item)
    db.commit()
    db.refresh(db_item)
    
    return TavernResponse(
        id=db_item.id,
        name=name,
        establishment_type=establishment_type,
        exterior=exterior,
        interior=interior,
        staff=staff,
        regulars=regulars,
        menu=menu,
        events=events,
        adventure_hooks=adventure_hooks,
        image_path=final_image
    )


# ===== GALLERY ENDPOINTS FOR TIER 3 + 4 =====

@router.get("/bosses")
def list_bosses(req: Request, system: str = None, db: Session = Depends(get_db)):
    """List all saved bosses for the user."""
    user_id = ensure_default_user_exists(db)
    query = db.query(Boss).filter(Boss.user_id == user_id)
    if system:
        query = query.filter(Boss.system == system)
    items = query.order_by(Boss.created_at.desc()).all()
    return [{"id": i.id, "name": i.name, "title": i.title, "system": i.system, "genre_theme": i.genre_theme,
             "boss_role": i.boss_role, "party_level": i.party_level, "image_path": i.image_path, 
             "created_at": i.created_at.isoformat()} for i in items]


@router.get("/bosses/{item_id}")
def get_boss(item_id: str, db: Session = Depends(get_db)):
    """Get a specific boss by ID."""
    item = db.query(Boss).filter(Boss.id == item_id).first()
    if not item:
        raise HTTPException(status_code=404, detail="Boss not found")
    return {
        "id": item.id, "name": item.name, "title": item.title, "system": item.system, "genre_theme": item.genre_theme,
        "boss_role": item.boss_role, "party_level": item.party_level, "tone": item.tone, "theme_notes": item.theme_notes,
        "lair": json.loads(item.lair), "phases": json.loads(item.phases), "minions": json.loads(item.minions),
        "weaknesses": json.loads(item.weaknesses), "story_hooks": json.loads(item.story_hooks),
        "image_path": item.image_path, "created_at": item.created_at.isoformat()
    }


@router.get("/map-sketches")
def list_map_sketches(req: Request, system: str = None, db: Session = Depends(get_db)):
    """List all saved map sketches for the user."""
    user_id = ensure_default_user_exists(db)
    query = db.query(MapSketch).filter(MapSketch.user_id == user_id)
    if system:
        query = query.filter(MapSketch.system == system)
    items = query.order_by(MapSketch.created_at.desc()).all()
    return [{"id": i.id, "title": i.title, "system": i.system, "genre_theme": i.genre_theme,
             "map_type": i.map_type, "complexity": i.complexity, "image_path": i.image_path,
             "created_at": i.created_at.isoformat()} for i in items]


@router.get("/map-sketches/{item_id}")
def get_map_sketch(item_id: str, db: Session = Depends(get_db)):
    """Get a specific map sketch by ID."""
    item = db.query(MapSketch).filter(MapSketch.id == item_id).first()
    if not item:
        raise HTTPException(status_code=404, detail="Map Sketch not found")
    return {
        "id": item.id, "title": item.title, "system": item.system, "genre_theme": item.genre_theme,
        "map_type": item.map_type, "complexity": item.complexity, "overview": item.overview,
        "ascii_diagram": item.ascii_diagram, "nodes": json.loads(item.nodes),
        "image_path": item.image_path, "created_at": item.created_at.isoformat()
    }


@router.get("/spells")
def list_spells(req: Request, system: str = None, db: Session = Depends(get_db)):
    """List all saved spells for the user."""
    user_id = ensure_default_user_exists(db)
    query = db.query(Spell).filter(Spell.user_id == user_id)
    if system:
        query = query.filter(Spell.system == system)
    items = query.order_by(Spell.created_at.desc()).all()
    return [{"id": i.id, "name": i.name, "system": i.system, "genre_theme": i.genre_theme,
             "school": i.school, "tier": i.tier, "level_hint": i.level_hint, "image_path": i.image_path,
             "created_at": i.created_at.isoformat()} for i in items]


@router.get("/spells/{item_id}")
def get_spell(item_id: str, db: Session = Depends(get_db)):
    """Get a specific spell by ID."""
    item = db.query(Spell).filter(Spell.id == item_id).first()
    if not item:
        raise HTTPException(status_code=404, detail="Spell not found")
    return {
        "id": item.id, "name": item.name, "system": item.system, "genre_theme": item.genre_theme,
        "school": item.school, "tier": item.tier, "concept": item.concept, "level_hint": item.level_hint,
        "school_description": item.school_description, 
        "casting_details": {
            "time": item.casting_time, "range": item.spell_range,
            "components": item.components, "duration": item.duration
        },
        "effect": item.effect, "flavor": item.flavor, "upgrade_notes": item.upgrade_notes,
        "image_path": item.image_path, "created_at": item.created_at.isoformat()
    }


@router.get("/calendars")
def list_calendars(req: Request, system: str = None, db: Session = Depends(get_db)):
    """List all saved calendars for the user."""
    user_id = ensure_default_user_exists(db)
    query = db.query(Calendar).filter(Calendar.user_id == user_id)
    if system:
        query = query.filter(Calendar.system == system)
    items = query.order_by(Calendar.created_at.desc()).all()
    return [{"id": i.id, "calendar_name": i.calendar_name, "system": i.system, "genre_theme": i.genre_theme,
             "scope": i.scope, "span": i.span, "timeframe_label": i.timeframe_label, "image_path": i.image_path,
             "created_at": i.created_at.isoformat()} for i in items]


@router.get("/calendars/{item_id}")
def get_calendar(item_id: str, db: Session = Depends(get_db)):
    """Get a specific calendar by ID."""
    item = db.query(Calendar).filter(Calendar.id == item_id).first()
    if not item:
        raise HTTPException(status_code=404, detail="Calendar not found")
    return {
        "id": item.id, "calendar_name": item.calendar_name, "system": item.system, "genre_theme": item.genre_theme,
        "scope": item.scope, "span": item.span, "timeframe_label": item.timeframe_label,
        "structure_notes": item.structure_notes, "events": json.loads(item.events),
        "long_term_threads": json.loads(item.long_term_threads),
        "image_path": item.image_path, "created_at": item.created_at.isoformat()
    }


@router.get("/taverns")
def list_taverns(req: Request, system: str = None, db: Session = Depends(get_db)):
    """List all saved taverns for the user."""
    user_id = ensure_default_user_exists(db)
    query = db.query(Tavern).filter(Tavern.user_id == user_id)
    if system:
        query = query.filter(Tavern.system == system)
    items = query.order_by(Tavern.created_at.desc()).all()
    return [{"id": i.id, "name": i.name, "system": i.system, "genre_theme": i.genre_theme,
             "establishment_type": i.establishment_type, "reputation": i.reputation, "image_path": i.image_path,
             "created_at": i.created_at.isoformat()} for i in items]


@router.get("/taverns/{item_id}")
def get_tavern(item_id: str, db: Session = Depends(get_db)):
    """Get a specific tavern by ID."""
    item = db.query(Tavern).filter(Tavern.id == item_id).first()
    if not item:
        raise HTTPException(status_code=404, detail="Tavern not found")
    return {
        "id": item.id, "name": item.name, "system": item.system, "genre_theme": item.genre_theme,
        "establishment_type": item.establishment_type, "reputation": item.reputation,
        "exterior": item.exterior, "interior": item.interior, "staff": json.loads(item.staff),
        "regulars": json.loads(item.regulars), "menu": json.loads(item.menu),
        "events": json.loads(item.events), "adventure_hooks": json.loads(item.adventure_hooks),
        "image_path": item.image_path, "created_at": item.created_at.isoformat()
    }


# ===== PDF ENDPOINTS FOR TIER 3 + 4 GENERATORS =====

@router.get("/bosses/{item_id}/pdf")
def get_boss_pdf(item_id: str, db: Session = Depends(get_db)):
    """Generate and download PDF for a boss."""
    from app.services.pdfs import boss_pdf
    from fastapi.responses import FileResponse
    
    item = db.query(Boss).filter(Boss.id == item_id).first()
    if not item:
        raise HTTPException(status_code=404, detail="Boss not found")
    
    boss_data = {
        "id": item.id, "name": item.name, "title": item.title, "system": item.system,
        "genre_theme": item.genre_theme, "boss_role": item.boss_role, "party_level": item.party_level,
        "tone": item.tone, "lair": item.lair, "phases": item.phases, "minions": item.minions,
        "weaknesses": item.weaknesses, "story_hooks": item.story_hooks, "image_path": item.image_path
    }
    
    pdf_path = boss_pdf(boss_data)
    return FileResponse(pdf_path, media_type="application/pdf", 
                       filename=f"{item.name.replace(' ', '_')}_boss.pdf")


@router.get("/map-sketches/{item_id}/pdf")
def get_map_sketch_pdf(item_id: str, db: Session = Depends(get_db)):
    """Generate and download PDF for a map sketch."""
    from app.services.pdfs import map_sketch_pdf
    from fastapi.responses import FileResponse
    
    item = db.query(MapSketch).filter(MapSketch.id == item_id).first()
    if not item:
        raise HTTPException(status_code=404, detail="Map Sketch not found")
    
    map_data = {
        "id": item.id, "title": item.title, "system": item.system, "genre_theme": item.genre_theme,
        "map_type": item.map_type, "complexity": item.complexity, "overview": item.overview,
        "ascii_diagram": item.ascii_diagram, "nodes": item.nodes, "image_path": item.image_path
    }
    
    pdf_path = map_sketch_pdf(map_data)
    return FileResponse(pdf_path, media_type="application/pdf",
                       filename=f"{item.title.replace(' ', '_')}_map.pdf")


@router.get("/spells/{item_id}/pdf")
def get_spell_pdf(item_id: str, db: Session = Depends(get_db)):
    """Generate and download PDF for a spell."""
    from app.services.pdfs import spell_pdf
    from fastapi.responses import FileResponse
    
    item = db.query(Spell).filter(Spell.id == item_id).first()
    if not item:
        raise HTTPException(status_code=404, detail="Spell not found")
    
    spell_data = {
        "id": item.id, "name": item.name, "system": item.system, "genre_theme": item.genre_theme,
        "school": item.school, "tier": item.tier, "level_hint": item.level_hint,
        "casting_time": item.casting_time, "spell_range": item.spell_range,
        "components": item.components, "duration": item.duration,
        "effect": item.effect, "flavor": item.flavor, "upgrade_notes": item.upgrade_notes,
        "image_path": item.image_path
    }
    
    pdf_path = spell_pdf(spell_data)
    return FileResponse(pdf_path, media_type="application/pdf",
                       filename=f"{item.name.replace(' ', '_')}_spell.pdf")


@router.get("/calendars/{item_id}/pdf")
def get_calendar_pdf(item_id: str, db: Session = Depends(get_db)):
    """Generate and download PDF for a calendar/timeline."""
    from app.services.pdfs import calendar_pdf
    from fastapi.responses import FileResponse
    
    item = db.query(Calendar).filter(Calendar.id == item_id).first()
    if not item:
        raise HTTPException(status_code=404, detail="Calendar not found")
    
    cal_data = {
        "id": item.id, "calendar_name": item.calendar_name, "system": item.system,
        "genre_theme": item.genre_theme, "scope": item.scope, "span": item.span,
        "timeframe_label": item.timeframe_label, "structure_notes": item.structure_notes,
        "events": item.events, "long_term_threads": item.long_term_threads, "image_path": item.image_path
    }
    
    pdf_path = calendar_pdf(cal_data)
    return FileResponse(pdf_path, media_type="application/pdf",
                       filename=f"{item.calendar_name.replace(' ', '_')}_calendar.pdf")


@router.get("/taverns/{item_id}/pdf")
def get_tavern_pdf(item_id: str, db: Session = Depends(get_db)):
    """Generate and download PDF for a tavern."""
    from app.services.pdfs import tavern_pdf
    from fastapi.responses import FileResponse
    
    item = db.query(Tavern).filter(Tavern.id == item_id).first()
    if not item:
        raise HTTPException(status_code=404, detail="Tavern not found")
    
    tavern_data = {
        "id": item.id, "name": item.name, "system": item.system, "genre_theme": item.genre_theme,
        "establishment_type": item.establishment_type, "reputation": item.reputation,
        "exterior": item.exterior, "interior": item.interior, "staff": item.staff,
        "regulars": item.regulars, "menu": item.menu, "events": item.events,
        "adventure_hooks": item.adventure_hooks, "image_path": item.image_path
    }
    
    pdf_path = tavern_pdf(tavern_data)
    return FileResponse(pdf_path, media_type="application/pdf",
                       filename=f"{item.name.replace(' ', '_')}_tavern.pdf")
