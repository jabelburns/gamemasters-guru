from typing import List, Optional, Literal
from dataclasses import dataclass, field
from app.game_config.game_systems import GameSystemId

FieldType = Literal["number", "string", "textarea", "select"]

@dataclass
class StatField:
    key: str
    label: str
    field_type: FieldType
    description: Optional[str] = None
    optional: bool = False
    default: Optional[str] = None

@dataclass 
class SystemStatProfile:
    id: GameSystemId
    display_name: str
    fields: List[StatField] = field(default_factory=list)
    notes: Optional[str] = None

SYSTEM_STAT_PROFILES: List[SystemStatProfile] = [
    SystemStatProfile(
        id="DND_5E",
        display_name="D&D 5e Stat Block",
        notes="Uses SRD 5.1 compatible mechanics only.",
        fields=[
            StatField("cr", "Challenge Rating", "string", "SRD-safe CR value (e.g., 1/4, 1, 5)."),
            StatField("hp", "Hit Points", "string", "HP with dice formula (e.g., 45 (6d10 + 12))."),
            StatField("ac", "Armor Class", "string", "AC with armor type (e.g., 15 (natural armor))."),
            StatField("speed", "Speed", "string", "Movement speeds (e.g., 30 ft., fly 60 ft.)."),
            StatField("str", "Strength", "number", "Ability score 1-30."),
            StatField("dex", "Dexterity", "number", "Ability score 1-30."),
            StatField("con", "Constitution", "number", "Ability score 1-30."),
            StatField("int", "Intelligence", "number", "Ability score 1-30."),
            StatField("wis", "Wisdom", "number", "Ability score 1-30."),
            StatField("cha", "Charisma", "number", "Ability score 1-30."),
            StatField("skills", "Skills", "textarea", "Skill proficiencies.", optional=True),
            StatField("senses", "Senses", "textarea", "Special senses.", optional=True),
            StatField("resistances", "Damage Resistances", "textarea", optional=True),
            StatField("features", "Features", "textarea", "Special abilities and traits."),
            StatField("actions", "Actions", "textarea", "Combat actions."),
            StatField("attacks", "Attacks", "textarea", "Attack details.", optional=True),
        ]
    ),
    SystemStatProfile(
        id="DND_3_5E",
        display_name="D&D 3.5e Stat Block",
        notes="Uses d20 SRD 3.5 compatible mechanics.",
        fields=[
            StatField("cr", "Challenge Rating", "string", "SRD-safe CR value."),
            StatField("hp", "Hit Points", "string", "HP with HD formula."),
            StatField("ac", "Armor Class", "string", "AC with touch/flat-footed."),
            StatField("initiative", "Initiative", "string", "Initiative modifier.", optional=True),
            StatField("speed", "Speed", "string", "Movement speed."),
            StatField("bab", "Base Attack Bonus", "string", "BAB/Grapple values."),
            StatField("attack", "Attack", "textarea", "Primary attack line."),
            StatField("full_attack", "Full Attack", "textarea", "Full attack routine."),
            StatField("saves", "Saves", "string", "Fort/Ref/Will saves."),
            StatField("abilities", "Abilities", "string", "Str, Dex, Con, Int, Wis, Cha values."),
            StatField("skills", "Skills", "textarea", "Skill ranks and modifiers.", optional=True),
            StatField("feats", "Feats", "textarea", "SRD feats only.", optional=True),
            StatField("special_attacks", "Special Attacks", "textarea", optional=True),
            StatField("special_qualities", "Special Qualities", "textarea", optional=True),
        ]
    ),
    SystemStatProfile(
        id="PF1E",
        display_name="Pathfinder 1e Stat Block",
        notes="Uses Pathfinder SRD compatible mechanics.",
        fields=[
            StatField("cr", "CR", "string", "Challenge Rating."),
            StatField("xp", "XP", "string", "Experience point value.", optional=True),
            StatField("hp", "Hit Points", "string", "HP with HD formula."),
            StatField("ac", "Armor Class", "string", "AC, touch AC, flat-footed AC."),
            StatField("initiative", "Initiative", "string", optional=True),
            StatField("speed", "Speed", "string"),
            StatField("cmb", "CMB", "string", "Combat Maneuver Bonus.", optional=True),
            StatField("cmd", "CMD", "string", "Combat Maneuver Defense.", optional=True),
            StatField("melee", "Melee", "textarea", "Melee attack options."),
            StatField("ranged", "Ranged", "textarea", "Ranged attack options.", optional=True),
            StatField("saves", "Saves", "string", "Fort/Ref/Will."),
            StatField("abilities", "Abilities", "string", "Str, Dex, Con, Int, Wis, Cha."),
            StatField("skills", "Skills", "textarea", optional=True),
            StatField("feats", "Feats", "textarea", optional=True),
            StatField("special_abilities", "Special Abilities", "textarea", optional=True),
        ]
    ),
    SystemStatProfile(
        id="PF2E",
        display_name="Pathfinder 2e Stat Block",
        notes="Uses Pathfinder 2e Remaster ORC-compatible mechanics.",
        fields=[
            StatField("level", "Level", "number", "Creature level (-1 to 25)."),
            StatField("hp", "Hit Points", "string"),
            StatField("ac", "Armor Class", "number"),
            StatField("speed", "Speed", "string"),
            StatField("perception", "Perception", "string", "Perception modifier and special senses."),
            StatField("fortitude", "Fortitude", "string"),
            StatField("reflex", "Reflex", "string"),
            StatField("will", "Will", "string"),
            StatField("str_mod", "Str Mod", "number", "Ability modifier -5 to +10."),
            StatField("dex_mod", "Dex Mod", "number"),
            StatField("con_mod", "Con Mod", "number"),
            StatField("int_mod", "Int Mod", "number"),
            StatField("wis_mod", "Wis Mod", "number"),
            StatField("cha_mod", "Cha Mod", "number"),
            StatField("skills", "Skills", "textarea", optional=True),
            StatField("immunities", "Immunities", "textarea", optional=True),
            StatField("resistances", "Resistances", "textarea", optional=True),
            StatField("weaknesses", "Weaknesses", "textarea", optional=True),
            StatField("strikes", "Strikes", "textarea", "Melee and ranged Strikes."),
            StatField("abilities", "Abilities", "textarea", "Special abilities."),
        ]
    ),
    SystemStatProfile(
        id="OSR",
        display_name="OSR Stat Block",
        notes="Generic old-school renaissance format.",
        fields=[
            StatField("hd", "Hit Dice", "string", "Example: 2d8, 4d6, etc."),
            StatField("hp", "Hit Points", "string", "Optional specific HP value.", optional=True),
            StatField("ac", "Armor Class", "string", "Can be ascending or descending."),
            StatField("thac0", "THAC0/Attack Bonus", "string", "Attack modifier or THAC0.", optional=True),
            StatField("move", "Movement", "string", "Movement rate."),
            StatField("attacks", "Attacks", "textarea", "Attack description and damage."),
            StatField("morale", "Morale", "string", "Morale score (2-12).", optional=True),
            StatField("save", "Save", "string", "Saving throw value or type.", optional=True),
            StatField("special", "Special", "textarea", "Special abilities or notes.", optional=True),
            StatField("treasure", "Treasure", "string", "Treasure type or value.", optional=True),
        ]
    ),
    SystemStatProfile(
        id="GMG_2D6",
        display_name="GMG 2d6 Narrative Stats",
        notes="Original fiction-first 2d6 system. Roll 2d6 + stat, 7-9 partial, 10+ full success.",
        fields=[
            StatField("role", "Role", "string", "Narrative role (e.g., Hunter, Guardian, Tempter)."),
            StatField("power", "Power", "string", "Physical or forceful impact (-2 to +3).", default="0"),
            StatField("grace", "Grace", "string", "Agility, speed, and finesse (-2 to +3).", default="0"),
            StatField("wit", "Wit", "string", "Cleverness and awareness (-2 to +3).", default="0"),
            StatField("presence", "Presence", "string", "Social force or aura (-2 to +3).", default="0"),
            StatField("harm", "Harm Track", "string", "How much harm before out of scene.", default="3"),
            StatField("drives", "Drives", "textarea", "What motivates this creature.", optional=True),
            StatField("moves", "Signature Moves", "textarea", "2-3 narrative moves or reactions."),
        ]
    ),
    SystemStatProfile(
        id="GMG_TAGS",
        display_name="GMG Tag System Stats",
        notes="System-agnostic, purely narrative tag-based definition.",
        fields=[
            StatField("summary", "Summary", "textarea", "One or two-sentence description."),
            StatField("behavior", "Behavior", "textarea", "How it acts, habits, patterns."),
            StatField("tactics", "Tactics", "textarea", "How it prefers to engage in conflict."),
            StatField("threat", "Threat Level", "string", "Freeform: Low, Moderate, High, Extreme, etc."),
            StatField("tags", "Tags", "textarea", "Comma-separated descriptive tags."),
            StatField("weaknesses", "Weaknesses", "textarea", "Vulnerabilities or exploitable traits.", optional=True),
            StatField("hooks", "Story Hooks", "textarea", "Adventure hooks related to this creature.", optional=True),
        ]
    ),
    SystemStatProfile(
        id="GMG_DESCRIPTOR",
        display_name="GMG Descriptor Stats",
        notes="Qualitative descriptors instead of numbers. Original system.",
        fields=[
            StatField("concept", "Concept", "string", "Core identity phrase (e.g., 'Cursed Knight of the Ashen Gate')."),
            StatField("strengths", "Strength Descriptors", "textarea", "2-4 strengths as short phrases."),
            StatField("flaws", "Flaw Descriptors", "textarea", "1-3 weaknesses or complications."),
            StatField("edge", "Signature Edge", "string", "Key advantage the creature relies on."),
            StatField("trouble", "Trouble", "string", "What gets this creature into problems.", optional=True),
            StatField("scale", "Scale", "string", "Relative power: Minor, Notable, Major, Epic.", default="Notable"),
        ]
    ),
]

def get_system_profile(system_id: str) -> Optional[SystemStatProfile]:
    for profile in SYSTEM_STAT_PROFILES:
        if profile.id == system_id:
            return profile
    return None

def get_profile_fields(system_id: str) -> List[StatField]:
    profile = get_system_profile(system_id)
    return profile.fields if profile else []
