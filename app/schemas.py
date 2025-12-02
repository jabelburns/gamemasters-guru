from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any

class UserOut(BaseModel):
    id: str
    class Config:
        from_attributes = True

class UploadOut(BaseModel):
    id: str
    filename: str
    content_type: Optional[str]

# All 19 supported game system IDs
VALID_SYSTEM_IDS = (
    # Section A - Classic / SRD Systems
    "DND5E|DND_5E|PF1|PF1E|PF2|PF2E|OSR_BASIC|OSR|GENERIC_FANTASY_SRD|OSR_ADVANCED|DND_3_5E|"
    # Section B - GMG Original Universal Systems
    "GENERIC_2D6_NARRATIVE|GMG_2D6|NARRATIVE_TAG_SYSTEM|GMG_TAGS|CINEMATIC_DESCRIPTOR_SYSTEM|GMG_DESCRIPTOR|MOVES_BASED_NARRATIVE|"
    # Section C - Compatible Systems
    "DUAL_DICE_HEROIC|GLOOM_LODGE_INVESTIGATION|GRIM_PERIL_FANTASY|STARFARER_ADVENTURE|"
    # Section D - Genre / Theme Systems
    "CYBERPUNK_TECH_OPS|SCIFI_SPACEFARING|MECHA_ROBOTICS|DARK_FANTASY_HORROR|DOOM_ENGINE"
)

class JobCreate(BaseModel):
    upload_id: str
    mode: str = Field(default="monster", pattern="^(monster|companion|familiar)$")
    alignment: float = Field(ge=0.0, le=1.0, default=0.5)
    system: str = Field(default="DND5E", pattern=f"^({VALID_SYSTEM_IDS})$")
    role: str = Field(default="beast", pattern="^(beast|boss)$")
    cr_value: float = Field(ge=0.0, le=30.0, default=1.0)
    genre_theme: str = Field(default="fantasy")

class SummonCreate(BaseModel):
    """Schema for Summoning Circle - random creature generation without photo."""
    creature_type: str = Field(default="random")
    environment: str = Field(default="random")
    mode: str = Field(default="monster", pattern="^(monster|companion|familiar)$")
    alignment: float = Field(ge=0.0, le=1.0, default=0.5)
    system: str = Field(default="DND5E", pattern=f"^({VALID_SYSTEM_IDS})$")
    role: str = Field(default="beast", pattern="^(beast|boss)$")
    cr_value: float = Field(ge=0.0, le=30.0, default=1.0)
    genre_theme: str = Field(default="fantasy")

class JobOut(BaseModel):
    id: str
    status: str
    error: Optional[str]
    creature_id: Optional[str]
    system: Optional[str] = None
    role: Optional[str] = None
    cr_value: Optional[float] = None

class CreatureOut(BaseModel):
    id: str
    name: str = "Unknown"
    kind: str = "Unknown"
    mode: str = "monster"
    alignment: float = 0.5
    system: str = "DND_5E"  # DND_5E, DND_3_5E, or PF2E
    role: str = "beast"     # Default for backward compatibility
    cr_value: float = 1.0   # Default for backward compatibility
    parent_id: Optional[str] = None  # For evolution/variant lineage tracking
    cr: float = 1.0
    ac: int = 10
    hp: int = 10
    # D&D 5e ability scores (3-20)
    str: int
    dex: int
    con: int
    int: int
    wis: int
    cha: int
    # PF2e ability modifiers (-2 to +5)
    str_mod: Optional[int] = None
    dex_mod: Optional[int] = None
    con_mod: Optional[int] = None
    int_mod: Optional[int] = None
    wis_mod: Optional[int] = None
    cha_mod: Optional[int] = None
    # Stat block fields
    hp_dice: str = ""
    speed: str = ""
    abilities: str = ""
    traits: str = ""
    skills: str = ""
    senses: str = ""
    resistances: str = ""
    features: str = ""
    actions: str = ""
    attacks: str = ""
    spells: str = ""
    bonus_actions: str = ""
    legendary_actions: str = ""
    legendary_resistance: str = ""
    lore: str = ""
    portrait_path: Optional[str]
    original_photo_path: Optional[str] = None  # For before/after comparison
    token_path: Optional[str]
    pdf_path: Optional[str]
    # Advanced features (JSON fields)
    tags: List[str] = []
    habitat: Optional[Dict[str, Any]] = None
    battle_profile: Optional[Dict[str, Any]] = None
    phases: Optional[List[Dict[str, Any]]] = None
    variants: List[str] = []
    share_status: str = "private"
