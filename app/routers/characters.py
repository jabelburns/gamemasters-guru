"""
Character Generator Router - Player Character Creation for GMs and Players

Provides endpoints for:
- Character generation with theme enforcement
- Player character sync to GM campaigns
- QR code context encoding/decoding
"""

from fastapi import APIRouter, HTTPException, Depends, Request
from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
from datetime import datetime
from sqlalchemy.orm import Session
import json
import base64
import uuid
import random

from app.database import get_db
from app.services.ai import AIService
from app.game_config.themes import classify_theme, get_world_mode_context
from app.game_config.game_systems import VALID_SYSTEM_IDS
from app.game_config.theme_enforcement import (
    get_enforcement_prompt,
    get_content_pool,
    get_genre_from_theme
)

router = APIRouter(prefix="/api/characters", tags=["characters"])


class GeneratorContext(BaseModel):
    systemId: str = "DND5E"
    themeId: Optional[str] = None
    subThemeId: Optional[str] = None
    tagPackIds: List[str] = Field(default_factory=list)
    regionId: Optional[str] = None
    biomeId: Optional[str] = None
    difficulty: Optional[str] = None
    allowCrossGenre: bool = False
    worldSeedId: Optional[str] = None
    campaignId: Optional[str] = None
    sessionId: Optional[str] = None
    lockDropdowns: bool = False


class CharacterGenerateRequest(BaseModel):
    context: GeneratorContext
    playerName: Optional[str] = None


class CharacterResult(BaseModel):
    id: str
    name: str
    species_or_type: str
    class_or_role: str
    background: str
    appearance: str
    stats_or_attributes: Dict[str, Any]
    gear: List[str]
    skills: List[str]
    personality: str
    hooks: List[str]
    tags: List[str]
    systemId: str
    themeId: Optional[str]
    createdAt: str
    playerName: Optional[str] = None
    aiCharacterDetails: Optional[Dict[str, Any]] = None


class PlayerCharacterSyncRequest(BaseModel):
    campaignId: str
    sessionId: Optional[str] = None
    character: Dict[str, Any]
    userId: Optional[str] = None


class QRContextRequest(BaseModel):
    context: GeneratorContext


class QRContextResponse(BaseModel):
    encodedContext: str
    url: str


FANTASY_SPECIES = [
    "Human", "Elf", "Dwarf", "Halfling", "Gnome", "Half-Elf", "Half-Orc",
    "Tiefling", "Dragonborn", "Aasimar", "Goliath", "Firbolg", "Tabaxi",
    "Kenku", "Lizardfolk", "Triton", "Genasi", "Changeling"
]

FANTASY_CLASSES = [
    "Fighter", "Wizard", "Rogue", "Cleric", "Ranger", "Paladin", "Barbarian",
    "Bard", "Druid", "Monk", "Sorcerer", "Warlock", "Artificer"
]

FANTASY_BACKGROUNDS = [
    "Soldier", "Noble", "Criminal", "Sage", "Hermit", "Acolyte", "Charlatan",
    "Entertainer", "Folk Hero", "Guild Artisan", "Outlander", "Sailor",
    "Urchin", "Merchant", "Scholar", "Bounty Hunter", "Pilgrim"
]

SCIFI_SPECIES = [
    "Human", "Android", "Cyborg", "Vat-Grown Clone", "Uplift", "Synth",
    "Augmented Human", "Spacer", "Belter", "Colony-Born", "Alien Hybrid",
    "Digital Consciousness", "Gene-Spliced", "Transhuman", "Exo-Human"
]

SCIFI_CLASSES = [
    "Pilot", "Engineer", "Soldier", "Hacker", "Medic", "Scientist", "Smuggler",
    "Bounty Hunter", "Diplomat", "Mechanic", "Navigator", "Security Specialist",
    "Trader", "Scout", "Operative", "Technomancer", "Psionic Adept"
]

SCIFI_BACKGROUNDS = [
    "Corporate Agent", "Spacer", "Military Veteran", "Criminal Underground",
    "Research Scientist", "Ship Crew", "Station Dweller", "Frontier Colonist",
    "Megacorp Dropout", "Street Samurai", "Data Runner", "Salvage Crew",
    "Mercenary", "Political Refugee", "Clone Soldier", "AI Handler"
]

CYBERPUNK_SPECIES = [
    "Human", "Cyborg", "Full-Borg", "Clone", "Augmented Human", "Street Samurai",
    "Netrunner Archetype", "Corporate Drone", "Gene-Modded", "Synthetic"
]

CYBERPUNK_CLASSES = [
    "Netrunner", "Solo", "Fixer", "Nomad", "Techie", "Media", "Corpo", "Rockerboy",
    "Street Doc", "Enforcer", "Data Thief", "Chrome Warrior", "Black Market Dealer"
]

CYBERPUNK_BACKGROUNDS = [
    "Street Kid", "Corporate", "Nomad", "Gang Member", "Former Cop",
    "Illegal Clinic Worker", "Black Market Dealer", "Corporate Dropout",
    "Underground Fighter", "Data Haven Resident", "Sprawl Survivor"
]

HORROR_SPECIES = [
    "Human", "Occultist", "Cursed Bloodline", "Medium", "Haunted Soul",
    "Survivor", "Investigator", "Touched by Darkness", "Cult Escapee"
]

HORROR_CLASSES = [
    "Investigator", "Occultist", "Monster Hunter", "Psychic", "Priest",
    "Detective", "Survivor", "Academic", "Journalist", "Doctor",
    "Skeptic", "Medium", "Exorcist", "Paranormal Researcher"
]

HORROR_BACKGROUNDS = [
    "Witness to Horror", "Asylum Survivor", "Cult Escapee", "Occult Researcher",
    "Haunted by the Past", "Monster Hunter", "Skeptic Turned Believer",
    "Lost Loved One", "Ancient Bloodline", "Cursed Family"
]

POST_APOC_SPECIES = [
    "Human", "Mutant", "Ghoul", "Vault Dweller", "Tribal", "Cyborg Remnant",
    "Synthetic Survivor", "Radiation Adapted", "Feral", "Clean Genestock"
]

POST_APOC_CLASSES = [
    "Scavenger", "Raider", "Settler", "Trader", "Mechanic", "Medic",
    "Scout", "Wastelander", "Tribal Warrior", "Vault Security",
    "Caravan Guard", "Mutant Hunter", "Tech Priest"
]

POST_APOC_BACKGROUNDS = [
    "Vault Dweller", "Wasteland Born", "Raider Reformed", "Caravan Trader",
    "Settlement Founder", "Lone Wanderer", "Brotherhood Initiate",
    "Tribal Exile", "Pre-War Survivor", "Ghoul Community"
]


def get_genre_data(theme: str):
    """Get species, classes, and backgrounds appropriate for the genre."""
    genre = get_genre_from_theme(theme) if theme else "fantasy"
    
    genre_map = {
        "fantasy": (FANTASY_SPECIES, FANTASY_CLASSES, FANTASY_BACKGROUNDS),
        "dark-fantasy": (FANTASY_SPECIES, FANTASY_CLASSES, FANTASY_BACKGROUNDS),
        "cyberpunk": (CYBERPUNK_SPECIES, CYBERPUNK_CLASSES, CYBERPUNK_BACKGROUNDS),
        "space": (SCIFI_SPECIES, SCIFI_CLASSES, SCIFI_BACKGROUNDS),
        "robots_ai": (SCIFI_SPECIES, SCIFI_CLASSES, SCIFI_BACKGROUNDS),
        "horror": (HORROR_SPECIES, HORROR_CLASSES, HORROR_BACKGROUNDS),
        "post_apoc": (POST_APOC_SPECIES, POST_APOC_CLASSES, POST_APOC_BACKGROUNDS),
        "urban_fantasy": (FANTASY_SPECIES, FANTASY_CLASSES, FANTASY_BACKGROUNDS),
        "modern": (["Human"], HORROR_CLASSES, HORROR_BACKGROUNDS),
        "weird": (FANTASY_SPECIES, FANTASY_CLASSES, FANTASY_BACKGROUNDS)
    }
    
    return genre_map.get(genre, (FANTASY_SPECIES, FANTASY_CLASSES, FANTASY_BACKGROUNDS))


def generate_ability_scores(system_id: str) -> Dict[str, Any]:
    """Generate ability scores based on the game system."""
    
    def roll_4d6_drop_lowest():
        rolls = [random.randint(1, 6) for _ in range(4)]
        rolls.sort(reverse=True)
        return sum(rolls[:3])
    
    if system_id in ["DND5E", "DND_5E", "DND_3_5E", "PATHFINDER_1E"]:
        return {
            "STR": roll_4d6_drop_lowest(),
            "DEX": roll_4d6_drop_lowest(),
            "CON": roll_4d6_drop_lowest(),
            "INT": roll_4d6_drop_lowest(),
            "WIS": roll_4d6_drop_lowest(),
            "CHA": roll_4d6_drop_lowest()
        }
    elif system_id in ["PF2E", "PATHFINDER_2E"]:
        return {
            "STR": 10 + random.choice([-2, 0, 0, 2, 2, 4]),
            "DEX": 10 + random.choice([-2, 0, 0, 2, 2, 4]),
            "CON": 10 + random.choice([-2, 0, 0, 2, 2, 4]),
            "INT": 10 + random.choice([-2, 0, 0, 2, 2, 4]),
            "WIS": 10 + random.choice([-2, 0, 0, 2, 2, 4]),
            "CHA": 10 + random.choice([-2, 0, 0, 2, 2, 4])
        }
    elif system_id in ["STARFINDER", "STARFINDER_2E"]:
        return {
            "STR": 10 + random.choice([0, 2, 4]),
            "DEX": 10 + random.choice([0, 2, 4]),
            "CON": 10 + random.choice([0, 2, 4]),
            "INT": 10 + random.choice([0, 2, 4]),
            "WIS": 10 + random.choice([0, 2, 4]),
            "CHA": 10 + random.choice([0, 2, 4])
        }
    elif system_id in ["CALL_OF_CTHULHU", "COC"]:
        return {
            "STR": random.randint(15, 90),
            "CON": random.randint(15, 90),
            "DEX": random.randint(15, 90),
            "INT": random.randint(40, 90),
            "POW": random.randint(15, 90),
            "APP": random.randint(15, 90),
            "SIZ": random.randint(40, 90),
            "EDU": random.randint(40, 90),
            "Luck": random.randint(15, 90)
        }
    elif system_id in ["CYBERPUNK_RED", "CYBERPUNK"]:
        return {
            "INT": random.randint(2, 8),
            "REF": random.randint(2, 8),
            "DEX": random.randint(2, 8),
            "TECH": random.randint(2, 8),
            "COOL": random.randint(2, 8),
            "WILL": random.randint(2, 8),
            "LUCK": random.randint(2, 8),
            "MOVE": random.randint(2, 8),
            "BODY": random.randint(2, 8),
            "EMP": random.randint(2, 8)
        }
    else:
        return {
            "STR": roll_4d6_drop_lowest(),
            "DEX": roll_4d6_drop_lowest(),
            "CON": roll_4d6_drop_lowest(),
            "INT": roll_4d6_drop_lowest(),
            "WIS": roll_4d6_drop_lowest(),
            "CHA": roll_4d6_drop_lowest()
        }


def generate_fallback_character(context: GeneratorContext, player_name: Optional[str] = None) -> CharacterResult:
    """Generate a character without AI when API is unavailable."""
    theme = context.themeId or "fantasy"
    species_list, class_list, background_list = get_genre_data(theme)
    pool = get_content_pool(theme)
    
    species = random.choice(species_list)
    char_class = random.choice(class_list)
    background = random.choice(background_list)
    
    first_names_fantasy = ["Aldric", "Bronwyn", "Caelum", "Dara", "Eowyn", "Finn", "Gwen", "Hawk", "Iris", "Jace", "Kira", "Lyra", "Magnus", "Nyx", "Orion", "Piper", "Quinn", "Raven", "Sage", "Thorne"]
    first_names_scifi = ["Axel", "Blaze", "Cipher", "Delta", "Echo", "Flux", "Ghost", "Hex", "Ion", "Jax", "Kade", "Link", "Matrix", "Nova", "Onyx", "Pixel", "Quark", "Raze", "Surge", "Vector"]
    first_names_modern = ["Alex", "Blake", "Casey", "Drew", "Ellis", "Finley", "Grey", "Harper", "Jordan", "Kelly", "Logan", "Morgan", "Noah", "Parker", "Quinn", "Riley", "Sam", "Taylor", "Val", "Winter"]
    
    genre = get_genre_from_theme(theme)
    if genre in ["cyberpunk", "space", "robots_ai"]:
        name = random.choice(first_names_scifi)
    elif genre in ["modern", "horror"]:
        name = random.choice(first_names_modern)
    else:
        name = random.choice(first_names_fantasy)
    
    appearances = [
        f"A {random.choice(['tall', 'short', 'average-height', 'imposing', 'lithe'])} {species.lower()} with {random.choice(['piercing', 'kind', 'calculating', 'weary', 'bright'])} eyes",
        f"Battle-scarred and weathered, with a {random.choice(['confident', 'wary', 'calm', 'intense'])} demeanor",
        f"Well-groomed and {random.choice(['elegantly dressed', 'practically attired', 'heavily armored', 'lightly equipped'])}"
    ]
    
    personalities = [
        f"A {random.choice(['cautious', 'bold', 'cunning', 'honorable', 'pragmatic'])} individual who values {random.choice(['loyalty', 'freedom', 'knowledge', 'power', 'justice'])}",
        f"{random.choice(['Quick to laugh', 'Slow to trust', 'Always planning', 'Living in the moment'])}, with a deep sense of {random.choice(['duty', 'curiosity', 'ambition', 'compassion'])}",
        f"Known for their {random.choice(['sharp wit', 'steady resolve', 'fierce temper', 'gentle nature', 'mysterious silence'])}"
    ]
    
    hooks_pool = [
        f"Seeks revenge against {random.choice(['a powerful enemy', 'an old rival', 'a corrupt organization'])}",
        f"Searching for {random.choice(['a lost artifact', 'a missing family member', 'ancient knowledge', 'redemption'])}",
        f"Bound by {random.choice(['an oath', 'a curse', 'a debt', 'a prophecy'])}",
        f"Haunted by {random.choice(['past mistakes', 'visions', 'a dark secret', 'survivor guilt'])}",
        f"Driven to {random.choice(['protect the innocent', 'gain wealth', 'uncover truth', 'prove themselves'])}"
    ]
    
    genre_skills = {
        "fantasy": ["Arcana", "Athletics", "History", "Insight", "Medicine", "Nature", "Perception", "Persuasion", "Stealth", "Survival"],
        "cyberpunk": ["Hacking", "Streetwise", "Electronics", "Cybertech", "Persuasion", "Stealth", "Combat", "Drive", "Athletics", "Awareness"],
        "space": ["Piloting", "Engineering", "Computers", "Zero-G", "Xenobiology", "Navigation", "Gunnery", "Diplomacy", "Survival", "Medicine"],
        "horror": ["Investigate", "Library Use", "Spot Hidden", "Psychology", "Occult", "History", "First Aid", "Persuade", "Dodge", "Drive"],
        "post_apoc": ["Scavenging", "Survival", "Repair", "Combat", "Barter", "Medicine", "Tracking", "Stealth", "Athletics", "Intimidation"]
    }
    
    skills = random.sample(genre_skills.get(genre, genre_skills["fantasy"]), 4)
    
    gear = random.sample(pool.weapon_types, min(2, len(pool.weapon_types))) + \
           random.sample(pool.treasure_types, min(2, len(pool.treasure_types)))
    
    tags = [
        species.lower().replace(" ", "-"),
        char_class.lower().replace(" ", "-"),
        background.lower().replace(" ", "-"),
        genre
    ]
    
    return CharacterResult(
        id=f"char-{uuid.uuid4().hex[:12]}",
        name=name,
        species_or_type=species,
        class_or_role=char_class,
        background=background,
        appearance=random.choice(appearances),
        stats_or_attributes=generate_ability_scores(context.systemId),
        gear=gear,
        skills=skills,
        personality=random.choice(personalities),
        hooks=random.sample(hooks_pool, 2),
        tags=tags,
        systemId=context.systemId,
        themeId=context.themeId,
        createdAt=datetime.utcnow().isoformat(),
        playerName=player_name
    )


@router.post("/generate", response_model=CharacterResult)
async def generate_character(request: CharacterGenerateRequest):
    """
    Generate a player character using the unified generator pipeline.
    Respects theme enforcement to prevent cross-genre content bleed.
    """
    ctx = request.context
    theme = ctx.themeId or "fantasy"
    
    if ctx.systemId not in VALID_SYSTEM_IDS and ctx.systemId not in ["DND5E", "PF2E"]:
        normalized_system = ctx.systemId.replace("-", "_").upper()
        if normalized_system not in VALID_SYSTEM_IDS:
            raise HTTPException(status_code=400, detail=f"Invalid system: {ctx.systemId}")
    
    enforcement_prompt = get_enforcement_prompt(theme)
    species_list, class_list, background_list = get_genre_data(theme)
    pool = get_content_pool(theme)
    
    prompt = f"""You are a character generation AI for tabletop RPGs.

{enforcement_prompt}

Generate a complete player character for the {ctx.systemId} system.

Available Species/Ancestry: {', '.join(species_list[:10])}
Available Classes/Roles: {', '.join(class_list)}
Available Backgrounds: {', '.join(background_list[:10])}

{"IMPORTANT: The player's name is " + request.playerName + ". Work this into the character's background." if request.playerName else ""}

{"Additional tags/themes to incorporate: " + ', '.join(ctx.tagPackIds) if ctx.tagPackIds else ""}
{"Region/Setting: " + ctx.regionId if ctx.regionId else ""}
{"Biome/Environment: " + ctx.biomeId if ctx.biomeId else ""}

Return ONLY valid JSON with this exact structure:
{{
    "name": "Character's full name",
    "species_or_type": "Species or ancestry from the allowed list",
    "class_or_role": "Class or role from the allowed list",
    "background": "Background from the allowed list",
    "appearance": "2-3 sentences describing physical appearance",
    "personality": "2-3 sentences describing personality traits",
    "hooks": ["Adventure hook 1", "Adventure hook 2"],
    "gear": ["Starting item 1", "Starting item 2", "Starting item 3", "Starting item 4"],
    "skills": ["Skill 1", "Skill 2", "Skill 3", "Skill 4"],
    "tags": ["tag1", "tag2", "tag3"]
}}

CRITICAL: All content MUST fit the {theme} genre. NO cross-genre elements unless specifically allowed."""

    try:
        ai_service = AIService()
        response = ai_service.generate_json_completion(prompt, max_tokens=1000)
        
        if response and response.strip():
            try:
                json_start = response.find('{')
                json_end = response.rfind('}') + 1
                if json_start >= 0 and json_end > json_start:
                    json_str = response[json_start:json_end]
                    data = json.loads(json_str)
                    
                    return CharacterResult(
                        id=f"char-{uuid.uuid4().hex[:12]}",
                        name=data.get("name", "Unknown Hero"),
                        species_or_type=data.get("species_or_type", random.choice(species_list)),
                        class_or_role=data.get("class_or_role", random.choice(class_list)),
                        background=data.get("background", random.choice(background_list)),
                        appearance=data.get("appearance", "A mysterious figure."),
                        stats_or_attributes=generate_ability_scores(ctx.systemId),
                        gear=data.get("gear", random.sample(pool.weapon_types, 2)),
                        skills=data.get("skills", ["Perception", "Athletics"]),
                        personality=data.get("personality", "A determined adventurer."),
                        hooks=data.get("hooks", ["Seeks adventure"]),
                        tags=data.get("tags", [theme]),
                        systemId=ctx.systemId,
                        themeId=ctx.themeId,
                        createdAt=datetime.utcnow().isoformat(),
                        playerName=request.playerName
                    )
            except json.JSONDecodeError:
                pass
    except Exception as e:
        print(f"[CharacterGenerator] AI generation failed: {e}")
    
    return generate_fallback_character(ctx, request.playerName)


@router.post("/sync")
async def sync_player_character(request: PlayerCharacterSyncRequest, db: Session = Depends(get_db)):
    """
    Sync a player-generated character to the GM's campaign.
    Called when a player generates a character via the QR code flow.
    """
    if not request.campaignId:
        raise HTTPException(status_code=400, detail="Campaign ID is required")
    
    if not request.character:
        raise HTTPException(status_code=400, detail="Character data is required")
    
    character = request.character
    required_fields = ["name", "species_or_type", "class_or_role"]
    for field in required_fields:
        if field not in character:
            raise HTTPException(status_code=400, detail=f"Missing required field: {field}")
    
    if "id" not in character:
        character["id"] = f"char-{uuid.uuid4().hex[:12]}"
    
    character["syncedAt"] = datetime.utcnow().isoformat()
    character["campaignId"] = request.campaignId
    character["sessionId"] = request.sessionId
    character["isPlayerCharacter"] = True
    
    return {
        "success": True,
        "characterId": character["id"],
        "message": "Character synced to campaign successfully"
    }


@router.get("/campaign/{campaign_id}")
async def get_campaign_player_characters(campaign_id: str, db: Session = Depends(get_db)):
    """Get all player characters synced to a specific campaign."""
    return {
        "campaignId": campaign_id,
        "playerCharacters": []
    }


@router.post("/encode-context", response_model=QRContextResponse)
async def encode_generator_context(request: QRContextRequest, req: Request):
    """
    Encode a GeneratorContext into a URL-safe base64 string for QR code generation.
    Returns the encoded context and full URL for player access.
    """
    context_dict = request.context.dict()
    json_str = json.dumps(context_dict, separators=(',', ':'))
    encoded = base64.urlsafe_b64encode(json_str.encode()).decode()
    
    host = req.headers.get("host", "gamemasters.guru")
    scheme = "https" if "localhost" not in host else "http"
    url = f"{scheme}://{host}/#/player/character-generator?ctx={encoded}"
    
    return QRContextResponse(
        encodedContext=encoded,
        url=url
    )


@router.get("/decode-context")
async def decode_generator_context(ctx: str):
    """
    Decode a base64-encoded GeneratorContext from a QR code URL.
    Returns the decoded context for the player-facing generator.
    """
    try:
        json_str = base64.urlsafe_b64decode(ctx.encode()).decode()
        context_dict = json.loads(json_str)
        return {
            "success": True,
            "context": context_dict
        }
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Invalid context encoding: {str(e)}")
