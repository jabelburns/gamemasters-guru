"""
Theme-Aware Shop/Establishment Generators API Router
Provides 6 new shop generators with full theme adaptation:
1. Blacksmith / Armory
2. Apothecary / Medical Shop
3. Bookstore / Library / Archive
4. Stables / Vehicle Depot
5. Shipwright / Dockyard / Spaceport
6. Café / Tavern / Cantina (separate from existing Tavern generator)

All generators produce: Name, Owner, Services, Price list, Atmosphere, Plot Hooks, and 3-5 unique specials.
"""
from fastapi import APIRouter, HTTPException, Depends, Request
from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
from sqlalchemy.orm import Session
import json
import os

from app.database import get_db
from app.models import (
    Blacksmith, Apothecary, Bookshop, Stables, Shipwright, Cafe, User
)
from app.services.ai import AIService, get_system_display_name
from app.game_config.themes import classify_theme, get_world_mode_context
from app.game_config.game_systems import VALID_SYSTEM_IDS
from app.utils.object_storage import ObjectStorageService, OBJECT_STORAGE_AVAILABLE

router = APIRouter(prefix="/api", tags=["shops"])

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
        print(f"[SHOPS] Created default_user in users table")
    return DEFAULT_USER_ID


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
        print(f"[SHOPS] Image upload error: {e}")
        return f"/generated/{os.path.basename(local_path)}"


def build_theme_context(theme: str) -> str:
    """Build theme context description for AI prompts."""
    world_ctx = get_world_mode_context(theme)
    return f"""SETTING: {world_ctx.get('setting', 'genre-appropriate setting')}
TECH LEVEL: {world_ctx.get('tech_level', 'genre-appropriate technology')}
AESTHETIC: {world_ctx.get('aesthetic', 'genre-appropriate')}
CURRENCY: {world_ctx.get('currency', 'standard currency')}

All names, descriptions, and details MUST fit this {theme} theme."""


THEME_SHOP_TYPES = {
    "blacksmith": {
        "fantasy": ("Blacksmith", "forge, anvil, weapon racks, glowing coals, hanging armor"),
        "dark_fantasy": ("Dark Forge", "cursed flames, bone-inlaid anvil, shadow-touched weapons"),
        "horror": ("Cursed Blade Vendor", "blood-stained tools, whispering weapons, eerie glow"),
        "scifi": ("Weapons Depot", "plasma forges, holographic displays, energy weapon racks"),
        "cyberpunk": ("Chrome Shop", "neon lights, cybernetic upgrades, neural interfaces"),
        "modern": ("Tactical Supply", "gun cases, ballistic armor, military gear"),
        "post_apoc": ("Scrapyard Gearwright", "salvaged metal, improvised weapons, radiation-resistant gear"),
        "steampunk": ("Steam Armory", "brass fittings, clockwork weapons, steam-powered forges"),
        "wuxia": ("Weapon Master's Hall", "elegant blades, training dummies, calligraphy scrolls"),
    },
    "apothecary": {
        "fantasy": ("Apothecary", "herb bundles, bubbling cauldrons, crystal vials, mystical ingredients"),
        "dark_fantasy": ("Witch's Hut", "cursed ingredients, dark potions, forbidden herbs"),
        "horror": ("Occult Healer", "forbidden concoctions, eldritch ingredients, blood vials"),
        "scifi": ("Medical Nanotech Lab", "bio-printers, nano-injectors, sterile pods"),
        "cyberpunk": ("Stim Shop", "augmentation fluids, combat stims, neural boosters"),
        "modern": ("Pharmacy", "prescription counter, vitamin shelves, holistic remedies"),
        "post_apoc": ("Wasteland Medic", "rad-away, salvaged meds, mutagen antidotes"),
        "steampunk": ("Alchemist's Workshop", "brass distillers, steam-powered mixers, aetheric compounds"),
        "wuxia": ("Herbalist's Sanctum", "chi-enhancing herbs, meditation incense, healing teas"),
    },
    "bookshop": {
        "fantasy": ("Scroll Shop", "ancient tomes, magical scrolls, dusty shelves, candlelight"),
        "dark_fantasy": ("Forbidden Library", "chained books, cursed texts, whispered secrets"),
        "horror": ("Forbidden Tomes Cellar", "eldritch manuscripts, sanity-testing texts, occult knowledge"),
        "scifi": ("Data Archive", "holographic terminals, memory cores, AI librarians"),
        "cyberpunk": ("Encrypted Knowledge Den", "data chips, black market intel, hacker terminals"),
        "modern": ("Rare Books Shop", "first editions, manuscript archives, reading nooks"),
        "post_apoc": ("Salvaged Knowledge Cache", "pre-war texts, technical manuals, survivor journals"),
        "steampunk": ("Pneumatic Library", "brass tubes, automated shelves, aetheric catalogs"),
        "wuxia": ("Lorekeeper's Pavilion", "martial arts manuals, poetry scrolls, meditation guides"),
    },
    "stables": {
        "fantasy": ("Stables", "hay bales, horse stalls, carriage yard, tack room"),
        "dark_fantasy": ("Shadow Mount Pens", "nightmare steeds, dire wolves, cursed beasts"),
        "horror": ("Cursed Livery", "ghostly horses, undead mounts, spectral carriages"),
        "scifi": ("Starship Dock", "landing pads, fuel stations, cargo bays"),
        "cyberpunk": ("Motorcycle Hive", "hoverbikes, drone taxis, neural-linked vehicles"),
        "modern": ("Vehicle Depot", "car lots, service bays, rental fleet"),
        "post_apoc": ("Salvaged Vehicle Yard", "rusted trucks, jury-rigged bikes, armored transports"),
        "steampunk": ("Steam Carriage House", "brass vehicles, clockwork horses, aether-powered carts"),
        "wuxia": ("Mount Master's Compound", "war horses, exotic beasts, palanquin services"),
    },
    "shipwright": {
        "fantasy": ("Boatbuilder", "dry dock, ship hulls, rigging supplies, tar barrels"),
        "dark_fantasy": ("Ghost Ship Dock", "cursed vessels, undead crews, shadow sails"),
        "horror": ("Haunted Harbor", "spectral ships, drowned sailors, fog-shrouded berths"),
        "scifi": ("Spaceport Bay", "docking clamps, fuel umbilicals, repair drones"),
        "cyberpunk": ("Orbital Garage", "modular craft, hack-resistant systems, stealth plating"),
        "modern": ("Marina Repair Shop", "yacht berths, engine lifts, navigation equipment"),
        "post_apoc": ("Floating Scrap Dock", "salvaged hulls, improvised rafts, water purifiers"),
        "steampunk": ("Aether Shipyard", "brass propellers, steam engines, dirigible hangars"),
        "wuxia": ("River Master's Wharf", "elegant junks, dragon boats, river guides"),
    },
    "cafe": {
        "fantasy": ("Tea House", "cozy hearth, wooden tables, aromatic brews, soft music"),
        "dark_fantasy": ("Shadow Lounge", "dim corners, bitter drinks, whispered deals"),
        "horror": ("Haunted Supperhouse", "creaking floorboards, cold spots, phantom servers"),
        "scifi": ("Spaceport Cantina", "alien clientele, exotic drinks, universal translators"),
        "cyberpunk": ("Neon Dive Bar", "holographic dancers, synth-alcohol, data deals"),
        "modern": ("Coffee Shop", "espresso machines, laptop tables, comfortable seating"),
        "post_apoc": ("Bunker Diner", "canned food, purified water, survivor stories"),
        "steampunk": ("Clockwork Cafe", "brass tea services, mechanical waiters, gear-themed decor"),
        "wuxia": ("Wanderer's Rest", "elegant tea ceremony, martial artists, story exchange"),
    },
}


def get_theme_shop_context(shop_type: str, theme: str) -> tuple:
    """Get theme-appropriate shop name and description."""
    theme_class = classify_theme(theme)
    shop_themes = THEME_SHOP_TYPES.get(shop_type, {})
    return shop_themes.get(theme_class, shop_themes.get("fantasy", ("Shop", "generic shop")))


# ===== REQUEST/RESPONSE MODELS =====

class BlacksmithRequest(BaseModel):
    system: str = "DND_5E"
    theme: str = "fantasy"
    specialty: str = "general"
    campaign_id: Optional[str] = None


class BlacksmithResponse(BaseModel):
    id: str
    name: str
    shop_type: str
    specialty: str
    exterior: str
    interior: str
    owner_data: Dict[str, Any]
    staff: List[Dict[str, Any]]
    inventory: List[Dict[str, Any]]
    services: List[Dict[str, Any]]
    specials: List[str]
    adventure_hooks: List[str]
    image_path: Optional[str] = None


class ApothecaryRequest(BaseModel):
    system: str = "DND_5E"
    theme: str = "fantasy"
    specialty: str = "general"
    campaign_id: Optional[str] = None


class ApothecaryResponse(BaseModel):
    id: str
    name: str
    shop_type: str
    specialty: str
    exterior: str
    interior: str
    owner_data: Dict[str, Any]
    staff: List[Dict[str, Any]]
    inventory: List[Dict[str, Any]]
    services: List[Dict[str, Any]]
    specials: List[str]
    adventure_hooks: List[str]
    image_path: Optional[str] = None


class BookshopRequest(BaseModel):
    system: str = "DND_5E"
    theme: str = "fantasy"
    specialty: str = "general"
    campaign_id: Optional[str] = None


class BookshopResponse(BaseModel):
    id: str
    name: str
    shop_type: str
    specialty: str
    exterior: str
    interior: str
    owner_data: Dict[str, Any]
    staff: List[Dict[str, Any]]
    inventory: List[Dict[str, Any]]
    services: List[Dict[str, Any]]
    specials: List[str]
    adventure_hooks: List[str]
    image_path: Optional[str] = None


class StablesRequest(BaseModel):
    system: str = "DND_5E"
    theme: str = "fantasy"
    specialty: str = "general"
    campaign_id: Optional[str] = None


class StablesResponse(BaseModel):
    id: str
    name: str
    shop_type: str
    specialty: str
    exterior: str
    interior: str
    owner_data: Dict[str, Any]
    staff: List[Dict[str, Any]]
    inventory: List[Dict[str, Any]]
    services: List[Dict[str, Any]]
    specials: List[str]
    adventure_hooks: List[str]
    image_path: Optional[str] = None


class ShipwrightRequest(BaseModel):
    system: str = "DND_5E"
    theme: str = "fantasy"
    specialty: str = "general"
    campaign_id: Optional[str] = None


class ShipwrightResponse(BaseModel):
    id: str
    name: str
    shop_type: str
    specialty: str
    exterior: str
    interior: str
    owner_data: Dict[str, Any]
    staff: List[Dict[str, Any]]
    inventory: List[Dict[str, Any]]
    services: List[Dict[str, Any]]
    specials: List[str]
    adventure_hooks: List[str]
    image_path: Optional[str] = None


class CafeRequest(BaseModel):
    system: str = "DND_5E"
    theme: str = "fantasy"
    atmosphere: str = "cozy"
    campaign_id: Optional[str] = None


class CafeResponse(BaseModel):
    id: str
    name: str
    shop_type: str
    atmosphere: str
    exterior: str
    interior: str
    owner_data: Dict[str, Any]
    staff: List[Dict[str, Any]]
    regulars: List[Dict[str, Any]]
    menu: Dict[str, Any]
    services: List[Dict[str, Any]]
    specials: List[str]
    adventure_hooks: List[str]
    image_path: Optional[str] = None


# ===== BLACKSMITH GENERATOR =====

@router.post("/blacksmith", response_model=BlacksmithResponse)
def generate_blacksmith(request: BlacksmithRequest, db: Session = Depends(get_db)):
    """Generate a theme-aware blacksmith, armory, or weapons shop."""
    if request.system not in VALID_SYSTEM_IDS:
        raise HTTPException(status_code=400, detail=f"Invalid system: {request.system}")
    
    user_id = ensure_default_user_exists(db)
    theme_context = build_theme_context(request.theme)
    world_ctx = get_world_mode_context(request.theme)
    shop_name, shop_desc = get_theme_shop_context("blacksmith", request.theme)
    
    specialty_descs = {
        "general": "a general-purpose shop with weapons, armor, and repairs",
        "weapons": "specialized in blades, ranged weapons, and custom weaponry",
        "armor": "focused on protective gear, shields, and defensive equipment",
        "shields": "master of defensive crafts, shields, and barrier equipment",
        "custom": "takes custom orders for unique, personalized equipment"
    }
    specialty_desc = specialty_descs.get(request.specialty, specialty_descs["general"])
    
    prompt = f"""You are creating a {shop_name} for a TTRPG campaign.

{theme_context}

Shop Type: {shop_name} - {shop_desc}
Specialty: {request.specialty} - {specialty_desc}

Generate a complete establishment. Return ONLY valid JSON:
{{
  "name": "Evocative shop name fitting the {request.theme} theme",
  "shop_type": "{shop_name.lower()}",
  "exterior": "2-3 sentences describing the outside appearance, signage, and atmosphere",
  "interior": "2-3 sentences describing the workshop, displays, and environment",
  "owner": {{
    "name": "Owner's name",
    "description": "Physical appearance and demeanor",
    "personality": "Key personality traits",
    "secret": "Hidden motivation, past, or connection"
  }},
  "staff": [
    {{"role": "apprentice/assistant", "name": "Name", "personality": "Brief description"}}
  ],
  "inventory": [
    {{"name": "Item name", "type": "weapon/armor/shield/accessory", "quality": "common/fine/masterwork", "price": "Price in theme-appropriate currency"}},
    {{"name": "Another item", "type": "type", "quality": "quality", "price": "price"}}
  ],
  "services": [
    {{"service": "Repair", "price": "Price", "description": "Brief description"}},
    {{"service": "Custom order", "price": "Price range", "description": "What they can create"}}
  ],
  "specials": [
    "Unique signature item or service 1 with brief description",
    "Unique signature item or service 2 with brief description",
    "Unique signature item or service 3 with brief description"
  ],
  "adventure_hooks": [
    "Plot hook involving the shop or owner",
    "Another adventure opportunity",
    "Third quest hook"
  ]
}}

Requirements:
- Name should be memorable and fit {world_ctx['setting']} setting
- Include 4-6 inventory items appropriate to the theme
- 3-5 unique specials that make this shop stand out
- All content must be SRD-safe"""

    ai = AIService()
    result = ai.generate_json_completion(prompt, max_tokens=2000)
    
    try:
        data = json.loads(result)
        name = data.get("name", f"Unknown {shop_name}")
        shop_type = data.get("shop_type", shop_name.lower())
        exterior = data.get("exterior", "A sturdy building with smoke rising from the chimney.")
        interior = data.get("interior", "The heat from the forge fills the room.")
        owner_data = data.get("owner", {"name": "Unknown", "description": "", "personality": "", "secret": ""})
        staff = data.get("staff", [])
        inventory = data.get("inventory", [])
        services = data.get("services", [])
        specials = data.get("specials", [])
        adventure_hooks = data.get("adventure_hooks", [])
    except (json.JSONDecodeError, KeyError):
        name = f"Unknown {shop_name}"
        shop_type = shop_name.lower()
        exterior = "A sturdy building."
        interior = "A working forge."
        owner_data = {}
        staff = []
        inventory = []
        services = []
        specials = []
        adventure_hooks = []
    
    local_image = ai.generate_generator_image(
        "blacksmith", name, f"{shop_name} interior with {shop_desc}",
        request.theme, GENERATED_DIR
    )
    final_image = upload_image_to_storage(local_image, "blacksmiths") if local_image else None
    
    db_item = Blacksmith(
        user_id=user_id,
        campaign_id=request.campaign_id,
        name=name,
        system=request.system,
        genre_theme=request.theme,
        shop_type=shop_type,
        specialty=request.specialty,
        exterior=exterior,
        interior=interior,
        owner_data=json.dumps(owner_data),
        staff=json.dumps(staff),
        inventory=json.dumps(inventory),
        services=json.dumps(services),
        specials=json.dumps(specials),
        adventure_hooks=json.dumps(adventure_hooks),
        image_path=final_image,
        image_prompt=f"{shop_name}: {name}"
    )
    db.add(db_item)
    db.commit()
    db.refresh(db_item)
    
    return BlacksmithResponse(
        id=db_item.id,
        name=name,
        shop_type=shop_type,
        specialty=request.specialty,
        exterior=exterior,
        interior=interior,
        owner_data=owner_data,
        staff=staff,
        inventory=inventory,
        services=services,
        specials=specials,
        adventure_hooks=adventure_hooks,
        image_path=final_image
    )


# ===== APOTHECARY GENERATOR =====

@router.post("/apothecary", response_model=ApothecaryResponse)
def generate_apothecary(request: ApothecaryRequest, db: Session = Depends(get_db)):
    """Generate a theme-aware apothecary, alchemist, or medical shop."""
    if request.system not in VALID_SYSTEM_IDS:
        raise HTTPException(status_code=400, detail=f"Invalid system: {request.system}")
    
    user_id = ensure_default_user_exists(db)
    theme_context = build_theme_context(request.theme)
    world_ctx = get_world_mode_context(request.theme)
    shop_name, shop_desc = get_theme_shop_context("apothecary", request.theme)
    
    specialty_descs = {
        "general": "a general-purpose healing and potion shop",
        "potions": "specialized in magical or technological healing solutions",
        "herbs": "focused on natural remedies and botanical medicine",
        "augments": "deals in body modifications and enhancements",
        "forbidden": "offers questionable or illegal substances"
    }
    specialty_desc = specialty_descs.get(request.specialty, specialty_descs["general"])
    
    prompt = f"""You are creating a {shop_name} for a TTRPG campaign.

{theme_context}

Shop Type: {shop_name} - {shop_desc}
Specialty: {request.specialty} - {specialty_desc}

Generate a complete establishment. Return ONLY valid JSON:
{{
  "name": "Evocative shop name fitting the {request.theme} theme",
  "shop_type": "{shop_name.lower()}",
  "exterior": "2-3 sentences describing the outside appearance and atmosphere",
  "interior": "2-3 sentences describing the interior, ingredients, and equipment",
  "owner": {{
    "name": "Owner's name",
    "description": "Physical appearance and demeanor",
    "personality": "Key personality traits",
    "secret": "Hidden motivation, past, or connection"
  }},
  "staff": [
    {{"role": "assistant/apprentice", "name": "Name", "personality": "Brief description"}}
  ],
  "inventory": [
    {{"name": "Item name", "type": "potion/herb/medicine/augment", "effect": "What it does", "price": "Price"}},
    {{"name": "Another item", "type": "type", "effect": "effect", "price": "price"}}
  ],
  "services": [
    {{"service": "Healing", "price": "Price", "description": "Treatment offered"}},
    {{"service": "Custom brew", "price": "Price range", "description": "What they can create"}}
  ],
  "specials": [
    "Unique concoction or treatment 1 with brief description",
    "Unique concoction or treatment 2 with brief description",
    "Unique concoction or treatment 3 with brief description"
  ],
  "adventure_hooks": [
    "Plot hook involving the shop or owner",
    "Another adventure opportunity",
    "Third quest hook"
  ]
}}

Requirements:
- Name should be memorable and fit {world_ctx['setting']} setting
- Include 4-6 inventory items appropriate to the theme
- 3-5 unique specials that make this shop stand out
- All content must be SRD-safe"""

    ai = AIService()
    result = ai.generate_json_completion(prompt, max_tokens=2000)
    
    try:
        data = json.loads(result)
        name = data.get("name", f"Unknown {shop_name}")
        shop_type = data.get("shop_type", shop_name.lower())
        exterior = data.get("exterior", "A mysterious shop with strange smells wafting out.")
        interior = data.get("interior", "Shelves lined with bottles and jars.")
        owner_data = data.get("owner", {"name": "Unknown", "description": "", "personality": "", "secret": ""})
        staff = data.get("staff", [])
        inventory = data.get("inventory", [])
        services = data.get("services", [])
        specials = data.get("specials", [])
        adventure_hooks = data.get("adventure_hooks", [])
    except (json.JSONDecodeError, KeyError):
        name = f"Unknown {shop_name}"
        shop_type = shop_name.lower()
        exterior = "A mysterious building."
        interior = "Shelves of potions."
        owner_data = {}
        staff = []
        inventory = []
        services = []
        specials = []
        adventure_hooks = []
    
    local_image = ai.generate_generator_image(
        "apothecary", name, f"{shop_name} interior with {shop_desc}",
        request.theme, GENERATED_DIR
    )
    final_image = upload_image_to_storage(local_image, "apothecaries") if local_image else None
    
    db_item = Apothecary(
        user_id=user_id,
        campaign_id=request.campaign_id,
        name=name,
        system=request.system,
        genre_theme=request.theme,
        shop_type=shop_type,
        specialty=request.specialty,
        exterior=exterior,
        interior=interior,
        owner_data=json.dumps(owner_data),
        staff=json.dumps(staff),
        inventory=json.dumps(inventory),
        services=json.dumps(services),
        specials=json.dumps(specials),
        adventure_hooks=json.dumps(adventure_hooks),
        image_path=final_image,
        image_prompt=f"{shop_name}: {name}"
    )
    db.add(db_item)
    db.commit()
    db.refresh(db_item)
    
    return ApothecaryResponse(
        id=db_item.id,
        name=name,
        shop_type=shop_type,
        specialty=request.specialty,
        exterior=exterior,
        interior=interior,
        owner_data=owner_data,
        staff=staff,
        inventory=inventory,
        services=services,
        specials=specials,
        adventure_hooks=adventure_hooks,
        image_path=final_image
    )


# ===== BOOKSHOP GENERATOR =====

@router.post("/bookshop", response_model=BookshopResponse)
def generate_bookshop(request: BookshopRequest, db: Session = Depends(get_db)):
    """Generate a theme-aware bookstore, library, or archive."""
    if request.system not in VALID_SYSTEM_IDS:
        raise HTTPException(status_code=400, detail=f"Invalid system: {request.system}")
    
    user_id = ensure_default_user_exists(db)
    theme_context = build_theme_context(request.theme)
    world_ctx = get_world_mode_context(request.theme)
    shop_name, shop_desc = get_theme_shop_context("bookshop", request.theme)
    
    specialty_descs = {
        "general": "a general collection of books and knowledge",
        "arcane": "focused on magical texts and spellcraft",
        "history": "specializes in historical records and lore",
        "forbidden": "deals in dangerous or banned knowledge",
        "encrypted": "handles secret or encoded information"
    }
    specialty_desc = specialty_descs.get(request.specialty, specialty_descs["general"])
    
    prompt = f"""You are creating a {shop_name} for a TTRPG campaign.

{theme_context}

Shop Type: {shop_name} - {shop_desc}
Specialty: {request.specialty} - {specialty_desc}

Generate a complete establishment. Return ONLY valid JSON:
{{
  "name": "Evocative shop name fitting the {request.theme} theme",
  "shop_type": "{shop_name.lower()}",
  "exterior": "2-3 sentences describing the outside appearance and atmosphere",
  "interior": "2-3 sentences describing the shelves, organization, and ambiance",
  "owner": {{
    "name": "Owner's name",
    "description": "Physical appearance and demeanor",
    "personality": "Key personality traits",
    "secret": "Hidden motivation, past, or connection"
  }},
  "staff": [
    {{"role": "librarian/assistant", "name": "Name", "personality": "Brief description"}}
  ],
  "inventory": [
    {{"title": "Book/scroll title", "type": "tome/scroll/data/manuscript", "rarity": "common/uncommon/rare", "price": "Price"}},
    {{"title": "Another item", "type": "type", "rarity": "rarity", "price": "price"}}
  ],
  "services": [
    {{"service": "Research assistance", "price": "Price", "description": "How they help"}},
    {{"service": "Book binding/data recovery", "price": "Price", "description": "Restoration services"}}
  ],
  "specials": [
    "Unique rare book or service 1 with brief description",
    "Unique rare book or service 2 with brief description",
    "Unique rare book or service 3 with brief description"
  ],
  "adventure_hooks": [
    "Plot hook involving the shop or owner",
    "Another adventure opportunity",
    "Third quest hook"
  ]
}}

Requirements:
- Name should be memorable and fit {world_ctx['setting']} setting
- Include 4-6 inventory items appropriate to the theme
- 3-5 unique specials that make this shop stand out
- All content must be SRD-safe"""

    ai = AIService()
    result = ai.generate_json_completion(prompt, max_tokens=2000)
    
    try:
        data = json.loads(result)
        name = data.get("name", f"Unknown {shop_name}")
        shop_type = data.get("shop_type", shop_name.lower())
        exterior = data.get("exterior", "A quiet building with weathered sign.")
        interior = data.get("interior", "Shelves of books stretch to the ceiling.")
        owner_data = data.get("owner", {"name": "Unknown", "description": "", "personality": "", "secret": ""})
        staff = data.get("staff", [])
        inventory = data.get("inventory", [])
        services = data.get("services", [])
        specials = data.get("specials", [])
        adventure_hooks = data.get("adventure_hooks", [])
    except (json.JSONDecodeError, KeyError):
        name = f"Unknown {shop_name}"
        shop_type = shop_name.lower()
        exterior = "A quiet building."
        interior = "Rows of books."
        owner_data = {}
        staff = []
        inventory = []
        services = []
        specials = []
        adventure_hooks = []
    
    local_image = ai.generate_generator_image(
        "bookshop", name, f"{shop_name} interior with {shop_desc}",
        request.theme, GENERATED_DIR
    )
    final_image = upload_image_to_storage(local_image, "bookshops") if local_image else None
    
    db_item = Bookshop(
        user_id=user_id,
        campaign_id=request.campaign_id,
        name=name,
        system=request.system,
        genre_theme=request.theme,
        shop_type=shop_type,
        specialty=request.specialty,
        exterior=exterior,
        interior=interior,
        owner_data=json.dumps(owner_data),
        staff=json.dumps(staff),
        inventory=json.dumps(inventory),
        services=json.dumps(services),
        specials=json.dumps(specials),
        adventure_hooks=json.dumps(adventure_hooks),
        image_path=final_image,
        image_prompt=f"{shop_name}: {name}"
    )
    db.add(db_item)
    db.commit()
    db.refresh(db_item)
    
    return BookshopResponse(
        id=db_item.id,
        name=name,
        shop_type=shop_type,
        specialty=request.specialty,
        exterior=exterior,
        interior=interior,
        owner_data=owner_data,
        staff=staff,
        inventory=inventory,
        services=services,
        specials=specials,
        adventure_hooks=adventure_hooks,
        image_path=final_image
    )


# ===== STABLES GENERATOR =====

@router.post("/stables", response_model=StablesResponse)
def generate_stables(request: StablesRequest, db: Session = Depends(get_db)):
    """Generate a theme-aware stables, vehicle depot, or transport hub."""
    if request.system not in VALID_SYSTEM_IDS:
        raise HTTPException(status_code=400, detail=f"Invalid system: {request.system}")
    
    user_id = ensure_default_user_exists(db)
    theme_context = build_theme_context(request.theme)
    world_ctx = get_world_mode_context(request.theme)
    shop_name, shop_desc = get_theme_shop_context("stables", request.theme)
    
    specialty_descs = {
        "general": "a general-purpose mount/vehicle provider",
        "warhorses": "specialized in combat-ready mounts or military vehicles",
        "speeders": "focused on fast transportation",
        "cargo": "handles heavy hauling and transport",
        "salvage": "deals in repaired or modified mounts/vehicles"
    }
    specialty_desc = specialty_descs.get(request.specialty, specialty_descs["general"])
    
    prompt = f"""You are creating a {shop_name} for a TTRPG campaign.

{theme_context}

Shop Type: {shop_name} - {shop_desc}
Specialty: {request.specialty} - {specialty_desc}

Generate a complete establishment. Return ONLY valid JSON:
{{
  "name": "Evocative shop name fitting the {request.theme} theme",
  "shop_type": "{shop_name.lower()}",
  "exterior": "2-3 sentences describing the grounds and facilities",
  "interior": "2-3 sentences describing the stalls/bays and equipment",
  "owner": {{
    "name": "Owner's name",
    "description": "Physical appearance and demeanor",
    "personality": "Key personality traits",
    "secret": "Hidden motivation, past, or connection"
  }},
  "staff": [
    {{"role": "stablehand/mechanic", "name": "Name", "personality": "Brief description"}}
  ],
  "inventory": [
    {{"name": "Mount/vehicle name", "type": "horse/speeder/cart/etc", "condition": "excellent/good/fair", "price": "Price"}},
    {{"name": "Another mount/vehicle", "type": "type", "condition": "condition", "price": "price"}}
  ],
  "services": [
    {{"service": "Boarding/storage", "price": "Price per day", "description": "Care provided"}},
    {{"service": "Grooming/maintenance", "price": "Price", "description": "What's included"}}
  ],
  "specials": [
    "Unique mount or vehicle 1 with brief description",
    "Unique mount or vehicle 2 with brief description",
    "Unique mount or vehicle 3 with brief description"
  ],
  "adventure_hooks": [
    "Plot hook involving the establishment or owner",
    "Another adventure opportunity",
    "Third quest hook"
  ]
}}

Requirements:
- Name should be memorable and fit {world_ctx['setting']} setting
- Include 4-6 mounts/vehicles appropriate to the theme
- 3-5 unique specials that make this establishment stand out
- All content must be SRD-safe"""

    ai = AIService()
    result = ai.generate_json_completion(prompt, max_tokens=2000)
    
    try:
        data = json.loads(result)
        name = data.get("name", f"Unknown {shop_name}")
        shop_type = data.get("shop_type", shop_name.lower())
        exterior = data.get("exterior", "A large facility with fenced areas.")
        interior = data.get("interior", "Stalls and equipment fill the space.")
        owner_data = data.get("owner", {"name": "Unknown", "description": "", "personality": "", "secret": ""})
        staff = data.get("staff", [])
        inventory = data.get("inventory", [])
        services = data.get("services", [])
        specials = data.get("specials", [])
        adventure_hooks = data.get("adventure_hooks", [])
    except (json.JSONDecodeError, KeyError):
        name = f"Unknown {shop_name}"
        shop_type = shop_name.lower()
        exterior = "A large facility."
        interior = "Storage areas."
        owner_data = {}
        staff = []
        inventory = []
        services = []
        specials = []
        adventure_hooks = []
    
    local_image = ai.generate_generator_image(
        "stables", name, f"{shop_name} with {shop_desc}",
        request.theme, GENERATED_DIR
    )
    final_image = upload_image_to_storage(local_image, "stables") if local_image else None
    
    db_item = Stables(
        user_id=user_id,
        campaign_id=request.campaign_id,
        name=name,
        system=request.system,
        genre_theme=request.theme,
        shop_type=shop_type,
        specialty=request.specialty,
        exterior=exterior,
        interior=interior,
        owner_data=json.dumps(owner_data),
        staff=json.dumps(staff),
        inventory=json.dumps(inventory),
        services=json.dumps(services),
        specials=json.dumps(specials),
        adventure_hooks=json.dumps(adventure_hooks),
        image_path=final_image,
        image_prompt=f"{shop_name}: {name}"
    )
    db.add(db_item)
    db.commit()
    db.refresh(db_item)
    
    return StablesResponse(
        id=db_item.id,
        name=name,
        shop_type=shop_type,
        specialty=request.specialty,
        exterior=exterior,
        interior=interior,
        owner_data=owner_data,
        staff=staff,
        inventory=inventory,
        services=services,
        specials=specials,
        adventure_hooks=adventure_hooks,
        image_path=final_image
    )


# ===== SHIPWRIGHT GENERATOR =====

@router.post("/shipwright", response_model=ShipwrightResponse)
def generate_shipwright(request: ShipwrightRequest, db: Session = Depends(get_db)):
    """Generate a theme-aware shipwright, dockyard, or spaceport bay."""
    if request.system not in VALID_SYSTEM_IDS:
        raise HTTPException(status_code=400, detail=f"Invalid system: {request.system}")
    
    user_id = ensure_default_user_exists(db)
    theme_context = build_theme_context(request.theme)
    world_ctx = get_world_mode_context(request.theme)
    shop_name, shop_desc = get_theme_shop_context("shipwright", request.theme)
    
    specialty_descs = {
        "general": "a general shipbuilding and repair facility",
        "warships": "specialized in military vessels",
        "cargo": "focused on transport and hauling vessels",
        "luxury": "builds high-end pleasure craft",
        "salvage": "repairs and refurbishes damaged vessels"
    }
    specialty_desc = specialty_descs.get(request.specialty, specialty_descs["general"])
    
    prompt = f"""You are creating a {shop_name} for a TTRPG campaign.

{theme_context}

Shop Type: {shop_name} - {shop_desc}
Specialty: {request.specialty} - {specialty_desc}

Generate a complete establishment. Return ONLY valid JSON:
{{
  "name": "Evocative shop name fitting the {request.theme} theme",
  "shop_type": "{shop_name.lower()}",
  "exterior": "2-3 sentences describing the docks, facilities, and atmosphere",
  "interior": "2-3 sentences describing the workshop, drydock, or repair bays",
  "owner": {{
    "name": "Owner's name",
    "description": "Physical appearance and demeanor",
    "personality": "Key personality traits",
    "secret": "Hidden motivation, past, or connection"
  }},
  "staff": [
    {{"role": "shipwright/technician", "name": "Name", "personality": "Brief description"}}
  ],
  "inventory": [
    {{"name": "Vessel name", "type": "boat/ship/spacecraft", "condition": "new/good/needs work", "price": "Price"}},
    {{"name": "Another vessel", "type": "type", "condition": "condition", "price": "price"}}
  ],
  "services": [
    {{"service": "Repairs", "price": "Price range", "description": "What can be fixed"}},
    {{"service": "Modifications", "price": "Price range", "description": "Upgrades available"}}
  ],
  "specials": [
    "Unique vessel or modification 1 with brief description",
    "Unique vessel or modification 2 with brief description",
    "Unique vessel or modification 3 with brief description"
  ],
  "adventure_hooks": [
    "Plot hook involving the dockyard or owner",
    "Another adventure opportunity",
    "Third quest hook"
  ]
}}

Requirements:
- Name should be memorable and fit {world_ctx['setting']} setting
- Include 3-5 vessels/parts appropriate to the theme
- 3-5 unique specials that make this establishment stand out
- All content must be SRD-safe"""

    ai = AIService()
    result = ai.generate_json_completion(prompt, max_tokens=2000)
    
    try:
        data = json.loads(result)
        name = data.get("name", f"Unknown {shop_name}")
        shop_type = data.get("shop_type", shop_name.lower())
        exterior = data.get("exterior", "A busy dock with vessels in various states.")
        interior = data.get("interior", "Workshop filled with tools and materials.")
        owner_data = data.get("owner", {"name": "Unknown", "description": "", "personality": "", "secret": ""})
        staff = data.get("staff", [])
        inventory = data.get("inventory", [])
        services = data.get("services", [])
        specials = data.get("specials", [])
        adventure_hooks = data.get("adventure_hooks", [])
    except (json.JSONDecodeError, KeyError):
        name = f"Unknown {shop_name}"
        shop_type = shop_name.lower()
        exterior = "A busy dock."
        interior = "Workshop area."
        owner_data = {}
        staff = []
        inventory = []
        services = []
        specials = []
        adventure_hooks = []
    
    local_image = ai.generate_generator_image(
        "shipwright", name, f"{shop_name} with {shop_desc}",
        request.theme, GENERATED_DIR
    )
    final_image = upload_image_to_storage(local_image, "shipwrights") if local_image else None
    
    db_item = Shipwright(
        user_id=user_id,
        campaign_id=request.campaign_id,
        name=name,
        system=request.system,
        genre_theme=request.theme,
        shop_type=shop_type,
        specialty=request.specialty,
        exterior=exterior,
        interior=interior,
        owner_data=json.dumps(owner_data),
        staff=json.dumps(staff),
        inventory=json.dumps(inventory),
        services=json.dumps(services),
        specials=json.dumps(specials),
        adventure_hooks=json.dumps(adventure_hooks),
        image_path=final_image,
        image_prompt=f"{shop_name}: {name}"
    )
    db.add(db_item)
    db.commit()
    db.refresh(db_item)
    
    return ShipwrightResponse(
        id=db_item.id,
        name=name,
        shop_type=shop_type,
        specialty=request.specialty,
        exterior=exterior,
        interior=interior,
        owner_data=owner_data,
        staff=staff,
        inventory=inventory,
        services=services,
        specials=specials,
        adventure_hooks=adventure_hooks,
        image_path=final_image
    )


# ===== CAFE GENERATOR =====

@router.post("/cafe", response_model=CafeResponse)
def generate_cafe(request: CafeRequest, db: Session = Depends(get_db)):
    """Generate a theme-aware cafe, diner, or social establishment."""
    if request.system not in VALID_SYSTEM_IDS:
        raise HTTPException(status_code=400, detail=f"Invalid system: {request.system}")
    
    user_id = ensure_default_user_exists(db)
    theme_context = build_theme_context(request.theme)
    world_ctx = get_world_mode_context(request.theme)
    shop_name, shop_desc = get_theme_shop_context("cafe", request.theme)
    
    atmosphere_descs = {
        "cozy": "warm, inviting, comfortable for long stays",
        "bustling": "busy, energetic, lots of activity",
        "mysterious": "quiet corners, whispered conversations, hidden dealings",
        "dangerous": "rough clientele, potential for trouble",
        "haunted": "eerie atmosphere, strange occurrences"
    }
    atmosphere_desc = atmosphere_descs.get(request.atmosphere, atmosphere_descs["cozy"])
    
    prompt = f"""You are creating a {shop_name} for a TTRPG campaign.

{theme_context}

Shop Type: {shop_name} - {shop_desc}
Atmosphere: {request.atmosphere} - {atmosphere_desc}

Generate a complete establishment. Return ONLY valid JSON:
{{
  "name": "Evocative shop name fitting the {request.theme} theme",
  "shop_type": "{shop_name.lower()}",
  "exterior": "2-3 sentences describing the outside appearance and signage",
  "interior": "2-3 sentences describing the seating, decor, and atmosphere",
  "owner": {{
    "name": "Owner's name",
    "description": "Physical appearance and demeanor",
    "personality": "Key personality traits",
    "secret": "Hidden motivation, past, or connection"
  }},
  "staff": [
    {{"role": "server/barista/cook", "name": "Name", "personality": "Brief description"}}
  ],
  "regulars": [
    {{"name": "Regular's name", "description": "Appearance and behavior", "hook": "Quest potential"}},
    {{"name": "Another regular", "description": "Description", "hook": "Hook"}}
  ],
  "menu": {{
    "drinks": ["Drink name – brief description", "Another drink – description"],
    "food": ["Food item – brief description", "Another item – description"],
    "specials": ["House special – unique offering"]
  }},
  "services": [
    {{"service": "Private room", "price": "Price", "description": "For meetings"}},
    {{"service": "Message service", "price": "Price", "description": "Discreet delivery"}}
  ],
  "specials": [
    "Unique specialty or service 1 with brief description",
    "Unique specialty or service 2 with brief description",
    "Unique specialty or service 3 with brief description"
  ],
  "adventure_hooks": [
    "Plot hook involving the establishment",
    "Another adventure opportunity",
    "Third quest hook"
  ]
}}

Requirements:
- Name should be memorable and fit {world_ctx['setting']} setting
- Include at least 2 regulars with adventure potential
- Menu items should fit the theme
- 3-5 unique specials that make this establishment stand out
- All content must be SRD-safe"""

    ai = AIService()
    result = ai.generate_json_completion(prompt, max_tokens=2000)
    
    try:
        data = json.loads(result)
        name = data.get("name", f"Unknown {shop_name}")
        shop_type = data.get("shop_type", shop_name.lower())
        exterior = data.get("exterior", "An inviting establishment.")
        interior = data.get("interior", "Comfortable seating and warm atmosphere.")
        owner_data = data.get("owner", {"name": "Unknown", "description": "", "personality": "", "secret": ""})
        staff = data.get("staff", [])
        regulars = data.get("regulars", [])
        menu = data.get("menu", {"drinks": [], "food": [], "specials": []})
        services = data.get("services", [])
        specials = data.get("specials", [])
        adventure_hooks = data.get("adventure_hooks", [])
    except (json.JSONDecodeError, KeyError):
        name = f"Unknown {shop_name}"
        shop_type = shop_name.lower()
        exterior = "An inviting building."
        interior = "Comfortable seating."
        owner_data = {}
        staff = []
        regulars = []
        menu = {"drinks": [], "food": [], "specials": []}
        services = []
        specials = []
        adventure_hooks = []
    
    local_image = ai.generate_generator_image(
        "cafe", name, f"{shop_name} interior with {shop_desc}",
        request.theme, GENERATED_DIR
    )
    final_image = upload_image_to_storage(local_image, "cafes") if local_image else None
    
    db_item = Cafe(
        user_id=user_id,
        campaign_id=request.campaign_id,
        name=name,
        system=request.system,
        genre_theme=request.theme,
        shop_type=shop_type,
        atmosphere=request.atmosphere,
        exterior=exterior,
        interior=interior,
        owner_data=json.dumps(owner_data),
        staff=json.dumps(staff),
        regulars=json.dumps(regulars),
        menu=json.dumps(menu),
        services=json.dumps(services),
        specials=json.dumps(specials),
        adventure_hooks=json.dumps(adventure_hooks),
        image_path=final_image,
        image_prompt=f"{shop_name}: {name}"
    )
    db.add(db_item)
    db.commit()
    db.refresh(db_item)
    
    return CafeResponse(
        id=db_item.id,
        name=name,
        shop_type=shop_type,
        atmosphere=request.atmosphere,
        exterior=exterior,
        interior=interior,
        owner_data=owner_data,
        staff=staff,
        regulars=regulars,
        menu=menu,
        services=services,
        specials=specials,
        adventure_hooks=adventure_hooks,
        image_path=final_image
    )


# ===== LIST/GET ENDPOINTS =====

@router.get("/blacksmiths")
def list_blacksmiths(req: Request, system: str = None, db: Session = Depends(get_db)):
    """List all saved blacksmiths for the user."""
    user_id = ensure_default_user_exists(db)
    query = db.query(Blacksmith).filter(Blacksmith.user_id == user_id)
    if system:
        query = query.filter(Blacksmith.system == system)
    items = query.order_by(Blacksmith.created_at.desc()).all()
    return [{"id": i.id, "name": i.name, "system": i.system, "genre_theme": i.genre_theme,
             "shop_type": i.shop_type, "specialty": i.specialty, "image_path": i.image_path,
             "created_at": i.created_at.isoformat()} for i in items]


@router.get("/blacksmiths/{item_id}")
def get_blacksmith(item_id: str, db: Session = Depends(get_db)):
    """Get a specific blacksmith by ID."""
    item = db.query(Blacksmith).filter(Blacksmith.id == item_id).first()
    if not item:
        raise HTTPException(status_code=404, detail="Blacksmith not found")
    return {
        "id": item.id, "name": item.name, "system": item.system, "genre_theme": item.genre_theme,
        "shop_type": item.shop_type, "specialty": item.specialty,
        "exterior": item.exterior, "interior": item.interior,
        "owner_data": json.loads(item.owner_data), "staff": json.loads(item.staff),
        "inventory": json.loads(item.inventory), "services": json.loads(item.services),
        "specials": json.loads(item.specials), "adventure_hooks": json.loads(item.adventure_hooks),
        "image_path": item.image_path, "pdf_path": item.pdf_path, "created_at": item.created_at.isoformat()
    }


@router.get("/apothecaries")
def list_apothecaries(req: Request, system: str = None, db: Session = Depends(get_db)):
    """List all saved apothecaries for the user."""
    user_id = ensure_default_user_exists(db)
    query = db.query(Apothecary).filter(Apothecary.user_id == user_id)
    if system:
        query = query.filter(Apothecary.system == system)
    items = query.order_by(Apothecary.created_at.desc()).all()
    return [{"id": i.id, "name": i.name, "system": i.system, "genre_theme": i.genre_theme,
             "shop_type": i.shop_type, "specialty": i.specialty, "image_path": i.image_path,
             "created_at": i.created_at.isoformat()} for i in items]


@router.get("/apothecaries/{item_id}")
def get_apothecary(item_id: str, db: Session = Depends(get_db)):
    """Get a specific apothecary by ID."""
    item = db.query(Apothecary).filter(Apothecary.id == item_id).first()
    if not item:
        raise HTTPException(status_code=404, detail="Apothecary not found")
    return {
        "id": item.id, "name": item.name, "system": item.system, "genre_theme": item.genre_theme,
        "shop_type": item.shop_type, "specialty": item.specialty,
        "exterior": item.exterior, "interior": item.interior,
        "owner_data": json.loads(item.owner_data), "staff": json.loads(item.staff),
        "inventory": json.loads(item.inventory), "services": json.loads(item.services),
        "specials": json.loads(item.specials), "adventure_hooks": json.loads(item.adventure_hooks),
        "image_path": item.image_path, "pdf_path": item.pdf_path, "created_at": item.created_at.isoformat()
    }


@router.get("/bookshops")
def list_bookshops(req: Request, system: str = None, db: Session = Depends(get_db)):
    """List all saved bookshops for the user."""
    user_id = ensure_default_user_exists(db)
    query = db.query(Bookshop).filter(Bookshop.user_id == user_id)
    if system:
        query = query.filter(Bookshop.system == system)
    items = query.order_by(Bookshop.created_at.desc()).all()
    return [{"id": i.id, "name": i.name, "system": i.system, "genre_theme": i.genre_theme,
             "shop_type": i.shop_type, "specialty": i.specialty, "image_path": i.image_path,
             "created_at": i.created_at.isoformat()} for i in items]


@router.get("/bookshops/{item_id}")
def get_bookshop(item_id: str, db: Session = Depends(get_db)):
    """Get a specific bookshop by ID."""
    item = db.query(Bookshop).filter(Bookshop.id == item_id).first()
    if not item:
        raise HTTPException(status_code=404, detail="Bookshop not found")
    return {
        "id": item.id, "name": item.name, "system": item.system, "genre_theme": item.genre_theme,
        "shop_type": item.shop_type, "specialty": item.specialty,
        "exterior": item.exterior, "interior": item.interior,
        "owner_data": json.loads(item.owner_data), "staff": json.loads(item.staff),
        "inventory": json.loads(item.inventory), "services": json.loads(item.services),
        "specials": json.loads(item.specials), "adventure_hooks": json.loads(item.adventure_hooks),
        "image_path": item.image_path, "pdf_path": item.pdf_path, "created_at": item.created_at.isoformat()
    }


@router.get("/stables")
def list_stables(req: Request, system: str = None, db: Session = Depends(get_db)):
    """List all saved stables for the user."""
    user_id = ensure_default_user_exists(db)
    query = db.query(Stables).filter(Stables.user_id == user_id)
    if system:
        query = query.filter(Stables.system == system)
    items = query.order_by(Stables.created_at.desc()).all()
    return [{"id": i.id, "name": i.name, "system": i.system, "genre_theme": i.genre_theme,
             "shop_type": i.shop_type, "specialty": i.specialty, "image_path": i.image_path,
             "created_at": i.created_at.isoformat()} for i in items]


@router.get("/stables/{item_id}")
def get_stables_item(item_id: str, db: Session = Depends(get_db)):
    """Get a specific stables by ID."""
    item = db.query(Stables).filter(Stables.id == item_id).first()
    if not item:
        raise HTTPException(status_code=404, detail="Stables not found")
    return {
        "id": item.id, "name": item.name, "system": item.system, "genre_theme": item.genre_theme,
        "shop_type": item.shop_type, "specialty": item.specialty,
        "exterior": item.exterior, "interior": item.interior,
        "owner_data": json.loads(item.owner_data), "staff": json.loads(item.staff),
        "inventory": json.loads(item.inventory), "services": json.loads(item.services),
        "specials": json.loads(item.specials), "adventure_hooks": json.loads(item.adventure_hooks),
        "image_path": item.image_path, "pdf_path": item.pdf_path, "created_at": item.created_at.isoformat()
    }


@router.get("/shipwrights")
def list_shipwrights(req: Request, system: str = None, db: Session = Depends(get_db)):
    """List all saved shipwrights for the user."""
    user_id = ensure_default_user_exists(db)
    query = db.query(Shipwright).filter(Shipwright.user_id == user_id)
    if system:
        query = query.filter(Shipwright.system == system)
    items = query.order_by(Shipwright.created_at.desc()).all()
    return [{"id": i.id, "name": i.name, "system": i.system, "genre_theme": i.genre_theme,
             "shop_type": i.shop_type, "specialty": i.specialty, "image_path": i.image_path,
             "created_at": i.created_at.isoformat()} for i in items]


@router.get("/shipwrights/{item_id}")
def get_shipwright(item_id: str, db: Session = Depends(get_db)):
    """Get a specific shipwright by ID."""
    item = db.query(Shipwright).filter(Shipwright.id == item_id).first()
    if not item:
        raise HTTPException(status_code=404, detail="Shipwright not found")
    return {
        "id": item.id, "name": item.name, "system": item.system, "genre_theme": item.genre_theme,
        "shop_type": item.shop_type, "specialty": item.specialty,
        "exterior": item.exterior, "interior": item.interior,
        "owner_data": json.loads(item.owner_data), "staff": json.loads(item.staff),
        "inventory": json.loads(item.inventory), "services": json.loads(item.services),
        "specials": json.loads(item.specials), "adventure_hooks": json.loads(item.adventure_hooks),
        "image_path": item.image_path, "pdf_path": item.pdf_path, "created_at": item.created_at.isoformat()
    }


@router.get("/cafes")
def list_cafes(req: Request, system: str = None, db: Session = Depends(get_db)):
    """List all saved cafes for the user."""
    user_id = ensure_default_user_exists(db)
    query = db.query(Cafe).filter(Cafe.user_id == user_id)
    if system:
        query = query.filter(Cafe.system == system)
    items = query.order_by(Cafe.created_at.desc()).all()
    return [{"id": i.id, "name": i.name, "system": i.system, "genre_theme": i.genre_theme,
             "shop_type": i.shop_type, "atmosphere": i.atmosphere, "image_path": i.image_path,
             "created_at": i.created_at.isoformat()} for i in items]


@router.get("/cafes/{item_id}")
def get_cafe(item_id: str, db: Session = Depends(get_db)):
    """Get a specific cafe by ID."""
    item = db.query(Cafe).filter(Cafe.id == item_id).first()
    if not item:
        raise HTTPException(status_code=404, detail="Cafe not found")
    return {
        "id": item.id, "name": item.name, "system": item.system, "genre_theme": item.genre_theme,
        "shop_type": item.shop_type, "atmosphere": item.atmosphere,
        "exterior": item.exterior, "interior": item.interior,
        "owner_data": json.loads(item.owner_data), "staff": json.loads(item.staff),
        "regulars": json.loads(item.regulars), "menu": json.loads(item.menu),
        "services": json.loads(item.services), "specials": json.loads(item.specials),
        "adventure_hooks": json.loads(item.adventure_hooks),
        "image_path": item.image_path, "pdf_path": item.pdf_path, "created_at": item.created_at.isoformat()
    }
