from sqlalchemy import Column, String, Integer, Float, Boolean, ForeignKey, DateTime, Text, Date
from sqlalchemy.orm import relationship
from datetime import datetime, date
from app.database import Base
import uuid

def uid() -> str:
    return uuid.uuid4().hex

class User(Base):
    __tablename__ = "users"
    id = Column(String, primary_key=True, default=uid)
    created_at = Column(DateTime, default=datetime.utcnow)
    anon = Column(Boolean, default=True)
    
    email = Column(String, nullable=True, unique=True, index=True)
    magic_token_hash = Column(String, nullable=True)
    token_expires_at = Column(DateTime, nullable=True)
    secret_gm_token = Column(String, nullable=True, unique=True, index=True)
    display_name = Column(String, nullable=True)
    last_login_at = Column(DateTime, nullable=True)

    creations = relationship("Creature", back_populates="owner")
    gm_sessions = relationship("GMSession", back_populates="user", cascade="all, delete-orphan")
    shared_links = relationship("SharedLink", back_populates="owner", cascade="all, delete-orphan")

class UserState(Base):
    """Tracks daily generation limits and premium status for monetization"""
    __tablename__ = "user_states"
    user_id = Column(String, ForeignKey("users.id"), primary_key=True)
    is_premium = Column(Boolean, default=False)
    last_generation_date = Column(Date, nullable=True)
    generations_today = Column(Integer, default=0)
    generation_version = Column(Integer, default=0)  # For optimistic concurrency control
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

class Upload(Base):
    __tablename__ = "uploads"
    id = Column(String, primary_key=True, default=uid)
    user_id = Column(String, ForeignKey("users.id"), index=True)
    filename = Column(String, nullable=False)
    content_type = Column(String, nullable=True)
    path = Column(String, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)

class Job(Base):
    __tablename__ = "jobs"
    id = Column(String, primary_key=True, default=uid)
    user_id = Column(String, ForeignKey("users.id"), index=True)
    upload_id = Column(String, ForeignKey("uploads.id"), index=True)
    mode = Column(String, default="monster")  # monster|companion|familiar
    alignment = Column(Float, default=0.5)     # 0.0 evil → 1.0 wholesome/cute
    system = Column(String, default="DND_5E")  # DND_5E|DND_3_5E|PF2E
    role = Column(String, default="beast")     # beast|boss
    cr_value = Column(Float, default=1.0)      # CR (D&D 5e) or Level (PF2e)
    genre_theme = Column(String, default="fantasy")  # Genre theme for AI generation
    status = Column(String, default="queued") # queued|running|done|error
    error = Column(Text, nullable=True)
    creature_id = Column(String, ForeignKey("creatures.id"), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

class Campaign(Base):
    """Campaigns/Worlds to organize all generated content"""
    __tablename__ = "campaigns"
    id = Column(String, primary_key=True, default=uid)
    user_id = Column(String, index=True)  # No FK - user_ids are client-generated identifiers
    
    name = Column(String, nullable=False)
    system = Column(String, default="DND_5E")
    theme = Column(String, default="fantasy")
    description = Column(Text, default="")
    world_notes = Column(Text, default="{}")  # JSON for flexible world-building notes
    
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


class Creature(Base):
    __tablename__ = "creatures"
    id = Column(String, primary_key=True, default=uid)
    user_id = Column(String, ForeignKey("users.id"), index=True)
    campaign_id = Column(String, ForeignKey("campaigns.id"), nullable=True, index=True)
    source_upload_id = Column(String, ForeignKey("uploads.id"))
    parent_id = Column(String, ForeignKey("creatures.id"), nullable=True, index=True)  # For mutations/evolutions
    copied_from_id = Column(String, nullable=True)  # For manual user copies (preserves original reference)

    name = Column(String, default="SnapBeast")
    kind = Column(String, default="Construct")  # high-level archetype
    mode = Column(String, default="monster")
    alignment = Column(Float, default=0.5)
    system = Column(String, default="DND_5E")  # DND_5E, DND_3_5E, or PF2E
    role = Column(String, default="beast")     # beast|boss
    cr_value = Column(Float, default=1.0)      # CR (D&D 5e) or Level (PF2e)

    # D&D 5e core stats (cr field kept for backward compatibility, equals cr_value)
    cr = Column(Float, default=1.0)
    ac = Column(Integer, default=12)
    hp = Column(Integer, default=11)
    hp_dice = Column(String, default="2d8 + 2")
    speed = Column(String, default="30 ft.")
    
    # D&D 5e ability scores (3-20)
    str = Column(Integer, default=10)
    dex = Column(Integer, default=10)
    con = Column(Integer, default=10)
    int = Column(Integer, default=10)
    wis = Column(Integer, default=10)
    cha = Column(Integer, default=10)
    
    # PF2e ability modifiers (-2 to +5)
    str_mod = Column(Integer, nullable=True)
    dex_mod = Column(Integer, nullable=True)
    con_mod = Column(Integer, nullable=True)
    int_mod = Column(Integer, nullable=True)
    wis_mod = Column(Integer, nullable=True)
    cha_mod = Column(Integer, nullable=True)

    # D&D 5e stat block sections
    skills = Column(Text, default="")
    senses = Column(Text, default="")
    resistances = Column(Text, default="")
    features = Column(Text, default="")
    actions = Column(Text, default="")
    attacks = Column(Text, default="")
    spells = Column(Text, default="")
    bonus_actions = Column(Text, default="")
    legendary_actions = Column(Text, default="")
    legendary_resistance = Column(Text, default="")
    
    # Legacy fields (kept for backward compatibility)
    abilities = Column(Text, default="")
    traits = Column(Text, default="")
    lore = Column(Text, default="")
    
    # AI-generated image prompt for regeneration/upgrades
    image_prompt = Column(Text, nullable=True)

    portrait_path = Column(String, nullable=True)
    token_path = Column(String, nullable=True)
    pdf_path = Column(String, nullable=True)
    
    # Mutation chain tracking
    original_portrait_path = Column(String, nullable=True)  # Pre-mutation portrait for reversion
    mutation_order = Column(Text, default="[]", server_default="[]")  # JSON array: ["Fire Adaptation", "Crystal Growth"]
    mutation_data = Column(Text, default="{}", server_default="{}")  # JSON object: {"Fire Adaptation": {"visual_change": "...", "stat_changes": {...}}}

    # Advanced features (JSON stored as Text)
    tags = Column(Text, default="[]")  # JSON array: ["legendary", "evolved", "mutation:crystal"]
    habitat = Column(Text, nullable=True)  # JSON: {"name": "...", "description": "..."}
    battle_profile = Column(Text, nullable=True)  # JSON: {"attack": ..., "defense": ..., "speed": ...}
    phases = Column(Text, nullable=True)  # JSON array: [{"name": "...", "trigger": "...", "description": "...", "mechanics": "..."}]
    variants = Column(Text, default="[]")  # JSON array of related creature IDs
    share_status = Column(String, default="public")  # private | public | unlisted

    created_at = Column(DateTime, default=datetime.utcnow)

    owner = relationship("User", back_populates="creations")


class Item(Base):
    """Magic/unique items for TTRPG systems"""
    __tablename__ = "items"
    id = Column(String, primary_key=True, default=uid)
    user_id = Column(String, ForeignKey("users.id"), index=True)
    campaign_id = Column(String, ForeignKey("campaigns.id"), nullable=True, index=True)
    copied_from_id = Column(String, nullable=True)  # For manual user copies
    
    name = Column(String, nullable=False)
    system = Column(String, default="DND_5E")  # DND_5E, DND_3_5E, or PF2E
    item_type = Column(String, nullable=False)  # Weapon, Armor, Consumable, Relic, Artifact, Other
    rarity = Column(String, nullable=False)  # Common, Uncommon, Rare, Very Rare, Legendary, Artifact
    theme_tags = Column(Text, default="[]")  # JSON array: ["fire", "frost", "necrotic"]
    
    # D&D 5e specific fields
    attunement = Column(Boolean, default=False)
    
    # PF2e specific fields
    item_level = Column(Integer, default=1)
    bulk = Column(String, default="1")
    pf2e_traits = Column(Text, default="[]")  # JSON array: ["magical", "evocation"]
    activation = Column(Text, default="")
    
    # Common fields
    effects = Column(Text, default="")  # Mechanical effects
    drawbacks = Column(Text, default="")  # Any drawbacks or curses
    flavor = Column(Text, default="")  # Flavor text
    lore = Column(Text, default="")  # History/origin paragraph
    
    # Full stats as JSON for flexibility
    stats = Column(Text, default="{}")  # JSON object with all system-specific stats
    
    # AI-generated image
    image_path = Column(String, nullable=True)
    image_prompt = Column(Text, nullable=True)
    
    pdf_path = Column(String, nullable=True)
    share_status = Column(String, default="public")  # private | public | unlisted
    
    created_at = Column(DateTime, default=datetime.utcnow)
    
    owner = relationship("User", backref="items")


class Dungeon(Base):
    """AI-generated dungeons/lairs for TTRPG systems"""
    __tablename__ = "dungeons"
    id = Column(String, primary_key=True, default=uid)
    user_id = Column(String, ForeignKey("users.id"), index=True)
    campaign_id = Column(String, ForeignKey("campaigns.id"), nullable=True, index=True)
    copied_from_id = Column(String, nullable=True)  # For manual user copies
    
    name = Column(String, nullable=False)
    system = Column(String, default="DND_5E")  # DND_5E, DND_3_5E, or PF2E
    description = Column(Text, default="")  # Overall dungeon description
    
    # Party configuration
    party_level = Column(Integer, default=1)
    party_size = Column(Integer, default=4)
    
    # Dungeon configuration
    size = Column(String, default="small")  # small (3-5), medium (6-10), large (10+)
    theme = Column(String, default="Cavern")  # Cavern, Ruins, Forest, Infernal, Undead, Arcane, Underwater, etc.
    
    # Optional linked creature (boss/key encounter)
    boss_creature_id = Column(String, ForeignKey("creatures.id"), nullable=True)
    
    # AI-generated content (stored as JSON Text)
    rooms = Column(Text, default="[]")  # JSON array: [{"name": "...", "description": "...", "hazards": "...", "traps": "...", "creatures": "..."}]
    hooks = Column(Text, default="[]")  # JSON array: ["Hook 1", "Hook 2", "Hook 3"]
    difficulty_notes = Column(Text, default="")  # Overall difficulty assessment
    
    # AI-generated map image
    map_path = Column(String, nullable=True)
    map_prompt = Column(Text, nullable=True)
    
    pdf_path = Column(String, nullable=True)
    share_status = Column(String, default="public")  # private | public | unlisted
    
    created_at = Column(DateTime, default=datetime.utcnow)
    
    owner = relationship("User", backref="dungeons")
    boss_creature = relationship("Creature", foreign_keys=[boss_creature_id])


class LootBundle(Base):
    """AI-generated loot bundles for TTRPG systems"""
    __tablename__ = "loot_bundles"
    id = Column(String, primary_key=True, default=uid)
    user_id = Column(String, ForeignKey("users.id"), index=True)
    campaign_id = Column(String, ForeignKey("campaigns.id"), nullable=True, index=True)
    copied_from_id = Column(String, nullable=True)  # For manual user copies
    
    name = Column(String, nullable=False)
    system = Column(String, default="DND_5E")  # DND_5E, DND_3_5E, or PF2E
    
    tier = Column(String, default="Standard")  # Minor, Standard, Major, Epic
    party_level = Column(Integer, default=1)
    loot_type = Column(String, default="General Treasure")  # General Treasure, Boss Hoard, Dungeon Room Reward, Quest Reward
    theme = Column(String, default="General")  # Fire, Frost, Undead, Fey, Celestial, Infernal, Arcane, Natural
    
    associated_creature_id = Column(String, ForeignKey("creatures.id"), nullable=True)
    associated_dungeon_id = Column(String, ForeignKey("dungeons.id"), nullable=True)
    
    contents = Column(Text, default="{}")  # JSON: {coins: {...}, mundane_items: [...], magic_items: [...]}
    lore = Column(Text, default="")  # Short flavor text about this treasure
    
    tags = Column(Text, default="[]")  # JSON array for filtering
    
    # AI-generated image
    image_path = Column(String, nullable=True)
    image_prompt = Column(Text, nullable=True)
    
    pdf_path = Column(String, nullable=True)
    share_status = Column(String, default="public")
    
    created_at = Column(DateTime, default=datetime.utcnow)
    
    owner = relationship("User", backref="loot_bundles")
    associated_creature = relationship("Creature", foreign_keys=[associated_creature_id])
    associated_dungeon = relationship("Dungeon", foreign_keys=[associated_dungeon_id])


class Quest(Base):
    """AI-generated quests for TTRPG systems"""
    __tablename__ = "quests"
    id = Column(String, primary_key=True, default=uid)
    user_id = Column(String, ForeignKey("users.id"), index=True)
    campaign_id = Column(String, ForeignKey("campaigns.id"), nullable=True, index=True)
    copied_from_id = Column(String, nullable=True)  # For manual user copies
    
    title = Column(String, nullable=False)
    system = Column(String, default="DND_5E")  # DND_5E, DND_3_5E, or PF2E
    
    scope = Column(String, default="Standard")  # Minor (1 session), Standard (2-3 sessions), Major (multi-session arc)
    tone = Column(String, default="Heroic")  # Heroic, Grimdark, Whimsical, Horror, Mystery
    
    associated_creature_id = Column(String, ForeignKey("creatures.id"), nullable=True)
    associated_dungeon_id = Column(String, ForeignKey("dungeons.id"), nullable=True)
    associated_loot_id = Column(String, ForeignKey("loot_bundles.id"), nullable=True)
    
    hook = Column(Text, default="")  # Why the party cares
    objective = Column(Text, default="")  # Main goal
    steps = Column(Text, default="[]")  # JSON array: [{name, description, challenges}]
    rewards = Column(Text, default="")  # Narrative description of rewards
    
    tags = Column(Text, default="[]")  # JSON array for filtering
    
    # AI-generated image
    image_path = Column(String, nullable=True)
    image_prompt = Column(Text, nullable=True)
    
    pdf_path = Column(String, nullable=True)
    share_status = Column(String, default="public")
    
    created_at = Column(DateTime, default=datetime.utcnow)
    
    owner = relationship("User", backref="quests")
    associated_creature = relationship("Creature", foreign_keys=[associated_creature_id])
    associated_dungeon = relationship("Dungeon", foreign_keys=[associated_dungeon_id])
    associated_loot = relationship("LootBundle", foreign_keys=[associated_loot_id])


class Puzzle(Base):
    """AI-generated puzzles for TTRPG systems"""
    __tablename__ = "puzzles"
    id = Column(String, primary_key=True, default=uid)
    user_id = Column(String, ForeignKey("users.id"), index=True)
    campaign_id = Column(String, ForeignKey("campaigns.id"), nullable=True, index=True)
    copied_from_id = Column(String, nullable=True)  # For manual user copies
    
    title = Column(String, nullable=False)
    
    puzzle_type = Column(String, default="Riddle")  # Riddle, Logic Puzzle, Environmental Puzzle, Mechanism/Device, Symbol/Pattern, Social/Roleplay
    difficulty = Column(String, default="Moderate")  # Easy, Moderate, Hard, Deadly
    theme = Column(String, default="Arcane")  # Arcane, Nature, Undead, Celestial, Infernal, Mechanical, Ancient Ruins, Fey
    
    associated_creature_id = Column(String, ForeignKey("creatures.id"), nullable=True)
    associated_dungeon_id = Column(String, ForeignKey("dungeons.id"), nullable=True)
    associated_quest_id = Column(String, ForeignKey("quests.id"), nullable=True)
    
    description = Column(Text, default="")  # Setup and environment
    challenge_text = Column(Text, default="")  # The riddle/puzzle/mechanism details
    solution = Column(Text, default="")  # How it's solved
    hints = Column(Text, default="[]")  # JSON array: ["Hint 1", "Hint 2", "Hint 3"]
    failure_consequences = Column(Text, default="")  # What happens on failure
    success_outcome = Column(Text, default="")  # What happens on success
    
    tags = Column(Text, default="[]")  # JSON array for filtering
    
    # AI-generated image
    image_path = Column(String, nullable=True)
    image_prompt = Column(Text, nullable=True)
    
    pdf_path = Column(String, nullable=True)
    share_status = Column(String, default="public")
    
    created_at = Column(DateTime, default=datetime.utcnow)
    
    owner = relationship("User", backref="puzzles")
    associated_creature = relationship("Creature", foreign_keys=[associated_creature_id])
    associated_dungeon = relationship("Dungeon", foreign_keys=[associated_dungeon_id])
    associated_quest = relationship("Quest", foreign_keys=[associated_quest_id])


class NPCWeb(Base):
    """AI-generated NPC relationship webs"""
    __tablename__ = "npc_webs"
    id = Column(String, primary_key=True, default=uid)
    user_id = Column(String, ForeignKey("users.id"), index=True)
    campaign_id = Column(String, ForeignKey("campaigns.id"), nullable=True, index=True)
    copied_from_id = Column(String, nullable=True)
    
    title = Column(String, nullable=False)
    system = Column(String, default="DND_5E")
    genre_theme = Column(String, default="fantasy")
    focus = Column(String, nullable=True)  # Optional focus like "thieves guild"
    
    npcs = Column(Text, default="[]")  # JSON array: [{name, role, description, secret}]
    relationships = Column(Text, default="[]")  # JSON array: [{from, to, type, description}]
    hooks = Column(Text, default="[]")  # JSON array of plot hooks
    
    image_path = Column(String, nullable=True)
    image_prompt = Column(Text, nullable=True)
    pdf_path = Column(String, nullable=True)
    share_status = Column(String, default="public")
    created_at = Column(DateTime, default=datetime.utcnow)
    
    owner = relationship("User", backref="npc_webs")


class EncounterPack(Base):
    """AI-generated 3-scene encounter packs"""
    __tablename__ = "encounter_packs"
    id = Column(String, primary_key=True, default=uid)
    user_id = Column(String, ForeignKey("users.id"), index=True)
    campaign_id = Column(String, ForeignKey("campaigns.id"), nullable=True, index=True)
    copied_from_id = Column(String, nullable=True)
    
    title = Column(String, nullable=False)
    system = Column(String, default="DND_5E")
    genre_theme = Column(String, default="fantasy")
    party_level = Column(Integer, default=5)
    party_size = Column(Integer, default=4)
    difficulty = Column(String, default="Medium")
    
    encounters = Column(Text, default="[]")  # JSON array: [{type, title, setup, environment, participants, rewards, twist}]
    
    image_path = Column(String, nullable=True)
    image_prompt = Column(Text, nullable=True)
    pdf_path = Column(String, nullable=True)
    share_status = Column(String, default="public")
    created_at = Column(DateTime, default=datetime.utcnow)
    
    owner = relationship("User", backref="encounter_packs")


class TownHub(Base):
    """AI-generated settlements/hubs"""
    __tablename__ = "town_hubs"
    id = Column(String, primary_key=True, default=uid)
    user_id = Column(String, ForeignKey("users.id"), index=True)
    campaign_id = Column(String, ForeignKey("campaigns.id"), nullable=True, index=True)
    copied_from_id = Column(String, nullable=True)
    
    name = Column(String, nullable=False)
    system = Column(String, default="DND_5E")
    genre_theme = Column(String, default="fantasy")
    settlement_type = Column(String, default="Town")
    size = Column(String, default="Town")  # Hamlet, Village, Town, City, Mega-Hub
    special_feature = Column(String, nullable=True)
    
    description = Column(Text, default="")
    districts = Column(Text, default="[]")  # JSON array: [{name, description}]
    locations = Column(Text, default="[]")  # JSON array: [{name, type, description}]
    npcs = Column(Text, default="[]")  # JSON array: [{name, role, description}]
    problems = Column(Text, default="[]")  # JSON array of current problems
    rumors = Column(Text, default="[]")  # JSON array of rumors/hooks
    
    image_path = Column(String, nullable=True)
    image_prompt = Column(Text, nullable=True)
    pdf_path = Column(String, nullable=True)
    share_status = Column(String, default="public")
    created_at = Column(DateTime, default=datetime.utcnow)
    
    owner = relationship("User", backref="town_hubs")


class FullQuestOutline(Base):
    """AI-generated full session adventure outlines"""
    __tablename__ = "full_quest_outlines"
    id = Column(String, primary_key=True, default=uid)
    user_id = Column(String, ForeignKey("users.id"), index=True)
    campaign_id = Column(String, ForeignKey("campaigns.id"), nullable=True, index=True)
    copied_from_id = Column(String, nullable=True)
    
    title = Column(String, nullable=False)
    system = Column(String, default="DND_5E")
    genre_theme = Column(String, default="fantasy")
    length = Column(String, default="Standard")  # Short, Standard, Long
    focus = Column(String, default="Mixed")  # Combat-heavy, Social, Exploration, Mixed
    
    hook = Column(Text, default="")
    act1 = Column(Text, default="{}")  # JSON: {summary, first_obstacle}
    act2 = Column(Text, default="{}")  # JSON: {summary, midpoint_twist}
    act3 = Column(Text, default="{}")  # JSON: {summary, climax}
    locations = Column(Text, default="[]")  # JSON array of location names
    npcs = Column(Text, default="[]")  # JSON array: [{name, role, description}]
    opponents = Column(Text, default="[]")  # JSON array: [{name, type, description}]
    rewards = Column(Text, default="")
    cliffhanger = Column(Text, default="")
    
    image_path = Column(String, nullable=True)
    image_prompt = Column(Text, nullable=True)
    pdf_path = Column(String, nullable=True)
    share_status = Column(String, default="public")
    created_at = Column(DateTime, default=datetime.utcnow)
    
    owner = relationship("User", backref="full_quest_outlines")


class CreatureTemplate(Base):
    """AI-generated creature templates (undead, elemental, etc.)"""
    __tablename__ = "creature_templates"
    id = Column(String, primary_key=True, default=uid)
    user_id = Column(String, ForeignKey("users.id"), index=True)
    campaign_id = Column(String, ForeignKey("campaigns.id"), nullable=True, index=True)
    copied_from_id = Column(String, nullable=True)
    
    template_name = Column(String, nullable=False)
    system = Column(String, default="DND_5E")
    genre_theme = Column(String, default="fantasy")
    base_concept = Column(String, nullable=True)  # Original creature concept
    template_type = Column(String, default="Theme-Warped")  # Undead, Elemental, Aberration, etc.
    
    description = Column(Text, default="")
    visuals = Column(Text, default="")  # Visual changes description
    behaviors = Column(Text, default="")  # Behavioral traits
    resistances = Column(Text, default="")
    vulnerabilities = Column(Text, default="")
    lair_ideas = Column(Text, default="")
    
    image_path = Column(String, nullable=True)
    image_prompt = Column(Text, nullable=True)
    pdf_path = Column(String, nullable=True)
    share_status = Column(String, default="public")
    created_at = Column(DateTime, default=datetime.utcnow)
    
    owner = relationship("User", backref="creature_templates")


class D100Table(Base):
    """AI-generated d100 random tables"""
    __tablename__ = "d100_tables"
    id = Column(String, primary_key=True, default=uid)
    user_id = Column(String, ForeignKey("users.id"), index=True)
    campaign_id = Column(String, ForeignKey("campaigns.id"), nullable=True, index=True)
    copied_from_id = Column(String, nullable=True)
    
    title = Column(String, nullable=False)
    system = Column(String, default="DND_5E")
    genre_theme = Column(String, default="fantasy")
    table_category = Column(String, default="Loot")  # Loot, Room Features, Wilderness Events, etc.
    
    entries = Column(Text, default="[]")  # JSON array: [{roll, text}]
    
    image_path = Column(String, nullable=True)
    image_prompt = Column(Text, nullable=True)
    pdf_path = Column(String, nullable=True)
    share_status = Column(String, default="public")
    created_at = Column(DateTime, default=datetime.utcnow)
    
    owner = relationship("User", backref="d100_tables")


class Faction(Base):
    """AI-generated factions/organizations"""
    __tablename__ = "factions"
    id = Column(String, primary_key=True, default=uid)
    user_id = Column(String, ForeignKey("users.id"), index=True)
    campaign_id = Column(String, ForeignKey("campaigns.id"), nullable=True, index=True)
    copied_from_id = Column(String, nullable=True)
    
    name = Column(String, nullable=False)
    system = Column(String, default="DND_5E")
    genre_theme = Column(String, default="fantasy")
    scale = Column(String, default="Local")  # Local, Regional, Global, Cosmic
    role = Column(String, default="Criminal")  # Government, Criminal, Religious, Corporate, Cult, Rebel
    
    emblem = Column(Text, default="")
    public_face = Column(Text, default="")
    hidden_agenda = Column(Text, default="")
    leadership = Column(Text, default="")
    internal_conflict = Column(Text, default="")
    resources = Column(Text, default="")
    weaknesses = Column(Text, default="")
    plots = Column(Text, default="[]")  # JSON array of current plots
    
    image_path = Column(String, nullable=True)
    image_prompt = Column(Text, nullable=True)
    pdf_path = Column(String, nullable=True)
    share_status = Column(String, default="public")
    created_at = Column(DateTime, default=datetime.utcnow)
    
    owner = relationship("User", backref="factions")


class MagicShop(Base):
    """AI-generated magic/gear shops"""
    __tablename__ = "magic_shops"
    id = Column(String, primary_key=True, default=uid)
    user_id = Column(String, ForeignKey("users.id"), index=True)
    campaign_id = Column(String, ForeignKey("campaigns.id"), nullable=True, index=True)
    copied_from_id = Column(String, nullable=True)
    
    name = Column(String, nullable=False)
    system = Column(String, default="DND_5E")
    genre_theme = Column(String, default="fantasy")
    size = Column(String, default="Standard")  # Small, Standard, Major
    legality = Column(String, default="Legal")  # Legal, Grey Market, Black Market
    
    description = Column(Text, default="")
    owner_data = Column(Text, default="{}")  # JSON: {name, description, quirks}
    inventory = Column(Text, default="[]")  # JSON array: [{name, type, rarity, price_hint}]
    hooks = Column(Text, default="[]")  # JSON array of plot hooks
    
    image_path = Column(String, nullable=True)
    image_prompt = Column(Text, nullable=True)
    pdf_path = Column(String, nullable=True)
    share_status = Column(String, default="public")
    created_at = Column(DateTime, default=datetime.utcnow)
    
    owner = relationship("User", backref="magic_shops")


class DungeonRoom(Base):
    """AI-generated individual dungeon rooms/locations"""
    __tablename__ = "dungeon_rooms"
    id = Column(String, primary_key=True, default=uid)
    user_id = Column(String, ForeignKey("users.id"), index=True)
    campaign_id = Column(String, ForeignKey("campaigns.id"), nullable=True, index=True)
    copied_from_id = Column(String, nullable=True)
    
    title = Column(String, nullable=False)
    system = Column(String, default="DND_5E")
    genre_theme = Column(String, default="fantasy")
    location_type = Column(String, default="Dungeon Room")  # Dungeon Room, City Location, Wilderness Scene, etc.
    
    description = Column(Text, default="")
    features = Column(Text, default="[]")  # JSON array of notable features
    hazards = Column(Text, default="")
    inhabitants = Column(Text, default="")
    secret = Column(Text, default="")
    hook = Column(Text, default="")
    
    image_path = Column(String, nullable=True)
    image_prompt = Column(Text, nullable=True)
    pdf_path = Column(String, nullable=True)
    share_status = Column(String, default="public")
    created_at = Column(DateTime, default=datetime.utcnow)
    
    owner = relationship("User", backref="dungeon_rooms")


class Boss(Base):
    """AI-generated multi-phase boss encounters"""
    __tablename__ = "bosses"
    id = Column(String, primary_key=True, default=uid)
    user_id = Column(String, ForeignKey("users.id"), index=True)
    campaign_id = Column(String, ForeignKey("campaigns.id"), nullable=True, index=True)
    copied_from_id = Column(String, nullable=True)
    
    name = Column(String, nullable=False)
    title = Column(String, default="")
    system = Column(String, default="DND_5E")
    genre_theme = Column(String, default="fantasy")
    boss_role = Column(String, default="warlord")  # warlord, sorcerer, monster, trickster, machine, other
    party_level = Column(Integer, default=5)
    tone = Column(String, default="standard")  # standard, brutal, puzzle, cinematic
    
    theme_notes = Column(Text, default="")
    lair = Column(Text, default="{}")  # JSON: {description, hazards[], features[]}
    phases = Column(Text, default="[]")  # JSON array: [{name, description, tactics, abilities}]
    minions = Column(Text, default="[]")  # JSON array: [{concept, role}]
    weaknesses = Column(Text, default="[]")  # JSON array of strings
    story_hooks = Column(Text, default="[]")  # JSON array of strings
    
    image_path = Column(String, nullable=True)
    image_prompt = Column(Text, nullable=True)
    pdf_path = Column(String, nullable=True)
    share_status = Column(String, default="public")
    created_at = Column(DateTime, default=datetime.utcnow)
    
    owner = relationship("User", backref="bosses")


class MapSketch(Base):
    """AI-generated adventure map sketches with stylized map images"""
    __tablename__ = "map_sketches"
    id = Column(String, primary_key=True, default=uid)
    user_id = Column(String, ForeignKey("users.id"), index=True)
    campaign_id = Column(String, ForeignKey("campaigns.id"), nullable=True, index=True)
    copied_from_id = Column(String, nullable=True)
    
    title = Column(String, nullable=False)
    system = Column(String, default="DND_5E")
    genre_theme = Column(String, default="fantasy")
    map_type = Column(String, default="dungeon")  # dungeon, wilderness, city, station, weird
    complexity = Column(String, default="medium")  # small, medium, large
    
    overview = Column(Text, default="")
    ascii_diagram = Column(Text, default="")
    nodes = Column(Text, default="[]")  # JSON array: [{label, name, description, connections[]}]
    
    image_path = Column(String, nullable=True)
    image_prompt = Column(Text, nullable=True)
    pdf_path = Column(String, nullable=True)
    share_status = Column(String, default="public")
    created_at = Column(DateTime, default=datetime.utcnow)
    
    owner = relationship("User", backref="map_sketches")


class Spell(Base):
    """AI-generated custom spells (SRD-safe)"""
    __tablename__ = "spells"
    id = Column(String, primary_key=True, default=uid)
    user_id = Column(String, ForeignKey("users.id"), index=True)
    campaign_id = Column(String, ForeignKey("campaigns.id"), nullable=True, index=True)
    copied_from_id = Column(String, nullable=True)
    
    name = Column(String, nullable=False)
    system = Column(String, default="DND_5E")
    genre_theme = Column(String, default="fantasy")
    school = Column(String, default="attack")  # attack, control, defense, healing, utility, illusion
    tier = Column(String, default="mid")  # low, mid, high
    concept = Column(Text, nullable=True)
    
    level_hint = Column(String, default="")
    school_description = Column(String, default="")
    casting_time = Column(String, default="")
    spell_range = Column(String, default="")
    components = Column(String, default="")
    duration = Column(String, default="")
    effect = Column(Text, default="")
    flavor = Column(Text, default="")
    upgrade_notes = Column(Text, default="")
    
    image_path = Column(String, nullable=True)
    image_prompt = Column(Text, nullable=True)
    pdf_path = Column(String, nullable=True)
    share_status = Column(String, default="public")
    created_at = Column(DateTime, default=datetime.utcnow)
    
    owner = relationship("User", backref="spells")


class Calendar(Base):
    """AI-generated in-world calendars and timelines"""
    __tablename__ = "calendars"
    id = Column(String, primary_key=True, default=uid)
    user_id = Column(String, ForeignKey("users.id"), index=True)
    campaign_id = Column(String, ForeignKey("campaigns.id"), nullable=True, index=True)
    copied_from_id = Column(String, nullable=True)
    
    calendar_name = Column(String, nullable=False)
    system = Column(String, default="DND_5E")
    genre_theme = Column(String, default="fantasy")
    scope = Column(String, default="local")  # local, kingdom, world
    span = Column(String, default="month")  # month, season, year
    
    timeframe_label = Column(String, default="")
    structure_notes = Column(Text, default="")
    events = Column(Text, default="[]")  # JSON array: [{day_or_period, name, description, story_impact}]
    long_term_threads = Column(Text, default="[]")  # JSON array of strings
    
    image_path = Column(String, nullable=True)
    image_prompt = Column(Text, nullable=True)
    pdf_path = Column(String, nullable=True)
    share_status = Column(String, default="public")
    created_at = Column(DateTime, default=datetime.utcnow)
    
    owner = relationship("User", backref="calendars")


class Tavern(Base):
    """AI-generated taverns, inns, and social hubs"""
    __tablename__ = "taverns"
    id = Column(String, primary_key=True, default=uid)
    user_id = Column(String, ForeignKey("users.id"), index=True)
    campaign_id = Column(String, ForeignKey("campaigns.id"), nullable=True, index=True)
    copied_from_id = Column(String, nullable=True)
    
    name = Column(String, nullable=False)
    system = Column(String, default="DND_5E")
    genre_theme = Column(String, default="fantasy")
    establishment_type = Column(String, default="tavern")  # tavern, bar, cantina, weird
    reputation = Column(String, default="friendly")  # friendly, rough, elite, secretive
    
    exterior = Column(Text, default="")
    interior = Column(Text, default="")
    staff = Column(Text, default="[]")  # JSON array: [{role, name, personality, secret}]
    regulars = Column(Text, default="[]")  # JSON array: [{name, description, hook}]
    menu = Column(Text, default="{}")  # JSON: {drinks[], food[], specials[]}
    events = Column(Text, default="[]")  # JSON array of event descriptions
    adventure_hooks = Column(Text, default="[]")  # JSON array of hooks
    
    image_path = Column(String, nullable=True)
    image_prompt = Column(Text, nullable=True)
    pdf_path = Column(String, nullable=True)
    share_status = Column(String, default="public")
    created_at = Column(DateTime, default=datetime.utcnow)
    
    owner = relationship("User", backref="taverns")


class Blacksmith(Base):
    """AI-generated blacksmiths, armories, and weapon/armor shops (theme-aware)"""
    __tablename__ = "blacksmiths"
    id = Column(String, primary_key=True, default=uid)
    user_id = Column(String, ForeignKey("users.id"), index=True)
    campaign_id = Column(String, ForeignKey("campaigns.id"), nullable=True, index=True)
    copied_from_id = Column(String, nullable=True)
    
    name = Column(String, nullable=False)
    system = Column(String, default="DND_5E")
    genre_theme = Column(String, default="fantasy")
    shop_type = Column(String, default="blacksmith")  # blacksmith, armory, weapons_depot, chrome_shop, etc.
    specialty = Column(String, default="general")  # general, weapons, armor, shields, custom
    
    exterior = Column(Text, default="")
    interior = Column(Text, default="")
    owner_data = Column(Text, default="{}")  # JSON: {name, description, personality, secret}
    staff = Column(Text, default="[]")  # JSON array: [{role, name, personality}]
    inventory = Column(Text, default="[]")  # JSON array: [{name, type, quality, price}]
    services = Column(Text, default="[]")  # JSON array: [{service, price, description}]
    specials = Column(Text, default="[]")  # JSON array of 3-5 unique signature items/services
    adventure_hooks = Column(Text, default="[]")  # JSON array of plot hooks
    
    image_path = Column(String, nullable=True)
    image_prompt = Column(Text, nullable=True)
    pdf_path = Column(String, nullable=True)
    share_status = Column(String, default="public")
    created_at = Column(DateTime, default=datetime.utcnow)
    
    owner = relationship("User", backref="blacksmiths")


class Apothecary(Base):
    """AI-generated apothecaries, alchemists, medical shops (theme-aware)"""
    __tablename__ = "apothecaries"
    id = Column(String, primary_key=True, default=uid)
    user_id = Column(String, ForeignKey("users.id"), index=True)
    campaign_id = Column(String, ForeignKey("campaigns.id"), nullable=True, index=True)
    copied_from_id = Column(String, nullable=True)
    
    name = Column(String, nullable=False)
    system = Column(String, default="DND_5E")
    genre_theme = Column(String, default="fantasy")
    shop_type = Column(String, default="apothecary")  # apothecary, alchemist, pharmacy, bio_clinic, etc.
    specialty = Column(String, default="general")  # general, potions, herbs, augments, forbidden
    
    exterior = Column(Text, default="")
    interior = Column(Text, default="")
    owner_data = Column(Text, default="{}")  # JSON: {name, description, personality, secret}
    staff = Column(Text, default="[]")  # JSON array: [{role, name, personality}]
    inventory = Column(Text, default="[]")  # JSON array: [{name, type, effect, price}]
    services = Column(Text, default="[]")  # JSON array: [{service, price, description}]
    specials = Column(Text, default="[]")  # JSON array of 3-5 unique concoctions/treatments
    adventure_hooks = Column(Text, default="[]")  # JSON array of plot hooks
    
    image_path = Column(String, nullable=True)
    image_prompt = Column(Text, nullable=True)
    pdf_path = Column(String, nullable=True)
    share_status = Column(String, default="public")
    created_at = Column(DateTime, default=datetime.utcnow)
    
    owner = relationship("User", backref="apothecaries")


class Bookshop(Base):
    """AI-generated bookstores, libraries, archives (theme-aware)"""
    __tablename__ = "bookshops"
    id = Column(String, primary_key=True, default=uid)
    user_id = Column(String, ForeignKey("users.id"), index=True)
    campaign_id = Column(String, ForeignKey("campaigns.id"), nullable=True, index=True)
    copied_from_id = Column(String, nullable=True)
    
    name = Column(String, nullable=False)
    system = Column(String, default="DND_5E")
    genre_theme = Column(String, default="fantasy")
    shop_type = Column(String, default="bookshop")  # bookshop, library, archive, data_vault, etc.
    specialty = Column(String, default="general")  # general, arcane, history, forbidden, encrypted
    
    exterior = Column(Text, default="")
    interior = Column(Text, default="")
    owner_data = Column(Text, default="{}")  # JSON: {name, description, personality, secret}
    staff = Column(Text, default="[]")  # JSON array: [{role, name, personality}]
    inventory = Column(Text, default="[]")  # JSON array: [{title, type, rarity, price}]
    services = Column(Text, default="[]")  # JSON array: [{service, price, description}]
    specials = Column(Text, default="[]")  # JSON array of 3-5 unique tomes/data
    adventure_hooks = Column(Text, default="[]")  # JSON array of plot hooks
    
    image_path = Column(String, nullable=True)
    image_prompt = Column(Text, nullable=True)
    pdf_path = Column(String, nullable=True)
    share_status = Column(String, default="public")
    created_at = Column(DateTime, default=datetime.utcnow)
    
    owner = relationship("User", backref="bookshops")


class Stables(Base):
    """AI-generated stables, vehicle depots, transport hubs (theme-aware)"""
    __tablename__ = "stables"
    id = Column(String, primary_key=True, default=uid)
    user_id = Column(String, ForeignKey("users.id"), index=True)
    campaign_id = Column(String, ForeignKey("campaigns.id"), nullable=True, index=True)
    copied_from_id = Column(String, nullable=True)
    
    name = Column(String, nullable=False)
    system = Column(String, default="DND_5E")
    genre_theme = Column(String, default="fantasy")
    shop_type = Column(String, default="stables")  # stables, vehicle_depot, speeder_garage, drone_bay, etc.
    specialty = Column(String, default="general")  # general, warhorses, speeders, cargo, salvage
    
    exterior = Column(Text, default="")
    interior = Column(Text, default="")
    owner_data = Column(Text, default="{}")  # JSON: {name, description, personality, secret}
    staff = Column(Text, default="[]")  # JSON array: [{role, name, personality}]
    inventory = Column(Text, default="[]")  # JSON array: [{name, type, condition, price}]
    services = Column(Text, default="[]")  # JSON array: [{service, price, description}]
    specials = Column(Text, default="[]")  # JSON array of 3-5 unique mounts/vehicles
    adventure_hooks = Column(Text, default="[]")  # JSON array of plot hooks
    
    image_path = Column(String, nullable=True)
    image_prompt = Column(Text, nullable=True)
    pdf_path = Column(String, nullable=True)
    share_status = Column(String, default="public")
    created_at = Column(DateTime, default=datetime.utcnow)
    
    owner = relationship("User", backref="stables")


class Shipwright(Base):
    """AI-generated shipwrights, dockyards, spaceport bays (theme-aware)"""
    __tablename__ = "shipwrights"
    id = Column(String, primary_key=True, default=uid)
    user_id = Column(String, ForeignKey("users.id"), index=True)
    campaign_id = Column(String, ForeignKey("campaigns.id"), nullable=True, index=True)
    copied_from_id = Column(String, nullable=True)
    
    name = Column(String, nullable=False)
    system = Column(String, default="DND_5E")
    genre_theme = Column(String, default="fantasy")
    shop_type = Column(String, default="shipwright")  # shipwright, dockyard, spaceport, marina, scrap_dock
    specialty = Column(String, default="general")  # general, warships, cargo, luxury, salvage
    
    exterior = Column(Text, default="")
    interior = Column(Text, default="")
    owner_data = Column(Text, default="{}")  # JSON: {name, description, personality, secret}
    staff = Column(Text, default="[]")  # JSON array: [{role, name, personality}]
    inventory = Column(Text, default="[]")  # JSON array: [{name, type, condition, price}]
    services = Column(Text, default="[]")  # JSON array: [{service, price, description}]
    specials = Column(Text, default="[]")  # JSON array of 3-5 unique vessels/modifications
    adventure_hooks = Column(Text, default="[]")  # JSON array of plot hooks
    
    image_path = Column(String, nullable=True)
    image_prompt = Column(Text, nullable=True)
    pdf_path = Column(String, nullable=True)
    share_status = Column(String, default="public")
    created_at = Column(DateTime, default=datetime.utcnow)
    
    owner = relationship("User", backref="shipwrights")


class Cafe(Base):
    """AI-generated cafes, diners, social spots (separate from tavern - theme-aware)"""
    __tablename__ = "cafes"
    id = Column(String, primary_key=True, default=uid)
    user_id = Column(String, ForeignKey("users.id"), index=True)
    campaign_id = Column(String, ForeignKey("campaigns.id"), nullable=True, index=True)
    copied_from_id = Column(String, nullable=True)
    
    name = Column(String, nullable=False)
    system = Column(String, default="DND_5E")
    genre_theme = Column(String, default="fantasy")
    shop_type = Column(String, default="cafe")  # cafe, diner, cantina, mead_hall, dive_bar, etc.
    atmosphere = Column(String, default="cozy")  # cozy, bustling, mysterious, dangerous, haunted
    
    exterior = Column(Text, default="")
    interior = Column(Text, default="")
    owner_data = Column(Text, default="{}")  # JSON: {name, description, personality, secret}
    staff = Column(Text, default="[]")  # JSON array: [{role, name, personality}]
    regulars = Column(Text, default="[]")  # JSON array: [{name, description, hook}]
    menu = Column(Text, default="{}")  # JSON: {drinks[], food[], specials[]}
    services = Column(Text, default="[]")  # JSON array: [{service, price, description}]
    specials = Column(Text, default="[]")  # JSON array of 3-5 unique offerings
    adventure_hooks = Column(Text, default="[]")  # JSON array of plot hooks
    
    image_path = Column(String, nullable=True)
    image_prompt = Column(Text, nullable=True)
    pdf_path = Column(String, nullable=True)
    share_status = Column(String, default="public")
    created_at = Column(DateTime, default=datetime.utcnow)
    
    owner = relationship("User", backref="cafes")


class GenerationJob(Base):
    """Unified background job queue for all generator types.
    
    Allows users to queue multiple generations and navigate away while content loads.
    Supports: creature, item, dungeon, loot, quest, puzzle, chaos, npc_web, encounter_pack, town_hub, full_quest, creature_template, d100_table, faction, magic_shop, dungeon_room
    """
    __tablename__ = "generation_jobs"
    id = Column(String, primary_key=True, default=uid)
    user_id = Column(String, ForeignKey("users.id"), index=True)
    
    # Job type and status
    job_type = Column(String, nullable=False)  # creature, item, dungeon, loot, quest, puzzle, chaos
    status = Column(String, default="queued")  # queued, running, completed, failed, cancelled
    priority = Column(Integer, default=0)  # Higher = processed first
    
    # Generation parameters (stored as JSON)
    params = Column(Text, default="{}")  # JSON: All parameters needed for generation
    
    # Result references (polymorphic - only one will be set based on job_type)
    result_creature_id = Column(String, ForeignKey("creatures.id"), nullable=True)
    result_item_id = Column(String, ForeignKey("items.id"), nullable=True)
    result_dungeon_id = Column(String, ForeignKey("dungeons.id"), nullable=True)
    result_loot_id = Column(String, ForeignKey("loot_bundles.id"), nullable=True)
    result_quest_id = Column(String, ForeignKey("quests.id"), nullable=True)
    result_puzzle_id = Column(String, ForeignKey("puzzles.id"), nullable=True)
    result_chaos_data = Column(Text, nullable=True)  # JSON for chaos button (no separate table)
    
    # Error handling
    error = Column(Text, nullable=True)
    
    # Timestamps for tracking and cleanup
    created_at = Column(DateTime, default=datetime.utcnow)
    started_at = Column(DateTime, nullable=True)
    completed_at = Column(DateTime, nullable=True)
    expires_at = Column(DateTime, nullable=True)  # For cleanup: auto-expire after N days
    
    # Relationships for easy access
    owner = relationship("User", backref="generation_jobs")
    result_creature = relationship("Creature", foreign_keys=[result_creature_id])
    result_item = relationship("Item", foreign_keys=[result_item_id])
    result_dungeon = relationship("Dungeon", foreign_keys=[result_dungeon_id])
    result_loot = relationship("LootBundle", foreign_keys=[result_loot_id])
    result_quest = relationship("Quest", foreign_keys=[result_quest_id])
    result_puzzle = relationship("Puzzle", foreign_keys=[result_puzzle_id])


class EncounterSession(Base):
    """Live encounter/combat session for the Encounter Runner feature.
    
    Tracks initiative order, HP, conditions, and session state during gameplay.
    Can be linked to campaigns and encounter packs.
    """
    __tablename__ = "encounter_sessions"
    id = Column(String, primary_key=True, default=uid)
    user_id = Column(String, index=True)  # No FK - user_ids are client-generated identifiers
    campaign_id = Column(String, ForeignKey("campaigns.id"), nullable=True, index=True)
    
    name = Column(String, nullable=False, default="New Encounter")
    system = Column(String, default="DND_5E")
    
    status = Column(String, default="active")  # active, paused, completed
    current_round = Column(Integer, default=1)
    current_turn_index = Column(Integer, default=0)  # Index in initiative order
    
    notes = Column(Text, default="")
    environment = Column(Text, default="")
    
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    participants = relationship("EncounterParticipant", back_populates="session", cascade="all, delete-orphan", order_by="EncounterParticipant.initiative.desc()")


class EncounterParticipant(Base):
    """Individual participant (PC, NPC, or creature) in an encounter session.
    
    Tracks HP, conditions, initiative, and other combat-relevant state.
    Can be linked to creatures from the library or be custom entries.
    """
    __tablename__ = "encounter_participants"
    id = Column(String, primary_key=True, default=uid)
    session_id = Column(String, ForeignKey("encounter_sessions.id", ondelete="CASCADE"), nullable=False, index=True)
    
    name = Column(String, nullable=False)
    participant_type = Column(String, default="enemy")  # player, ally, enemy, neutral
    
    creature_id = Column(String, ForeignKey("creatures.id"), nullable=True)
    
    initiative = Column(Integer, default=0)
    initiative_modifier = Column(Integer, default=0)
    
    max_hp = Column(Integer, default=10)
    current_hp = Column(Integer, default=10)
    temp_hp = Column(Integer, default=0)
    
    ac = Column(Integer, default=10)
    
    conditions = Column(Text, default="[]")  # JSON array: ["Poisoned", "Frightened"]
    concentration = Column(String, nullable=True)  # What they're concentrating on
    
    death_saves_success = Column(Integer, default=0)
    death_saves_failure = Column(Integer, default=0)
    
    is_active = Column(Boolean, default=True)  # False = dead/fled/removed
    sort_order = Column(Integer, default=0)  # For manual ordering within same initiative
    
    notes = Column(Text, default="")
    
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    session = relationship("EncounterSession", back_populates="participants")
    creature = relationship("Creature", foreign_keys=[creature_id])


class ChatSession(Base):
    """AI Campaign Assistant chat session for the AI Co-DM feature.
    
    Provides contextual AI assistance using campaign content.
    Tracks conversation history and session state.
    """
    __tablename__ = "chat_sessions"
    id = Column(String, primary_key=True, default=uid)
    user_id = Column(String, ForeignKey("users.id"), index=True)
    campaign_id = Column(String, ForeignKey("campaigns.id"), nullable=True, index=True)
    
    title = Column(String, default="New Chat")
    
    # Session configuration
    assistant_mode = Column(String, default="dm")  # dm, worldbuilder, rules_expert, narrator
    system_context = Column(Text, default="")  # Custom system prompt additions
    
    # State tracking
    status = Column(String, default="active")  # active, archived
    message_count = Column(Integer, default=0)
    
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    owner = relationship("User", backref="chat_sessions")
    messages = relationship("ChatMessage", back_populates="session", cascade="all, delete-orphan", order_by="ChatMessage.created_at")


class ChatMessage(Base):
    """Individual message in an AI Campaign Assistant chat session.
    
    Stores both user messages and AI responses with metadata.
    """
    __tablename__ = "chat_messages"
    id = Column(String, primary_key=True, default=uid)
    session_id = Column(String, ForeignKey("chat_sessions.id", ondelete="CASCADE"), nullable=False, index=True)
    
    role = Column(String, nullable=False)  # user, assistant, system
    content = Column(Text, nullable=False)
    
    # Metadata for context and analytics
    tokens_used = Column(Integer, default=0)
    model_used = Column(String, default="gpt-4")
    
    # Context references (what campaign content was used)
    context_refs = Column(Text, default="[]")  # JSON array: [{"type": "creature", "id": "xyz", "name": "Goblin"}]
    
    created_at = Column(DateTime, default=datetime.utcnow)
    
    session = relationship("ChatSession", back_populates="messages")


class CloudState(Base):
    """Cloud sync storage for user app state.
    
    Stores the complete GMG app state (World Seeds, Custom Tag Packs, 
    Campaigns, Session History) for a user, enabling cross-device sync.
    Uses anonymous userId from browser localStorage.
    """
    __tablename__ = "cloud_states"
    
    user_id = Column(String, primary_key=True, index=True)
    
    state_data = Column(Text, nullable=False, default="{}")
    
    version = Column(Integer, default=1)
    
    last_updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    created_at = Column(DateTime, default=datetime.utcnow)


class GMSession(Base):
    """Authenticated session for a logged-in user.
    
    Tracks active sessions for both magic link and secret GM link authentication.
    Sessions expire after 30 days by default.
    """
    __tablename__ = "gm_sessions"
    
    id = Column(String, primary_key=True, default=uid)
    user_id = Column(String, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    
    session_token_hash = Column(String, nullable=False, index=True)
    auth_method = Column(String, default="magic_link")  # magic_link, secret_gm_link
    
    ip_address = Column(String, nullable=True)
    user_agent = Column(String, nullable=True)
    
    expires_at = Column(DateTime, nullable=False)
    last_active_at = Column(DateTime, default=datetime.utcnow)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    user = relationship("User", back_populates="gm_sessions")


class SharedLink(Base):
    """Public sharing link for campaigns and entities.
    
    Allows GMs to share player-safe views of their content.
    Filters out GM-only information like secrets, notes, and hidden details.
    """
    __tablename__ = "shared_links"
    
    id = Column(String, primary_key=True, default=uid)
    slug = Column(String, unique=True, nullable=False, index=True)
    
    user_id = Column(String, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    
    share_type = Column(String, nullable=False)  # campaign, entity
    target_id = Column(String, nullable=False)  # campaign_id or entity_id
    target_type = Column(String, nullable=True)  # For entities: npc, quest, location, encounter, item, creature, dungeon, faction
    
    title = Column(String, nullable=True)
    description = Column(Text, nullable=True)
    
    visibility = Column(String, default="public")  # public, unlisted
    
    view_count = Column(Integer, default=0)
    
    expires_at = Column(DateTime, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    owner = relationship("User", back_populates="shared_links")
