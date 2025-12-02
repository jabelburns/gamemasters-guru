from typing import Literal, List, Optional, Dict, Any
from dataclasses import dataclass, field

# ============================================================================
# GAME SYSTEM DEFINITIONS - CENTRAL REGISTRY
# ============================================================================
# This file defines all 19 supported TTRPG game systems for the GameMasters.guru
# toolbox. Each system has unique stat block formats and generation rules.
#
# CHANGELOG:
# - 2024-11: Added 5 narrative/story-focused systems
# - 2024-11: Expanded to 19 total systems with full architecture:
#   * SECTION A - Classic / SRD Systems (6): DND5E, PF1, PF2, OSR_BASIC, 
#     GENERIC_FANTASY_SRD, OSR_ADVANCED
#   * SECTION B - GMG Original Universal Systems (4): GENERIC_2D6_NARRATIVE,
#     NARRATIVE_TAG_SYSTEM, CINEMATIC_DESCRIPTOR_SYSTEM, MOVES_BASED_NARRATIVE
#   * SECTION C - Compatible Systems (4): DUAL_DICE_HEROIC, GLOOM_LODGE_INVESTIGATION,
#     GRIM_PERIL_FANTASY, STARFARER_ADVENTURE
#   * SECTION D - Genre/Theme Systems (5): CYBERPUNK_TECH_OPS, SCIFI_SPACEFARING,
#     MECHA_ROBOTICS, DARK_FANTASY_HORROR, DOOM_ENGINE
#
# ARCHITECTURE:
# - All generators branch behavior based on system ID from this registry
# - Each system defines: id, display names, category, schema fields, rules summary
# - Theme-to-system preferences map default systems for genre selections
#
# LEGAL NOTE:
# All systems use completely original terminology and mechanics text.
# Compatible systems are inspired by existing games but use no protected content.
# No trademarked terms reproduced (see legal scan in codebase).
# ============================================================================

GameSystemId = Literal[
    # Section A - Classic / SRD Systems
    "DND5E",
    "PF1",
    "PF2",
    "OSR_BASIC",
    "GENERIC_FANTASY_SRD",
    "OSR_ADVANCED",
    # Section B - GMG Original Universal Systems
    "GENERIC_2D6_NARRATIVE",
    "NARRATIVE_TAG_SYSTEM",
    "CINEMATIC_DESCRIPTOR_SYSTEM",
    "MOVES_BASED_NARRATIVE",
    # Section C - Compatible Systems (Legally Distinct)
    "DUAL_DICE_HEROIC",
    "GLOOM_LODGE_INVESTIGATION",
    "GRIM_PERIL_FANTASY",
    "STARFARER_ADVENTURE",
    # Section D - Genre / Theme Systems
    "CYBERPUNK_TECH_OPS",
    "SCIFI_SPACEFARING",
    "MECHA_ROBOTICS",
    "DARK_FANTASY_HORROR",
    "DOOM_ENGINE"
]

GameSystemCategory = Literal[
    "srd",           # Classic SRD-based systems (D&D, Pathfinder, OSR)
    "original",      # GMG Original narrative systems
    "compatible",    # Legally distinct compatible systems
    "genre"          # Genre/Theme-specific systems
]

@dataclass
class GameSystem:
    id: str
    label: str
    short_label: str
    description: str
    category: GameSystemCategory
    schema_fields: Dict[str, Any] = field(default_factory=dict)
    rules_summary: str = ""
    srd_reference: Optional[str] = None
    compatible_note: Optional[str] = None

# ============================================================================
# SECTION A - CLASSIC / SRD SYSTEMS
# ============================================================================

SYSTEM_DND5E = GameSystem(
    id="DND5E",
    label="D&D 5e (SRD 5.1)",
    short_label="5e SRD",
    description="Fifth Edition fantasy rules using the 5.1 System Reference Document only.",
    category="srd",
    srd_reference="SRD 5.1",
    schema_fields={
        "abilities": ["STR", "DEX", "CON", "INT", "WIS", "CHA"],
        "core_stats": ["AC", "HP", "proficiency_bonus", "speed"],
        "combat": ["saves", "skills", "attacks", "spells"],
        "features": ["traits", "actions", "reactions", "legendary_actions"]
    },
    rules_summary="""**D&D 5e (SRD 5.1)**
Roll d20 + modifiers vs DC or AC. Six ability scores (STR, DEX, CON, INT, WIS, CHA) with modifiers from -5 to +10.
Proficiency bonus adds to trained skills, saves, and attacks. Advantage/disadvantage rolls 2d20, takes best/worst."""
)

SYSTEM_PF1 = GameSystem(
    id="PF1",
    label="Pathfinder 1e (SRD)",
    short_label="PF1e",
    description="Pathfinder 1e-compatible stat format using open SRD content only.",
    category="srd",
    srd_reference="Pathfinder SRD",
    schema_fields={
        "abilities": ["STR", "DEX", "CON", "INT", "WIS", "CHA"],
        "core_stats": ["AC", "touch_AC", "flat_footed_AC", "HP", "BAB", "CMB", "CMD"],
        "saves": ["Fort", "Ref", "Will"],
        "combat": ["feats", "skills", "attacks", "spells", "special_abilities"]
    },
    rules_summary="""**Pathfinder 1e (SRD)**
d20 + modifiers vs DC or AC. Six ability scores with extensive feat and skill systems.
Combat Maneuver Bonus (CMB) and Defense (CMD) for grapples, trips, etc. Touch and flat-footed AC variants."""
)

SYSTEM_PF2 = GameSystem(
    id="PF2",
    label="Pathfinder 2e (Remaster)",
    short_label="PF2e",
    description="Pathfinder 2e Remaster-compatible stat blocks using ORC content.",
    category="srd",
    srd_reference="Pathfinder 2e ORC",
    schema_fields={
        "abilities": ["STR", "DEX", "CON", "INT", "WIS", "CHA"],
        "core_stats": ["level", "AC", "HP", "perception", "speed"],
        "saves": ["Fortitude", "Reflex", "Will"],
        "traits": ["creature_traits", "rarity"],
        "actions": ["single_actions", "two_actions", "three_actions", "reactions", "free_actions"]
    },
    rules_summary="""**Pathfinder 2e (Remaster)**
d20 + modifier vs DC with four degrees of success. Three-action economy per turn.
Level-based proficiency (Untrained to Legendary). Traits categorize abilities and creatures."""
)

SYSTEM_OSR_BASIC = GameSystem(
    id="OSR_BASIC",
    label="OSR Basic",
    short_label="OSR Basic",
    description="Simple old-school style stat blocks: HD, AC, attacks, morale.",
    category="srd",
    schema_fields={
        "abilities": ["STR", "DEX", "CON", "INT", "WIS", "CHA"],
        "core_stats": ["HD", "HP", "AC", "THAC0_or_attack_bonus", "movement"],
        "combat": ["damage", "special_attacks"],
        "morale": True
    },
    rules_summary="""**OSR Basic**
Classic old-school rules. Hit Dice (HD) determine HP and attack capability.
Armor Class (descending or ascending). THAC0 or attack bonus for combat.
Morale checks determine if creatures flee. Simple, fast, deadly."""
)

SYSTEM_GENERIC_FANTASY_SRD = GameSystem(
    id="GENERIC_FANTASY_SRD",
    label="Generic Fantasy SRD",
    short_label="Generic Fantasy",
    description="Minimal stat format: level, role, HP, AC, attack, damage, defenses, traits.",
    category="srd",
    schema_fields={
        "core_stats": ["level", "role", "HP", "AC", "attack_bonus", "damage"],
        "defenses": ["physical", "mental", "special"],
        "traits": ["descriptive_abilities"]
    },
    rules_summary="""**Generic Fantasy SRD**
Streamlined universal fantasy format. Level indicates power tier.
Role describes combat function (brute, striker, controller, etc.).
Simple attack bonus vs AC, with descriptive traits for special abilities."""
)

SYSTEM_OSR_ADVANCED = GameSystem(
    id="OSR_ADVANCED",
    label="OSR Advanced",
    short_label="OSR Advanced",
    description="Enhanced old-school format with saving throws, morale, XP, and elite/boss tags.",
    category="srd",
    schema_fields={
        "abilities": ["STR", "DEX", "CON", "INT", "WIS", "CHA"],
        "core_stats": ["HD", "HP", "AC", "attack_bonus", "movement", "XP_value"],
        "saves": ["death", "wands", "paralysis", "breath", "spells"],
        "combat": ["damage", "special_attacks", "number_appearing"],
        "morale": True,
        "tags": ["elite", "boss", "minion", "swarm"]
    },
    rules_summary="""**OSR Advanced**
Enhanced old-school format with five saving throw categories.
Morale score for retreat checks. XP value for encounter rewards.
Tags indicate special roles: elite (tougher), boss (legendary), minion (weak), swarm (group)."""
)

# ============================================================================
# SECTION B - GMG ORIGINAL UNIVERSAL SYSTEMS
# ============================================================================

SYSTEM_GENERIC_2D6_NARRATIVE = GameSystem(
    id="GENERIC_2D6_NARRATIVE",
    label="Generic 2d6 Narrative",
    short_label="2d6 Narrative",
    description="Rules-light story game using 2d6 + modifier with Body/Mind/Spirit attributes.",
    category="original",
    schema_fields={
        "attributes": {"body": "int", "mind": "int", "spirit": "int"},
        "skills": [{"name": "str", "bonus": "int"}],
        "concept": "str",
        "drive": "str"
    },
    rules_summary="""**Generic 2d6 Narrative System**
Roll 2d6 + Attribute (+ Skill if applicable):
- **2-6 (Miss):** Failure with setback or complication.
- **7-9 (Complicated):** Success with cost, compromise, or twist.
- **10+ (Strong):** Clean success with possible advantage.

Attributes: Body (physical), Mind (reasoning), Spirit (willpower). Rated -1 to +3.
Skills: Freeform tags for expertise. Concept: Who they are. Drive: Motivation."""
)

SYSTEM_NARRATIVE_TAG_SYSTEM = GameSystem(
    id="NARRATIVE_TAG_SYSTEM",
    label="Narrative Tag System",
    short_label="Tag System",
    description="Tag-based characters with d20 + best tag bonus vs difficulty targets.",
    category="original",
    schema_fields={
        "coreTags": [{"label": "str", "bonus": "int"}],
        "specialtyTags": [{"label": "str", "bonus": "int"}],
        "flawTags": [{"label": "str", "penalty": "int"}]
    },
    rules_summary="""**Narrative Tag System**
Roll 1d20 + best relevant tag bonus vs Difficulty:
- **DC 10:** Routine uncertain tasks
- **DC 15:** Challenging tasks
- **DC 20:** Very hard or risky tasks

Tag Types:
- **Core Tags (3-5):** Defining characteristics (+1 or +2)
- **Specialty Tags (2-4):** Strong capability areas (+1 or +2)
- **Flaw Tags (1-2):** Weaknesses that drive story (no bonus)

When multiple tags apply, use best single tag or best two (max +3 total)."""
)

SYSTEM_CINEMATIC_DESCRIPTOR_SYSTEM = GameSystem(
    id="CINEMATIC_DESCRIPTOR_SYSTEM",
    label="Cinematic Descriptor System (Fate-Inspired)",
    short_label="Cinematic",
    description="Fate-inspired 3d6 high system with Role/Edge/Issue/Style descriptors and Story Tokens.",
    category="original",
    compatible_note="Original system inspired by Fate but not affiliated with Evil Hat Productions.",
    schema_fields={
        "roleDescriptor": "str",
        "edgeDescriptor": "str",
        "issueDescriptor": "str",
        "styleDescriptor": "str",
        "startingStoryTokens": "int"
    },
    rules_summary="""**Cinematic Descriptor System (Fate-Inspired)**
Roll 3d6, take highest:
- **3-4:** Minor effect
- **5:** Good effect
- **6:** Strong effect

Descriptors (each grants +1 or reroll one die when applicable):
- **Role:** Who they are ("Cunning investigator")
- **Edge:** Key advantage ("Always one step ahead")
- **Issue:** Main vulnerability ("Owes dangerous debts")
- **Style:** Problem-solving approach ("Careful and methodical")

**Story Tokens:** Start with 3. Spend 1 to roll 4d6 (pick highest) or upgrade outcome.
Gain tokens by accepting GM Twists tied to your Issue."""
)

SYSTEM_MOVES_BASED_NARRATIVE = GameSystem(
    id="MOVES_BASED_NARRATIVE",
    label="Moves-Based Narrative System (PbtA-Style)",
    short_label="Moves-Based",
    description="Story-driven 2d6 system with stats and moves. Original mechanics, PbtA-compatible style.",
    category="original",
    compatible_note="Original system using similar conventions to Powered by the Apocalypse games but not affiliated.",
    schema_fields={
        "stats": {"grit": "int", "grace": "int", "wits": "int", "heart": "int"},
        "archetype": "str",
        "coreMoves": ["str"],
        "specialMoves": ["str"]
    },
    rules_summary="""**Moves-Based Narrative System (PbtA-Style)**
When you trigger a Move, roll 2d6 + relevant stat:
- **6- (Hard Turn):** The GM makes a move against you.
- **7-9 (Mixed):** You succeed but with cost, complication, or hard choice.
- **10+ (Strong):** You succeed cleanly with possible bonus.

Stats: Grit (toughness), Grace (agility), Wits (cunning), Heart (empathy). Rated -1 to +2.
Archetype: Character concept that unlocks special moves.
Core Moves: Universal actions everyone can take.
Special Moves: Unique to archetype or earned through play."""
)

# ============================================================================
# SECTION C - COMPATIBLE SYSTEMS (LEGALLY DISTINCT)
# ============================================================================

SYSTEM_DUAL_DICE_HEROIC = GameSystem(
    id="DUAL_DICE_HEROIC",
    label="Dual-Dice Heroic Fantasy (Daggerheart-Compatible)",
    short_label="Dual-Dice Heroic",
    description="Heroic fantasy using dual d12 (Light/Shadow) with five attributes. Daggerheart-compatible.",
    category="compatible",
    compatible_note="Original system designed for compatibility with Daggerheart but not affiliated with Darrington Press.",
    schema_fields={
        "attributes": {"force": "int", "finesse": "int", "presence": "int", "insight": "int", "lore": "int"},
        "role": "str",
        "pathTraits": ["str"],
        "lightMarks": ["str"],
        "shadowMarks": ["str"]
    },
    rules_summary="""**Dual-Dice Heroic Fantasy (Daggerheart-Compatible)**
Roll 2d12 (one Light die, one Shadow die), take higher + Attribute:
- **1-7 (Weak):** Fail or succeed with major cost
- **8-15 (Solid):** Succeed with noticeable tradeoff
- **16+ (Strong):** Decisive success with possible advantage

**Shadow Effect:** If Shadow die is highest on success, GM adds a minor twist or marks a Shadow Mark.

Attributes: Force, Finesse, Presence, Insight, Lore (-1 to +3).
Role: Character function. Path Traits: Defining style (2-3).
Marks: Light Marks (boons) and Shadow Marks (consequences)."""
)

SYSTEM_GLOOM_LODGE_INVESTIGATION = GameSystem(
    id="GLOOM_LODGE_INVESTIGATION",
    label="Gloom Lodge Investigation (Candela-Compatible)",
    short_label="Gloom Lodge",
    description="Occult investigation using d6 pools with Strain/Gloom tracking. Candela-compatible.",
    category="compatible",
    compatible_note="Original system designed for compatibility with Candela Obscura but not affiliated with Darrington Press.",
    schema_fields={
        "position": "str",
        "backgroundNote": "str",
        "approach": "str",
        "strengthTags": ["str"],
        "fractureTags": ["str"],
        "gloomTrack": {"max": "int", "current": "int"}
    },
    rules_summary="""**Gloom Lodge Investigation (Candela-Compatible)**
Build d6 pool (base 1d6, +1d6 per Strength Tag or Position fit), roll highest:
- **1-2:** Things go wrong, danger escalates
- **3-4:** Partial success with heavy cost
- **5:** Solid success with minor side effect
- **6:** Strong success with possible advantage

Position: Lodge role. Approach: Problem-solving style.
Strength Tags (2-3): Competency areas. Fracture Tags (1-2): Vulnerabilities.
**Gloom Track:** Fills under occult stress. When full, trigger Crisis with lasting effects.
Lodge: Team structure with Theme, Resource, and Burden."""
)

SYSTEM_GRIM_PERIL_FANTASY = GameSystem(
    id="GRIM_PERIL_FANTASY",
    label="Grim Peril Fantasy (Warhammer-Compatible)",
    short_label="Grim Peril",
    description="Original grim fantasy system designed to be compatible with Warhammer Fantasy Roleplay. Features brutal injuries, corruption, and lethal combat.",
    category="compatible",
    compatible_note="Original system designed for gritty fantasy gaming. Not affiliated with Games Workshop or Cubicle 7.",
    schema_fields={
        "identity": {"name": "str", "species": "str", "profession": "str", "tier": "str"},
        "stats": {"combat": "int", "accuracy": "int", "might": "int", "endurance": "int", 
                  "agility": "int", "resolve": "int", "presence": "int"},
        "durability": {
            "wounds": {"max": "int", "current": "int"},
            "perilTrack": {"max": "int", "current": "int"},
            "taintTrack": {"max": "int", "current": "int"}
        },
        "combatProfile": {
            "armorRating": "int",
            "initiativeBonus": "int",
            "meleeWeapon": {"name": "str", "damage": "str", "tags": ["str"]},
            "rangedWeapon": {"name": "str", "damage": "str", "tags": ["str"]}
        },
        "traits": {"talentTags": ["str"], "flawTags": ["str"], "backgroundNote": "str"},
        "grimInjuries": ["str"]
    },
    rules_summary="""**Grim Peril Fantasy (Warhammer-Compatible)**
Original grim fantasy system. Roll 2d10 + stat vs Target Number (TN):
- **TN 10:** Easy | **TN 14:** Standard | **TN 18:** Hard | **TN 22+:** Extreme

**Outcomes:**
- **Below TN:** Failure; GM adds danger, loss, or complication
- **TN to TN+3:** Success with cost or complication
- **TN+4 or higher:** Strong success with advantage

**Optional:** Favorable = 3d10 keep highest + stat. Desperate = 3d10 keep lowest + stat.

**Stats:** Combat, Accuracy, Might, Endurance, Agility, Resolve, Presence (-1 to +3 starter, up to +5 veteran).
**Species:** Human, Dwarf, Halfling, Elf. **Tier:** Starter/Seasoned/Veteran.
**Peril Track:** Fear, stress, trauma. When full, trigger Peril Episode (panic, despair, rage).
**Taint Track:** Corruption and dark power. Thresholds trigger Taint Events (marks, stigma, cursed abilities).
**Wounds:** At 0, character is dying and suffers a Grim Injury (brutal lasting effects)."""
)

SYSTEM_STARFARER_ADVENTURE = GameSystem(
    id="STARFARER_ADVENTURE",
    label="Starfarer Adventure Mode (Starfinder-Compatible)",
    short_label="Starfarer",
    description="Sci-fi d20 with stamina, shields, and ship roles. Starfinder-compatible.",
    category="compatible",
    compatible_note="Original system for sci-fi adventure. Not affiliated with Paizo Inc.",
    schema_fields={
        "role": "str",
        "species": "str",
        "attributes": {"might": "int", "agility": "int", "focus": "int", 
                       "will": "int", "charm": "int", "tech": "int"},
        "stamina": "int",
        "shields": "int",
        "armorRating": "int",
        "attackBonus": "int",
        "spaceRole": "str"
    },
    rules_summary="""**Starfarer Adventure Mode (Starfinder-Compatible)**
Roll d20 + attribute/proficiency vs DC or defense:
- **Natural 20:** Critical success
- **Beat DC:** Success
- **Miss DC:** Failure
- **Natural 1:** Critical failure

Attributes: Might, Agility, Focus, Will, Charm, Tech (8-18).
Stamina: Recoverable HP. Shields: Tech-based protection.
Species: Human, Spacer, Bio-Modified, Synthetic, etc.
Space Role: Pilot, Gunner, Engineer, Science Officer, Captain.
Ship Tags: Size, role, hull rating for starship encounters."""
)

# ============================================================================
# SECTION D - GENRE / THEME SYSTEMS
# ============================================================================

SYSTEM_CYBERPUNK_TECH_OPS = GameSystem(
    id="CYBERPUNK_TECH_OPS",
    label="Cyberpunk / Tech Ops System",
    short_label="Tech Ops",
    description="Neon-noir d10 system with cyberware, edge points, and street roles.",
    category="genre",
    schema_fields={
        "role": "str",
        "stats": {"body": "int", "reflex": "int", "mind": "int", "cool": "int", "tech": "int"},
        "edgePoints": "int",
        "cyberwareTags": ["str"],
        "streetTags": ["str"]
    },
    rules_summary="""**Cyberpunk / Tech Ops System**
Roll d10 + stat vs target number:
- **10+ over:** Exceptional success
- **Beat target:** Success
- **Miss target:** Failure with consequence

Stats: Body (strength), Reflex (speed), Mind (intelligence), Cool (composure), Tech (gear skill).
Role: Street identity (Net infiltrator, Chrome soldier, Fixer, etc.).
Edge Points: Spend to boost rolls, activate cyberware abilities, or pull off stunts.
Cyberware Tags: Augmentations. Street Tags: Contacts and reputation."""
)

SYSTEM_SCIFI_SPACEFARING = GameSystem(
    id="SCIFI_SPACEFARING",
    label="Sci-Fi Spacefaring System",
    short_label="Spacefaring",
    description="Exploration-focused 2d6 system with crew roles and ship operations.",
    category="genre",
    schema_fields={
        "crewRole": "str",
        "background": "str",
        "attributes": {"command": "int", "navigation": "int", "engineering": "int", 
                       "science": "int", "tactics": "int"},
        "shipAssignment": {
            "shipName": "str",
            "classTag": "str",
            "shipTags": ["str"]
        }
    },
    rules_summary="""**Sci-Fi Spacefaring System**
Roll 2d6 + attribute for challenges:
- **6-:** Failure with complication
- **7-9:** Mixed success with cost
- **10+:** Full success

Attributes: Command, Navigation, Engineering, Science, Tactics (-1 to +3).
Crew Role: Captain, Pilot, Chief Engineer, Science Officer, Tactical Officer, etc.
Background: Origin and training. Ship Assignment: Vessel details.
Focus: Exploration, diplomacy, and starship operations over pure combat."""
)

SYSTEM_MECHA_ROBOTICS = GameSystem(
    id="MECHA_ROBOTICS",
    label="Mecha / Robotics Combat System",
    short_label="Mecha Combat",
    description="Giant robot battles with pilot stress, frame stats, and weapon systems.",
    category="genre",
    schema_fields={
        "pilotProfile": {
            "name": "str",
            "callSign": "str",
            "stressTrack": {"max": "int", "current": "int"}
        },
        "frameStats": {"power": "int", "mobility": "int", "armor": "int", "systems": "int"},
        "weaponSystems": [{"name": "str", "rangeTag": "str", "damageTag": "str"}],
        "mechTags": ["str"]
    },
    rules_summary="""**Mecha / Robotics Combat System**
Roll d20 + relevant frame stat vs target:
- **20+:** Devastating hit with bonus effect
- **Beat target:** Hit, deal weapon damage
- **Miss target:** Miss, possible counterattack

Frame Stats: Power (raw force), Mobility (speed/evasion), Armor (defense), Systems (tech/support).
Pilot Profile: Name, callsign, stress track.
Weapon Systems: Name, range tag (melee/close/medium/long), damage tag (light/medium/heavy/massive).
Mech Tags: Special capabilities. Stress Track: High stress causes pilot drawbacks."""
)

SYSTEM_DARK_FANTASY_HORROR = GameSystem(
    id="DARK_FANTASY_HORROR",
    label="Dark Fantasy Horror System",
    short_label="Dark Fantasy",
    description="Gothic horror d20 with dread tracking, dark secrets, and curse mechanics.",
    category="genre",
    schema_fields={
        "role": "str",
        "attributes": {"might": "int", "reflex": "int", "will": "int", "intuition": "int"},
        "vitality": {"max": "int", "current": "int"},
        "dreadTrack": {"max": "int", "current": "int"},
        "darkSecrets": ["str"],
        "boonTags": ["str"],
        "curseTags": ["str"]
    },
    rules_summary="""**Dark Fantasy Horror System**
Roll d20 + attribute vs DC:
- **Beat DC by 10+:** Triumph, gain advantage
- **Beat DC:** Success
- **Miss DC:** Failure with dread
- **Miss by 10+:** Disaster, gain curse effect

Attributes: Might, Reflex, Will, Intuition (0 to +5).
Vitality: Physical health. Dread Track: Terror and corruption accumulation.
Dark Secrets: Hidden knowledge with dangerous power.
Boon Tags: Supernatural gifts. Curse Tags: Afflictions and mutations.
At dread thresholds, trigger horror events or forced transformations."""
)

SYSTEM_DOOM_ENGINE = GameSystem(
    id="DOOM_ENGINE",
    label="Doom Engine (Mork Borg-Inspired)",
    short_label="Doom Engine",
    description="Bleak apocalyptic d20 with doom stats, omens, and misfortune mechanics.",
    category="genre",
    compatible_note="Original system inspired by dark fantasy games. Not affiliated with Stockholm Kartell.",
    schema_fields={
        "stats": {"brawn": "int", "deftness": "int", "wits": "int", "doom": "int"},
        "omens": "int",
        "hitPoints": "int",
        "doomTags": ["str"],
        "misfortuneTableRef": "str"
    },
    rules_summary="""**Doom Engine (Mork Borg-Inspired)**
Roll d20 + stat vs target:
- **20+:** Unlikely triumph
- **Beat target:** Desperate success
- **Miss target:** Grim failure
- **Natural 1:** Invoke doom

Stats: Brawn (muscle), Deftness (agility), Wits (cunning), Doom (fate resistance).
Omens: Spend for rerolls or minor fate adjustments (limited per day).
Doom Tags: Harbinger traits that attract dark events.
Misfortune Table: Reference for random calamities.
Daily Doom: Each session, the world decays. Original apocalyptic progression."""
)

# ============================================================================
# MASTER SYSTEM REGISTRY
# ============================================================================

GAME_SYSTEMS: List[GameSystem] = [
    # Section A - Classic / SRD Systems
    SYSTEM_DND5E,
    SYSTEM_PF1,
    SYSTEM_PF2,
    SYSTEM_OSR_BASIC,
    SYSTEM_GENERIC_FANTASY_SRD,
    SYSTEM_OSR_ADVANCED,
    # Section B - GMG Original Universal Systems
    SYSTEM_GENERIC_2D6_NARRATIVE,
    SYSTEM_NARRATIVE_TAG_SYSTEM,
    SYSTEM_CINEMATIC_DESCRIPTOR_SYSTEM,
    SYSTEM_MOVES_BASED_NARRATIVE,
    # Section C - Compatible Systems
    SYSTEM_DUAL_DICE_HEROIC,
    SYSTEM_GLOOM_LODGE_INVESTIGATION,
    SYSTEM_GRIM_PERIL_FANTASY,
    SYSTEM_STARFARER_ADVENTURE,
    # Section D - Genre / Theme Systems
    SYSTEM_CYBERPUNK_TECH_OPS,
    SYSTEM_SCIFI_SPACEFARING,
    SYSTEM_MECHA_ROBOTICS,
    SYSTEM_DARK_FANTASY_HORROR,
    SYSTEM_DOOM_ENGINE,
]

DEFAULT_GAME_SYSTEM_ID: str = "DND5E"

VALID_SYSTEM_IDS: List[str] = [s.id for s in GAME_SYSTEMS]

# ============================================================================
# THEME-TO-SYSTEM PREFERENCE MAPPING
# ============================================================================
# When a theme is selected, these systems are preferred/suggested

THEME_SYSTEM_PREFERENCES: Dict[str, List[str]] = {
    "fantasy": ["DND5E", "PF1", "PF2", "OSR_BASIC", "OSR_ADVANCED", "GENERIC_FANTASY_SRD", 
                "GRIM_PERIL_FANTASY", "DARK_FANTASY_HORROR", "DOOM_ENGINE",
                "DUAL_DICE_HEROIC", "GENERIC_2D6_NARRATIVE", "NARRATIVE_TAG_SYSTEM",
                "CINEMATIC_DESCRIPTOR_SYSTEM", "MOVES_BASED_NARRATIVE"],
    "dark_fantasy": ["DARK_FANTASY_HORROR", "DOOM_ENGINE", "GRIM_PERIL_FANTASY", 
                     "GLOOM_LODGE_INVESTIGATION", "OSR_ADVANCED"],
    "cyberpunk": ["CYBERPUNK_TECH_OPS", "GENERIC_2D6_NARRATIVE", "NARRATIVE_TAG_SYSTEM",
                  "MOVES_BASED_NARRATIVE", "CINEMATIC_DESCRIPTOR_SYSTEM"],
    "scifi": ["SCIFI_SPACEFARING", "STARFARER_ADVENTURE", "GENERIC_2D6_NARRATIVE",
              "NARRATIVE_TAG_SYSTEM", "MOVES_BASED_NARRATIVE"],
    "space_opera": ["SCIFI_SPACEFARING", "STARFARER_ADVENTURE"],
    "mecha": ["MECHA_ROBOTICS", "SCIFI_SPACEFARING"],
    "horror": ["DARK_FANTASY_HORROR", "GLOOM_LODGE_INVESTIGATION", "DOOM_ENGINE",
               "CINEMATIC_DESCRIPTOR_SYSTEM"],
    "investigation": ["GLOOM_LODGE_INVESTIGATION", "CINEMATIC_DESCRIPTOR_SYSTEM",
                      "NARRATIVE_TAG_SYSTEM", "GENERIC_2D6_NARRATIVE"],
    "narrative": ["GENERIC_2D6_NARRATIVE", "NARRATIVE_TAG_SYSTEM", "CINEMATIC_DESCRIPTOR_SYSTEM",
                  "MOVES_BASED_NARRATIVE"],
    "post_apocalyptic": ["DOOM_ENGINE", "GRIM_PERIL_FANTASY", "GENERIC_2D6_NARRATIVE"],
    "steampunk": ["GRIM_PERIL_FANTASY", "GENERIC_FANTASY_SRD", "CYBERPUNK_TECH_OPS"],
    "wuxia": ["DUAL_DICE_HEROIC", "CINEMATIC_DESCRIPTOR_SYSTEM", "GENERIC_2D6_NARRATIVE"],
    "cosmic_horror": ["GLOOM_LODGE_INVESTIGATION", "DARK_FANTASY_HORROR", "DOOM_ENGINE"],
    "western": ["GRIM_PERIL_FANTASY", "GENERIC_2D6_NARRATIVE", "MOVES_BASED_NARRATIVE"],
}

# ============================================================================
# CATEGORY GROUPINGS FOR UI
# ============================================================================

SYSTEM_CATEGORIES: Dict[str, Dict[str, Any]] = {
    "srd": {
        "label": "Classic / SRD Systems",
        "description": "Traditional tabletop RPG formats based on open gaming content.",
        "systems": ["DND5E", "PF1", "PF2", "OSR_BASIC", "GENERIC_FANTASY_SRD", "OSR_ADVANCED"]
    },
    "original": {
        "label": "GMG Original Systems",
        "description": "Universal narrative systems created by GameMasters.guru.",
        "systems": ["GENERIC_2D6_NARRATIVE", "NARRATIVE_TAG_SYSTEM", 
                    "CINEMATIC_DESCRIPTOR_SYSTEM", "MOVES_BASED_NARRATIVE"]
    },
    "compatible": {
        "label": "Compatible Systems",
        "description": "Legally distinct systems designed for compatibility with popular games.",
        "systems": ["DUAL_DICE_HEROIC", "GLOOM_LODGE_INVESTIGATION", 
                    "GRIM_PERIL_FANTASY", "STARFARER_ADVENTURE"]
    },
    "genre": {
        "label": "Genre Systems",
        "description": "Specialized systems for specific genres and themes.",
        "systems": ["CYBERPUNK_TECH_OPS", "SCIFI_SPACEFARING", "MECHA_ROBOTICS",
                    "DARK_FANTASY_HORROR", "DOOM_ENGINE"]
    }
}

# ============================================================================
# HELPER FUNCTIONS
# ============================================================================

def get_system_by_id(system_id: str) -> Optional[GameSystem]:
    """Get a game system by its ID."""
    for system in GAME_SYSTEMS:
        if system.id == system_id:
            return system
    return None

def get_systems_by_category(category: GameSystemCategory) -> List[GameSystem]:
    """Get all systems in a category."""
    return [s for s in GAME_SYSTEMS if s.category == category]

def get_system_label(system_id: str) -> str:
    """Get display label for a system ID."""
    system = get_system_by_id(system_id)
    return system.label if system else system_id

def get_system_short_label(system_id: str) -> str:
    """Get short display label for a system ID."""
    system = get_system_by_id(system_id)
    return system.short_label if system else system_id

def get_rules_summary(system_id: str) -> Optional[str]:
    """Get rules summary for a system (for help text / tooltips)."""
    system = get_system_by_id(system_id)
    return system.rules_summary if system else None

def get_preferred_systems_for_theme(theme: str) -> List[str]:
    """Get preferred system IDs for a given theme."""
    return THEME_SYSTEM_PREFERENCES.get(theme, ["DND5E"])

def get_category_info(category: str) -> Optional[Dict[str, Any]]:
    """Get category metadata for UI grouping."""
    return SYSTEM_CATEGORIES.get(category)

def is_valid_system_id(system_id: str) -> bool:
    """Check if a system ID is valid."""
    return system_id in VALID_SYSTEM_IDS


# ============================================================================
# LEGACY COMPATIBILITY - Map old IDs to new IDs
# ============================================================================
# Some older content may use different IDs; this maps them to current IDs

LEGACY_SYSTEM_ID_MAP: Dict[str, str] = {
    "DND_5E": "DND5E",
    "DND_3_5E": "PF1",  # Map old 3.5e to PF1 which is similar
    "PF1E": "PF1",
    "PF2E": "PF2",
    "OSR": "OSR_BASIC",
    "GMG_2D6": "GENERIC_2D6_NARRATIVE",
    "GMG_TAGS": "NARRATIVE_TAG_SYSTEM",
    "GMG_DESCRIPTOR": "CINEMATIC_DESCRIPTOR_SYSTEM",
}

def normalize_system_id(system_id: str) -> str:
    """Convert legacy system IDs to current IDs."""
    return LEGACY_SYSTEM_ID_MAP.get(system_id, system_id)
