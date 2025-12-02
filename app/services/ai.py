from app.config import settings
from app.utils.imageops import safe_basename
from app.utils.object_storage import ObjectStorageService, OBJECT_STORAGE_AVAILABLE
from app.game_config.game_systems import VALID_SYSTEM_IDS
from app.game_config.theme_flavors import get_theme_flavor, get_theme_prompt_context, ThemeFlavorPack
from app.game_config.themes import ThemeId, THEMES, DEFAULT_THEME_ID
from app.game_config.theme_enforcement import (
    get_enforcement_prompt, 
    get_dungeon_enforcement_prompt, 
    get_content_pool,
    get_fallback_creatures,
    get_fallback_environments,
    get_fallback_treasures,
    filter_creatures_by_genre
)
from pathlib import Path
import base64
import json
import os
import gc
from PIL import Image, ImageOps
import uuid
import random
import re


def robust_json_parse(text: str, context: str = "response") -> dict | None:
    """
    Robustly parse JSON from AI response text, handling various edge cases.
    
    Args:
        text: The text containing JSON (may have markdown, extra text, etc.)
        context: Description for logging purposes
    
    Returns:
        Parsed dict or None if parsing fails
    """
    if not text or not text.strip():
        print(f"[JSON] Empty text received for {context}")
        return None
    
    original_text = text
    
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        pass
    
    try:
        if "```json" in text:
            match = re.search(r'```json\s*([\s\S]*?)\s*```', text)
            if match:
                return json.loads(match.group(1).strip())
        
        if "```" in text:
            match = re.search(r'```\s*([\s\S]*?)\s*```', text)
            if match:
                potential_json = match.group(1).strip()
                if potential_json.startswith('{'):
                    return json.loads(potential_json)
    except json.JSONDecodeError:
        pass
    
    try:
        brace_start = text.find('{')
        if brace_start != -1:
            depth = 0
            in_string = False
            escape_next = False
            brace_end = -1
            
            for i, char in enumerate(text[brace_start:], brace_start):
                if escape_next:
                    escape_next = False
                    continue
                if char == '\\':
                    escape_next = True
                    continue
                if char == '"' and not escape_next:
                    in_string = not in_string
                    continue
                if in_string:
                    continue
                if char == '{':
                    depth += 1
                elif char == '}':
                    depth -= 1
                    if depth == 0:
                        brace_end = i + 1
                        break
            
            if brace_end > brace_start:
                json_str = text[brace_start:brace_end]
                return json.loads(json_str)
    except json.JSONDecodeError:
        pass
    
    try:
        cleaned = text.strip()
        cleaned = re.sub(r',\s*}', '}', cleaned)
        cleaned = re.sub(r',\s*]', ']', cleaned)
        
        brace_start = cleaned.find('{')
        brace_end = cleaned.rfind('}') + 1
        if brace_start != -1 and brace_end > brace_start:
            json_str = cleaned[brace_start:brace_end]
            return json.loads(json_str)
    except json.JSONDecodeError:
        pass
    
    try:
        cleaned = text.strip()
        cleaned = re.sub(r'[\x00-\x1f\x7f-\x9f]', '', cleaned)
        cleaned = cleaned.replace('\n', ' ').replace('\r', '')
        cleaned = re.sub(r'\s+', ' ', cleaned)
        
        brace_start = cleaned.find('{')
        brace_end = cleaned.rfind('}') + 1
        if brace_start != -1 and brace_end > brace_start:
            json_str = cleaned[brace_start:brace_end]
            return json.loads(json_str)
    except json.JSONDecodeError as e:
        print(f"[JSON] All parsing attempts failed for {context}: {e}")
        print(f"[JSON] First 500 chars: {original_text[:500]}")
    
    return None


def get_theme_image_style(theme_id: ThemeId) -> str:
    """Get image style directives for a theme."""
    styles = {
        "fantasy": "medieval fantasy style, magical atmosphere, warm candlelight or sunlit forests",
        "dark-fantasy": "grimdark style, muted colors, gothic shadows, ominous atmosphere",
        "urban-fantasy": "modern city with magical elements, neon mixed with arcane glows, urban night scenes",
        "mythic-ancient": "classical antiquity style, marble and bronze, Mediterranean sunlight, heroic poses",
        "horror-gothic": "Victorian gothic horror, candlelit, fog-shrouded, baroque architecture, pale moonlight",
        "horror-cosmic": "Lovecraftian horror, impossible geometry, deep space voids, unsettling non-Euclidean forms",
        "cyberpunk": "neon-lit, rain-slicked streets, chrome and holographics, megacity nightscape",
        "scifi-space-opera": "epic space opera, starships and stations, vibrant nebulae, heroic lighting",
        "scifi-frontier": "dusty frontier colonies, rugged survival, alien wilderness, practical gear",
        "scifi-robots-ai": "sleek robotics, server farms, holographic interfaces, chrome and glass",
        "post-apoc": "wasteland aesthetic, rusted metal, scavenged gear, irradiated skies, survival themes",
        "modern-urban": "contemporary urban setting, realistic lighting, street-level gritty realism",
        "weird-surreal": "surrealist dreamscape, impossible perspectives, melting reality, vivid strange colors",
        "any": "versatile fantasy style with rich atmospheric lighting"
    }
    return styles.get(theme_id, styles["fantasy"])


def get_system_display_name(system: str) -> str:
    """
    Get a human-readable display name for a game system ID.
    Used in AI prompts and content generation.
    """
    system_names = {
        # Section A - Classic / SRD Systems
        "DND5E": "D&D 5e (SRD 5.1)",
        "DND_5E": "D&D 5e (SRD 5.1)",  # Legacy support
        "DND_3_5E": "D&D 3.5e (SRD 3.5)",  # Legacy - map to PF1
        "PF1": "Pathfinder 1e (SRD)",
        "PF1E": "Pathfinder 1e (SRD)",  # Legacy support
        "PF2": "Pathfinder 2e (Remaster)",
        "PF2E": "Pathfinder 2e (Remaster)",  # Legacy support
        "OSR_BASIC": "OSR Basic",
        "OSR": "OSR Basic",  # Legacy support
        "GENERIC_FANTASY_SRD": "Generic Fantasy SRD",
        "OSR_ADVANCED": "OSR Advanced",
        # Section B - GMG Original Universal Systems
        "GENERIC_2D6_NARRATIVE": "Generic 2d6 Narrative",
        "GMG_2D6": "Generic 2d6 Narrative",  # Legacy support
        "NARRATIVE_TAG_SYSTEM": "Narrative Tag System",
        "GMG_TAGS": "Narrative Tag System",  # Legacy support
        "CINEMATIC_DESCRIPTOR_SYSTEM": "Cinematic Descriptor System (Fate-Inspired)",
        "GMG_DESCRIPTOR": "Cinematic Descriptor System",  # Legacy support
        "MOVES_BASED_NARRATIVE": "Moves-Based Narrative System (PbtA-Style)",
        # Section C - Compatible Systems
        "DUAL_DICE_HEROIC": "Dual-Dice Heroic Fantasy (Daggerheart-Compatible)",
        "GLOOM_LODGE_INVESTIGATION": "Gloom Lodge Investigation (Candela-Compatible)",
        "GRIM_PERIL_FANTASY": "Grim Peril Fantasy (Warhammer-Compatible)",
        "STARFARER_ADVENTURE": "Starfarer Adventure Mode (Starfinder-Compatible)",
        # Section D - Genre / Theme Systems
        "CYBERPUNK_TECH_OPS": "Cyberpunk / Tech Ops System",
        "SCIFI_SPACEFARING": "Sci-Fi Spacefaring System",
        "MECHA_ROBOTICS": "Mecha / Robotics Combat System",
        "DARK_FANTASY_HORROR": "Dark Fantasy Horror System",
        "DOOM_ENGINE": "Doom Engine (Mork Borg-Inspired)"
    }
    return system_names.get(system, "D&D 5e (SRD 5.1)")


def get_system_category(system: str) -> str:
    """
    Get the category of a game system for prompt building.
    Categories: srd, original, compatible, genre
    """
    # Normalize legacy system IDs first
    system = normalize_system_id(system)
    
    # SRD Systems (Classic / SRD Systems)
    if system in ["DND5E", "PF1", "PF2", "OSR_BASIC", "GENERIC_FANTASY_SRD", "OSR_ADVANCED"]:
        return "srd"
    # GMG Original Systems
    elif system in ["GENERIC_2D6_NARRATIVE", "NARRATIVE_TAG_SYSTEM",
                    "CINEMATIC_DESCRIPTOR_SYSTEM", "MOVES_BASED_NARRATIVE"]:
        return "original"
    # Compatible Systems
    elif system in ["DUAL_DICE_HEROIC", "GLOOM_LODGE_INVESTIGATION", 
                    "GRIM_PERIL_FANTASY", "STARFARER_ADVENTURE"]:
        return "compatible"
    # Genre Systems
    elif system in ["CYBERPUNK_TECH_OPS", "SCIFI_SPACEFARING", "MECHA_ROBOTICS",
                    "DARK_FANTASY_HORROR", "DOOM_ENGINE"]:
        return "genre"
    else:
        return "srd"


def normalize_system_id(system: str) -> str:
    """
    Normalize legacy system IDs to current IDs.
    """
    legacy_map = {
        "DND_5E": "DND5E",
        "DND_3_5E": "PF1",
        "PF1E": "PF1",
        "PF2E": "PF2",
        "OSR": "OSR_BASIC",
        "GMG_2D6": "GENERIC_2D6_NARRATIVE",
        "GMG_TAGS": "NARRATIVE_TAG_SYSTEM",
        "GMG_DESCRIPTOR": "CINEMATIC_DESCRIPTOR_SYSTEM",
    }
    return legacy_map.get(system, system)


def get_creature_stat_block_prompt(system: str, cr_value: float, role: str = "beast") -> str:
    """
    Get system-specific stat block format instructions for creature generation.
    Returns the JSON schema and field descriptions for the target system.
    """
    # Normalize legacy system IDs to current IDs
    system = normalize_system_id(system)
    role_is_boss = role == "boss"
    boss_note = " (INCREASED for boss)" if role_is_boss else ""
    
    if system == "DND5E":
        return f'''3. "stat_block" - Complete D&D 5e (SRD 5.1) stat block with these fields:
   - "name": creature name (REQUIRED)
   - "kind": creature type (e.g., "Medium Beast", "Large Monstrosity") (REQUIRED)
   - "cr": MUST be exactly {cr_value} (Challenge Rating) (REQUIRED)
   - "ac": armor class with armor type (e.g., "15 (natural armor)") (REQUIRED)
   - "hp": hit points{boss_note} (REQUIRED)
   - "hp_dice": hit dice formula (e.g., "6d8 + 12") (REQUIRED)
   - "speed": movement speeds (e.g., "30 ft., climb 20 ft.") (REQUIRED)
   - "str", "dex", "con", "int", "wis", "cha": ability SCORES 1-30 (REQUIRED)
   - "skills": skill proficiencies (e.g., "Perception +5, Stealth +4") (REQUIRED)
   - "senses": senses including passive Perception (e.g., "darkvision 60 ft., passive Perception 15") (REQUIRED)
   - "resistances": damage resistances/immunities or empty string
   - "features": special traits and abilities (newline-separated){"- include boss abilities" if role_is_boss else ""}
   - "actions": combat actions (REQUIRED)
   - "attacks": attack details (REQUIRED)
   - "spells": spellcasting if any, empty string otherwise
   - "bonus_actions": bonus actions if any
   - "legendary_actions": legendary actions if CR >= 5{"- REQUIRED for boss" if role_is_boss else ""}
   - "legendary_resistance": legendary resistance text if CR >= 10
   - "lore": 2-3 sentence backstory (REQUIRED)'''
    
    elif system == "PF1":  # Handles PF1, legacy PF1E, and legacy DND_3_5E (d20 SRD 3.5)
        return f'''3. "stat_block" - Complete Pathfinder 1e / d20 SRD 3.5 stat block with these fields:
   - "name": creature name (REQUIRED)
   - "kind": type and subtypes (e.g., "Medium Magical Beast") (REQUIRED)
   - "cr": MUST be exactly {cr_value} (Challenge Rating) (REQUIRED)
   - "hp": hit points with HD (e.g., "45 (6d8+18)"){boss_note} (REQUIRED)
   - "hp_dice": hit dice only (e.g., "6d8+18")
   - "ac": AC with touch and flat-footed (e.g., "18 (+2 Dex, +6 natural), touch 12, flat-footed 16") (REQUIRED)
   - "speed": base speeds (e.g., "40 ft., climb 20 ft.") (REQUIRED)
   - "str", "dex", "con", "int", "wis", "cha": ability SCORES 3-30 (REQUIRED)
   - "bab_grapple": Base Attack/Grapple (e.g., "+6/+10") (REQUIRED)
   - "attacks": attack line (e.g., "Bite +10 melee (2d6+6)") (REQUIRED)
   - "full_attack": full attack routine (e.g., "Bite +10 melee (2d6+6) and 2 claws +5 melee (1d4+3)")
   - "space_reach": space/reach (e.g., "5 ft./5 ft." or "10 ft./10 ft.")
   - "saves": Fort/Ref/Will (e.g., "Fort +8, Ref +7, Will +3") (REQUIRED)
   - "skills": skill ranks and modifiers (e.g., "Listen +8, Spot +8, Hide +6") (REQUIRED)
   - "feats": SRD feats (e.g., "Alertness, Power Attack, Improved Initiative")
   - "special_attacks": special attack abilities
   - "special_qualities": special qualities (e.g., "Darkvision 60 ft., low-light vision, scent")
   - "senses": sensory abilities
   - "features": additional abilities or traits
   - "actions": tactical notes or signature moves
   - "resistances": damage reduction, resistances, immunities
   - "spells": spell-like abilities or spellcasting
   - "lore": 2-3 sentence backstory (REQUIRED)'''
    
    elif system == "PF2":
        return f'''3. "stat_block" - Complete Pathfinder 2e (Remaster) stat block with these fields:
   - "name": creature name (REQUIRED)
   - "kind": traits string (e.g., "Uncommon Medium Beast") (REQUIRED)
   - "cr": MUST be exactly {cr_value} (this is the creature's Level) (REQUIRED)
   - "ac": armor class 10-30 appropriate for Level {cr_value} (REQUIRED)
   - "hp": hit points{boss_note} (REQUIRED)
   - "hp_dice": leave empty for PF2e
   - "speed": movement (e.g., "25 feet, climb 15 feet") (REQUIRED)
   - "str", "dex", "con", "int", "wis", "cha": ability MODIFIERS -5 to +10 (REQUIRED)
   - "perception": Perception modifier with special senses (REQUIRED)
   - "fortitude", "reflex", "will": saving throw modifiers (REQUIRED)
   - "skills": trained skills (e.g., "Acrobatics +8, Stealth +10") (REQUIRED)
   - "senses": passive senses (REQUIRED)
   - "resistances": resistances/immunities/weaknesses or empty
   - "features": special abilities with action symbols [one-action], [two-actions], [three-actions], [reaction]{"- include boss abilities" if role_is_boss else ""}
   - "actions": actions and activities (REQUIRED)
   - "attacks": Strikes with damage (e.g., "Jaws +12, Damage 2d8+6 piercing") (REQUIRED)
   - "spells": innate spells if any
   - "bonus_actions": leave empty for PF2e
   - "legendary_actions": leave empty for PF2e
   - "legendary_resistance": leave empty for PF2e
   - "lore": 2-3 sentence backstory (REQUIRED)'''
    
    elif system == "OSR_BASIC":
        return f'''3. "stat_block" - Complete OSR/Old School stat block with these fields:
   - "name": creature name (REQUIRED)
   - "kind": creature type (e.g., "Monster", "Beast", "Undead") (REQUIRED)
   - "cr": equivalent challenge (use {cr_value} as HD guideline) (REQUIRED)
   - "hd": Hit Dice (e.g., "{int(max(1, cr_value))}d8" or "{int(max(1, cr_value))}d8+{int(cr_value)}"){boss_note} (REQUIRED)
   - "hp": specific HP value or average (REQUIRED)
   - "hp_dice": same as hd
   - "ac": Armor Class - can use ascending (12+) or descending (7 or lower) (REQUIRED)
   - "thac0": THAC0 value OR attack bonus (e.g., "15" or "+5") (REQUIRED)
   - "speed": movement rate (e.g., "120' (40')" or "30 ft.") (REQUIRED)
   - "attacks": attack description with damage (e.g., "2 claws (1d4), 1 bite (1d8)") (REQUIRED)
   - "morale": morale score 2-12 (REQUIRED)
   - "save": save as Fighter level or save value (e.g., "F4" or "14")
   - "special": special abilities (e.g., "Infravision 60', Surprise on 1-3")
   - "treasure": treasure type or value
   - "alignment": alignment if used
   - "str", "dex", "con", "int", "wis", "cha": optional ability scores (usually not used in OSR)
   - "skills": leave empty for OSR
   - "senses": special senses if any
   - "features": additional abilities
   - "actions": tactical notes
   - "resistances": immunities or resistances
   - "spells": spell-like abilities if any
   - "lore": 2-3 sentence backstory (REQUIRED)'''
    
    elif system == "GENERIC_2D6_NARRATIVE":
        harm_track = "4-5" if role_is_boss else "2-3"
        return f'''3. "stat_block" - Complete GMG 2d6 Narrative stat block with these fields:
   - "name": creature name (REQUIRED)
   - "kind": narrative role (e.g., "Hunter", "Guardian", "Trickster", "Destroyer") (REQUIRED)
   - "cr": threat tier 1-5 (use {int(max(1, min(5, cr_value/4 + 1)))} based on input) (REQUIRED)
   - "power": physical/forceful impact -2 to +3 (REQUIRED)
   - "grace": agility and finesse -2 to +3 (REQUIRED)
   - "wit": cleverness and awareness -2 to +3 (REQUIRED)
   - "presence": social force or aura -2 to +3 (REQUIRED)
   - "harm": harm track capacity {harm_track} (REQUIRED)
   - "drives": what motivates this creature (1-2 sentences) (REQUIRED)
   - "moves": 2-4 signature narrative moves (e.g., "When cornered, lash out viciously") (REQUIRED)
   - "weaknesses": exploitable vulnerabilities
   - "triggers": what provokes specific reactions
   - "str", "dex", "con", "int", "wis", "cha": leave empty for GMG 2d6
   - "skills": leave empty
   - "senses": narrative senses (e.g., "Keen smell", "Senses fear")
   - "features": special narrative abilities
   - "actions": tactical or narrative action descriptions
   - "attacks": narrative attack descriptions (e.g., "Savage bite - deals 2 harm on hit")
   - "resistances": narrative resistances
   - "spells": magical abilities described narratively
   - "lore": 2-3 sentence backstory (REQUIRED)'''
    
    elif system == "NARRATIVE_TAG_SYSTEM":
        return f'''3. "stat_block" - Complete GMG Tag System stat block with these fields:
   - "name": creature name (REQUIRED)
   - "kind": creature category (e.g., "Predator", "Construct", "Spirit") (REQUIRED)
   - "cr": threat level descriptor (use {["Minor", "Moderate", "Serious", "Dangerous", "Extreme"][min(4, int(cr_value/5))]}) (REQUIRED)
   - "summary": 1-2 sentence core description (REQUIRED)
   - "behavior": typical behavior patterns (REQUIRED)
   - "tactics": preferred combat/conflict approach (REQUIRED)
   - "tags": 5-10 comma-separated descriptive tags (REQUIRED)
      Examples: "Armored, Fast, Nocturnal, Pack Hunter, Venomous, Territorial"
   - "weaknesses": exploitable weaknesses as tags (e.g., "Fire-Vulnerable, Slow to React, Easily Distracted")
   - "hooks": 2-3 adventure/story hooks involving this creature
   - "str", "dex", "con", "int", "wis", "cha": leave empty for GMG Tags
   - "skills": leave empty
   - "senses": sensory tags (e.g., "Keen Hearing, Tremorsense")
   - "features": special ability tags
   - "actions": leave empty
   - "attacks": attack tags (e.g., "Venomous Bite, Crushing Grip")
   - "resistances": defensive tags
   - "spells": magical tags if any
   - "hp": leave empty
   - "ac": leave empty
   - "speed": movement tags (e.g., "Swift, Burrowing, Climbing")
   - "lore": 2-3 sentence backstory (REQUIRED)'''
    
    elif system == "CINEMATIC_DESCRIPTOR_SYSTEM":
        scale = ["Minor", "Notable", "Major", "Epic"][min(3, int(cr_value/7))]
        return f'''3. "stat_block" - Complete GMG Descriptor stat block with these fields:
   - "name": creature name (REQUIRED)
   - "kind": archetype (e.g., "Cursed Beast", "Elemental Guardian", "Shadow Hunter") (REQUIRED)
   - "cr": scale level (use "{scale}") (REQUIRED)
   - "concept": core identity phrase (e.g., "Corrupted guardian of the forgotten shrine") (REQUIRED)
   - "scale": power scale - Minor/Notable/Major/Epic (REQUIRED)
   - "strengths": 2-4 strength descriptors as short phrases (REQUIRED)
      Example: "Unnaturally strong, Thick hide turns blades, Relentless pursuer"
   - "flaws": 1-3 weakness/complication descriptors (REQUIRED)
      Example: "Blind in bright light, Cannot cross running water"
   - "edge": signature advantage it relies on (REQUIRED)
   - "trouble": what gets this creature into problems
   - "instinct": core behavioral drive (e.g., "Protect the nest at all costs")
   - "str", "dex", "con", "int", "wis", "cha": leave empty for GMG Descriptor
   - "skills": leave empty
   - "senses": narrative sense descriptions
   - "features": special descriptors
   - "actions": leave empty
   - "attacks": attack descriptors (e.g., "Crushing jaws that can snap bone")
   - "resistances": defensive descriptors
   - "spells": magical descriptors if any
   - "hp": leave empty
   - "ac": leave empty
   - "speed": movement descriptors (e.g., "Deceptively quick for its size")
   - "lore": 2-3 sentence backstory (REQUIRED)'''
    
    # ========================================================================
    # NEW NARRATIVE SYSTEMS (2024-11)
    # All terminology and rules text is original - no protected content used.
    # ========================================================================
    
    elif system == "GENERIC_2D6_NARRATIVE":
        threat_tier = int(max(1, min(5, cr_value/4 + 1)))
        harm_capacity = "4-5" if role_is_boss else "2-3"
        return f'''3. "stat_block" - Complete Generic 2d6 Narrative stat block with these fields:
   - "name": creature/NPC name (REQUIRED)
   - "kind": narrative role (e.g., "Hunter", "Guardian", "Trickster", "Destroyer") (REQUIRED)
   - "cr": threat tier 1-5 (use {threat_tier}) (REQUIRED)
   - "body": physical actions and toughness, rating -1 to +3 (REQUIRED)
   - "mind": reasoning, knowledge, analysis, rating -1 to +3 (REQUIRED)
   - "spirit": willpower, presence, intuition, rating -1 to +3 (REQUIRED)
   - "skills": JSON array of skill objects, e.g., [{{"name": "Stealth", "bonus": 1}}, {{"name": "Intimidation", "bonus": 2}}] (REQUIRED)
   - "concept": freeform description line (e.g., "Reckless treasure hunter", "Ancient forest guardian") (REQUIRED)
   - "drive": what motivates this creature (1-2 short phrases) (REQUIRED)
   - "harm_capacity": harm track capacity {harm_capacity} (REQUIRED)
   - "signature_moves": 2-4 signature narrative actions (e.g., "When cornered, lash out viciously") (REQUIRED)
   - "weaknesses": exploitable vulnerabilities as narrative phrases
   - "str", "dex", "con", "int", "wis", "cha": leave empty for this system
   - "senses": narrative senses (e.g., "Keen smell", "Senses fear")
   - "features": special narrative abilities
   - "actions": tactical or narrative action descriptions
   - "attacks": narrative attack descriptions (e.g., "Savage bite - deals 2 harm on strong hit")
   - "resistances": narrative resistances or immunities
   - "spells": magical abilities described narratively
   - "hp": leave empty
   - "ac": leave empty
   - "speed": movement style (e.g., "Swift and silent", "Ponderous but relentless")
   - "lore": 2-3 sentence backstory (REQUIRED)
   
RESOLUTION SYSTEM (for reference):
- Roll 2d6 + relevant Attribute (+ Skill bonus if applicable)
- 2-6: Miss - things go badly, GM introduces a setback
- 7-9: Complicated success - action works but with a cost or twist
- 10+: Strong success - goal achieved cleanly or with an edge'''
    
    elif system == "NARRATIVE_TAG_SYSTEM":
        threat_level = ["Minor Threat", "Moderate Threat", "Serious Threat", "Dangerous Threat", "Extreme Threat"][min(4, int(cr_value/5))]
        return f'''3. "stat_block" - Complete Narrative Tag System stat block with these fields:
   - "name": creature/NPC name (REQUIRED)
   - "kind": creature category (e.g., "Predator", "Construct", "Spirit", "Humanoid") (REQUIRED)
   - "cr": threat level descriptor (use "{threat_level}") (REQUIRED)
   - "core_tags": JSON array of 3-5 defining tag objects, e.g., [{{"label": "Veteran scout", "bonus": 2}}, {{"label": "Cunning tactician", "bonus": 1}}] (REQUIRED)
   - "specialty_tags": JSON array of 2-4 focus area tags with bonuses (REQUIRED)
   - "flaw_tags": JSON array of 1-2 weakness/complication tags (bonus: 0), e.g., [{{"label": "Impulsive risk-taker", "bonus": 0}}] (REQUIRED)
   - "summary": 1-2 sentence core description (REQUIRED)
   - "behavior": typical behavior patterns (REQUIRED)
   - "tactics": preferred combat/conflict approach (REQUIRED)
   - "hooks": 2-3 adventure/story hooks involving this creature
   - "str", "dex", "con", "int", "wis", "cha": leave empty for this system
   - "skills": leave empty (use tags instead)
   - "senses": sensory capabilities as tags (e.g., "Keen Hearing", "Tremorsense")
   - "features": special abilities described as tags
   - "actions": leave empty
   - "attacks": attack capabilities as tags (e.g., "Venomous Bite +2", "Crushing Grip +1")
   - "resistances": defensive capabilities as tags
   - "spells": magical capabilities as tags if any
   - "hp": leave empty
   - "ac": leave empty
   - "speed": movement capabilities as tags (e.g., "Swift", "Burrowing", "Climbing")
   - "lore": 2-3 sentence backstory (REQUIRED)
   
RESOLUTION SYSTEM (for reference):
- Roll 1d20 + best relevant tag bonus vs Difficulty
- DC 10: Routine but uncertain tasks
- DC 15: Challenging tasks
- DC 20: Very hard or risky tasks
- Flaw tags provide no bonus but drive story complications'''
    
    elif system == "CINEMATIC_DESCRIPTOR_SYSTEM":
        scale = ["Minor", "Notable", "Major", "Epic"][min(3, int(cr_value/7))]
        starting_tokens = 4 if role_is_boss else 3
        return f'''3. "stat_block" - Complete Cinematic Descriptor System (Fate-Inspired) stat block with these fields:
   - "name": creature/NPC name (REQUIRED)
   - "kind": archetype (e.g., "Grim detective", "Reckless warrior", "Cunning spy") (REQUIRED)
   - "cr": scale level (use "{scale}") (REQUIRED)
   - "role_descriptor": who they are - core identity (e.g., "Battle-scarred knight", "Cunning investigator") (REQUIRED)
   - "edge_descriptor": key advantage (e.g., "Always one step ahead", "Master of forgotten lore") (REQUIRED)
   - "issue_descriptor": main vulnerability or problem (e.g., "Owes debts to dangerous people") (REQUIRED)
   - "style_descriptor": how they approach problems (e.g., "Careful and methodical", "Loud and reckless") (REQUIRED)
   - "starting_story_tokens": story token pool (use {starting_tokens}) (REQUIRED)
   - "signature_moves": 2-3 signature actions that showcase their style (REQUIRED)
   - "weaknesses": situations where their Issue comes into play
   - "str", "dex", "con", "int", "wis", "cha": leave empty for this system
   - "skills": leave empty (use descriptors instead)
   - "senses": narrative sense descriptions
   - "features": special abilities tied to descriptors
   - "actions": leave empty
   - "attacks": attack descriptions tied to Role or Edge
   - "resistances": defensive capabilities tied to descriptors
   - "spells": magical descriptors if any
   - "hp": leave empty
   - "ac": leave empty
   - "speed": movement style (e.g., "Graceful and quick", "Deliberate and unstoppable")
   - "lore": 2-3 sentence backstory (REQUIRED)
   
RESOLUTION SYSTEM (for reference - Fate-inspired but original):
- Roll 3d6, take the highest die
- 3-4: Minor effect, 5: Good effect, 6: Strong effect
- If a Descriptor applies: add +1 to result OR reroll one die
- Story Tokens: Spend 1 to roll 4d6 (pick highest) or upgrade outcome
- Earn Tokens by accepting GM-offered Twists tied to your Issue'''
    
    elif system == "DUAL_DICE_HEROIC":
        force_val = max(-1, min(3, int((cr_value - 5) / 5)))
        finesse_val = max(-1, min(3, int((cr_value - 3) / 6)))
        presence_val = max(-1, min(3, int((cr_value - 4) / 5)))
        insight_val = max(-1, min(3, int((cr_value - 6) / 6)))
        lore_val = max(-1, min(3, int((cr_value - 8) / 7)))
        return f'''3. "stat_block" - Complete Dual-Dice Heroic Fantasy (Daggerheart-Compatible) stat block with these fields:
   - "name": creature/NPC name (REQUIRED)
   - "kind": creature type or role (e.g., "Stalwart guardian", "Swift skirmisher", "Mystic seer") (REQUIRED)
   - "cr": threat level 1-20 (use {int(cr_value)}) (REQUIRED)
   - "force": physical power and might, rating -1 to +3 (REQUIRED)
   - "finesse": agility, precision, stealth, rating -1 to +3 (REQUIRED)
   - "presence": social force, intimidation, leadership, rating -1 to +3 (REQUIRED)
   - "insight": perception, intuition, awareness, rating -1 to +3 (REQUIRED)
   - "lore_stat": knowledge, arcana, history, rating -1 to +3 (REQUIRED)
   - "role": short line about main function (e.g., "Shield-bearing guardian", "Swift skirmisher") (REQUIRED)
   - "path_traits": JSON array of 2-3 defining style phrases (e.g., ["Storm-forged blade", "Unyielding defender"]) (REQUIRED)
   - "light_marks": JSON array of current boons/favored moments (start empty or with 1-2 for bosses) (REQUIRED)
   - "shadow_marks": JSON array of current risks/dark influences (start empty) (REQUIRED)
   - "signature_attacks": 2-3 combat actions with Light/Shadow flavor
   - "str", "dex", "con", "int", "wis", "cha": leave empty for this system
   - "skills": leave empty (use attributes instead)
   - "senses": narrative senses
   - "features": special abilities with heroic flavor
   - "actions": tactical actions
   - "attacks": attack descriptions with damage narrative
   - "resistances": defensive capabilities
   - "spells": magical abilities if any
   - "hp": leave empty (use narrative harm instead)
   - "ac": leave empty
   - "speed": movement style
   - "lore": 2-3 sentence backstory (REQUIRED)
   
RESOLUTION SYSTEM (for reference - Daggerheart-compatible but original):
- Roll 2d12: one Light die, one Shadow die, take the higher + Attribute
- 1-7: Weak result - fail or succeed with major cost
- 8-15: Solid result - succeed with noticeable tradeoff or risk
- 16+: Strong result - decisive success, possible advantage
- If Shadow die is highest on success: GM may add a twist or mark a Shadow Mark'''
    
    elif system == "GLOOM_LODGE_INVESTIGATION":
        max_gloom = 8 if role_is_boss else 6
        return f'''3. "stat_block" - Complete Gloom Lodge Investigation (Candela-Compatible) stat block with these fields:
   - "name": investigator/creature name (REQUIRED)
   - "kind": creature type or position (e.g., "Occult archivist", "Shadow-touched entity", "Corrupted cultist") (REQUIRED)
   - "cr": threat level descriptor (use one of: "Minor Threat", "Significant Threat", "Major Threat", "Overwhelming Threat") (REQUIRED)
   - "position": role in the lodge or opposition (e.g., "Occult researcher", "Streetwise fixer", "Battle-hardened protector") (REQUIRED)
   - "background_note": 1-2 lines of history (e.g., "Former academic who burned his career chasing the unseen") (REQUIRED)
   - "approach": style of problem solving (e.g., "Careful planner", "Reckless improviser") (REQUIRED)
   - "strength_tags": JSON array of 2-3 competency areas (e.g., ["Deep knowledge of forbidden texts", "Patient researcher"]) (REQUIRED)
   - "fracture_tags": JSON array of 1-2 emotional/mental vulnerabilities (e.g., ["Sleepless and haunted by visions"]) (REQUIRED)
   - "gloom_track": JSON object with max and current (e.g., {{"max": {max_gloom}, "current": 0}}) (REQUIRED)
   - "special_abilities": 2-3 occult or supernatural abilities for creatures
   - "str", "dex", "con", "int", "wis", "cha": leave empty for this system
   - "skills": leave empty (use strength_tags instead)
   - "senses": supernatural senses if any
   - "features": special occult abilities
   - "actions": tactical or investigative actions
   - "attacks": attack descriptions if applicable
   - "resistances": supernatural resistances
   - "spells": occult powers if any
   - "hp": leave empty (use gloom_track instead)
   - "ac": leave empty
   - "speed": movement style
   - "lore": 2-3 sentence backstory involving occult elements (REQUIRED)
   
RESOLUTION SYSTEM (for reference - Candela-compatible but original):
- Build a d6 pool: base 1d6, +1d6 per relevant Strength Tag or Position fit
- Roll pool and take the highest d6
- 1-2: Things go wrong, danger escalates
- 3-4: Partial success with heavy cost
- 5: Solid success with minor side effect
- 6: Strong success with possible advantage
- Gloom/Strain Track: Fills when facing occult horror or failed rolls
- When full: Crisis triggers (panic, obsession, burnout) with lasting effects'''
    
    # ========================================================================
    # NEW SYSTEMS (2024-11 Expansion)
    # ========================================================================
    
    elif system == "OSR_BASIC":
        return f'''3. "stat_block" - Complete OSR Basic stat block with these fields:
   - "name": creature name (REQUIRED)
   - "kind": creature type (e.g., "Monster", "Beast", "Undead") (REQUIRED)
   - "cr": equivalent challenge (use {cr_value} as HD guideline) (REQUIRED)
   - "hd": Hit Dice (e.g., "{int(max(1, cr_value))}d8" or "{int(max(1, cr_value))}d8+{int(cr_value)}"){boss_note} (REQUIRED)
   - "hp": specific HP value or average (REQUIRED)
   - "hp_dice": same as hd
   - "ac": Armor Class - can use ascending (12+) or descending (7 or lower) (REQUIRED)
   - "thac0": THAC0 value OR attack bonus (e.g., "15" or "+5") (REQUIRED)
   - "speed": movement rate (e.g., "120' (40')" or "30 ft.") (REQUIRED)
   - "attacks": attack description with damage (e.g., "2 claws (1d4), 1 bite (1d8)") (REQUIRED)
   - "morale": morale score 2-12 (REQUIRED)
   - "save": save as Fighter level or save value (e.g., "F4" or "14")
   - "special": special abilities (e.g., "Infravision 60', Surprise on 1-3")
   - "treasure": treasure type or value
   - "alignment": alignment if used
   - "str", "dex", "con", "int", "wis", "cha": optional ability scores (usually not used in OSR)
   - "skills": leave empty for OSR
   - "senses": special senses if any
   - "features": additional abilities
   - "actions": tactical notes
   - "resistances": immunities or resistances
   - "spells": spell-like abilities if any
   - "lore": 2-3 sentence backstory (REQUIRED)'''
    
    elif system == "GENERIC_FANTASY_SRD":
        role_type = "Boss" if role_is_boss else "Standard"
        return f'''3. "stat_block" - Complete Generic Fantasy SRD stat block with these fields:
   - "name": creature name (REQUIRED)
   - "kind": creature type and role (e.g., "Large Beast Brute", "Medium Humanoid Controller") (REQUIRED)
   - "cr": level/threat {int(cr_value)} (REQUIRED)
   - "role_type": "{role_type}" - combat function (Brute, Striker, Controller, Leader, Minion) (REQUIRED)
   - "hp": hit points{boss_note} (REQUIRED)
   - "hp_dice": leave empty
   - "ac": defense value (REQUIRED)
   - "attack_bonus": attack modifier (e.g., "+5") (REQUIRED)
   - "damage": typical damage (e.g., "2d6+3") (REQUIRED)
   - "speed": movement (REQUIRED)
   - "physical_defense": resistance to physical attacks
   - "mental_defense": resistance to mental attacks
   - "special_defense": other defenses
   - "traits": 2-4 descriptive abilities (REQUIRED)
   - "str", "dex", "con", "int", "wis", "cha": optional simple modifiers -3 to +5
   - "skills": leave empty
   - "senses": special senses if any
   - "features": special abilities
   - "actions": available actions
   - "attacks": attack options
   - "resistances": resistances and immunities
   - "spells": magical abilities if any
   - "lore": 2-3 sentence backstory (REQUIRED)'''
    
    elif system == "OSR_ADVANCED":
        xp_value = int(100 * (2 ** (cr_value / 2)))
        return f'''3. "stat_block" - Complete OSR Advanced stat block with these fields:
   - "name": creature name (REQUIRED)
   - "kind": creature type with tags (e.g., "Undead Beast [Elite]", "Construct [Boss]") (REQUIRED)
   - "cr": threat level (use {int(cr_value)}) (REQUIRED)
   - "hd": Hit Dice (e.g., "{int(max(1, cr_value))}d8+{int(cr_value*2)}"){boss_note} (REQUIRED)
   - "hp": specific HP value (REQUIRED)
   - "hp_dice": same as hd
   - "ac": Armor Class ascending (REQUIRED)
   - "attack_bonus": attack modifier (e.g., "+{int(cr_value/2 + 2)}") (REQUIRED)
   - "speed": movement rate (REQUIRED)
   - "attacks": attack description with damage (REQUIRED)
   - "morale": morale score 2-12 (REQUIRED)
   - "xp_value": experience points for defeat (use approximately {xp_value}) (REQUIRED)
   - "save_death": save vs death/poison
   - "save_wands": save vs wands
   - "save_paralysis": save vs paralysis/petrification
   - "save_breath": save vs breath weapons
   - "save_spells": save vs spells
   - "number_appearing": typical group size (e.g., "1-3" or "2d6")
   - "tags": JSON array of special tags (e.g., ["elite", "boss", "spellcaster"]) (REQUIRED)
   - "str", "dex", "con", "int", "wis", "cha": optional ability scores
   - "skills": leave empty
   - "senses": special senses
   - "features": special abilities
   - "actions": tactical notes
   - "resistances": immunities or resistances
   - "spells": spell-like abilities
   - "lore": 2-3 sentence backstory (REQUIRED)'''
    
    elif system == "MOVES_BASED_NARRATIVE":
        threat_tier = int(max(1, min(5, cr_value/4 + 1)))
        harm_capacity = "4-5" if role_is_boss else "2-3"
        return f'''3. "stat_block" - Complete Moves-Based Narrative System (PbtA-Style) stat block with these fields:
   - "name": creature/NPC name (REQUIRED)
   - "kind": archetype or nature (e.g., "Cunning Predator", "Otherworldly Horror", "Scheming Villain") (REQUIRED)
   - "cr": threat tier 1-5 (use {threat_tier}) (REQUIRED)
   - "grit": toughness and endurance, rating -1 to +2 (REQUIRED)
   - "grace": agility and precision, rating -1 to +2 (REQUIRED)
   - "wits": cunning and awareness, rating -1 to +2 (REQUIRED)
   - "heart": empathy and influence, rating -1 to +2 (REQUIRED)
   - "archetype": descriptive role (e.g., "Pack Hunter", "Corrupted Guardian") (REQUIRED)
   - "core_moves": JSON array of 3-4 universal actions available (REQUIRED)
      Example moves (ORIGINAL names only): "Stand Firm", "Strike Swiftly", "Sense Danger", "Intimidate"
   - "special_moves": JSON array of 2-3 unique moves for this creature (REQUIRED)
      Example: "When you corner prey, roll +grace to..."
   - "harm_capacity": track capacity {harm_capacity} (REQUIRED)
   - "instinct": core behavior drive (e.g., "Protect the pack at all costs") (REQUIRED)
   - "weaknesses": exploitable vulnerabilities
   - "str", "dex", "con", "int", "wis", "cha": leave empty for this system
   - "skills": leave empty (use moves instead)
   - "senses": narrative senses
   - "features": special narrative abilities
   - "actions": leave empty (use moves)
   - "attacks": narrative attack descriptions
   - "resistances": narrative resistances
   - "spells": magical moves if any
   - "hp": leave empty
   - "ac": leave empty
   - "speed": movement description
   - "lore": 2-3 sentence backstory (REQUIRED)
   
RESOLUTION SYSTEM (for reference - PbtA-style but original):
- When a move triggers, roll 2d6 + relevant stat
- 6-: Hard turn - the GM makes a move against you
- 7-9: Mixed result - success with cost, complication, or hard choice
- 10+: Strong result - clean success with possible bonus'''
    
    elif system == "GRIM_PERIL_FANTASY":
        tier = ["Starter", "Seasoned", "Veteran"][min(2, int(cr_value/7))]
        peril_max = 8 if role_is_boss else 5
        taint_max = 6 if role_is_boss else 4
        wounds_max = 14 if role_is_boss else 8
        stat_max = 5 if tier == "Veteran" else (3 if tier == "Seasoned" else 2)
        armor = 3 if role_is_boss else 1
        return f'''3. "stat_block" - Complete Grim Peril Fantasy (Warhammer-Compatible) stat block with these fields:
   IMPORTANT: This is an ORIGINAL grim fantasy system. Use ONLY original names - NO Warhammer content.
   
   IDENTITY:
   - "name": creature/NPC name (REQUIRED)
   - "kind": creature type (e.g., "Corrupted Soldier", "Plague Beast", "Dark Cultist") (REQUIRED)
   - "cr": threat level (use {int(cr_value)}) (REQUIRED)
   - "species": generic fantasy species (Human, Dwarf, Halfling, Elf, or creature type) (REQUIRED)
   - "profession": ORIGINAL career name - e.g., "Road scout", "Dock enforcer", "Plague medic", "Bounty hunter" (REQUIRED)
   - "tier": power tier (use "{tier}") (REQUIRED)
   
   STATS (range: -1 to +{stat_max} for {tier} tier):
   - "combat": melee fighting skill (REQUIRED)
   - "accuracy": ranged/finesse skill (REQUIRED)
   - "might": physical power (REQUIRED)
   - "endurance": toughness and stamina (REQUIRED)
   - "agility": speed and reflexes (REQUIRED)
   - "resolve": willpower and mental fortitude (REQUIRED)
   - "presence": social force and intimidation (REQUIRED)
   
   DURABILITY:
   - "wounds": JSON object {{"max": {wounds_max}, "current": {wounds_max}}} (REQUIRED)
   - "peril_track": JSON object {{"max": {peril_max}, "current": 0}} - stress/fear/trauma (REQUIRED)
   - "taint_track": JSON object {{"max": {taint_max}, "current": 0}} - corruption/dark power (REQUIRED)
   
   COMBAT PROFILE:
   - "armor_rating": physical protection 0-5 (use {armor}) (REQUIRED)
   - "initiative_bonus": agility + combat/2 modifier (REQUIRED)
   - "melee_weapon": JSON object {{"name": "weapon name", "damage": "1d10+might", "tags": ["close", "brutal"]}} (REQUIRED)
       Note: Damage dice are separate from resolution. Light weapons use 1d6, standard 1d10, heavy 2d10.
   - "ranged_weapon": JSON object {{"name": "weapon name", "damage": "1d10", "tags": ["ranged", "reload"]}} or null if none
   
   TRAITS:
   - "talent_tags": JSON array of 2-4 abilities (e.g., ["Hardy", "Streetwise", "Intimidating", "Quick reflexes"]) (REQUIRED)
   - "flaw_tags": JSON array of 1-2 weaknesses (e.g., ["Greedy", "Scarred", "Paranoid"]) (REQUIRED)
   - "background_note": 1-2 sentence origin story (REQUIRED)
   
   INJURIES:
   - "grim_injuries": JSON array, empty for healthy creatures (use []) (REQUIRED)
   
   LEGACY FIELDS (for compatibility - map appropriately):
   - "str", "dex", "con", "int", "wis", "cha": leave empty
   - "skills": leave empty (use talent_tags)
   - "senses": special senses if any
   - "features": special abilities
   - "actions": tactical actions
   - "attacks": attack descriptions with 2d10 + stat vs TN format
   - "resistances": resistances and immunities
   - "spells": dark magic if any
   - "hp": leave empty (use wounds)
   - "ac": leave empty (use armor_rating)
   - "speed": movement description
   - "lore": 2-3 sentence backstory with grim fantasy flavor (REQUIRED)
   
RESOLUTION SYSTEM (2d10 + stat vs Target Number):
- TN 10 = Easy | TN 14 = Standard | TN 18 = Hard | TN 22+ = Extreme
- Below TN: Failure; GM adds danger or complication
- TN to TN+3: Success with cost or complication
- TN+4 or higher: Strong success with advantage
- Favorable situations: 3d10 keep highest + stat
- Desperate actions: 3d10 keep lowest + stat

PERIL TRACK: Fills from terror, betrayal, exhaustion. When full → Peril Episode.
TAINT TRACK: Fills from dark power. At thresholds → Taint Events (marks, stigma).
GRIM INJURIES (examples - use ORIGINAL names only):
- "Shattered knee - movement halved"
- "Gouged eye - accuracy reduced by 2"
- "Crushed hand - cannot wield two-handed weapons"
- "Broken ribs - endurance checks at disadvantage"'''
    
    elif system == "STARFARER_ADVENTURE":
        return f'''3. "stat_block" - Complete Starfarer Adventure Mode (Starfinder-Compatible) stat block with these fields:
   - "name": creature/NPC name (REQUIRED)
   - "kind": creature type (e.g., "Alien Predator", "Rogue Android", "Space Pirate") (REQUIRED)
   - "cr": threat level (use {int(cr_value)}) (REQUIRED)
   - "might": physical power 8-18 (REQUIRED)
   - "agility": speed and reflexes 8-18 (REQUIRED)
   - "focus": concentration and precision 8-18 (REQUIRED)
   - "will": mental fortitude 8-18 (REQUIRED)
   - "charm": social influence 8-18 (REQUIRED)
   - "tech": technology skill 8-18 (REQUIRED)
   - "role": character function (e.g., "Void Scout", "Combat Specialist") (REQUIRED)
   - "species": origin type (e.g., "Human", "Spacer", "Bio-Modified", "Synthetic") (REQUIRED)
   - "stamina": recoverable HP (REQUIRED)
   - "shields": tech-based protection (use 0 if none)
   - "armor_rating": physical defense (REQUIRED)
   - "attack_bonus": attack modifier (REQUIRED)
   - "space_role": ship role if applicable (e.g., "Pilot", "Gunner", "Engineer", "Science Officer")
   - "ship_tags": if ship-related, array of tags (e.g., ["Small craft", "Fast", "Armed"])
   - "str", "dex", "con", "int", "wis", "cha": leave empty for this system
   - "skills": trained skills as list
   - "senses": special senses
   - "features": special abilities
   - "actions": tactical actions
   - "attacks": weapon attacks
   - "resistances": resistances and immunities
   - "spells": tech or psionic abilities
   - "hp": leave empty (use stamina)
   - "ac": leave empty (use armor_rating)
   - "speed": movement
   - "lore": 2-3 sentence backstory with sci-fi flavor (REQUIRED)
   
RESOLUTION SYSTEM (for reference - Starfinder-compatible but original):
- Roll d20 + attribute/proficiency vs DC or defense
- Natural 20: Critical success
- Beat DC: Success
- Miss DC: Failure
- Natural 1: Critical failure'''
    
    elif system == "CYBERPUNK_TECH_OPS":
        edge_points = 3 if role_is_boss else 2
        return f'''3. "stat_block" - Complete Cyberpunk / Tech Ops System stat block with these fields:
   - "name": character/entity name (REQUIRED)
   - "kind": type and role (e.g., "Corporate Enforcer", "Street Samurai", "Rogue AI") (REQUIRED)
   - "cr": threat level (use {int(cr_value)}) (REQUIRED)
   - "body": physical strength and toughness 2-10 (REQUIRED)
   - "reflex": speed and agility 2-10 (REQUIRED)
   - "mind": intelligence and tech skill 2-10 (REQUIRED)
   - "cool": composure and social influence 2-10 (REQUIRED)
   - "tech_stat": technology and hacking 2-10 (REQUIRED)
   - "role": street identity (e.g., "Net Infiltrator", "Chrome Soldier", "Fixer", "Techie") (REQUIRED)
   - "edge_points": edge pool (use {edge_points}) (REQUIRED)
   - "cyberware_tags": JSON array of augmentations (e.g., ["Neural interface", "Reflex boosters", "Arm blade"]) (REQUIRED)
   - "street_tags": JSON array of contacts/reputation (e.g., ["Known in the combat zone", "Has corp enemies"])
   - "special_abilities": 2-3 signature capabilities
   - "str", "dex", "con", "int", "wis", "cha": leave empty for this system
   - "skills": tech and street skills
   - "senses": enhanced senses from cyberware
   - "features": special abilities
   - "actions": tactical actions
   - "attacks": weapon and cyberware attacks
   - "resistances": resistances from augmentation
   - "spells": leave empty (use tech abilities)
   - "hp": hit points or "meat" damage track
   - "ac": leave empty (use armor value in features)
   - "speed": movement
   - "lore": 2-3 sentence backstory with neon-noir flavor (REQUIRED)
   
RESOLUTION SYSTEM (for reference):
- Roll d10 + stat vs target number
- 10+ over: Exceptional success
- Beat target: Success
- Miss target: Failure with consequence
- Edge Points: Spend to boost rolls or activate special stunts'''
    
    elif system == "SCIFI_SPACEFARING":
        return f'''3. "stat_block" - Complete Sci-Fi Spacefaring System stat block with these fields:
   - "name": character/entity name (REQUIRED)
   - "kind": type and role (e.g., "Starship Captain", "Alien Diplomat", "Space Creature") (REQUIRED)
   - "cr": threat level (use {int(cr_value)}) (REQUIRED)
   - "command": leadership and authority -1 to +3 (REQUIRED)
   - "navigation": piloting and spatial awareness -1 to +3 (REQUIRED)
   - "engineering": repair and construction -1 to +3 (REQUIRED)
   - "science": research and analysis -1 to +3 (REQUIRED)
   - "tactics": combat and strategy -1 to +3 (REQUIRED)
   - "crew_role": ship position (e.g., "Captain", "Pilot", "Chief Engineer", "Science Officer") (REQUIRED)
   - "background": origin and training (REQUIRED)
   - "ship_assignment": JSON object with ship details if applicable
      Example: {{"ship_name": "ISS Horizon", "class_tag": "Explorer", "ship_tags": ["Fast", "Well-armed", "Long-range sensors"]}}
   - "special_abilities": 2-3 signature capabilities
   - "str", "dex", "con", "int", "wis", "cha": leave empty for this system
   - "skills": specialized skills
   - "senses": special senses
   - "features": special abilities
   - "actions": tactical and ship actions
   - "attacks": personal and ship weapons
   - "resistances": defenses
   - "spells": leave empty (unless psionic)
   - "hp": endurance track
   - "ac": leave empty
   - "speed": movement
   - "lore": 2-3 sentence backstory with space exploration flavor (REQUIRED)
   
RESOLUTION SYSTEM (for reference):
- Roll 2d6 + attribute for challenges
- 6-: Failure with complication
- 7-9: Mixed success with cost
- 10+: Full success
- Focus on exploration, diplomacy, and starship operations'''
    
    elif system == "MECHA_ROBOTICS":
        stress_max = 8 if role_is_boss else 5
        return f'''3. "stat_block" - Complete Mecha / Robotics Combat System stat block with these fields:
   - "name": mech designation or pilot name (REQUIRED)
   - "kind": frame type (e.g., "Heavy Assault Frame", "Scout Mech", "Artillery Platform") (REQUIRED)
   - "cr": threat level (use {int(cr_value)}) (REQUIRED)
   - "pilot_name": pilot character name (REQUIRED)
   - "pilot_callsign": combat callsign (REQUIRED)
   - "pilot_stress_track": JSON object (e.g., {{"max": {stress_max}, "current": 0}}) (REQUIRED)
   - "frame_power": raw force and weapon power 1-10 (REQUIRED)
   - "frame_mobility": speed and evasion 1-10 (REQUIRED)
   - "frame_armor": defensive capability 1-10 (REQUIRED)
   - "frame_systems": tech and support systems 1-10 (REQUIRED)
   - "weapon_systems": JSON array of weapons (REQUIRED)
      Example: [{{"name": "Plasma Cannon", "range_tag": "long", "damage_tag": "heavy"}}, {{"name": "Energy Blade", "range_tag": "melee", "damage_tag": "medium"}}]
   - "mech_tags": JSON array of special capabilities (e.g., ["Stealth coating", "Jump jets", "Electronic warfare suite"])
   - "special_systems": 2-3 unique mech abilities
   - "str", "dex", "con", "int", "wis", "cha": leave empty for this system
   - "skills": pilot skills
   - "senses": sensor capabilities
   - "features": special systems
   - "actions": combat actions
   - "attacks": weapon attacks
   - "resistances": armor resistances
   - "spells": leave empty
   - "hp": frame structural integrity
   - "ac": leave empty (use frame_armor)
   - "speed": movement speed
   - "lore": 2-3 sentence backstory for pilot and/or mech (REQUIRED)
   
RESOLUTION SYSTEM (for reference):
- Roll d20 + relevant frame stat vs target
- 20+: Devastating hit with bonus effect
- Beat target: Hit, deal weapon damage
- Miss target: Miss, possible counterattack
- Stress Track: High pilot stress causes performance drawbacks'''
    
    elif system == "DARK_FANTASY_HORROR":
        vitality_max = 15 if role_is_boss else 8
        dread_max = 10 if role_is_boss else 6
        return f'''3. "stat_block" - Complete Dark Fantasy Horror System stat block with these fields:
   - "name": creature/character name (REQUIRED)
   - "kind": archetype (e.g., "Cursed Hunter", "Reluctant Magician", "Corrupted Noble") (REQUIRED)
   - "cr": threat level (use {int(cr_value)}) (REQUIRED)
   - "might": physical power 0 to +5 (REQUIRED)
   - "reflex": speed and agility 0 to +5 (REQUIRED)
   - "will": mental fortitude 0 to +5 (REQUIRED)
   - "intuition": perception and instinct 0 to +5 (REQUIRED)
   - "role": character function (e.g., "Monster slayer", "Occult scholar") (REQUIRED)
   - "vitality": JSON object (e.g., {{"max": {vitality_max}, "current": {vitality_max}}}) (REQUIRED)
   - "dread_track": JSON object (e.g., {{"max": {dread_max}, "current": 0}}) (REQUIRED)
   - "dark_secrets": JSON array of forbidden knowledge (e.g., ["Knows the true name of the shadow lord"])
   - "boon_tags": JSON array of supernatural gifts (e.g., ["Silver-touched blade", "Eyes that see the unseen"])
   - "curse_tags": JSON array of afflictions (e.g., ["Hunted by night terrors", "Blood craving"])
   - "special_abilities": 2-3 horror-themed abilities
   - "str", "dex", "con", "int", "wis", "cha": leave empty for this system
   - "skills": trained skills
   - "senses": supernatural senses
   - "features": special abilities
   - "actions": combat and horror actions
   - "attacks": attack descriptions
   - "resistances": supernatural resistances
   - "spells": dark magic abilities
   - "hp": leave empty (use vitality)
   - "ac": leave empty
   - "speed": movement
   - "lore": 2-3 sentence backstory with gothic horror flavor (REQUIRED)
   
RESOLUTION SYSTEM (for reference):
- Roll d20 + attribute vs DC
- Beat DC by 10+: Triumph, gain advantage
- Beat DC: Success
- Miss DC: Failure with dread
- Miss by 10+: Disaster, gain curse effect
- Dread Track: At thresholds, trigger horror events or forced transformations'''
    
    elif system == "DOOM_ENGINE":
        omens = 3 if role_is_boss else 2
        hp = int(cr_value * 4 + 8) if role_is_boss else int(cr_value * 2 + 4)
        return f'''3. "stat_block" - Complete Doom Engine (Mork Borg-Inspired) stat block with these fields:
   - "name": creature/character name (REQUIRED)
   - "kind": bleak archetype (e.g., "Harbinger of Ruin", "Plague Rat King", "Broken Zealot") (REQUIRED)
   - "cr": threat level (use {int(cr_value)}) (REQUIRED)
   - "brawn": physical muscle -3 to +3 (REQUIRED)
   - "deftness": agility and precision -3 to +3 (REQUIRED)
   - "wits": cunning and awareness -3 to +3 (REQUIRED)
   - "doom_stat": fate resistance and dark power -3 to +3 (REQUIRED)
   - "omens": fate points (use {omens}) (REQUIRED)
   - "hit_points": HP value (use {hp}) (REQUIRED)
   - "doom_tags": JSON array of harbinger traits (e.g., ["Herald of the end", "Marked by rot"]) (REQUIRED)
   - "misfortune_table_ref": reference name for random calamity (e.g., "Corruption table", "Mutation roll")
   - "special_abilities": 2-3 bleak, apocalyptic abilities
   - "str", "dex", "con", "int", "wis", "cha": leave empty for this system
   - "skills": leave empty
   - "senses": special senses
   - "features": dark abilities
   - "actions": desperate actions
   - "attacks": brutal attack descriptions
   - "resistances": resistances
   - "spells": forbidden magic
   - "hp": same as hit_points
   - "ac": armor value if any
   - "speed": movement
   - "lore": 2-3 sentence backstory with bleak apocalyptic flavor (REQUIRED)
   
RESOLUTION SYSTEM (for reference - Mork Borg-inspired but original):
- Roll d20 + stat vs target
- 20+: Unlikely triumph against the dying world
- Beat target: Desperate success
- Miss target: Grim failure
- Natural 1: Invoke doom - something terrible happens
- Omens: Spend for rerolls or minor fate adjustments
- Daily Doom: Each session, the world decays further'''
    
    else:
        return get_creature_stat_block_prompt("DND5E", cr_value, role)


def get_item_stat_block_prompt(system: str, item_type: str, rarity: str) -> str:
    """
    Get system-specific item stat format for the AI prompt.
    """
    # Normalize legacy system IDs to current IDs
    system = normalize_system_id(system)
    
    if system == "DND5E":
        return f'''Return a JSON object with these exact fields:
{{
    "name": "Creative item name",
    "attunement": true/false,
    "effects": "Detailed mechanical effects using D&D 5e SRD rules",
    "drawbacks": "Any drawbacks or curses (can be empty string)",
    "flavor": "Short evocative description",
    "lore": "2-3 sentences about the item's history",
    "image_prompt": "Detailed 2-3 sentence visual description for image generation",
    "stats": {{
        "damage": "if weapon, damage dice",
        "ac_bonus": "if armor, AC bonus",
        "charges": "if applicable",
        "properties": ["property1", "property2"]
    }}
}}'''
    
    elif system == "PF1":  # Handles PF1, legacy PF1E, and legacy DND_3_5E (d20 SRD 3.5)
        return f'''Return a JSON object with these exact fields:
{{
    "name": "Creative item name",
    "caster_level": <caster level 1-20>,
    "aura": "aura strength and school",
    "slot": "body slot or none",
    "effects": "Detailed mechanical effects using d20 SRD 3.5 / Pathfinder 1e rules",
    "activation": "activation method",
    "drawbacks": "Any drawbacks or curses (can be empty string)",
    "flavor": "Short evocative description",
    "lore": "2-3 sentences about the item's history",
    "image_prompt": "Detailed 2-3 sentence visual description for image generation",
    "stats": {{
        "price": "gp value",
        "weight": "weight in lbs",
        "craft_requirements": "feat and spell requirements"
    }}
}}'''
    
    elif system == "PF2":
        return f'''Return a JSON object with these exact fields:
{{
    "name": "Creative item name",
    "item_level": <appropriate level 1-20 based on rarity>,
    "bulk": "<L, 1, 2, etc>",
    "pf2e_traits": ["trait1", "trait2"],
    "activation": "Activation requirements if any",
    "effects": "Detailed mechanical effects using PF2e Remaster rules",
    "drawbacks": "Any drawbacks or curses (can be empty string)",
    "flavor": "Short evocative description",
    "lore": "2-3 sentences about the item's history",
    "image_prompt": "Detailed 2-3 sentence visual description for image generation",
    "stats": {{
        "price": "gp value",
        "usage": "worn, held, etc",
        "craft_requirements": "if any"
    }}
}}'''
    
    elif system == "OSR_BASIC":
        return f'''Return a JSON object with these exact fields:
{{
    "name": "Creative item name",
    "effects": "Simple, direct mechanical effects in old-school style",
    "charges": "number of charges or 'permanent'",
    "drawbacks": "Any drawbacks or curses (can be empty string)",
    "flavor": "Short evocative description",
    "lore": "2-3 sentences about the item's history",
    "image_prompt": "Detailed 2-3 sentence visual description for image generation",
    "stats": {{
        "value": "gp value",
        "encumbrance": "weight/slots",
        "save_bonus": "if applicable"
    }}
}}'''
    
    elif system == "GENERIC_2D6_NARRATIVE":
        return f'''Return a JSON object with these exact fields:
{{
    "name": "Creative item name",
    "effects": "Narrative effects - what happens in the fiction when used",
    "modifier": "Stat bonus when relevant (e.g., '+1 to Power when intimidating')",
    "cost": "narrative cost or limitation to use",
    "drawbacks": "Complications or narrative drawbacks (can be empty string)",
    "flavor": "Short evocative description",
    "lore": "2-3 sentences about the item's history",
    "image_prompt": "Detailed 2-3 sentence visual description for image generation",
    "stats": {{
        "tier": "Common/Uncommon/Rare/Legendary",
        "tags": ["tag1", "tag2"]
    }}
}}'''
    
    elif system == "NARRATIVE_TAG_SYSTEM":
        return f'''Return a JSON object with these exact fields:
{{
    "name": "Creative item name",
    "tags": ["5-8 descriptive tags like Magical, Ancient, Cursed, Sharp, etc."],
    "effects": "What the tags mean in play - narrative effects",
    "drawbacks": "Negative tags or complications (can be empty string)",
    "flavor": "Short evocative description",
    "lore": "2-3 sentences about the item's history",
    "image_prompt": "Detailed 2-3 sentence visual description for image generation",
    "stats": {{
        "power_tags": ["positive capability tags"],
        "flaw_tags": ["negative or limiting tags"]
    }}
}}'''
    
    elif system == "CINEMATIC_DESCRIPTOR_SYSTEM":
        return f'''Return a JSON object with these exact fields:
{{
    "name": "Creative item name",
    "concept": "Core identity phrase (e.g., 'Blade forged from fallen star')",
    "strengths": "2-3 strength descriptors as phrases",
    "flaws": "1-2 flaw descriptors",
    "edge": "What makes this item special in a pinch",
    "effects": "Narrative description of what the item does",
    "drawbacks": "Narrative complications (can be empty string)",
    "flavor": "Short evocative description",
    "lore": "2-3 sentences about the item's history",
    "image_prompt": "Detailed 2-3 sentence visual description for image generation",
    "stats": {{
        "scale": "Minor/Notable/Major/Epic"
    }}
}}'''
    
    # ========================================================================
    # NEW NARRATIVE SYSTEMS - ITEM PROMPTS (2024-11)
    # All terminology and rules text is original - no protected content used.
    # ========================================================================
    
    elif system == "GENERIC_2D6_NARRATIVE":
        return f'''Return a JSON object with these exact fields:
{{
    "name": "Creative item name",
    "effects": "Narrative effects - what happens in the fiction when used",
    "attribute_bonus": "Which attribute (Body/Mind/Spirit) gets a bonus and how much (e.g., '+1 to Body when defending')",
    "skill_bonus": "Optional skill tag bonus (e.g., '+1 to Stealth attempts')",
    "cost": "Narrative cost or limitation to use (can be empty string)",
    "drawbacks": "Complications or narrative drawbacks (can be empty string)",
    "flavor": "Short evocative description",
    "lore": "2-3 sentences about the item's history",
    "image_prompt": "Detailed 2-3 sentence visual description for image generation",
    "stats": {{
        "tier": "Common/Uncommon/Rare/Legendary",
        "harm_bonus": "bonus to harm dealt if weapon",
        "protection": "harm reduction if armor"
    }}
}}'''
    
    elif system == "NARRATIVE_TAG_SYSTEM":
        return f'''Return a JSON object with these exact fields:
{{
    "name": "Creative item name",
    "core_tags": ["3-5 defining tags for this item (e.g., 'Ancient blade', 'Whispers of the fallen')"],
    "specialty_tags": ["2-3 specific capability tags with bonuses (e.g., 'Sharp +2', 'Intimidating +1')"],
    "flaw_tags": ["1-2 weakness or complication tags (e.g., 'Cursed', 'Fragile')"],
    "effects": "What the tags mean in play - narrative effects",
    "drawbacks": "How flaw tags manifest in play (can be empty string)",
    "flavor": "Short evocative description",
    "lore": "2-3 sentences about the item's history",
    "image_prompt": "Detailed 2-3 sentence visual description for image generation",
    "stats": {{
        "threat_level": "Minor/Moderate/Serious/Dangerous/Extreme",
        "best_bonus": "highest tag bonus value"
    }}
}}'''
    
    elif system == "CINEMATIC_DESCRIPTOR_SYSTEM":
        return f'''Return a JSON object with these exact fields:
{{
    "name": "Creative item name",
    "concept": "Core identity phrase (e.g., 'Blade forged from fallen star')",
    "edge_descriptor": "What advantage this item provides (e.g., 'Cuts through any defense')",
    "issue_descriptor": "What complication comes with this item (e.g., 'Draws unwanted attention')",
    "style_descriptor": "How the item influences its wielder's approach (e.g., 'Demands bold action')",
    "effects": "Narrative description of what the item does when invoked",
    "token_interaction": "How the item interacts with Story Tokens (e.g., 'Spend 1 Token to ignore a single attack')",
    "drawbacks": "How the Issue manifests (can be empty string)",
    "flavor": "Short evocative description",
    "lore": "2-3 sentences about the item's history",
    "image_prompt": "Detailed 2-3 sentence visual description for image generation",
    "stats": {{
        "scale": "Minor/Notable/Major/Epic",
        "reroll_allowed": true/false
    }}
}}'''
    
    elif system == "DUAL_DICE_HEROIC":
        return f'''Return a JSON object with these exact fields:
{{
    "name": "Creative item name",
    "attribute_bonus": "Which attribute (Force/Finesse/Presence/Insight/Lore) gets a bonus and how much",
    "light_effect": "What happens when the Light die is highest while using this item",
    "shadow_effect": "What happens when the Shadow die is highest while using this item",
    "path_trait": "A Path Trait phrase this item grants (e.g., 'Storm-blessed striker')",
    "effects": "General effects and capabilities",
    "mark_interaction": "How the item interacts with Light/Shadow Marks",
    "drawbacks": "Complications or costs (can be empty string)",
    "flavor": "Short evocative description",
    "lore": "2-3 sentences about the item's history",
    "image_prompt": "Detailed 2-3 sentence visual description for image generation",
    "stats": {{
        "tier": "Common/Uncommon/Rare/Legendary/Artifact",
        "light_affinity": true/false,
        "shadow_affinity": true/false
    }}
}}'''
    
    elif system == "GLOOM_LODGE_INVESTIGATION":
        return f'''Return a JSON object with these exact fields:
{{
    "name": "Creative item name",
    "pool_bonus": "How many extra d6 this item adds to relevant pools",
    "strength_tag": "A Strength Tag this item grants (e.g., 'Arcane detection')",
    "fracture_risk": "What Fracture Tag prolonged use might cause (e.g., 'Paranoid visions')",
    "gloom_cost": "How much Gloom/Strain using this item costs (0 if none)",
    "effects": "What the item does, especially regarding occult investigation",
    "occult_nature": "Description of the item's supernatural properties",
    "drawbacks": "Dangers or complications from use (can be empty string)",
    "flavor": "Short evocative description",
    "lore": "2-3 sentences about the item's history involving occult elements",
    "image_prompt": "Detailed 2-3 sentence visual description for image generation",
    "stats": {{
        "tier": "Common/Uncommon/Rare/Legendary",
        "lodge_resource": true/false,
        "crisis_trigger": "what happens if used when Gloom is high"
    }}
}}'''
    
    elif system == "GRIM_PERIL_FANTASY":
        return f'''Return a JSON object with these exact fields:
IMPORTANT: Use ONLY original names and content - NO Warhammer/Games Workshop material.
{{
    "name": "Creative item name with grim fantasy flavor",
    "item_type": "{item_type}",
    "rarity": "{rarity}",
    "stat_bonus": "Which stat (Combat/Accuracy/Might/Endurance/Agility/Resolve/Presence) gets a bonus and how much (e.g., '+1 to Combat')",
    "damage": "Damage dice if weapon (light: 1d6, standard: 1d10, heavy: 2d10) or empty string",
    "armor_rating": "Protection value 0-5 if armor, or 0",
    "weapon_tags": ["2-3 tags like 'brutal', 'reach', 'reload', 'parrying', 'two-handed', 'close', 'crushing'"],
    "quality": "mundane/crafted/masterwork/artifact",
    "peril_effect": "How item affects Peril Track (e.g., '+1 Peril when used in violence', 'Reduce Peril by 1 when resting with it', or 'None')",
    "taint_risk": "0-3 corruption points if cursed/dark/forbidden, 0 otherwise",
    "taint_effect": "How item interacts with Taint Track (e.g., 'Gain 1 Taint each dawn while carried', 'Whispers dark secrets at Taint thresholds', or 'None')",
    "effects": "Mechanical effects using 2d10 + stat vs TN system (e.g., '+1 to Combat rolls, advantage in duels')",
    "special_ability": "Unique ability if rare or higher (e.g., 'Once per session, reroll a failed Combat check', 'When Taint exceeds 3, deal +1d10 damage')",
    "drawbacks": "Curses, maintenance costs, social stigma, corruption risks (can be empty string)",
    "flavor": "Short grim evocative description with dark or desperate undertones",
    "lore": "2-3 sentences about the item's dark history - wars fought, blood spilled, curses acquired",
    "image_prompt": "Detailed 2-3 sentence visual description for image generation - grim, worn, battle-scarred aesthetic",
    "stats": {{
        "tier": "Starter/Seasoned/Veteran",
        "encumbrance": "light/medium/heavy",
        "value": "estimated worth in silver or gold",
        "condition": "pristine/worn/battered/ruined"
    }}
}}'''
    
    else:
        return get_item_stat_block_prompt("DND5E", item_type, rarity)


def cleanup_memory(*objects):
    """
    Explicitly clean up image objects and run garbage collection.
    Call this after large image operations to free memory immediately.
    
    Args:
        *objects: PIL Image objects or other large objects to close/delete
                  Safely handles None values
    """
    for obj in objects:
        if obj is None:
            continue
        try:
            if hasattr(obj, 'close'):
                obj.close()
        except Exception:
            pass
    gc.collect()

class AIService:
    def __init__(self):
        self.use_openai = settings.OPENAI_API_KEY is not None
        if self.use_openai:
            from openai import OpenAI
            self.client = OpenAI(
                api_key=settings.OPENAI_API_KEY,
                timeout=120.0  # 2 minute timeout for DALL-E image generation
            )

    def _ensure_file_exists(self, img_path: str) -> str:
        """
        Ensure the image file exists locally, recovering from Object Storage if needed.
        
        Args:
            img_path: Path to the local image file
            
        Returns:
            Valid path to the local file (may be recovered from Object Storage)
            
        Raises:
            FileNotFoundError: If file cannot be found locally or in Object Storage
        """
        local_path = Path(img_path)
        
        if local_path.exists():
            print(f"[FILE] Local file exists: {img_path}")
            return str(local_path)
        
        print(f"[FILE] Local file missing: {img_path}, attempting Object Storage recovery...")
        
        if not OBJECT_STORAGE_AVAILABLE:
            raise FileNotFoundError(
                f"File not found: {img_path}. Object Storage unavailable for recovery. "
                "Please re-upload your photo."
            )
        
        try:
            storage_service = ObjectStorageService()
            
            if str(img_path).startswith("./"):
                storage_key = str(img_path)[2:]
            elif str(img_path).startswith("/"):
                storage_key = str(img_path).lstrip("/")
            else:
                storage_key = str(img_path)
            
            print(f"[FILE] Checking Object Storage for key: {storage_key}")
            
            if storage_service.exists(storage_key):
                print(f"[FILE] Found in Object Storage, downloading...")
                image_bytes = storage_service.download_image(storage_key)
                
                local_path.parent.mkdir(parents=True, exist_ok=True)
                
                with open(local_path, 'wb') as f:
                    f.write(image_bytes)
                
                print(f"[FILE] Recovered file from Object Storage: {img_path}")
                return str(local_path)
            else:
                print(f"[FILE] Not found in Object Storage: {storage_key}")
                raise FileNotFoundError(
                    f"File not found: {img_path}. Not available in Object Storage either. "
                    "Please re-upload your photo."
                )
                
        except FileNotFoundError:
            raise
        except Exception as e:
            print(f"[FILE] Object Storage recovery failed: {e}")
            raise FileNotFoundError(
                f"File not found: {img_path}. Recovery failed: {str(e)}. "
                "Please re-upload your photo."
            )

    def _encode_image(self, img_path: str) -> str:
        img_path = self._ensure_file_exists(img_path)
        with open(img_path, "rb") as f:
            return base64.b64encode(f.read()).decode('utf-8')

    def _fallback_analyze_image(self, img_path: str) -> dict:
        name_hint = safe_basename(img_path).lower()
        tags = []
        if any(k in name_hint for k in ("dog", "puppy", "hound")):
            tags = ["canine", "loyal", "fast"]
        elif any(k in name_hint for k in ("cat", "kitty")):
            tags = ["feline", "agile", "stealthy"]
        elif any(k in name_hint for k in ("lego", "brick")):
            tags = ["construct", "modular", "sturdy"]
        else:
            tags = ["mysterious", "unknown", "quirky"]
        return {"tags": tags}
    
    def _ensure_required_creature_stats(self, stat_block: dict, system: str, cr_value: float, mode: str) -> dict:
        """
        Validates and fills in required stat block fields if the AI left them empty.
        Every creature must have: attacks, skills, senses, and actions at minimum.
        """
        # Calculate appropriate bonuses based on CR/Level
        cr_int = int(cr_value) if cr_value >= 1 else 0
        proficiency_bonus = max(2, 2 + (cr_int - 1) // 4) if cr_int >= 1 else 2
        
        # Default ability modifier based on CR (simple approximation)
        primary_mod = min(cr_int + 2, 7) if cr_int >= 1 else 2
        
        # Attack bonus calculation
        attack_bonus = proficiency_bonus + primary_mod
        
        # Damage based on CR
        if cr_value < 0.5:
            damage_dice = "1d4"
            damage_mod = 1
        elif cr_value < 2:
            damage_dice = "1d6"
            damage_mod = 2
        elif cr_value < 5:
            damage_dice = "1d8"
            damage_mod = 3
        elif cr_value < 10:
            damage_dice = "2d6"
            damage_mod = 4
        else:
            damage_dice = "2d8"
            damage_mod = 5
        
        # Mode-specific attack names
        if mode == "familiar":
            attack_name = "Bite"
            damage_type = "piercing"
        elif mode == "companion":
            attack_name = "Weapon Attack"
            damage_type = "slashing"
        else:  # monster
            attack_name = "Claw" if cr_value >= 2 else "Bite"
            damage_type = "slashing" if attack_name == "Claw" else "piercing"
        
        # Perception bonus
        perception_bonus = proficiency_bonus + 2  # Assume +2 WIS mod
        passive_perception = 10 + perception_bonus
        
        if system == "PF2":
            if not stat_block.get("skills") or stat_block.get("skills", "").strip() == "":
                stat_block["skills"] = f"Perception +{perception_bonus}, Stealth +{proficiency_bonus + 1}"
            if not stat_block.get("senses") or stat_block.get("senses", "").strip() == "":
                stat_block["senses"] = f"Perception +{perception_bonus}, low-light vision"
            if not stat_block.get("attacks") or stat_block.get("attacks", "").strip() == "":
                stat_block["attacks"] = f"{attack_name} +{attack_bonus}, Damage {damage_dice}+{damage_mod} {damage_type}"
            if not stat_block.get("actions") or stat_block.get("actions", "").strip() == "":
                stat_block["actions"] = f"[one-action] Strike: The creature makes a {attack_name.lower()} Strike."
        elif system == "PF1":  # Handles PF1, legacy PF1E, and legacy DND_3_5E
            if not stat_block.get("skills") or stat_block.get("skills", "").strip() == "":
                stat_block["skills"] = f"Perception +{perception_bonus}, Stealth +{proficiency_bonus + 1}"
            if not stat_block.get("senses") or stat_block.get("senses", "").strip() == "":
                stat_block["senses"] = f"Perception +{perception_bonus}, darkvision 60 ft."
            if not stat_block.get("attacks") or stat_block.get("attacks", "").strip() == "":
                stat_block["attacks"] = f"{attack_name.lower()} +{attack_bonus} ({damage_dice}+{damage_mod})"
            if not stat_block.get("actions") or stat_block.get("actions", "").strip() == "":
                stat_block["actions"] = f"Melee {attack_name.lower()} +{attack_bonus} ({damage_dice}+{damage_mod} {damage_type})"
        elif system == "OSR_BASIC":
            hd = int(max(1, cr_value))
            if not stat_block.get("hd") or stat_block.get("hd", "").strip() == "":
                stat_block["hd"] = f"{hd}d8"
            if not stat_block.get("hp") or stat_block.get("hp", "").strip() == "":
                stat_block["hp"] = str(hd * 4 + hd)
            if not stat_block.get("attacks") or stat_block.get("attacks", "").strip() == "":
                stat_block["attacks"] = f"1 {attack_name.lower()} ({damage_dice})"
            if not stat_block.get("morale") or stat_block.get("morale", "").strip() == "":
                stat_block["morale"] = "8"
            if not stat_block.get("thac0") or stat_block.get("thac0", "").strip() == "":
                stat_block["thac0"] = str(max(10, 20 - hd))
        elif system == "GENERIC_2D6_NARRATIVE":
            if not stat_block.get("power"):
                stat_block["power"] = "+1"
            if not stat_block.get("grace"):
                stat_block["grace"] = "+0"
            if not stat_block.get("wit"):
                stat_block["wit"] = "+0"
            if not stat_block.get("presence"):
                stat_block["presence"] = "+0"
            if not stat_block.get("harm"):
                stat_block["harm"] = "3"
            if not stat_block.get("moves") or stat_block.get("moves", "").strip() == "":
                stat_block["moves"] = "When threatened, it attacks ferociously.\nWhen cornered, it fights to escape."
        elif system == "NARRATIVE_TAG_SYSTEM":
            if not stat_block.get("tags") or stat_block.get("tags", "").strip() == "":
                stat_block["tags"] = "Dangerous, Territorial, Fast"
            if not stat_block.get("summary") or stat_block.get("summary", "").strip() == "":
                stat_block["summary"] = "A mysterious creature of unknown origin."
            if not stat_block.get("behavior") or stat_block.get("behavior", "").strip() == "":
                stat_block["behavior"] = "Hunts when hungry, hides when threatened."
            if not stat_block.get("tactics") or stat_block.get("tactics", "").strip() == "":
                stat_block["tactics"] = "Ambush predator, strikes from concealment."
        elif system == "CINEMATIC_DESCRIPTOR_SYSTEM":
            if not stat_block.get("concept") or stat_block.get("concept", "").strip() == "":
                stat_block["concept"] = "Mysterious creature of unknown nature"
            if not stat_block.get("strengths") or stat_block.get("strengths", "").strip() == "":
                stat_block["strengths"] = "Dangerous when provoked, surprisingly resilient"
            if not stat_block.get("flaws") or stat_block.get("flaws", "").strip() == "":
                stat_block["flaws"] = "Easily startled, fears fire"
            if not stat_block.get("edge") or stat_block.get("edge", "").strip() == "":
                stat_block["edge"] = "Natural camouflage"
            if not stat_block.get("scale") or stat_block.get("scale", "").strip() == "":
                stat_block["scale"] = "Notable"
        else:  # D&D 5e (default)
            if not stat_block.get("skills") or stat_block.get("skills", "").strip() == "":
                stat_block["skills"] = f"Perception +{perception_bonus}, Stealth +{proficiency_bonus + 1}"
            if not stat_block.get("senses") or stat_block.get("senses", "").strip() == "":
                stat_block["senses"] = f"passive Perception {passive_perception}"
            if not stat_block.get("attacks") or stat_block.get("attacks", "").strip() == "":
                stat_block["attacks"] = f"{attack_name} +{attack_bonus} to hit, {damage_dice}+{damage_mod} {damage_type}"
            if not stat_block.get("actions") or stat_block.get("actions", "").strip() == "":
                stat_block["actions"] = f"{attack_name}. Melee Weapon Attack: +{attack_bonus} to hit, reach 5 ft., one target. Hit: {damage_dice}+{damage_mod} {damage_type} damage."
        
        if not stat_block.get("features") or stat_block.get("features", "").strip() == "":
            stat_block["features"] = ""
        
        return stat_block
    
    def unified_creature_analysis(self, img_path: str, mode: str = "monster", alignment: float = 0.5, system: str = "DND5E", role: str = "beast", cr_value: float = 1.0) -> dict:
        """
        COST-OPTIMIZED: Single GPT-4 Vision call that returns traits + image_prompt + stat_block.
        Replaces separate analyze_image() and generate_stats_and_lore() calls.
        
        Supports all 19 TTRPG systems with appropriate stat generation.
        Supports Beast and Boss roles at specified CR/Level.
        
        Args:
            img_path: Path to the source image
            mode: monster|companion|familiar
            alignment: 0.0 (evil) to 1.0 (wholesome/cute)
            system: Any of 19 supported system IDs (e.g., DND5E, PF1, PF2, etc.)
            role: beast (standard creature) or boss (elite/boss version at same CR/Level)
            cr_value: Challenge Rating (D&D 5e) or Level (PF2e), range 0-30
        
        Returns:
        {
            "traits": "Visual/roleplay description of the creature",
            "image_prompt": "Concise prompt for image generation preserving key features",
            "stat_block": {
                "name": "Creature Name",
                "kind": "Creature Type",
                "cr": 1.0,  # or "level" for PF2e
                ... (system-specific stats)
            }
        }
        """
        from app.utils.statgen import base_stat_block
        
        # Normalize legacy system IDs to current IDs
        system = normalize_system_id(system)
        
        # Fallback for no OpenAI
        if not self.use_openai:
            fallback_analysis = self._fallback_analyze_image(img_path)
            fallback_stats = base_stat_block(tags=fallback_analysis.get("tags", []), mode=mode, alignment=alignment)
            return {
                "traits": "A mysterious creature with unknown origins",
                "image_prompt": f"Fantasy {mode} creature",
                "stat_block": fallback_stats
            }
        
        try:
            base64_image = self._encode_image(img_path)
            
            alignment_desc = "evil" if alignment < 0.3 else "neutral" if alignment < 0.7 else "wholesome and cute"
            
            # Build mode-specific descriptions
            if mode == "monster":
                mode_desc = "monster (like hydra, manticore, beholder, owlbear, displacer beast)"
                kind_examples = "Monstrosity, Dragon, Aberration, Giant"
                stat_focus = "high offense stats (STR/DEX), combat-focused actions, monstrous abilities"
            elif mode == "companion":
                mode_desc = "humanoid character (like warrior, rogue, mage, ranger, paladin)"
                kind_examples = "Humanoid (human), Humanoid (elf), Humanoid (dwarf)"
                stat_focus = "balanced stats, class-based abilities (weapon attacks, spells, or skills)"
            else:  # familiar
                mode_desc = "small animal familiar (like cat, owl, raven, fox, pseudodragon)"
                kind_examples = "Beast, Fey (tiny), Celestial (tiny)"
                stat_focus = "low HP, utility abilities, possible cantrips or special senses"
            
            # Build role-specific descriptions
            if role == "boss":
                role_desc = "BOSS VERSION - This is an elite/boss encounter at the same CR/Level. Design it with:"
                role_modifiers = """
                - Higher HP than standard (150-200% of typical)
                - More dangerous/impactful abilities
                - Multiple actions per turn or powerful limited-use abilities
                - Higher damage output
                - Boss-style special traits (resistances, immunities, legendary resistance)
                DO NOT increase the CR/Level numerically - just make it more threatening at that same CR/Level."""
            else:  # beast
                role_desc = "STANDARD VERSION - This is a normal creature at the specified CR/Level"
                role_modifiers = "Use standard stat allocations and abilities for this CR/Level"
            
            # Format CR/Level for display
            cr_display = cr_value if cr_value >= 1 else f"{int(cr_value * 8)}/8" if cr_value > 0 else "0"
            
            # Build system-specific prompts
            if system == "PF2":
                prompt = f"""Analyze this photo and create a complete Pathfinder 2e fantasy creature. Mode: {mode_desc}. Alignment: {alignment_desc}.

{role_desc}
{role_modifiers}

CRITICAL: This creature must be EXACTLY Level {cr_value} (use {cr_value} for the "cr" field).

Return a JSON object with these THREE top-level keys:

1. "traits" - A 2-3 sentence visual/roleplay description of the creature, preserving distinctive features from the photo (colors, markings, build)

2. "image_prompt" - A concise, vivid text prompt (2-3 sentences) for generating fantasy art:
   - MODE-SPECIFIC TRANSFORMATION RULES:
     * If MONSTER: FULLY TRANSFORM the subject into a large threatening creature with monstrous body (scales, horns, fangs, claws) - the subject BECOMES the monster
     * If COMPANION: CREATE A PORTRAIT OF THE SAME PERSON from the photo in fantasy attire. PRESERVE their exact face shape, nose, lips, jawline, eye placement, skin tone, freckles, hair color, expression, and head angle. Keep age and gender the same. Style: realistic fantasy adventure portrait. The person wears heroic fantasy clothing (ranger, scout, healer, or mage attire). Do NOT obscure the face with helmet or mask.
     * If FAMILIAR: Transform into a SMALL cute animal companion (cat/owl/fox sized, adorable) - the subject BECOMES the tiny creature
   - ALIGNMENT AESTHETIC: Apply {alignment_desc} mood through expression and pose (NOT darkness):
     * Evil: menacing expression, intense eyes, ominous aura - but WELL-LIT so features are clearly visible
     * Wholesome: friendly expression, soft lighting, warm colors
     * Neutral: balanced expression and natural lighting
   - IMPORTANT: For COMPANION mode, the portrait MUST look like the same person. For MONSTER/FAMILIAR modes, full transformation is expected.
   - Use bright accent/rim lighting so the subject is always clearly visible.

3. "stat_block" - Complete Pathfinder 2e stat block with these fields:
   - "name": creature name (REQUIRED)
   - "kind": traits string (e.g., "Uncommon Medium Beast", "Rare Large Humanoid") (REQUIRED)
   - "cr": MUST be exactly {cr_value} (this is the creature's Level) (REQUIRED)
   - "ac": armor class (10-30, appropriate for Level {cr_value}) (REQUIRED)
   - "hp": hit points (appropriate for Level {cr_value}{', INCREASED for boss' if role == 'boss' else ''}) (REQUIRED)
   - "hp_dice": leave empty for PF2e
   - "speed": movement (e.g., "25 feet, climb 15 feet") (REQUIRED)
   - "str", "dex", "con", "int", "wis", "cha": ability score MODIFIERS (-2 to +5, appropriate for Level {cr_value}) (REQUIRED)
   - "skills": REQUIRED - at minimum include "Perception +X" based on level, add 1-3 other relevant skills (e.g., "Perception +7, Stealth +5, Athletics +6")
   - "senses": REQUIRED - always include "Perception +X" as passive sense, add other senses as appropriate (e.g., "Perception +7, darkvision 60 feet, low-light vision")
   - "resistances": resistances/immunities/weaknesses or empty string if none
   - "features": special abilities with action symbols [one-action], [two-actions], [three-actions], [reaction]{' - include boss abilities' if role == 'boss' else ''} or empty string if none
   - "actions": REQUIRED - at minimum include one melee Strike action (newline-separated){' - include powerful boss actions' if role == 'boss' else ''}
   - "attacks": REQUIRED - primary Strikes, MUST include at least one attack (e.g., "Jaws +10, Damage 2d6+4 piercing" or "Claw +8, Damage 1d6+3 slashing")
   - "spells": spell list if any, empty string otherwise
   - "bonus_actions": leave empty for PF2e
   - "legendary_actions": leave empty for PF2e
   - "legendary_resistance": leave empty for PF2e
   - "lore": 2-3 sentence backstory (REQUIRED)

CRITICAL: Every creature MUST have attacks, skills, senses, and actions. Do NOT leave these empty.
Use Pathfinder 2e terminology: Strikes, actions with symbols, proper skill/save bonuses.
Stat focus for {mode}: {stat_focus}"""
            elif system == "PF1":  # Handles PF1, legacy PF1E, and legacy DND_3_5E
                prompt = f"""Analyze this photo and create a complete Pathfinder 1e / d20 SRD 3.5 fantasy creature. Mode: {mode_desc}. Alignment: {alignment_desc}.

{role_desc}
{role_modifiers}

CRITICAL: This creature must be EXACTLY Challenge Rating {cr_display} (use {cr_value} for the "cr" field).
IMPORTANT: Use only d20 SRD 3.5-compatible content. Do not reference closed or copyrighted book content.

Return a JSON object with these THREE top-level keys:

1. "traits" - A 2-3 sentence visual/roleplay description of the creature, preserving distinctive features from the photo (colors, markings, build)

2. "image_prompt" - A concise, vivid text prompt (2-3 sentences) for generating fantasy art:
   - MODE-SPECIFIC TRANSFORMATION RULES:
     * If MONSTER: FULLY TRANSFORM the subject into a large threatening creature with monstrous body (scales, horns, fangs, claws) - the subject BECOMES the monster
     * If COMPANION: CREATE A PORTRAIT OF THE SAME PERSON from the photo in fantasy attire. PRESERVE their exact face shape, nose, lips, jawline, eye placement, skin tone, freckles, hair color, expression, and head angle. Keep age and gender the same. Style: realistic fantasy adventure portrait. The person wears heroic fantasy clothing (ranger, scout, healer, or mage attire). Do NOT obscure the face with helmet or mask.
     * If FAMILIAR: Transform into a SMALL cute animal companion (cat/owl/fox sized, adorable) - the subject BECOMES the tiny creature
   - ALIGNMENT AESTHETIC: Apply {alignment_desc} mood through expression and pose (NOT darkness):
     * Evil: menacing expression, intense eyes, ominous aura - but WELL-LIT so features are clearly visible
     * Wholesome: friendly expression, soft lighting, warm colors
     * Neutral: balanced expression and natural lighting
   - IMPORTANT: For COMPANION mode, the portrait MUST look like the same person. For MONSTER/FAMILIAR modes, full transformation is expected.
   - Use bright accent/rim lighting so the subject is always clearly visible.

3. "stat_block" - Complete D&D 3.5e (SRD 3.5) stat block with these fields:
   - "name": creature name (REQUIRED)
   - "kind": creature type from {kind_examples} (REQUIRED)
   - "cr": MUST be exactly {cr_value} (Challenge Rating {cr_display}) (REQUIRED)
   - "ac": armor class (10-30, appropriate for CR {cr_display}) (REQUIRED)
   - "hp": hit points (appropriate for CR {cr_display}{', INCREASED for boss' if role == 'boss' else ''}) (REQUIRED)
   - "hp_dice": hit dice formula (e.g., "6d8+12" without spaces) (REQUIRED)
   - "speed": movement (e.g., "30 ft., climb 20 ft.") (REQUIRED)
   - "str", "dex", "con", "int", "wis", "cha": ability scores (3-30, appropriate for CR {cr_display}) (REQUIRED)
   - "skills": REQUIRED - at minimum include "Listen +X, Spot +X" based on CR, add 1-3 other relevant skills (e.g., "Listen +5, Spot +5, Hide +7, Move Silently +4")
   - "senses": REQUIRED - always include "Listen +X, Spot +X" as passive senses, add other senses as appropriate (e.g., "darkvision 60 ft., Listen +5, Spot +5")
   - "resistances": damage reduction, resistances/immunities or empty string if none
   - "features": 2-4 special qualities and special attacks (newline-separated){' - include boss abilities' if role == 'boss' else ''} or empty string if none
   - "actions": REQUIRED - at minimum include one full attack action with attack bonus and damage (newline-separated){' - include powerful boss actions' if role == 'boss' else ''}
   - "attacks": REQUIRED - primary attacks, MUST include at least one attack (e.g., "Bite +8 melee (1d8+4)" or "Claw +6 melee (1d6+2)")
   - "spells": spell-like abilities or spellcasting, empty string if not a spellcaster
   - "bonus_actions": swift actions{' - include boss swift actions' if role == 'boss' else ''} or empty string if none
   - "legendary_actions": empty string (not used in 3.5e)
   - "legendary_resistance": empty string (not used in 3.5e)
   - "lore": 2-3 sentence backstory (REQUIRED)

CRITICAL: Every creature MUST have attacks, skills, senses, and actions. Do NOT leave these empty.
Use D&D 3.5e terminology: Base Attack Bonus, full attack actions, skill ranks, proper d20 SRD format.
Stat focus for {mode}: {stat_focus}

Alignment guidelines:
- evil (0-0.3): aggressive features, high STR/DEX, damaging attacks
- neutral (0.3-0.7): balanced features and stats
- wholesome (0.7-1.0): defensive/supportive features, high WIS/CHA"""
            elif system == "OSR_BASIC":
                stat_block_instructions = get_creature_stat_block_prompt("OSR_BASIC", cr_value, role)
                prompt = f"""Analyze this photo and create a complete OSR (Old School Revival) fantasy creature in classic D&D Basic/Expert style. Mode: {mode_desc}. Alignment: {alignment_desc}.

{role_desc}
{role_modifiers}

CRITICAL: Use {int(max(1, cr_value))} Hit Dice as the power guideline.
Use old-school terminology and simple stat blocks.

Return a JSON object with these THREE top-level keys:

1. "traits" - A 2-3 sentence visual/roleplay description of the creature

2. "image_prompt" - A concise, vivid text prompt (2-3 sentences) for generating fantasy art that TRANSFORMS the entire subject:
   - Transform the ENTIRE subject into a {mode_desc}
   - PRESERVE RECOGNIZABLE FEATURES from the photo
   - Apply {alignment_desc} mood through expression

{stat_block_instructions}

Use classic OSR terminology: Hit Dice, THAC0 or attack bonus, Morale, etc.
Keep it simple and evocative like classic monster manuals."""
            elif system == "GENERIC_2D6_NARRATIVE":
                stat_block_instructions = get_creature_stat_block_prompt("GENERIC_2D6_NARRATIVE", cr_value, role)
                prompt = f"""Analyze this photo and create a narrative creature for a fiction-first 2d6 game system. Mode: {mode_desc}. Alignment: {alignment_desc}.

{role_desc}
{role_modifiers}

This is a NARRATIVE system using 2d6 + stat modifier (7-9 partial success, 10+ full success).
Focus on narrative moves and fiction-first design over mechanical precision.

Return a JSON object with these THREE top-level keys:

1. "traits" - A 2-3 sentence visual/roleplay description of the creature

2. "image_prompt" - A concise, vivid text prompt (2-3 sentences) for generating fantasy art that TRANSFORMS the entire subject:
   - Transform the ENTIRE subject into a {mode_desc}
   - PRESERVE RECOGNIZABLE FEATURES from the photo
   - Apply {alignment_desc} mood through expression

{stat_block_instructions}

Focus on narrative moves, drives, and story-forward abilities rather than tactical precision."""
            elif system == "NARRATIVE_TAG_SYSTEM":
                stat_block_instructions = get_creature_stat_block_prompt("NARRATIVE_TAG_SYSTEM", cr_value, role)
                prompt = f"""Analyze this photo and create a system-agnostic creature defined entirely by descriptive tags. Mode: {mode_desc}. Alignment: {alignment_desc}.

{role_desc}
{role_modifiers}

This is a TAG-BASED system with no numbers. Define the creature through evocative descriptive tags.
GMs interpret the tags to fit their system of choice.

Return a JSON object with these THREE top-level keys:

1. "traits" - A 2-3 sentence visual/roleplay description of the creature

2. "image_prompt" - A concise, vivid text prompt (2-3 sentences) for generating fantasy art that TRANSFORMS the entire subject:
   - Transform the ENTIRE subject into a {mode_desc}
   - PRESERVE RECOGNIZABLE FEATURES from the photo
   - Apply {alignment_desc} mood through expression

{stat_block_instructions}

Create evocative, specific tags that paint a vivid picture of the creature's capabilities."""
            elif system == "CINEMATIC_DESCRIPTOR_SYSTEM":
                stat_block_instructions = get_creature_stat_block_prompt("CINEMATIC_DESCRIPTOR_SYSTEM", cr_value, role)
                prompt = f"""Analyze this photo and create a creature using qualitative descriptors instead of numbers. Mode: {mode_desc}. Alignment: {alignment_desc}.

{role_desc}
{role_modifiers}

This is a DESCRIPTOR system that uses phrases instead of numbers.
Define the creature through its concept, strengths, flaws, and narrative edge.

Return a JSON object with these THREE top-level keys:

1. "traits" - A 2-3 sentence visual/roleplay description of the creature

2. "image_prompt" - A concise, vivid text prompt (2-3 sentences) for generating fantasy art that TRANSFORMS the entire subject:
   - Transform the ENTIRE subject into a {mode_desc}
   - PRESERVE RECOGNIZABLE FEATURES from the photo
   - Apply {alignment_desc} mood through expression

{stat_block_instructions}

Focus on evocative descriptors that capture the creature's essence in play."""
            else:  # D&D 5e
                prompt = f"""Analyze this photo and create a complete Dungeons & Dragons 5th Edition (5e) fantasy creature using the System Reference Document (SRD 5.1) ruleset. Mode: {mode_desc}. Alignment: {alignment_desc}.

{role_desc}
{role_modifiers}

CRITICAL: This creature must be EXACTLY Challenge Rating {cr_display} (use {cr_value} for the "cr" field).
IMPORTANT: Use only SRD-compatible content. Do not reference closed or copyrighted book content.

Return a JSON object with these THREE top-level keys:

1. "traits" - A 2-3 sentence visual/roleplay description of the creature, preserving distinctive features from the photo (colors, markings, build)

2. "image_prompt" - A concise, vivid text prompt (2-3 sentences) for generating fantasy art:
   - MODE-SPECIFIC TRANSFORMATION RULES:
     * If MONSTER: FULLY TRANSFORM the subject into a large threatening creature with monstrous body (scales, horns, fangs, claws) - the subject BECOMES the monster
     * If COMPANION: CREATE A PORTRAIT OF THE SAME PERSON from the photo in fantasy attire. PRESERVE their exact face shape, nose, lips, jawline, eye placement, skin tone, freckles, hair color, expression, and head angle. Keep age and gender the same. Style: realistic fantasy adventure portrait. The person wears heroic fantasy clothing (ranger, scout, healer, or mage attire). Do NOT obscure the face with helmet or mask.
     * If FAMILIAR: Transform into a SMALL cute animal companion (cat/owl/fox sized, adorable) - the subject BECOMES the tiny creature
   - ALIGNMENT AESTHETIC: Apply {alignment_desc} mood through expression and pose (NOT darkness):
     * Evil: menacing expression, intense eyes, ominous aura - but WELL-LIT so features are clearly visible
     * Wholesome: friendly expression, soft lighting, warm colors
     * Neutral: balanced expression and natural lighting
   - IMPORTANT: For COMPANION mode, the portrait MUST look like the same person. For MONSTER/FAMILIAR modes, full transformation is expected.
   - Use bright accent/rim lighting so the subject is always clearly visible.

3. "stat_block" - Complete D&D 5e (SRD 5.1) stat block with these fields:
   - "name": creature name (REQUIRED)
   - "kind": creature type from {kind_examples} (REQUIRED)
   - "cr": MUST be exactly {cr_value} (Challenge Rating {cr_display}) (REQUIRED)
   - "ac": armor class (8-25, appropriate for CR {cr_display}) (REQUIRED)
   - "hp": hit points (appropriate for CR {cr_display}{', INCREASED for boss' if role == 'boss' else ''}) (REQUIRED)
   - "hp_dice": hit dice formula (e.g., "6d8 + 12") (REQUIRED)
   - "speed": movement (e.g., "30 ft., climb 20 ft.") (REQUIRED)
   - "str", "dex", "con", "int", "wis", "cha": ability scores (3-20, appropriate for CR {cr_display}) (REQUIRED)
   - "skills": REQUIRED - at minimum include "Perception +X" based on CR, add 1-3 other relevant skills (e.g., "Perception +5, Stealth +7, Athletics +4")
   - "senses": REQUIRED - always include "passive Perception X" calculated from Perception skill, add other senses as appropriate (e.g., "darkvision 60 ft., passive Perception 15")
   - "resistances": resistances/immunities/vulnerabilities or empty string if none
   - "features": 2-4 special traits (newline-separated){' - include boss traits' if role == 'boss' else ''} or empty string if none
   - "actions": REQUIRED - at minimum include one melee attack action with full mechanics (newline-separated){' - include powerful boss actions' if role == 'boss' else ''}
   - "attacks": REQUIRED - primary attacks, MUST include at least one attack (e.g., "Bite +5 to hit, 1d8+3 piercing" or "Claw +4 to hit, 1d6+2 slashing")
   - "spells": spellcasting text or empty string if not a spellcaster
   - "bonus_actions": bonus actions{' - include boss bonus actions' if role == 'boss' else ''} or empty string if none
   - "legendary_actions": legendary actions{' (required for boss)' if role == 'boss' else ' if CR >= 5'}, else empty string
   - "legendary_resistance": legendary resistance{' (required for boss)' if role == 'boss' else ' if CR >= 10'}, else empty string
   - "lore": 2-3 sentence backstory (REQUIRED)

CRITICAL: Every creature MUST have attacks, skills, senses, and actions. Do NOT leave these empty.
Stat focus for {mode}: {stat_focus}

Alignment guidelines:
- evil (0-0.3): aggressive features, high STR/DEX, damaging actions
- neutral (0.3-0.7): balanced features and stats
- wholesome (0.7-1.0): defensive/supportive features, high WIS/CHA"""

            response = self.client.chat.completions.create(
                model="gpt-4o",
                messages=[
                    {
                        "role": "user",
                        "content": [
                            {"type": "text", "text": prompt},
                            {
                                "type": "image_url",
                                "image_url": {
                                    "url": f"data:image/jpeg;base64,{base64_image}"
                                }
                            }
                        ]
                    }
                ],
                response_format={"type": "json_object"},
                max_tokens=2000
            )
            
            result = json.loads(response.choices[0].message.content)
            
            # Validate and fill in required fields if AI left them empty
            stat_block = result.get("stat_block", {})
            stat_block = self._ensure_required_creature_stats(stat_block, system, cr_value, mode)
            result["stat_block"] = stat_block
            
            return result
            
        except Exception as e:
            print(f"OpenAI API error in unified_creature_analysis: {e}, using fallback")
            fallback_analysis = self._fallback_analyze_image(img_path)
            fallback_stats = base_stat_block(tags=fallback_analysis.get("tags", []), mode=mode, alignment=alignment)
            return {
                "traits": "A mysterious creature with unknown origins",
                "image_prompt": f"Fantasy {mode} creature",
                "stat_block": fallback_stats
            }

    def analyze_image(self, img_path: str) -> dict:
        if not self.use_openai:
            return self._fallback_analyze_image(img_path)

        try:
            base64_image = self._encode_image(img_path)
            
            response = self.client.chat.completions.create(
                model="gpt-4o",
                messages=[
                    {
                        "role": "user",
                        "content": [
                            {
                                "type": "text",
                                "text": """Analyze this image with EXTREME DETAIL to preserve the subject's identity when creating a fantasy creature version.

Return ONLY a JSON object with these exact fields:

{
  "subject_type": "dog/cat/bird/person/object/etc",
  "breed_or_species": "specific breed or type (e.g., 'golden retriever', 'tabby cat', 'parakeet')",
  "primary_colors": ["list", "of", "exact colors in the subject"],
  "distinctive_markings": "detailed description of any spots, stripes, patches, scars, unique features",
  "face_shape": "detailed face/head shape description",
  "eye_color": "exact eye color",
  "ear_type": "ear shape and position (floppy, pointed, round, etc.)",
  "coat_or_texture": "fur/skin/surface texture details",
  "body_type": "body build and proportions",
  "pose": "current pose/posture",
  "accessories": "any collars, clothing, objects the subject is wearing/holding",
  "tags": ["3-5 descriptive tags for D&D stats"]
}

Be EXTREMELY specific about identifying features. The goal is to preserve the subject's exact appearance."""
                            },
                            {
                                "type": "image_url",
                                "image_url": {
                                    "url": f"data:image/jpeg;base64,{base64_image}"
                                }
                            }
                        ]
                    }
                ],
                max_tokens=500
            )
            
            content = response.choices[0].message.content
            result = json.loads(content)
            return result
        except Exception as e:
            print(f"OpenAI API error in analyze_image: {e}, using fallback")
            fallback = self._fallback_analyze_image(img_path)
            fallback["visual_description"] = "mysterious creature"
            fallback["subject_type"] = "unknown"
            fallback["breed_or_species"] = "unknown"
            fallback["primary_colors"] = ["gray"]
            fallback["distinctive_markings"] = "none"
            fallback["face_shape"] = "standard"
            fallback["eye_color"] = "dark"
            fallback["ear_type"] = "standard"
            fallback["coat_or_texture"] = "smooth"
            fallback["body_type"] = "medium"
            fallback["pose"] = "neutral"
            fallback["accessories"] = "none"
            return fallback

    def generate_json_completion(self, prompt: str, max_tokens: int = 2000) -> str:
        """
        Generic JSON completion for structured generators.
        Returns raw JSON string that can be parsed by the caller.
        """
        if not self.use_openai:
            print("[AI] OpenAI not available for JSON completion")
            return "{}"
        
        try:
            print(f"[AI] Starting JSON completion, max_tokens={max_tokens}")
            response = self.client.chat.completions.create(
                model=settings.OPENAI_MODEL or "gpt-4o",
                messages=[
                    {
                        "role": "system", 
                        "content": "You are a creative TTRPG content generator specializing in SRD-safe content. Always respond with valid JSON only, no markdown code blocks or explanation. Never include copyrighted names, settings, or material."
                    },
                    {"role": "user", "content": prompt}
                ],
                max_tokens=max_tokens,
                temperature=0.8,
                response_format={"type": "json_object"}
            )
            result = response.choices[0].message.content
            print(f"[AI] JSON completion success, response length: {len(result) if result else 0}")
            return result
        except Exception as e:
            print(f"[AI] JSON completion error: {e}")
            import traceback
            traceback.print_exc()
            return "{}"

    def generate_stats_and_lore(self, tags: list[str], mode: str, alignment: float) -> dict:
        from app.utils.statgen import base_stat_block
        
        if not self.use_openai:
            return base_stat_block(tags=tags, mode=mode, alignment=alignment)

        try:
            alignment_desc = "evil" if alignment < 0.3 else "neutral" if alignment < 0.7 else "wholesome and cute"
            
            # Build mode-specific descriptions for stat generation
            if mode == "monster":
                mode_desc = "a D&D monster (like hydra, manticore, beholder, owlbear, displacer beast, or similar fantasy creature)"
                kind_examples = "Monstrosity, Dragon, Aberration, Giant"
                cr_range = "CR 2-8"
                stat_focus = "high offense stats (STR/DEX), combat-focused actions, monstrous abilities"
            elif mode == "companion":
                mode_desc = "a humanoid D&D character (like warrior, rogue, mage, ranger, paladin, or other adventurer)"
                kind_examples = "Humanoid (human), Humanoid (elf), Humanoid (dwarf)"
                cr_range = "CR 1-3"
                stat_focus = "balanced stats, class-based abilities (weapon attacks, spells, or skills), adventurer features"
            else:  # familiar
                mode_desc = "a small animal familiar (like cat, owl, raven, fox, pseudodragon, or other magical pet)"
                kind_examples = "Beast, Fey (tiny), Celestial (tiny)"
                cr_range = "CR 0.125-0.5"
                stat_focus = "low HP, utility abilities, possible cantrips or special senses"

            prompt = f"""Create a complete Dungeons & Dragons 5th Edition (5e) stat block using the System Reference Document (SRD 5.1) ruleset for {mode_desc} based on these characteristics: {', '.join(tags)}.
The creature should have a {alignment_desc} temperament.

IMPORTANT: Use only SRD-compatible content. Do not reference closed or copyrighted book content.

Return a JSON object with ALL of these fields (REQUIRED fields must not be empty):
- "kind": creature type from: {kind_examples} (REQUIRED)
- "cr": challenge rating (float, {cr_range}) (REQUIRED)
- "ac": armor class (8-20) (REQUIRED)
- "hp": hit points (5-200) (REQUIRED)
- "hp_dice": hit dice formula (e.g., "6d8 + 12") (REQUIRED)
- "speed": movement speeds (e.g., "30 ft., climb 20 ft.") (REQUIRED)
- "str", "dex", "con", "int", "wis", "cha": ability scores (3-20) (REQUIRED)
- "skills": REQUIRED - at minimum include "Perception +X", add 1-3 other relevant skills (e.g., "Perception +5, Stealth +7")
- "senses": REQUIRED - always include "passive Perception X", add other senses as appropriate (e.g., "darkvision 60 ft., passive Perception 15")
- "resistances": damage resistances/immunities/vulnerabilities or empty string if none
- "features": 2-4 special features/traits (newline-separated, e.g., "Pack Tactics\\nKeen Hearing") or empty string if none
- "actions": REQUIRED - at minimum include one attack action (newline-separated, e.g., "Bite: +5 to hit, 1d8+3 piercing damage")
- "attacks": REQUIRED - MUST include at least one attack (e.g., "Bite +5 to hit, 1d8+3 piercing; Claw +5 to hit, 1d6+3 slashing")
- "spells": spellcasting text if applicable, empty string if none
- "bonus_actions": bonus actions if any, empty string if none
- "legendary_actions": legendary actions if CR >= 5, empty string otherwise
- "legendary_resistance": legendary resistance text if CR >= 10, empty string otherwise
- "lore": 2-3 sentence rich backstory describing origin and nature (REQUIRED)

CRITICAL: Every creature MUST have attacks, skills, senses, and actions. Do NOT leave these empty.

Mode-specific guidelines:
- monster: high offense stats (STR/DEX), combat-focused actions, monstrous abilities
- companion: balanced stats, class-based abilities (weapon attacks, spells, or skills), adventurer features
- familiar: low HP, utility abilities, possible cantrips or special senses

Alignment guidelines:
- evil (0-0.3): aggressive features, high STR/DEX, damaging actions
- neutral (0.3-0.7): balanced features and stats
- wholesome (0.7-1.0): defensive/supportive features, high WIS/CHA

Ensure all text fields use proper D&D 5e formatting and terminology."""

            response = self.client.chat.completions.create(
                model="gpt-4o",
                messages=[
                    {"role": "user", "content": prompt}
                ],
                response_format={"type": "json_object"},
                max_tokens=1500
            )

            result = json.loads(response.choices[0].message.content)
            
            # Validate and fill in required fields if AI left them empty
            cr_value = result.get("cr", 1.0)
            result = self._ensure_required_creature_stats(result, "DND_5E", cr_value, mode)
            
            return result
        except Exception as e:
            print(f"OpenAI API error in generate_stats_and_lore: {e}, using fallback")
            return base_stat_block(tags=tags, mode=mode, alignment=alignment)

    def transform_photo_to_creature(self, img_path: str, out_dir: str, image_prompt: str = None,
                                    mode: str = "monster", alignment: float = 0.5, is_premium: bool = False,
                                    unique_id: str = None) -> str:
        """
        Transform uploaded photo into fantasy creature using OpenAI Image Edit API.
        Uses gpt-image-1 model with input_fidelity='high' to preserve facial features.
        
        COST-OPTIMIZED: Supports tiered image quality based on user premium status.
        - Free: medium quality, resized to 512x512 after API call
        - Premium: high quality, full 1024x1024 resolution
        
        All OpenAI API calls use size="1024x1024" (required by API).
        
        Args:
            unique_id: Optional unique identifier to ensure each generation creates a unique file
        """
        from app.config import settings
        import uuid
        
        # Quality tier: free = "medium", premium = "high"
        quality = settings.PREMIUM_IMAGE_QUALITY if is_premium else settings.FREE_IMAGE_QUALITY
        
        # All API calls use 1024x1024 (OpenAI requirement)
        api_size_int = 1024
        
        # Output size: premium = 1024, free = 512 (resized after API)
        output_size = settings.PREMIUM_OUTPUT_SIZE if is_premium else settings.FREE_OUTPUT_SIZE
        
        # Generate unique filename to prevent overwriting when creating multiple creatures from same photo
        unique_suffix = unique_id if unique_id else uuid.uuid4().hex[:8]
        p = Path(out_dir) / f"{safe_basename(img_path)}_{unique_suffix}_portrait.png"
        p.parent.mkdir(parents=True, exist_ok=True)
        
        # Pre-initialize for cleanup in finally block
        subject_image = None
        transformed_image = None
        square_image = None
        temp_path = None
        
        try:
            # Ensure file exists (recover from Object Storage if needed)
            img_path = self._ensure_file_exists(img_path)
            
            # Load and prepare image using with block, then copy for downstream use
            with Image.open(img_path) as src:
                transposed = ImageOps.exif_transpose(src) or src
                subject_image = transposed.copy()  # Copy to use after with block closes
            
            # Convert to square format (required by API)
            width, height = subject_image.size
            if width != height:
                # Make square by padding smaller dimension
                new_size = max(width, height)
                square_image = Image.new('RGBA', (new_size, new_size), (0, 0, 0, 0))
                offset = ((new_size - width) // 2, (new_size - height) // 2)
                square_image.paste(subject_image, offset)
                # Keep both for cleanup - subject_image will be cleaned in finally
                subject_image = square_image.copy()
                # square_image is now tracked separately for cleanup
            
            # Resize to 1024x1024 for API (always required)
            if subject_image.size != (api_size_int, api_size_int):
                subject_image = subject_image.resize((api_size_int, api_size_int), Image.Resampling.LANCZOS)
            
            # Convert to RGBA if not already
            if subject_image.mode != 'RGBA':
                subject_image = subject_image.convert('RGBA')
            
            # Save prepared image temporarily with unique filename to avoid race conditions
            temp_filename = f"temp_input_{uuid.uuid4().hex}.png"
            temp_path = Path(out_dir) / temp_filename
            subject_image.save(str(temp_path), 'PNG')
            
            # Fallback if no OpenAI API
            if not self.use_openai:
                print("OpenAI not available, using original photo as fallback...")
                # Resize to output size before saving
                if subject_image.size != (output_size, output_size):
                    subject_image = subject_image.resize((output_size, output_size), Image.Resampling.LANCZOS)
                subject_image.save(str(p), 'PNG')
                return str(p)
            
            print(f"\n=== IMAGE TRANSFORMATION (COST-OPTIMIZED) ===")
            print(f"Quality Tier: {'PREMIUM' if is_premium else 'FREE'}")
            print(f"API Size: 1024x1024, Quality: {quality}")
            print(f"Output Size: {output_size}x{output_size}")
            print(f"Mode: {mode.upper()}, Alignment: {alignment:.2f}")
            
            # Use provided image_prompt from unified analysis, or generate fallback
            if image_prompt:
                transformation_prompt = image_prompt
                print("Using AI-generated image prompt from unified analysis")
            else:
                # Fallback: generate basic prompt (for backward compatibility)
                transformation_prompt = f"Transform into a fantasy {mode} creature while preserving recognizable facial features"
                print("WARNING: No image_prompt provided, using basic fallback")
            
            print("Transforming photo using Image Edit API (gpt-image-1)...")
            
            # Call Image Edit API - always use 1024x1024, differentiate by quality
            from typing import Literal
            api_quality: Literal["medium", "high"] = "high" if is_premium else "medium"
            
            # Use with block for file handle
            with open(str(temp_path), "rb") as prepared_file:
                response = self.client.images.edit(
                    image=prepared_file,
                    prompt=transformation_prompt,
                    model="gpt-image-1",
                    size="1024x1024",  # Always 1024x1024 (OpenAI requirement)
                    quality=api_quality  # "medium" for free, "high" for premium
                )
            
            # Decode base64 image data (API returns b64_json by default)
            import base64
            image_b64 = response.data[0].b64_json
            transformed_data = base64.b64decode(image_b64)
            
            # Load the transformed image
            from io import BytesIO
            transformed_image = Image.open(BytesIO(transformed_data))
            
            # Resize for free tier (premium keeps full 1024x1024)
            if not is_premium and output_size != api_size_int:
                print(f"Resizing from {api_size_int}x{api_size_int} to {output_size}x{output_size} (free tier)")
                transformed_image = transformed_image.resize((output_size, output_size), Image.Resampling.LANCZOS)
            
            # Save final portrait
            transformed_image.save(str(p), 'PNG')
            print(f"✓ Transformation complete: {p}")
            print(f"=== IMAGE TRANSFORMATION COMPLETE ===\n")
            
            return str(p)
            
        except Exception as e:
            import traceback
            error_details = traceback.format_exc()
            print(f"\n=== IMAGE TRANSFORMATION ERROR ===")
            print(f"Error: {e}")
            print(f"Error Type: {type(e).__name__}")
            print(f"Full traceback:\n{error_details}")
            print(f"=== END ERROR ===\n")
            print("Falling back to original photo...")
            
            # Fallback: save original prepared image at output size
            if subject_image is not None:
                if subject_image.size != (output_size, output_size):
                    subject_image = subject_image.resize((output_size, output_size), Image.Resampling.LANCZOS)
                subject_image.save(str(p), 'PNG')
            
            return str(p)
            
        finally:
            # Always cleanup temp file and images
            if temp_path is not None and temp_path.exists():
                temp_path.unlink()
            # Cleanup all images - cleanup_memory handles None values
            cleanup_memory(subject_image, transformed_image, square_image)

    def generate_item(self, system: str, item_type: str, rarity: str, theme_tags: list = None, genre_theme: str = "fantasy") -> dict:
        """
        Generate a magic/unique item with stats and lore for D&D 5e or Pathfinder 2e.
        
        Args:
            system: DND_5E or PF2E
            item_type: Weapon, Armor, Consumable, Relic, Artifact, Other
            rarity: Common, Uncommon, Rare, Very Rare, Legendary, Artifact
            theme_tags: Optional list of themes like ["fire", "frost", "necrotic"]
            genre_theme: Genre theme for flavor (fantasy, cyberpunk, horror-gothic, etc.)
        
        Returns:
            Dict with item name, stats, effects, and lore
        """
        if theme_tags is None:
            theme_tags = []
        
        # Fallback if no OpenAI
        if not self.use_openai:
            return self._fallback_generate_item(system, item_type, rarity, theme_tags, genre_theme)
        
        try:
            theme_str = ", ".join(theme_tags) if theme_tags else "general magical"
            system_name = get_system_display_name(system)
            item_format = get_item_stat_block_prompt(system, item_type, rarity)
            
            # Get genre theme context
            theme_context = get_theme_prompt_context(genre_theme)
            theme_style = get_theme_image_style(genre_theme)
            
            prompt = f"""Generate a unique magic item for {system_name} with the following specifications:

Item Type: {item_type}
Rarity: {rarity}
Themes: {theme_str}

{theme_context}

STYLE DIRECTIVE: The item's name, appearance, and lore should match the genre theme above.
- For image_prompt, use this style: {theme_style}

{item_format}

Use appropriate {system_name} terminology and balance for the rarity level. Make it creative and unique.
Return ONLY valid JSON, no markdown or explanation."""

            response = self.client.chat.completions.create(
                model="gpt-4o",
                messages=[
                    {"role": "system", "content": "You are a creative TTRPG game designer specializing in magic items. Generate balanced, evocative items with interesting mechanics and lore."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.8,
                max_tokens=1000
            )
            
            content = response.choices[0].message.content.strip()
            
            # Clean up markdown code blocks if present
            if content.startswith("```"):
                lines = content.split("\n")
                content = "\n".join(lines[1:-1] if lines[-1] == "```" else lines[1:])
            
            item_data = json.loads(content)
            print(f"[AI] Generated item: {item_data.get('name', 'Unknown')}")
            return item_data
            
        except json.JSONDecodeError as e:
            print(f"[ERROR] Failed to parse item JSON: {e}")
            return self._fallback_generate_item(system, item_type, rarity, theme_tags, genre_theme)
        except Exception as e:
            print(f"[ERROR] Item generation failed: {e}")
            return self._fallback_generate_item(system, item_type, rarity, theme_tags, genre_theme)

    def _fallback_generate_item(self, system: str, item_type: str, rarity: str, theme_tags: list, genre_theme: str = "fantasy") -> dict:
        """Fallback item generation without AI - supports all 8 systems"""
        # Use theme flavor for naming
        flavor = get_theme_flavor(genre_theme)
        if flavor and flavor.name_prefixes:
            prefix = random.choice(flavor.name_prefixes)
            root = random.choice(flavor.name_roots) if flavor.name_roots else item_type.lower()
            name = f"{prefix}{root.title()}"
        else:
            theme_str = theme_tags[0] if theme_tags else "Mystical"
            name = f"{theme_str.title()} {item_type}"
        
        theme_str = theme_tags[0] if theme_tags else "Mystical"
        theme_style = get_theme_image_style(genre_theme)
        
        base_item = {
            "name": name,
            "effects": f"A {rarity.lower()} {item_type.lower()} with {theme_str.lower()} properties.",
            "drawbacks": "",
            "flavor": f"An ancient {item_type.lower()} radiating {theme_str.lower()} energy.",
            "lore": f"This {item_type.lower()} was crafted by unknown artisans in ages past.",
            "image_prompt": f"A {item_type.lower()} with {theme_str.lower()} magical energy, {theme_style}",
            "stats": {}
        }
        
        if system == "PF2":
            level_map = {"Common": 1, "Uncommon": 5, "Rare": 10, "Very Rare": 15, "Legendary": 18, "Artifact": 20}
            base_item.update({"item_level": level_map.get(rarity, 1), "bulk": "1", "pf2e_traits": ["magical"], "activation": ""})
        elif system == "PF1":  # Handles PF1, legacy PF1E, and legacy DND_3_5E
            base_item.update({"caster_level": 5, "aura": "moderate transmutation", "slot": "none", "activation": ""})
        elif system == "OSR_BASIC":
            base_item.update({"charges": "permanent", "stats": {"value": "500 gp", "encumbrance": "1 slot"}})
        elif system == "GENERIC_2D6_NARRATIVE":
            base_item.update({"modifier": "+1 when relevant", "cost": "None", "stats": {"tier": rarity, "tags": [theme_str.lower()]}})
        elif system == "NARRATIVE_TAG_SYSTEM":
            base_item.update({"tags": [theme_str, "Magical", "Ancient"], "stats": {"power_tags": [theme_str], "flaw_tags": []}})
        elif system == "CINEMATIC_DESCRIPTOR_SYSTEM":
            base_item.update({"concept": f"Ancient {item_type.lower()} of {theme_str.lower()} power", "strengths": f"{theme_str} enhancement", "flaws": "", "edge": f"Powerful {theme_str.lower()} effect", "stats": {"scale": "Notable"}})
        else:  # D&D 5e default
            base_item.update({"attunement": rarity in ["Rare", "Very Rare", "Legendary", "Artifact"]})
        
        return base_item

    def generate_item_image(self, item_name: str, item_type: str, image_prompt: str, out_dir: str, unique_id: str = None) -> str:
        """
        Generate an image for a magic item using OpenAI's image generation API.
        
        Args:
            item_name: Name of the item (used for filename)
            item_type: Type of item (Weapon, Armor, etc.)
            image_prompt: Detailed description for image generation
            out_dir: Directory to save the generated image
            unique_id: Optional unique identifier for filename
        
        Returns:
            Path to the generated image or None if generation fails
        """
        import uuid
        import requests
        
        if not self.use_openai:
            print("[AI] OpenAI not available, skipping item image generation")
            return None
        
        try:
            # Build the full prompt for item generation
            full_prompt = f"""High-quality fantasy art of a magic item: {image_prompt}

Style: Detailed digital illustration, dramatic lighting, magical glow effects, centered on dark atmospheric background. 
The {item_type.lower()} should appear as a treasured artifact, with visible magical energy and intricate details.
Professional TTRPG item art style, suitable for a magic item card or inventory display."""

            print(f"[AI] Generating item image for: {item_name}")
            
            response = self.client.images.generate(
                model="gpt-image-1",
                prompt=full_prompt,
                size="1024x1024",
                quality="medium",
                n=1
            )
            
            # Get the image data
            image_url = response.data[0].url if hasattr(response.data[0], 'url') else None
            image_b64 = response.data[0].b64_json if hasattr(response.data[0], 'b64_json') else None
            
            # Generate unique filename
            safe_name = "".join(c if c.isalnum() or c in "-_" else "_" for c in item_name.lower())[:30]
            unique_suffix = unique_id if unique_id else uuid.uuid4().hex[:8]
            p = Path(out_dir) / f"item_{safe_name}_{unique_suffix}.png"
            p.parent.mkdir(parents=True, exist_ok=True)
            
            if image_b64:
                # Decode base64 image
                image_data = base64.b64decode(image_b64)
                with open(p, "wb") as f:
                    f.write(image_data)
            elif image_url:
                # Download from URL
                img_response = requests.get(image_url, timeout=30)
                img_response.raise_for_status()
                with open(p, "wb") as f:
                    f.write(img_response.content)
            else:
                print("[ERROR] No image data returned from OpenAI")
                return None
            
            print(f"[AI] Item image saved to: {p}")
            return str(p)
            
        except Exception as e:
            print(f"[ERROR] Item image generation failed: {e}")
            return None

    def generate_item_unified(self, system: str, item_type: str, rarity: str, theme_tags: list = None, out_dir: str = None, unique_id: str = None, genre_theme: str = "fantasy", subtype: str = None) -> dict:
        """
        COST-OPTIMIZED: Generate item stats AND image in a SINGLE API call using Responses API.
        Reduces from 2 API calls to 1 (50% cost savings).
        
        Args:
            system: DND_5E or PF2E
            item_type: Weapon, Armor, Consumable, Relic, Artifact, Other
            rarity: Common, Uncommon, Rare, Very Rare, Legendary, Artifact
            theme_tags: Optional list of themes like ["fire", "frost", "necrotic"]
            out_dir: Directory to save generated image
            unique_id: Optional unique identifier for filename
            genre_theme: Genre theme for flavor (fantasy, cyberpunk, horror-gothic, etc.)
            subtype: Specific item subtype (e.g., "longsword", "scroll", "chainmail")
        
        Returns:
            Dict with item stats, lore, AND image_path (if generation succeeds)
        """
        if theme_tags is None:
            theme_tags = []
        
        if not self.use_openai:
            fallback = self._fallback_generate_item(system, item_type, rarity, theme_tags, genre_theme)
            fallback["image_path"] = None
            return fallback
        
        try:
            theme_str = ", ".join(theme_tags) if theme_tags else "general magical"
            theme_context = get_theme_prompt_context(genre_theme)
            theme_style = get_theme_image_style(genre_theme)
            
            # Build specific item description from type and subtype
            if subtype:
                # Convert underscores to spaces and title case (e.g., "longsword" -> "Longsword")
                subtype_display = subtype.replace("_", " ").title()
                item_description = f"{subtype_display} ({item_type})"
            else:
                item_description = item_type
            
            if system == "PF2E":
                text_prompt = f"""You are creating a unique Pathfinder 2e magic item.

Item Type: {item_description}
Rarity: {rarity}
Themes: {theme_str}

{theme_context}
STYLE DIRECTIVE: The item's name, appearance, and lore should match the genre theme above.
IMPORTANT: This MUST be a {item_description}. Do not change the item type.

TASK 1: Generate the item stats as JSON with these fields:
{{
    "name": "Creative {item_description} name",
    "item_level": <appropriate level 1-20 based on rarity>,
    "bulk": "<L, 1, 2, etc>",
    "pf2e_traits": ["trait1", "trait2"],
    "activation": "Activation requirements if any",
    "effects": "Detailed mechanical effects using PF2e rules",
    "drawbacks": "Any drawbacks or curses (can be empty string)",
    "flavor": "Short evocative description",
    "lore": "2-3 sentences about the item's history",
    "stats": {{"price": "gp value", "usage": "worn, held, etc", "craft_requirements": "if any"}}
}}

TASK 2: After providing the JSON, generate an image of this item using the image generation tool.
The image should show a detailed art of a {item_description} with {theme_str} magical properties.
Style: {theme_style}, professional TTRPG item art, dramatic lighting, dark atmospheric background.

Provide the JSON first, then generate the image."""
            else:
                text_prompt = f"""You are creating a unique D&D 5e (SRD-compatible) magic item.

Item Type: {item_description}
Rarity: {rarity}
Themes: {theme_str}

{theme_context}
STYLE DIRECTIVE: The item's name, appearance, and lore should match the genre theme above.
IMPORTANT: This MUST be a {item_description}. Do not change the item type.

TASK 1: Generate the item stats as JSON with these fields:
{{
    "name": "Creative {item_description} name",
    "attunement": true/false,
    "effects": "Detailed mechanical effects using D&D 5e rules",
    "drawbacks": "Any drawbacks or curses (can be empty string)",
    "flavor": "Short evocative description",
    "lore": "2-3 sentences about the item's history",
    "stats": {{"damage": "if weapon", "ac_bonus": "if armor", "charges": "if applicable", "properties": []}}
}}

TASK 2: After providing the JSON, generate an image of this item using the image generation tool.
The image should show a detailed art of a {item_description} with {theme_str} magical properties.
Style: {theme_style}, professional TTRPG item art, dramatic lighting, dark atmospheric background.

Provide the JSON first, then generate the image."""

            print(f"[AI] Generating item with unified Responses API (1 call for stats + image)...")
            
            # Check if Responses API is available in the SDK
            if not hasattr(self.client, 'responses'):
                print("[INFO] Responses API not available in SDK, using fallback...")
                raise AttributeError("Responses API not available")
            
            response = self.client.responses.create(
                model="gpt-4o",
                input=text_prompt,
                tools=[{"type": "image_generation"}]
            )
            
            item_data = None
            image_path = None
            
            for output in response.output:
                if output.type == "message":
                    for content in output.content:
                        if hasattr(content, 'text'):
                            parsed = robust_json_parse(content.text, "item stats")
                            if parsed:
                                item_data = parsed
                
                elif output.type == "image_generation_call":
                    if out_dir and hasattr(output, 'result') and output.result:
                        try:
                            image_bytes = base64.b64decode(output.result)
                            
                            safe_name = "item"
                            if item_data and item_data.get("name"):
                                safe_name = "".join(c if c.isalnum() or c in "-_" else "_" for c in item_data["name"].lower())[:30]
                            
                            unique_suffix = unique_id if unique_id else uuid.uuid4().hex[:8]
                            p = Path(out_dir) / f"item_{safe_name}_{unique_suffix}.png"
                            p.parent.mkdir(parents=True, exist_ok=True)
                            
                            with open(p, "wb") as f:
                                f.write(image_bytes)
                            
                            image_path = str(p)
                            print(f"[AI] Item image saved to: {image_path}")
                        except Exception as img_err:
                            print(f"[WARN] Failed to save item image: {img_err}")
            
            if item_data:
                item_data["image_path"] = image_path
                item_data["image_prompt"] = f"{item_type} with {theme_str} magical properties"
                print(f"[AI] Generated item: {item_data.get('name', 'Unknown')} (unified call)")
                gc.collect()
                return item_data
            else:
                print("[WARN] No item data parsed, using fallback")
                fallback = self._fallback_generate_item(system, item_type, rarity, theme_tags, genre_theme)
                fallback["image_path"] = image_path
                gc.collect()
                return fallback
                
        except Exception as e:
            print(f"[ERROR] Unified item generation failed: {e}")
            print("[INFO] Falling back to separate calls...")
            item_data = self.generate_item(system, item_type, rarity, theme_tags, genre_theme)
            if out_dir:
                image_path = self.generate_item_image(
                    item_data.get("name", "Unknown Item"),
                    item_type,
                    item_data.get("image_prompt", f"Fantasy {item_type}"),
                    out_dir,
                    unique_id
                )
                item_data["image_path"] = image_path
            gc.collect()
            return item_data

    def unified_creature_with_image(self, img_path: str, out_dir: str, mode: str = "monster", 
                                     alignment: float = 0.5, system: str = "DND_5E", 
                                     role: str = "beast", cr_value: float = 1.0,
                                     is_premium: bool = False, unique_id: str = None,
                                     genre_theme: str = "fantasy") -> dict:
        """
        COST-OPTIMIZED: Analyze photo AND generate creature portrait in a SINGLE API call.
        Uses Responses API with image input and image_generation tool.
        Reduces from 2 API calls to 1 (50% cost savings).
        
        Args:
            img_path: Path to the source photo
            out_dir: Directory to save generated portrait
            mode: monster|companion|familiar
            alignment: 0.0 (evil) to 1.0 (wholesome)
            system: DND_5E or PF2E
            role: beast or boss
            cr_value: Challenge Rating / Level
            is_premium: Premium tier for higher quality
            unique_id: Unique identifier for filename
            genre_theme: Genre theme for flavor (fantasy, cyberpunk, horror-gothic, etc.)
        
        Returns:
            Dict with traits, stat_block, AND portrait_path
        """
        from app.utils.statgen import base_stat_block
        
        if not self.use_openai:
            # Ensure file exists for fallback path
            img_path = self._ensure_file_exists(img_path)
            fallback_analysis = self._fallback_analyze_image(img_path)
            fallback_stats = base_stat_block(tags=fallback_analysis.get("tags", []), mode=mode, alignment=alignment)
            p = Path(out_dir) / f"{safe_basename(img_path)}_{unique_id or uuid.uuid4().hex[:8]}_portrait.png"
            p.parent.mkdir(parents=True, exist_ok=True)
            processed = None
            try:
                # Use with block for source file, then copy for processing
                with Image.open(img_path) as src:
                    transposed = ImageOps.exif_transpose(src) or src
                    processed = transposed.copy()
                processed.save(str(p), 'PNG')
            finally:
                cleanup_memory(processed)
            return {
                "traits": "A mysterious creature with unknown origins",
                "stat_block": fallback_stats,
                "portrait_path": str(p)
            }
        
        try:
            base64_image = self._encode_image(img_path)
            alignment_desc = "evil" if alignment < 0.3 else "neutral" if alignment < 0.7 else "wholesome and cute"
            
            # Get theme context and style
            theme_context = get_theme_prompt_context(genre_theme)
            theme_style = get_theme_image_style(genre_theme)
            
            if mode == "monster":
                mode_desc = "monster (like hydra, manticore, beholder, owlbear)"
                kind_examples = "Monstrosity, Dragon, Aberration, Giant"
                transform_desc = "Transform into a large threatening creature with monstrous body (scales, horns, fangs, claws)"
            elif mode == "companion":
                mode_desc = "humanoid character (like warrior, rogue, mage, ranger)"
                kind_examples = "Humanoid (human), Humanoid (elf), Humanoid (dwarf)"
                transform_desc = "Create a fantasy portrait of THE SAME PERSON from the photo. PRESERVE their exact face shape, nose, lips, jawline, eye placement, skin tone, freckles, hair color, expression, and head angle. Keep age and gender the same. Dress them in heroic fantasy attire (ranger, mage, or warrior clothing). Do NOT obscure the face"
            else:
                mode_desc = "small animal familiar (like cat, owl, raven, fox)"
                kind_examples = "Beast, Fey (tiny), Celestial (tiny)"
                transform_desc = "Transform into a SMALL cute animal companion (cat/owl/fox sized, adorable)"
            
            if role == "boss":
                role_desc = "BOSS VERSION with higher HP, more dangerous abilities, legendary actions"
            else:
                role_desc = "STANDARD VERSION with typical stats for this CR/Level"
            
            cr_display = cr_value if cr_value >= 1 else f"{int(cr_value * 8)}/8" if cr_value > 0 else "0"
            system_name = "Pathfinder 2e" if system == "PF2E" else "D&D 5e (SRD)"
            
            prompt = f"""Analyze this photo and create a complete {system_name} creature.

Mode: {mode_desc}
Alignment: {alignment_desc}
Role: {role_desc}
{"Level" if system == "PF2E" else "Challenge Rating"}: {cr_display}

{theme_context}
STYLE DIRECTIVE: The creature's name, appearance, abilities, and lore should match the genre theme above.

TASK 1: Provide a JSON response with:
{{
    "traits": "2-3 sentence visual/roleplay description preserving distinctive features from the photo",
    "stat_block": {{
        "name": "Creature Name",
        "kind": "{kind_examples}",
        "cr": {cr_value},
        "ac": <armor class>,
        "hp": <hit points>,
        "hp_dice": "<dice formula or empty for PF2e>",
        "speed": "<movement speeds>",
        "str": <score>, "dex": <score>, "con": <score>, "int": <score>, "wis": <score>, "cha": <score>,
        "skills": "<skill bonuses>",
        "senses": "<creature senses>",
        "resistances": "<resistances/immunities>",
        "features": "<special traits>",
        "actions": "<actions with mechanics>",
        "attacks": "<primary attacks>",
        "spells": "<spellcasting or empty>",
        "bonus_actions": "<bonus actions or empty>",
        "legendary_actions": "<legendary actions if applicable>",
        "legendary_resistance": "<legendary resistance if applicable>",
        "lore": "2-3 sentence backstory"
    }}
}}

TASK 2: After providing the JSON, generate a portrait image using the image generation tool.
{transform_desc} while preserving the subject's distinctive colors, markings, and features.
The creature has a {alignment_desc} personality - convey this through facial expression and body language, NOT through darkness.
Style: {theme_style}, WELL-LIT with dramatic highlights, detailed, professional TTRPG illustration.
IMPORTANT: The creature must be clearly visible and recognizable. Use bright accent lighting even for evil creatures.

Provide the JSON first, then generate the portrait image."""

            print(f"[AI] Generating creature with unified Responses API (1 call for stats + portrait)...")
            
            # Check if Responses API is available in the SDK
            if not hasattr(self.client, 'responses'):
                print("[INFO] Responses API not available in SDK, using fallback...")
                raise AttributeError("Responses API not available")
            
            response = self.client.responses.create(
                model="gpt-4o",
                input=[
                    {
                        "role": "user",
                        "content": [
                            {"type": "input_text", "text": prompt},
                            {"type": "input_image", "image_url": f"data:image/jpeg;base64,{base64_image}"}
                        ]
                    }
                ],
                tools=[{"type": "image_generation"}]
            )
            
            result_data = None
            portrait_path = None
            
            for output in response.output:
                if output.type == "message":
                    for content in output.content:
                        if hasattr(content, 'text'):
                            parsed = robust_json_parse(content.text, "creature stats")
                            if parsed:
                                result_data = parsed
                
                elif output.type == "image_generation_call":
                    if hasattr(output, 'result') and output.result:
                        img = None
                        try:
                            image_bytes = base64.b64decode(output.result)
                            
                            unique_suffix = unique_id if unique_id else uuid.uuid4().hex[:8]
                            p = Path(out_dir) / f"{safe_basename(img_path)}_{unique_suffix}_portrait.png"
                            p.parent.mkdir(parents=True, exist_ok=True)
                            
                            img = Image.open(__import__('io').BytesIO(image_bytes))
                            
                            output_size = settings.PREMIUM_OUTPUT_SIZE if is_premium else settings.FREE_OUTPUT_SIZE
                            if img.size != (output_size, output_size):
                                img = img.resize((output_size, output_size), Image.Resampling.LANCZOS)
                            
                            img.save(str(p), 'PNG')
                            portrait_path = str(p)
                            print(f"[AI] Portrait saved to: {portrait_path}")
                        except Exception as img_err:
                            print(f"[WARN] Failed to save portrait: {img_err}")
                        finally:
                            cleanup_memory(img)
            
            if result_data:
                result_data["portrait_path"] = portrait_path
                print(f"[AI] Generated creature: {result_data.get('stat_block', {}).get('name', 'Unknown')} (unified call)")
                # Final memory cleanup
                gc.collect()
                return result_data
            else:
                print("[WARN] No creature data parsed, falling back to separate calls")
                gc.collect()
                return self._fallback_creature_generation(img_path, out_dir, mode, alignment, system, role, cr_value, is_premium, unique_id)
                
        except Exception as e:
            print(f"[ERROR] Unified creature generation failed: {e}")
            print("[INFO] Falling back to separate calls...")
            gc.collect()
            return self._fallback_creature_generation(img_path, out_dir, mode, alignment, system, role, cr_value, is_premium, unique_id)

    def _fallback_creature_generation(self, img_path: str, out_dir: str, mode: str, 
                                       alignment: float, system: str, role: str, 
                                       cr_value: float, is_premium: bool, unique_id: str) -> dict:
        """Fallback to original 2-call approach if Responses API fails."""
        analysis = self.unified_creature_analysis(img_path, mode, alignment, system, role, cr_value)
        
        portrait_path = self.transform_photo_to_creature(
            img_path, out_dir,
            image_prompt=analysis.get("image_prompt"),
            mode=mode, alignment=alignment,
            is_premium=is_premium, unique_id=unique_id
        )
        
        return {
            "traits": analysis.get("traits", "A mysterious creature"),
            "stat_block": analysis.get("stat_block", {}),
            "portrait_path": portrait_path
        }

    def summon_creature(self, creature_type: str, environment: str, out_dir: str,
                        mode: str = "monster", alignment: float = 0.5, 
                        system: str = "DND_5E", role: str = "beast", 
                        cr_value: float = 1.0, is_premium: bool = False, 
                        unique_id: str = None, genre_theme: str = "fantasy") -> dict:
        """
        Summoning Circle: Generate a random creature without a source photo.
        Uses AI to create both concept and portrait from scratch.
        
        Args:
            creature_type: Type of creature (dragon, undead, beast, random, etc.)
            environment: Environment/habitat (forest, dungeon, arctic, random, etc.)
            out_dir: Directory to save generated portrait
            mode: monster|companion|familiar
            alignment: 0.0 (evil) to 1.0 (wholesome)
            system: DND_5E, PF2E, etc.
            role: beast or boss
            cr_value: Challenge Rating / Level
            is_premium: Premium tier for higher quality
            unique_id: Unique identifier for filename
            genre_theme: Genre theme for flavor (fantasy, cyberpunk, horror-gothic, etc.)
            
        Returns:
            Dict with traits, stat_block, and portrait_path
        """
        from app.utils.statgen import base_stat_block
        
        if not self.use_openai:
            fallback_stats = base_stat_block(tags=[creature_type, environment], mode=mode, alignment=alignment)
            fallback_stats["name"] = f"Summoned {creature_type.capitalize()}"
            fallback_stats["kind"] = creature_type.capitalize() if creature_type != "random" else "Unknown"
            
            p = Path(out_dir) / f"summoned_{unique_id or uuid.uuid4().hex[:8]}_portrait.png"
            p.parent.mkdir(parents=True, exist_ok=True)
            
            img = Image.new('RGBA', (512, 512), (50, 50, 80, 255))
            img.save(str(p), 'PNG')
            
            return {
                "traits": f"A mysterious {creature_type} creature summoned from the {environment}",
                "stat_block": fallback_stats,
                "portrait_path": str(p)
            }
        
        try:
            type_desc = creature_type if creature_type != "random" else "any type of fantasy creature"
            env_desc = environment if environment != "random" else "a mysterious realm"
            alignment_desc = "evil and menacing" if alignment < 0.3 else "neutral" if alignment < 0.7 else "wholesome and friendly"
            
            if mode == "monster":
                mode_desc = "fearsome monster"
                kind_examples = "Monstrosity, Dragon, Aberration, Undead, Fiend"
            elif mode == "companion":
                mode_desc = "humanoid companion character"
                kind_examples = "Humanoid (various races)"
            else:
                mode_desc = "small magical familiar"
                kind_examples = "Beast, Fey (tiny), Celestial (tiny)"
            
            if role == "boss":
                role_desc = "BOSS VERSION with legendary actions and higher stats"
            else:
                role_desc = "standard encounter creature"
            
            cr_display = cr_value if cr_value >= 1 else f"{int(cr_value * 8)}/8" if cr_value > 0 else "0"
            system_name = get_system_display_name(system)
            stat_block_details = get_creature_stat_block_prompt(system, cr_value, role)
            
            # Get genre theme context
            theme_context = get_theme_prompt_context(genre_theme)
            image_style = get_theme_image_style(genre_theme)
            
            prompt = f"""Create a completely original {system_name} creature.

{theme_context}
STYLE DIRECTIVE: The creature's name, appearance, lore, and abilities should match the genre theme above.

SUMMONING PARAMETERS:
- Creature Type: {type_desc}
- Environment: {env_desc}
- Role: {mode_desc} ({role_desc})
- Alignment/Personality: {alignment_desc}
- {"Level" if system == "PF2E" else "Challenge Rating"}: {cr_display}

STAT BLOCK FORMAT:
{stat_block_details}

TASK 1: Generate a JSON response with a complete creature:
{{
    "traits": "2-3 sentence vivid description of the creature's appearance and personality",
    "stat_block": {{
        "name": "Creative unique name for this creature",
        "kind": "One of: {kind_examples}",
        "cr": {cr_value},
        "ac": <armor class>,
        "hp": <hit points>,
        "hp_dice": "<dice formula>",
        "speed": "<movement speeds>",
        "str": <score>, "dex": <score>, "con": <score>, "int": <score>, "wis": <score>, "cha": <score>,
        "skills": "<skill bonuses>",
        "senses": "<creature senses>",
        "resistances": "<resistances/immunities>",
        "features": "<special traits>",
        "actions": "<actions with mechanics>",
        "attacks": "<primary attacks>",
        "spells": "<spellcasting or empty>",
        "bonus_actions": "<bonus actions or empty>",
        "legendary_actions": "<legendary actions if applicable>",
        "legendary_resistance": "<legendary resistance if applicable>",
        "lore": "2-3 sentence backstory explaining the creature's origins and behavior"
    }},
    "image_prompt": "Detailed visual description for portrait generation"
}}

TASK 2: After providing the JSON, generate a portrait of this creature using the image generation tool.
Create a detailed illustration showing:
- The creature in its natural {env_desc} environment
- {alignment_desc} personality conveyed through expression and pose
- Dramatic lighting that highlights the creature's features
- Professional TTRPG illustration style
- IMPORTANT: Use this art style: {image_style}

Provide the JSON first, then generate the portrait image."""

            print(f"[SUMMONING] Generating {creature_type} from {environment} via Responses API...")
            
            if not hasattr(self.client, 'responses'):
                print("[INFO] Responses API not available, using fallback...")
                raise AttributeError("Responses API not available")
            
            response = self.client.responses.create(
                model="gpt-4o",
                input=[
                    {
                        "role": "user",
                        "content": [
                            {"type": "input_text", "text": prompt}
                        ]
                    }
                ],
                tools=[{"type": "image_generation"}]
            )
            
            result_data = None
            portrait_path = None
            
            for output in response.output:
                if output.type == "message":
                    for content in output.content:
                        if hasattr(content, 'text'):
                            parsed = robust_json_parse(content.text, "summoned creature")
                            if parsed:
                                result_data = parsed
                
                elif output.type == "image_generation_call":
                    if hasattr(output, 'result') and output.result:
                        img = None
                        try:
                            image_bytes = base64.b64decode(output.result)
                            
                            unique_suffix = unique_id if unique_id else uuid.uuid4().hex[:8]
                            p = Path(out_dir) / f"summoned_{unique_suffix}_portrait.png"
                            p.parent.mkdir(parents=True, exist_ok=True)
                            
                            img = Image.open(__import__('io').BytesIO(image_bytes))
                            
                            output_size = settings.PREMIUM_OUTPUT_SIZE if is_premium else settings.FREE_OUTPUT_SIZE
                            if img.size != (output_size, output_size):
                                img = img.resize((output_size, output_size), Image.Resampling.LANCZOS)
                            
                            img.save(str(p), 'PNG')
                            portrait_path = str(p)
                            print(f"[SUMMONING] Portrait saved to: {portrait_path}")
                        except Exception as img_err:
                            print(f"[WARN] Failed to save summoned portrait: {img_err}")
                        finally:
                            cleanup_memory(img)
            
            if result_data:
                result_data["portrait_path"] = portrait_path
                creature_name = result_data.get('stat_block', {}).get('name', 'Unknown')
                print(f"[SUMMONING] Created: {creature_name}")
                gc.collect()
                return result_data
            else:
                print("[WARN] No creature data parsed, using fallback")
                gc.collect()
                return self._fallback_summon(creature_type, environment, out_dir, mode, alignment, system, role, cr_value, is_premium, unique_id)
                
        except Exception as e:
            print(f"[ERROR] Summoning failed: {e}")
            gc.collect()
            return self._fallback_summon(creature_type, environment, out_dir, mode, alignment, system, role, cr_value, is_premium, unique_id)

    def _fallback_summon(self, creature_type: str, environment: str, out_dir: str,
                         mode: str, alignment: float, system: str, role: str,
                         cr_value: float, is_premium: bool, unique_id: str) -> dict:
        """Fallback for summoning when Responses API fails."""
        from app.utils.statgen import base_stat_block
        
        tags = [creature_type] if creature_type != "random" else ["mysterious"]
        if environment != "random":
            tags.append(environment)
        
        fallback_stats = base_stat_block(tags=tags, mode=mode, alignment=alignment)
        
        type_name = creature_type.capitalize() if creature_type != "random" else "Creature"
        env_name = environment.capitalize() if environment != "random" else "Unknown Realm"
        
        fallback_stats["name"] = f"{env_name} {type_name}"
        fallback_stats["kind"] = type_name
        
        try:
            image_prompt = f"Fantasy {mode} creature, {type_name} type, found in {env_name}, professional TTRPG illustration"
            
            unique_suffix = unique_id if unique_id else uuid.uuid4().hex[:8]
            
            if self.use_openai:
                response = self.client.images.generate(
                    model="gpt-image-1",
                    prompt=image_prompt,
                    n=1,
                    size="1024x1024",
                    quality="low" if not is_premium else "medium"
                )
                
                if response.data and response.data[0].b64_json:
                    img = None
                    try:
                        image_bytes = base64.b64decode(response.data[0].b64_json)
                        p = Path(out_dir) / f"summoned_{unique_suffix}_portrait.png"
                        p.parent.mkdir(parents=True, exist_ok=True)
                        
                        img = Image.open(__import__('io').BytesIO(image_bytes))
                        output_size = settings.PREMIUM_OUTPUT_SIZE if is_premium else settings.FREE_OUTPUT_SIZE
                        if img.size != (output_size, output_size):
                            img = img.resize((output_size, output_size), Image.Resampling.LANCZOS)
                        img.save(str(p), 'PNG')
                        
                        return {
                            "traits": f"A {type_name.lower()} creature summoned from the {env_name.lower()}",
                            "stat_block": fallback_stats,
                            "portrait_path": str(p)
                        }
                    finally:
                        cleanup_memory(img)
        except Exception as e:
            print(f"[WARN] Fallback image generation failed: {e}")
        
        p = Path(out_dir) / f"summoned_{unique_id or uuid.uuid4().hex[:8]}_portrait.png"
        p.parent.mkdir(parents=True, exist_ok=True)
        img = Image.new('RGBA', (512, 512), (50, 50, 80, 255))
        img.save(str(p), 'PNG')
        
        return {
            "traits": f"A mysterious {type_name.lower()} creature from the depths of {env_name.lower()}",
            "stat_block": fallback_stats,
            "portrait_path": str(p)
        }

    def generate_dungeon(self, system: str, party_level: int, party_size: int, 
                         size: str, theme: str, boss_creature_name: str = None,
                         genre_theme: str = "fantasy", room_count: int = None,
                         included_rooms: list = None, included_puzzles: list = None) -> dict:
        """
        Generate a complete dungeon with rooms, hazards, encounters, and adventure hooks.
        
        Args:
            system: DND_5E or PF2E
            party_level: Average party level (1-20)
            party_size: Number of party members (1-8)
            size: tiny, small, medium, large, huge, mega, epic, or custom
            theme: Cavern, Ruins, Forest, Infernal, Undead, Arcane, Underwater, etc.
            boss_creature_name: Optional name of a user's creature to include as boss
            genre_theme: Genre theme for flavor (fantasy, cyberpunk, horror-gothic, etc.)
            room_count: Custom room count (3-50), overrides size presets if provided
            included_rooms: List of room data dicts to include (name, description, etc.)
            included_puzzles: List of puzzle data dicts to include (title, challenge_text, etc.)
            
        Returns:
            Dict with name, description, rooms[], hooks[], difficulty_notes
        """
        if not self.use_openai:
            return self._fallback_dungeon(system, party_level, party_size, size, theme, genre_theme)
        
        # Expanded room count ranges for all sizes
        size_to_rooms = {
            "tiny": "3-4",
            "small": "5-7", 
            "medium": "8-12", 
            "large": "13-18",
            "huge": "19-25",
            "mega": "26-35",
            "epic": "36-50",
            "custom": str(room_count) if room_count else "8-12"
        }
        num_rooms = size_to_rooms.get(size, "8-12")
        
        # If custom room count provided, use exact number
        if room_count:
            num_rooms = str(room_count)
        
        system_name = get_system_display_name(system)
        level_term = "level"
        
        # Get STRICT genre enforcement (prevents cross-genre bleed)
        enforcement_prompt = get_dungeon_enforcement_prompt(genre_theme, theme)
        
        # Get content pool for examples
        content_pool = get_content_pool(genre_theme)
        
        boss_instruction = ""
        if boss_creature_name:
            boss_instruction = f"\nIMPORTANT: Include '{boss_creature_name}' as the boss/final encounter. Reference them by name in the final room."
        
        # Handle included content from previous generations
        included_content_instruction = ""
        num_included_rooms = 0
        num_included_puzzles = 0
        
        if included_rooms and len(included_rooms) > 0:
            num_included_rooms = len(included_rooms)
            # Build description of included rooms for the AI
            room_descriptions = []
            for i, room in enumerate(included_rooms):
                room_desc = f"  - \"{room.get('name', f'Room {i+1}')}\": {room.get('description', 'A mysterious room.')[:100]}"
                room_descriptions.append(room_desc)
            included_rooms_text = "\n".join(room_descriptions)
            
            included_content_instruction += f"""
PRE-SELECTED ROOMS ({num_included_rooms}): The user has selected the following existing rooms to include in this dungeon. Reference and incorporate these rooms naturally into the dungeon layout:
{included_rooms_text}

Generate {max(1, int(num_rooms) - num_included_rooms if num_rooms.isdigit() else int(num_rooms.split('-')[0]) - num_included_rooms)} additional NEW rooms to complete the dungeon. The pre-selected rooms will be merged into the final result."""
        
        if included_puzzles and len(included_puzzles) > 0:
            num_included_puzzles = len(included_puzzles)
            # Build description of included puzzles for the AI
            puzzle_descriptions = []
            for puzzle in included_puzzles:
                puzzle_desc = f"  - \"{puzzle.get('title', 'Unknown Puzzle')}\": {puzzle.get('challenge_text', puzzle.get('description', 'A challenging puzzle.'))[:100]}"
                puzzle_descriptions.append(puzzle_desc)
            included_puzzles_text = "\n".join(puzzle_descriptions)
            
            included_content_instruction += f"""
PRE-SELECTED PUZZLES ({num_included_puzzles}): The user has selected the following existing puzzles to include. Create rooms that can house these puzzles:
{included_puzzles_text}

Design puzzle rooms that naturally incorporate these challenges into the dungeon's narrative and layout."""
        
        prompt = f"""You are a TTRPG dungeon designer creating a {theme}-themed dungeon for {system_name}.

{enforcement_prompt}

PARTY INFO:
- Party size: {party_size} adventurers
- Party {level_term}: {party_level}
- System: {system_name}

DUNGEON REQUIREMENTS:
- Size: {size} ({num_rooms} rooms/areas)
- Biome/Type: {theme}
{boss_instruction}{included_content_instruction}

Generate a complete dungeon as JSON with this EXACT structure:
{{
    "name": "Evocative dungeon name matching the {content_pool.genre_id} genre",
    "description": "2-3 sentence overall description of the dungeon's atmosphere and history",
    "rooms": [
        {{
            "number": 1,
            "name": "Room Name (MUST fit {content_pool.genre_id} aesthetic)",
            "description": "Detailed description of the room (2-3 sentences)",
            "hazards": "Environmental hazards if any, or 'None'",
            "traps": "Trap details with DCs/damage if any, or 'None' (use {content_pool.tech_level})",
            "creatures": "Creatures/enemies from ALLOWED list with CR/level, or 'None'",
            "treasure": "Genre-appropriate loot ({', '.join(content_pool.treasure_types[:3])}), or 'None'",
            "difficulty": "easy|medium|hard|deadly"
        }}
    ],
    "hooks": [
        "Adventure hook 1 - why the party is here",
        "Adventure hook 2 - alternative motivation",
        "Adventure hook 3 - another option"
    ],
    "difficulty_notes": "Overall difficulty assessment and tips for the GM"
}}

CRITICAL REMINDERS:
- ALL creatures MUST be from the ALLOWED list in the enforcement block above
- NEVER use creatures from the FORBIDDEN list
- ALL room names, descriptions, and treasure MUST fit the {content_pool.genre_id} genre
- Weapons and traps should use: {content_pool.tech_level}

Create {num_rooms} distinct rooms with varied encounters. Include at least one trap, one environmental hazard, and escalating difficulty toward the final room. Ensure creatures and challenges are appropriate for {level_term} {party_level} {system_name} parties."""

        try:
            print(f"[AI] Generating {size} {theme} dungeon for {system_name} party level {party_level}...")
            response = self.client.chat.completions.create(
                model="gpt-4o",
                messages=[{"role": "user", "content": prompt}],
                temperature=0.8,
                max_tokens=4000
            )
            
            text = response.choices[0].message.content.strip()
            
            dungeon_data = robust_json_parse(text, "dungeon")
            if dungeon_data:
                # Merge pre-selected rooms into the generated dungeon
                if included_rooms and len(included_rooms) > 0:
                    existing_rooms = dungeon_data.get("rooms", [])
                    # Add pre-selected rooms at the beginning (after entrance)
                    merged_rooms = []
                    
                    # Take first room from AI as entrance
                    if existing_rooms:
                        merged_rooms.append(existing_rooms[0])
                    
                    # Insert pre-selected rooms
                    for i, room in enumerate(included_rooms):
                        merged_rooms.append({
                            "number": len(merged_rooms) + 1,
                            "name": room.get("name", f"Included Room {i+1}"),
                            "description": room.get("description", "A previously explored area."),
                            "hazards": room.get("hazards", "None"),
                            "traps": room.get("traps", "None"),
                            "creatures": room.get("creatures", "None"),
                            "treasure": room.get("treasure", "None"),
                            "difficulty": room.get("difficulty", "medium"),
                            "included_from_previous": True
                        })
                    
                    # Add remaining AI-generated rooms
                    for room in existing_rooms[1:]:
                        merged_rooms.append(room)
                    
                    # Renumber all rooms
                    for i, room in enumerate(merged_rooms):
                        room["number"] = i + 1
                    
                    dungeon_data["rooms"] = merged_rooms
                    print(f"[AI] Merged {len(included_rooms)} pre-selected rooms into dungeon")
                
                print(f"[AI] Generated dungeon: {dungeon_data.get('name', 'Unknown')} with {len(dungeon_data.get('rooms', []))} rooms")
                return dungeon_data
            else:
                raise ValueError("Failed to parse dungeon JSON")
            
        except Exception as e:
            print(f"[ERROR] Dungeon generation failed: {e}")
            return self._fallback_dungeon(system, party_level, party_size, size, theme, genre_theme)

    def _fallback_dungeon(self, system: str, party_level: int, party_size: int, 
                          size: str, theme: str, genre_theme: str = "fantasy") -> dict:
        """Fallback dungeon when AI is unavailable - now uses genre-appropriate content."""
        room_counts = {
            "tiny": 3, "small": 5, "medium": 10, "large": 15,
            "huge": 20, "mega": 30, "epic": 45, "custom": 10
        }
        num_rooms = room_counts.get(size, 10)
        
        # Use theme enforcement for genre-appropriate content
        content_pool = get_content_pool(genre_theme)
        environments = get_fallback_environments(genre_theme, 3)
        creatures = get_fallback_creatures(genre_theme, 5)
        treasures = get_fallback_treasures(genre_theme, 3)
        env_name = random.choice(environments) if environments else theme
        
        rooms = []
        for i in range(num_rooms):
            difficulty = "easy" if i < num_rooms // 3 else "medium" if i < 2 * num_rooms // 3 else "hard"
            if i == num_rooms - 1:
                difficulty = "deadly"
            
            # Use genre-appropriate creatures
            creature_entry = "None"
            if i % 2 != 0:
                creature = creatures[i % len(creatures)] if creatures else "hostile creature"
                creature_entry = f"CR {max(1, party_level - 2)} {creature}"
            
            # Use genre-appropriate treasure
            treasure_entry = "None"
            if i == num_rooms - 1:
                treasure = treasures[i % len(treasures)] if treasures else "valuable loot"
                treasure_entry = f"Hoard containing {treasure}"
            
            # Genre-appropriate hazards and traps
            hazard_types = {
                "fantasy": "Unstable floor sections",
                "cyberpunk": "Electrical conduit sparks",
                "space": "Depressurization warning",
                "horror": "Creeping dread",
                "post_apoc": "Radiation leak"
            }
            trap_types = {
                "fantasy": "Hidden pressure plate triggers dart volley (DC 14, 2d6 piercing)",
                "cyberpunk": "Security turret activates (DC 15, 3d6 energy damage)",
                "space": "Airlock override trap (DC 14, environmental hazard)",
                "horror": "Cursed rune triggers psychic assault (DC 13, 2d8 psychic)",
                "post_apoc": "Trip wire sets off explosive (DC 12, 3d6 fire damage)"
            }
            
            genre_key = content_pool.genre_id.replace("-", "_")
            hazard = hazard_types.get(genre_key, hazard_types["fantasy"])
            trap = trap_types.get(genre_key, trap_types["fantasy"])
            
            rooms.append({
                "number": i + 1,
                "name": f"{theme} Area {i + 1}",
                "description": f"A {content_pool.genre_id} themed area within the {env_name.lower()}.",
                "hazards": "None" if i % 3 != 0 else hazard,
                "traps": "None" if i % 4 != 1 else trap,
                "creatures": creature_entry,
                "treasure": treasure_entry,
                "difficulty": difficulty
            })
        
        return {
            "name": f"The {env_name}",
            "description": f"A {size} {theme.lower()}-themed lair ({content_pool.genre_id} setting) awaits those brave enough to enter.",
            "rooms": rooms,
            "hooks": [
                f"Someone needs you to recover something valuable from within.",
                f"Strange events have been linked to this {env_name.lower()}.",
                f"An old lead points to something important hidden here."
            ],
            "difficulty_notes": f"Designed for {party_size} adventurers of level {party_level}. Difficulty escalates toward the final chamber. Uses {content_pool.tech_level}."
        }

    def generate_dungeon_map(self, dungeon_name: str, theme: str, size: str, 
                              room_names: list, out_dir: str, unique_id: str = None,
                              genre_theme: str = "fantasy") -> str:
        """
        Generate a top-down dungeon map image.
        
        Args:
            dungeon_name: Name of the dungeon
            theme: Visual theme (Cavern, Ruins, etc.)
            size: small/medium/large
            room_names: List of room names to include
            out_dir: Directory to save the map
            unique_id: Unique identifier for filename
            genre_theme: Genre theme for image style (fantasy, cyberpunk, horror-gothic, etc.)
            
        Returns:
            Path to the saved map image
        """
        if not self.use_openai:
            return None
        
        room_count = len(room_names)
        room_list = ", ".join(room_names[:5])  # First 5 rooms for prompt
        if len(room_names) > 5:
            room_list += f", and {len(room_names) - 5} more areas"
        
        style_hints = {
            "Cavern": "natural cave formations, stalactites, underground pools, rough stone walls",
            "Ruins": "crumbling stone walls, fallen pillars, overgrown vegetation, ancient architecture",
            "Forest": "twisted roots, hollow trees, natural clearings, organic pathways",
            "Infernal": "lava rivers, obsidian walls, demonic symbols, hellish architecture",
            "Undead": "crypts, coffins, bone decorations, eerie mist, necromantic symbols",
            "Arcane": "magical circles, floating platforms, crystal formations, glowing runes",
            "Underwater": "coral structures, air pockets, submerged ruins, aquatic life"
        }
        
        theme_style = style_hints.get(theme, "mysterious dungeon architecture")
        
        # Get genre-specific image style
        image_style = get_theme_image_style(genre_theme)
        
        prompt = f"""Top-down dungeon map illustration. {dungeon_name}.

Style: Professional TTRPG battle map, grid-based layout, {theme.lower()} theme.
Features: {theme_style}
Layout: {room_count} connected rooms/chambers arranged naturally.
Rooms include: {room_list}

ART STYLE: {image_style}
Clean line art with muted colors, parchment texture background, clear room boundaries, decorative map elements. Professional tabletop RPG cartography style. Top-down orthographic view."""

        try:
            print(f"[AI] Generating map for {dungeon_name}...")
            response = self.client.images.generate(
                model="gpt-image-1",
                prompt=prompt,
                size="1024x1024",
                quality="high",
                n=1
            )
            
            image_data = response.data[0]
            
            if hasattr(image_data, 'b64_json') and image_data.b64_json:
                image_bytes = base64.b64decode(image_data.b64_json)
            elif hasattr(image_data, 'url') and image_data.url:
                import urllib.request
                with urllib.request.urlopen(image_data.url) as resp:
                    image_bytes = resp.read()
            else:
                print("[WARN] No image data in response")
                return None
            
            safe_name = "".join(c if c.isalnum() or c in "-_" else "_" for c in dungeon_name.lower())[:30]
            unique_suffix = unique_id if unique_id else uuid.uuid4().hex[:8]
            p = Path(out_dir) / f"dungeon_{safe_name}_{unique_suffix}_map.png"
            p.parent.mkdir(parents=True, exist_ok=True)
            
            with open(p, "wb") as f:
                f.write(image_bytes)
            
            print(f"[AI] Dungeon map saved to: {p}")
            return str(p)
            
        except Exception as e:
            print(f"[ERROR] Map generation failed: {e}")
            return None

    def generate_loot(self, system: str, tier: str, party_level: int, 
                      loot_type: str, theme: str, 
                      creature_name: str = None, dungeon_name: str = None,
                      genre_theme: str = "fantasy") -> dict:
        """
        Generate a loot bundle with coins, mundane items, and magic items.
        
        Args:
            system: DND_5E or PF2E
            tier: Minor, Standard, Major, Epic
            party_level: Average party level (1-20)
            loot_type: General Treasure, Boss Hoard, Dungeon Room Reward, Quest Reward
            theme: Fire, Frost, Undead, Fey, Celestial, Infernal, Arcane, Natural
            creature_name: Optional creature for context
            dungeon_name: Optional dungeon for context
            genre_theme: Genre theme for flavor (fantasy, cyberpunk, horror-gothic, etc.)
            
        Returns:
            Dict with name, contents, lore
        """
        if not self.use_openai:
            return self._fallback_loot(system, tier, party_level, loot_type, theme, genre_theme)
        
        system_name = get_system_display_name(system)
        
        # Get STRICT genre enforcement (prevents cross-genre bleed)
        enforcement_prompt = get_enforcement_prompt(genre_theme)
        content_pool = get_content_pool(genre_theme)
        
        context = ""
        if creature_name:
            context += f"\nThis treasure is associated with a creature called '{creature_name}'."
        if dungeon_name:
            context += f"\nThis treasure is found in a location called '{dungeon_name}'."
        
        category = get_system_category(system)
        if category == "narrative":
            coins_format = '"value": "Narrative treasure value description (e.g., \'A small fortune\', \'Modest reward\')"'
            item_format = '"notable_items": [{"name": "...", "description": "Narrative description of the item and its significance"}]'
        elif system == "PF2":
            coins_format = '"currency": {"gold": <gp>, "silver": <sp>, "copper": <cp>}'
            item_format = '"magic_items": [{"name": "...", "item_level": <1-20>, "traits": ["...", "..."], "effect": "Original mechanical effect"}]'
        elif system == "OSR_BASIC":
            coins_format = '"coins": {"gold": <gp>, "silver": <sp>, "copper": <cp>}'
            item_format = '"magic_items": [{"name": "...", "description": "Brief effect in classic OSR style"}]'
        else:  # d20 systems (5e, 3.5e, PF1E)
            coins_format = '"coins": {"copper": <cp>, "silver": <sp>, "electrum": <ep>, "gold": <gp>, "platinum": <pp>}'
            item_format = '"magic_items": [{"name": "...", "rarity": "Common/Uncommon/Rare/Very Rare/Legendary", "effect": "Original mechanical effect using SRD-compatible language"}]'
        
        prompt = f"""You are a TTRPG treasure designer creating a {tier} {loot_type} for {system_name}.

{enforcement_prompt}

PARTY INFO:
- Party level: {party_level}
- System: {system_name}

TREASURE REQUIREMENTS:
- Tier: {tier} (determines total value and magic item rarity)
- Type: {loot_type}
- Element/Power: {theme} (magic items should reflect this element)
{context}

Generate treasure as JSON with this EXACT structure:
{{
    "name": "Evocative name for this treasure hoard matching {content_pool.genre_id} genre",
    "contents": {{
        {coins_format},
        "mundane_items": [
            {{"name": "Genre-appropriate item name", "description": "Brief description", "value": "value"}}
        ],
        {item_format}
    }},
    "lore": "2-3 sentences about the origin or history of this treasure"
}}

IMPORTANT:
- All magic items must be ORIGINAL creations, not copied from official books
- ALL items MUST fit the {content_pool.genre_id} genre
- NEVER include fantasy items in sci-fi loot or vice versa
- Currency type: {', '.join(content_pool.treasure_types[:3])}
- Technology level: {content_pool.tech_level}
- Include 1-3 mundane items that fit the genre and theme
- Include 0-2 magic items based on tier (Minor: 0-1 common, Standard: 1 uncommon, Major: 1-2 rare, Epic: 1-2 very rare+)"""

        try:
            print(f"[AI] Generating {tier} {loot_type} for {system_name}...")
            response = self.client.chat.completions.create(
                model="gpt-4o",
                messages=[{"role": "user", "content": prompt}],
                temperature=0.8,
                max_tokens=2000
            )
            
            text = response.choices[0].message.content.strip()
            
            loot_data = robust_json_parse(text, "loot")
            if loot_data:
                print(f"[AI] Generated loot: {loot_data.get('name', 'Unknown')}")
                return loot_data
            else:
                raise ValueError("Failed to parse loot JSON")
            
        except Exception as e:
            print(f"[ERROR] Loot generation failed: {e}")
            return self._fallback_loot(system, tier, party_level, loot_type, theme, genre_theme)

    def _fallback_loot(self, system: str, tier: str, party_level: int,
                       loot_type: str, theme: str, genre_theme: str = "fantasy") -> dict:
        """Fallback loot when AI is unavailable - uses genre-appropriate content from enforcement pools."""
        tier_value_map = {"Minor": 100, "Standard": 500, "Major": 2500, "Epic": 10000}
        base_value = tier_value_map.get(tier, 500)
        category = get_system_category(system)
        
        # Use theme enforcement for STRICT genre-appropriate content
        content_pool = get_content_pool(genre_theme)
        treasures = get_fallback_treasures(genre_theme, 5)
        treasure_type = random.choice(treasures) if treasures else "valuable item"
        
        # Genre-specific currency naming
        currency_type = content_pool.treasure_types[0] if content_pool.treasure_types else "credits"
        tech_level = content_pool.tech_level
        
        # Genre-appropriate item names based on tech level
        if tech_level in ["futuristic", "high-tech", "advanced"]:
            mundane_item_name = random.choice(["Data Chip", "Salvaged Components", "Energy Cell", "Tech Parts", "Circuit Board"])
            special_item_name = random.choice(["Cybernetic Implant", "Plasma Device", "Neural Interface", "Energy Shield Generator"])
            item_effect = f"Grants advantage on {theme.lower()}-related tech checks"
        elif tech_level in ["industrial", "modern"]:
            mundane_item_name = random.choice(["Valuable Documents", "Electronic Device", "Ammunition", "Medical Supplies", "Equipment Parts"])
            special_item_name = random.choice(["Military-Grade Gear", "Specialized Equipment", "Advanced Tool Kit"])
            item_effect = f"Provides bonus to {theme.lower()}-related skill checks"
        else:  # medieval, low-tech, magical
            mundane_item_name = random.choice(["Ornate Jewelry", "Rare Herbs", "Precious Gems", "Antique Artifact", "Fine Cloth"])
            special_item_name = random.choice(["Enchanted Amulet", "Mystic Relic", "Blessed Charm", "Arcane Focus"])
            item_effect = f"Provides resistance to {theme.lower()}-related effects"
        
        if category == "narrative":
            tier_value = {"Minor": "A modest reward", "Standard": "A respectable haul", "Major": "A small fortune", "Epic": "A legendary treasure"}
            contents = {
                "value": tier_value.get(tier, "A respectable haul"),
                "notable_items": [
                    {"name": f"{theme} {special_item_name}", "description": f"A {tech_level} item imbued with {theme.lower()} properties."}
                ] if tier != "Minor" else []
            }
        else:
            # Use genre-appropriate currency
            contents = {
                "currency": {currency_type: base_value},
                "mundane_items": [
                    {"name": f"{mundane_item_name}", "description": f"A {tech_level} item with {theme.lower()} properties.", "value": str(base_value // 10)}
                ],
                "special_items": [
                    {"name": f"{special_item_name} of {theme}", "rarity": "Uncommon", 
                     "effect": item_effect}
                ] if tier != "Minor" else []
            }
        
        # Use theme flavor for genre-appropriate naming
        flavor = get_theme_flavor(genre_theme)
        prefix = random.choice(flavor.name_prefixes) if flavor else ""
        
        return {
            "name": f"{prefix}{treasure_type}".strip(),
            "contents": contents,
            "lore": f"This {tech_level} treasure contains items associated with {theme.lower()} power."
        }

    def generate_quest(self, system: str, scope: str, tone: str,
                       creature_name: str = None, dungeon_name: str = None, 
                       loot_name: str = None, genre_theme: str = "fantasy",
                       quest_type: str = None) -> dict:
        """
        Generate a quest with hook, objective, steps, and rewards.
        
        Args:
            system: DND_5E or PF2E
            scope: Minor (1 session), Standard (2-3 sessions), Major (multi-session arc)
            tone: Heroic, Grimdark, Whimsical, Horror, Mystery
            creature_name: Optional creature (boss/villain) for context
            dungeon_name: Optional dungeon (location) for context
            loot_name: Optional loot (reward) for context
            genre_theme: Genre theme for flavor (fantasy, cyberpunk, horror-gothic, etc.)
            quest_type: Specific quest type (Rescue, Retrieval, Exploration, Combat, etc.)
            
        Returns:
            Dict with title, hook, objective, steps, rewards
        """
        if not self.use_openai:
            return self._fallback_quest(system, scope, tone, genre_theme)
        
        system_name = get_system_display_name(system)
        
        # Get STRICT genre enforcement (prevents cross-genre bleed)
        enforcement_prompt = get_enforcement_prompt(genre_theme)
        content_pool = get_content_pool(genre_theme)
        
        scope_scenes = {"Minor": "2-3", "Standard": "4-6", "Major": "7-10"}
        num_scenes = scope_scenes.get(scope, "4-6")
        
        # Build quest type description
        quest_type_desc = ""
        if quest_type:
            quest_type_display = quest_type.replace("_", " ").title()
            quest_type_desc = f"\n- Quest Type: {quest_type_display} (the quest MUST follow this archetype)"
        
        context = ""
        if creature_name:
            context += f"\nFeature '{creature_name}' as the main antagonist/boss."
        if dungeon_name:
            context += f"\nSet key scenes in '{dungeon_name}'."
        if loot_name:
            context += f"\nInclude '{loot_name}' as a key reward or quest object."
        
        prompt = f"""You are a TTRPG quest designer creating a {scope} quest for {system_name}.

{enforcement_prompt}

CRITICAL: All quest content MUST match the {content_pool.genre_id} genre. NO cross-genre elements allowed.

QUEST REQUIREMENTS:
- Scope: {scope} ({scope_scenes.get(scope, "4-6")} key scenes)
- Tone: {tone}
- System: {system_name}{quest_type_desc}
{context}

Generate a quest as JSON with this EXACT structure:
{{
    "title": "Evocative quest title",
    "hook": "Why the party gets involved (1-2 sentences)",
    "objective": "The main goal of the quest",
    "steps": [
        {{
            "name": "Scene/Step name",
            "description": "What happens in this scene (2-3 sentences)",
            "challenges": "Key conflicts, obstacles, or skill challenges"
        }}
    ],
    "rewards": "Narrative description of quest rewards (experience, treasure, reputation, etc.)"
}}

IMPORTANT:
- Match the {tone} tone throughout (e.g., Grimdark = dark consequences, Whimsical = lighthearted humor)
- Create {num_scenes} distinct steps/scenes
- Include varied challenges: combat, social, exploration, puzzles
- Keep content system-neutral but flavored for {system_name}
- Do NOT include specific stat blocks or copyrighted content
- If a quest type is specified, the entire quest structure MUST follow that archetype

GENRE ENFORCEMENT REMINDERS:
- ALL antagonists/enemies MUST be from the ALLOWED list in the enforcement block
- NEVER use creatures from the FORBIDDEN list
- ALL locations MUST fit the {content_pool.genre_id} aesthetic
- Rewards MUST be genre-appropriate: {', '.join(content_pool.treasure_types[:3])}
- Technology references MUST match: {content_pool.tech_level}"""

        try:
            quest_type_log = f" ({quest_type})" if quest_type else ""
            print(f"[AI] Generating {scope} {tone} quest{quest_type_log} for {system_name}...")
            response = self.client.chat.completions.create(
                model="gpt-4o",
                messages=[{"role": "user", "content": prompt}],
                temperature=0.8,
                max_tokens=3000
            )
            
            text = response.choices[0].message.content.strip()
            
            quest_data = robust_json_parse(text, "quest")
            if quest_data:
                print(f"[AI] Generated quest: {quest_data.get('title', 'Unknown')} with {len(quest_data.get('steps', []))} steps")
                return quest_data
            else:
                raise ValueError("Failed to parse quest JSON")
            
        except Exception as e:
            print(f"[ERROR] Quest generation failed: {e}")
            return self._fallback_quest(system, scope, tone, genre_theme)

    def _fallback_quest(self, system: str, scope: str, tone: str, genre_theme: str = "fantasy") -> dict:
        """Fallback quest when AI is unavailable - now uses genre-appropriate content."""
        # Use theme enforcement for genre-appropriate content
        content_pool = get_content_pool(genre_theme)
        environments = get_fallback_environments(genre_theme, 3)
        creatures = get_fallback_creatures(genre_theme, 3)
        
        env_name = random.choice(environments) if environments else "mysterious location"
        antagonist = random.choice(creatures) if creatures else "hostile force"
        reward = random.choice(content_pool.treasure_types) if content_pool.treasure_types else "valuable reward"
        
        return {
            "title": f"The {tone} Journey ({content_pool.genre_id})".strip(),
            "hook": f"A contact approaches the party with an urgent request involving the {env_name}.",
            "objective": f"Complete the mission and stop the {antagonist} threat.",
            "steps": [
                {"name": "The Call", "description": "The party receives the quest hook and gathers information.", "challenges": "Social encounters, information gathering"},
                {"name": "The Journey", "description": f"Travel to the {env_name}, facing obstacles along the way.", "challenges": f"Travel hazards, encounters with {antagonist}"},
                {"name": "The Confrontation", "description": f"Face the main threat: a powerful {antagonist}.", "challenges": "Combat, boss encounter, moral dilemma"},
                {"name": "The Resolution", "description": "Wrap up the quest and collect rewards.", "challenges": "Loose ends, final decisions"}
            ],
            "rewards": f"{reward}, experience, and recognition for your efforts."
        }

    def generate_puzzle(self, puzzle_type: str, difficulty: str, theme: str,
                        creature_name: str = None, dungeon_name: str = None,
                        quest_title: str = None, system: str = "DND_5E",
                        genre_theme: str = "fantasy") -> dict:
        """
        Generate a puzzle with challenge, solution, hints, and consequences.
        
        Args:
            puzzle_type: Riddle, Logic Puzzle, Environmental Puzzle, Mechanism/Device, Symbol/Pattern, Social/Roleplay
            difficulty: Easy, Moderate, Hard, Deadly
            theme: Arcane, Nature, Undead, Celestial, Infernal, Mechanical, Ancient Ruins, Fey
            creature_name: Optional creature for context
            dungeon_name: Optional dungeon for context
            quest_title: Optional quest for context
            system: Game system for flavor (DND_5E, PF2E, etc.)
            genre_theme: Genre theme for flavor (fantasy, cyberpunk, horror-gothic, etc.)
            
        Returns:
            Dict with title, description, challenge_text, solution, hints, failure_consequences, success_outcome
        """
        if not self.use_openai:
            return self._fallback_puzzle(puzzle_type, difficulty, theme)
        
        system_name = get_system_display_name(system)
        theme_context = get_theme_prompt_context(genre_theme)
        
        context = ""
        if creature_name:
            context += f"\nThis puzzle is guarded by or related to '{creature_name}'."
        if dungeon_name:
            context += f"\nThis puzzle is located in '{dungeon_name}'."
        if quest_title:
            context += f"\nThis puzzle is part of the quest '{quest_title}'."
        
        hint_count = {"Easy": 2, "Moderate": 3, "Hard": 3, "Deadly": 4}
        num_hints = hint_count.get(difficulty, 3)
        
        prompt = f"""You are a TTRPG puzzle designer creating a {difficulty} {puzzle_type} with a {theme} theme for {system_name}.

{theme_context}
STYLE DIRECTIVE: The puzzle's setting, descriptions, and atmosphere should match the genre theme above.

PUZZLE REQUIREMENTS:
- Type: {puzzle_type}
- Difficulty: {difficulty}
- Theme: {theme}
{context}

Generate a puzzle as JSON with this EXACT structure:
{{
    "title": "Short evocative puzzle name",
    "description": "Setup and environment (2-3 sentences describing where/how the puzzle is encountered)",
    "challenge_text": "The actual puzzle content - for riddles include the riddle text, for mechanisms describe what the players see and can interact with, etc.",
    "solution": "Clear explanation of how the puzzle is solved",
    "hints": [
        "Hint 1 - subtle clue",
        "Hint 2 - more obvious clue",
        "Hint 3 - nearly gives it away"
    ],
    "failure_consequences": "What happens if the party fails or triggers the puzzle incorrectly",
    "success_outcome": "What happens when they solve it (door opens, treasure revealed, safe passage, etc.)"
}}

IMPORTANT:
- Make the puzzle solvable but appropriately challenging for {difficulty} difficulty
- Include exactly {num_hints} hints, escalating in helpfulness
- {puzzle_type} puzzles should have engaging, interactive elements
- Keep content system-neutral (mention that GMs may call for skill checks without specifying DCs)
- Make failure consequences proportional to difficulty ({difficulty} = {'minor setback' if difficulty == 'Easy' else 'significant danger' if difficulty == 'Hard' else 'potentially lethal' if difficulty == 'Deadly' else 'moderate challenge'})"""

        try:
            print(f"[AI] Generating {difficulty} {puzzle_type} puzzle with {theme} theme...")
            response = self.client.chat.completions.create(
                model="gpt-4o",
                messages=[{"role": "user", "content": prompt}],
                temperature=0.8,
                max_tokens=2000
            )
            
            text = response.choices[0].message.content.strip()
            
            puzzle_data = robust_json_parse(text, "puzzle")
            if puzzle_data:
                print(f"[AI] Generated puzzle: {puzzle_data.get('title', 'Unknown')}")
                return puzzle_data
            else:
                raise ValueError("Failed to parse puzzle JSON")
            
        except Exception as e:
            print(f"[ERROR] Puzzle generation failed: {e}")
            return self._fallback_puzzle(puzzle_type, difficulty, theme)

    def _fallback_puzzle(self, puzzle_type: str, difficulty: str, theme: str) -> dict:
        """Fallback puzzle when AI is unavailable."""
        return {
            "title": f"The {theme} {puzzle_type}",
            "description": f"A {difficulty.lower()} {puzzle_type.lower()} with {theme.lower()} elements stands before you.",
            "challenge_text": f"You encounter a mysterious {puzzle_type.lower()} that requires careful observation and clever thinking to solve.",
            "solution": "Observe the patterns, combine the clues, and apply logic to reveal the answer.",
            "hints": [
                "Look carefully at your surroundings for clues.",
                "The answer may be hidden in plain sight.",
                "Try combining elements in unexpected ways."
            ],
            "failure_consequences": "Triggering the puzzle incorrectly causes a minor hazard or alerts nearby creatures.",
            "success_outcome": "The puzzle mechanism clicks into place, revealing a hidden passage or treasure."
        }

    def generate_loot_image(self, loot_name: str, theme: str, tier: str, loot_type: str, 
                            out_dir: str, unique_id: str = None,
                            genre_theme: str = "fantasy") -> tuple:
        """
        Generate an image for a loot bundle/treasure hoard.
        
        Args:
            loot_name: Name of the loot bundle
            theme: Theme (Fire, Frost, Undead, etc.)
            tier: Tier level (Minor, Standard, Major, Epic)
            loot_type: Type (General Treasure, Boss Hoard, etc.)
            out_dir: Directory to save the image
            unique_id: Optional unique identifier for filename
            genre_theme: Genre theme for image style (fantasy, cyberpunk, horror-gothic, etc.)
        
        Returns:
            Tuple of (image_path, image_prompt) or (None, None) if generation fails
        """
        import requests
        
        if not self.use_openai:
            print("[AI] OpenAI not available, skipping loot image generation")
            return None, None
        
        try:
            tier_desc = {
                "Minor": "small pouch with a few coins and a minor trinket",
                "Standard": "modest treasure chest with gold coins and valuable items",
                "Major": "ornate treasure chest overflowing with gold, gems, and magical items",
                "Epic": "legendary treasure hoard with mountains of gold, rare gems, and powerful artifacts"
            }
            
            # Get genre-specific image style
            image_style = get_theme_image_style(genre_theme)
            
            image_prompt = f"""Treasure art: {tier_desc.get(tier, 'treasure chest with gold and items')}.

Theme: {theme} - the treasure should have {theme.lower()} magical elements, glowing with {theme.lower()} energy.
The treasure appears as a {loot_type.lower()}, artistically arranged to showcase its value.
ART STYLE: {image_style}
Professional TTRPG treasure art style, rich colors, high detail."""

            print(f"[AI] Generating loot image for: {loot_name}")
            
            response = self.client.images.generate(
                model="gpt-image-1",
                prompt=image_prompt,
                size="1024x1024",
                quality="medium",
                n=1
            )
            
            image_url = response.data[0].url if hasattr(response.data[0], 'url') else None
            image_b64 = response.data[0].b64_json if hasattr(response.data[0], 'b64_json') else None
            
            safe_name = "".join(c if c.isalnum() or c in "-_" else "_" for c in loot_name.lower())[:30]
            unique_suffix = unique_id if unique_id else uuid.uuid4().hex[:8]
            p = Path(out_dir) / f"loot_{safe_name}_{unique_suffix}.png"
            p.parent.mkdir(parents=True, exist_ok=True)
            
            if image_b64:
                image_data = base64.b64decode(image_b64)
                with open(p, "wb") as f:
                    f.write(image_data)
            elif image_url:
                img_response = requests.get(image_url, timeout=30)
                img_response.raise_for_status()
                with open(p, "wb") as f:
                    f.write(img_response.content)
            else:
                print("[ERROR] No image data returned from OpenAI")
                return None, None
            
            print(f"[AI] Loot image saved to: {p}")
            return str(p), image_prompt
            
        except Exception as e:
            print(f"[ERROR] Loot image generation failed: {e}")
            return None, None

    def generate_quest_image(self, quest_title: str, tone: str, scope: str,
                             out_dir: str, unique_id: str = None,
                             genre_theme: str = "fantasy") -> tuple:
        """
        Generate an image for a quest.
        
        Args:
            quest_title: Title of the quest
            tone: Tone (Heroic, Grimdark, Whimsical, Horror, Mystery)
            scope: Scope (Minor, Standard, Major)
            out_dir: Directory to save the image
            unique_id: Optional unique identifier for filename
            genre_theme: Genre theme for image style (fantasy, cyberpunk, horror-gothic, etc.)
        
        Returns:
            Tuple of (image_path, image_prompt) or (None, None) if generation fails
        """
        import requests
        
        if not self.use_openai:
            print("[AI] OpenAI not available, skipping quest image generation")
            return None, None
        
        try:
            tone_desc = {
                "Heroic": "brave heroes standing triumphant, golden light, inspiring atmosphere",
                "Grimdark": "dark ominous scene, shadowy figures, foreboding atmosphere, muted colors",
                "Whimsical": "colorful fantastical scene, playful magical creatures, bright cheerful lighting",
                "Horror": "terrifying dark scene, lurking danger, eerie fog, unsettling atmosphere",
                "Mystery": "mysterious foggy scene, hidden clues, dramatic shadows, intrigue"
            }
            
            scope_desc = {
                "Minor": "small adventure scene",
                "Standard": "epic adventure scene",
                "Major": "grand epic saga scene"
            }
            
            # Get genre-specific image style
            image_style = get_theme_image_style(genre_theme)
            
            image_prompt = f"""Quest illustration for "{quest_title}".

Tone: {tone} - {tone_desc.get(tone, 'dramatic fantasy scene')}.
Scale: {scope_desc.get(scope, 'adventure scene')}.
Show a key moment or iconic scene that captures the essence of the quest.
ART STYLE: {image_style}
Professional TTRPG adventure art, evocative storytelling through imagery."""

            print(f"[AI] Generating quest image for: {quest_title}")
            
            response = self.client.images.generate(
                model="gpt-image-1",
                prompt=image_prompt,
                size="1024x1024",
                quality="medium",
                n=1
            )
            
            image_url = response.data[0].url if hasattr(response.data[0], 'url') else None
            image_b64 = response.data[0].b64_json if hasattr(response.data[0], 'b64_json') else None
            
            safe_name = "".join(c if c.isalnum() or c in "-_" else "_" for c in quest_title.lower())[:30]
            unique_suffix = unique_id if unique_id else uuid.uuid4().hex[:8]
            p = Path(out_dir) / f"quest_{safe_name}_{unique_suffix}.png"
            p.parent.mkdir(parents=True, exist_ok=True)
            
            if image_b64:
                image_data = base64.b64decode(image_b64)
                with open(p, "wb") as f:
                    f.write(image_data)
            elif image_url:
                img_response = requests.get(image_url, timeout=30)
                img_response.raise_for_status()
                with open(p, "wb") as f:
                    f.write(img_response.content)
            else:
                print("[ERROR] No image data returned from OpenAI")
                return None, None
            
            print(f"[AI] Quest image saved to: {p}")
            return str(p), image_prompt
            
        except Exception as e:
            print(f"[ERROR] Quest image generation failed: {e}")
            return None, None

    def generate_puzzle_image(self, puzzle_title: str, puzzle_type: str, theme: str, difficulty: str,
                              out_dir: str, unique_id: str = None) -> tuple:
        """
        Generate an image for a puzzle.
        
        Args:
            puzzle_title: Title of the puzzle
            puzzle_type: Type (Riddle, Logic Puzzle, Environmental, etc.)
            theme: Theme (Arcane, Nature, Undead, etc.)
            difficulty: Difficulty level
            out_dir: Directory to save the image
            unique_id: Optional unique identifier for filename
        
        Returns:
            Tuple of (image_path, image_prompt) or (None, None) if generation fails
        """
        import requests
        
        if not self.use_openai:
            print("[AI] OpenAI not available, skipping puzzle image generation")
            return None, None
        
        try:
            type_desc = {
                "Riddle": "ancient stone tablet with mysterious inscriptions and symbols",
                "Logic Puzzle": "intricate mechanical device with gears, levers, and patterns",
                "Environmental Puzzle": "mysterious room with interactive magical elements",
                "Mechanism/Device": "complex ancient mechanism with moving parts and runes",
                "Symbol/Pattern": "arcane circle with glowing symbols and geometric patterns",
                "Social/Roleplay": "enigmatic figure or scene requiring interpretation"
            }
            
            theme_desc = {
                "Arcane": "magical glowing runes and arcane energy",
                "Nature": "living vines, natural elements, druidic symbols",
                "Undead": "skeletal motifs, ghostly energy, dark necromantic symbols",
                "Celestial": "divine light, angelic symbols, holy radiance",
                "Infernal": "hellfire, demonic runes, burning embers",
                "Mechanical": "clockwork, gears, bronze and copper mechanisms",
                "Ancient Ruins": "weathered stone, ancient civilizations, archaeological mystery",
                "Fey": "whimsical magical elements, fairy lights, otherworldly beauty"
            }
            
            image_prompt = f"""Fantasy puzzle illustration: {type_desc.get(puzzle_type, 'mysterious puzzle mechanism')}.

Theme: {theme} - incorporating {theme_desc.get(theme, 'magical elements')}.
Title: "{puzzle_title}"
Style: Detailed digital painting, mysterious atmosphere, dramatic lighting revealing puzzle elements.
The puzzle should appear challenging but solvable, with visible interactive elements.
Professional TTRPG puzzle art, intricate details that hint at the solution."""

            print(f"[AI] Generating puzzle image for: {puzzle_title}")
            
            response = self.client.images.generate(
                model="gpt-image-1",
                prompt=image_prompt,
                size="1024x1024",
                quality="medium",
                n=1
            )
            
            image_url = response.data[0].url if hasattr(response.data[0], 'url') else None
            image_b64 = response.data[0].b64_json if hasattr(response.data[0], 'b64_json') else None
            
            safe_name = "".join(c if c.isalnum() or c in "-_" else "_" for c in puzzle_title.lower())[:30]
            unique_suffix = unique_id if unique_id else uuid.uuid4().hex[:8]
            p = Path(out_dir) / f"puzzle_{safe_name}_{unique_suffix}.png"
            p.parent.mkdir(parents=True, exist_ok=True)
            
            if image_b64:
                image_data = base64.b64decode(image_b64)
                with open(p, "wb") as f:
                    f.write(image_data)
            elif image_url:
                img_response = requests.get(image_url, timeout=30)
                img_response.raise_for_status()
                with open(p, "wb") as f:
                    f.write(img_response.content)
            else:
                print("[ERROR] No image data returned from OpenAI")
                return None, None
            
            print(f"[AI] Puzzle image saved to: {p}")
            return str(p), image_prompt
            
        except Exception as e:
            print(f"[ERROR] Puzzle image generation failed: {e}")
            return None, None

    def generate_chaos_event(self, tone: str = "any", scope: str = "party", genre_theme: str = "fantasy") -> dict:
        """
        Generate a random story twist / chaos event for GMs.
        
        Args:
            tone: any, light, dark, weird, catastrophic
            scope: party, local, faction, world
            genre_theme: fantasy, sci-fi, horror, cyberpunk, etc.
            
        Returns:
            Dict with title, description, immediate_fallout, long_term_hooks
        """
        if not self.use_openai:
            return self._fallback_chaos_event(tone, scope)
        
        from app.game_config.themes import get_world_mode_context
        world_ctx = get_world_mode_context(genre_theme)
        
        tone_desc = {
            "any": "any tone (could be funny, serious, mysterious, or dramatic)",
            "light": "lighthearted and fun, possibly comedic but still impactful",
            "dark": "grim, serious, or ominous with darker implications",
            "weird": "surreal, strange, or otherworldly - the kind of event that makes players say 'wait, what?'",
            "catastrophic": "major disaster or crisis-level event with severe consequences"
        }
        
        scope_desc = {
            "party": "directly affects the player characters - something happens TO them or because of them",
            "local": "affects the local area (town, village, nearby region) - the party witnesses or gets involved",
            "faction": "involves political intrigue, faction conflict, or power struggles - alliances shift, betrayals occur",
            "world": "world-shaking event that has far-reaching consequences - wars begin, gods stir, planes collide"
        }
        
        prompt = f"""You are a creative TTRPG Game Master generating a random story twist / chaos event.

SETTING: {world_ctx['setting']}
Technology Level: {world_ctx['tech_level']}

PARAMETERS:
- Tone: {tone} - {tone_desc.get(tone, tone_desc['any'])}
- Scope: {scope} - {scope_desc.get(scope, scope_desc['party'])}

Generate an unexpected event, twist, complication, or miracle that fits the {genre_theme} genre and can shake up a campaign.
The event should be usable at the table in 1-2 minutes - give concrete, actionable content.

Return a JSON object with this EXACT structure:
{{
    "title": "Short, punchy title for the event (3-6 words)",
    "description": "2-3 sentences describing what happens. Be specific and dramatic. Include sensory details - what do the players see, hear, feel?",
    "immediate_fallout": "What happens right now as a result? Give the GM 2-3 immediate consequences or situations they need to address in the next few minutes of play.",
    "long_term_hooks": [
        "First story hook this creates - a specific follow-up adventure or complication",
        "Second hook - another direction this could go",
        "Third hook - a twist or revelation this event might lead to"
    ]
}}

IMPORTANT:
- Be creative and surprising - avoid cliches
- Make it actionable - the GM should be able to use this immediately
- The hooks should give specific adventure ideas, not vague suggestions
- Keep it system-agnostic (no specific DCs or rules)
- Match the requested tone and scope

Return ONLY valid JSON, no markdown or explanation."""

        try:
            print(f"[AI] Generating chaos event with tone={tone}, scope={scope}...")
            response = self.client.chat.completions.create(
                model="gpt-4o",
                messages=[{"role": "user", "content": prompt}],
                temperature=1.0,
                max_tokens=1000
            )
            
            text = response.choices[0].message.content.strip()
            
            if "```json" in text:
                json_str = text.split("```json")[1].split("```")[0].strip()
            elif "```" in text:
                json_str = text.split("```")[1].split("```")[0].strip()
            else:
                json_str = text
            
            result = json.loads(json_str)
            print(f"[AI] Chaos event generated: {result.get('title', 'Unknown')}")
            return result
            
        except json.JSONDecodeError as e:
            print(f"[ERROR] Failed to parse chaos event JSON: {e}")
            return self._fallback_chaos_event(tone, scope)
        except Exception as e:
            print(f"[ERROR] Chaos event generation failed: {e}")
            return self._fallback_chaos_event(tone, scope)
    
    def _fallback_chaos_event(self, tone: str, scope: str) -> dict:
        """Fallback chaos event when AI is not available."""
        import random
        
        fallback_events = [
            {
                "title": "The Sky Turns Red",
                "description": "Without warning, the sky shifts to a deep crimson. Birds fall silent, and animals grow restless. A distant horn sounds from nowhere.",
                "immediate_fallout": "Townsfolk panic. Religious figures claim it's an omen. The temperature drops noticeably.",
                "long_term_hooks": [
                    "An ancient prophecy speaks of 'the red dawn before the reckoning'",
                    "A cult has been waiting for this sign to begin their ritual",
                    "The phenomenon is localized - what's at the center?"
                ]
            },
            {
                "title": "A Stranger Knows Your Name",
                "description": "A hooded figure approaches the party and addresses each member by their full name, including names they've never shared. They leave a cryptic warning and vanish.",
                "immediate_fallout": "The figure cannot be found or tracked. They left behind a small token - a coin with each party member's face on it.",
                "long_term_hooks": [
                    "The stranger is a time traveler trying to prevent a future catastrophe",
                    "Someone has been scrying on the party for months",
                    "The 'stranger' is actually a future version of someone the party knows"
                ]
            },
            {
                "title": "The Dead Return... Briefly",
                "description": "For exactly one hour, the spirits of the recently deceased become visible throughout the region. They can speak, but cannot interact with the physical world.",
                "immediate_fallout": "Murder victims identify their killers. Lost loved ones share final words. Some spirits beg for help.",
                "long_term_hooks": [
                    "One spirit reveals the location of a hidden treasure - and its deadly guardian",
                    "A powerful figure's dark secrets are exposed by a vengeful ghost",
                    "The veil between worlds is thinning - this is just the beginning"
                ]
            }
        ]
        
        return random.choice(fallback_events)

    def generate_generator_image(self, generator_type: str, title: str, description: str, 
                                  genre_theme: str, out_dir: str, unique_id: str = None) -> str:
        """
        Unified image generation for all 9 advanced generator types.
        
        Args:
            generator_type: One of: npc_web, encounter_pack, town_hub, full_quest, 
                          creature_template, d100_table, faction, magic_shop, dungeon_room
            title: Title/name of the generated content
            description: Brief description for context
            genre_theme: Genre theme for styling (fantasy, cyberpunk, horror, etc.)
            out_dir: Directory to save the generated image
            unique_id: Optional unique identifier for filename
        
        Returns:
            Path to the generated image or None if generation fails
        """
        import uuid
        import requests
        
        if not self.use_openai:
            print(f"[AI] OpenAI not available, skipping {generator_type} image generation")
            return None
        
        theme_style = get_theme_image_style(genre_theme)
        
        image_prompts = {
            "npc_web": f"A dramatic group portrait showing interconnected characters in a {genre_theme} setting. Multiple figures with distinct personalities visible, some whispering secrets, others in conflict or alliance. {theme_style}. Professional TTRPG character art style.",
            
            "encounter_pack": f"An action scene showing adventurers facing challenges in a {genre_theme} environment. Combat, exploration, and social elements visible. Dynamic composition with dramatic lighting. {theme_style}. Professional RPG encounter illustration.",
            
            "town_hub": f"A panoramic view of a {genre_theme} settlement: {title}. {description[:100]}. Atmospheric establishing shot showing buildings, streets, and atmosphere. {theme_style}. Professional fantasy map/location art style.",
            
            "full_quest": f"An epic scene depicting a climactic moment from an adventure: {title}. Heroes facing dramatic challenges with high stakes visible. {theme_style}. Professional TTRPG adventure cover art style.",
            
            "creature_template": f"A detailed creature portrait showing a transformed/templated creature: {title}. {description[:100]}. Visible signs of supernatural alteration. {theme_style}. Professional monster manual art style.",
            
            "d100_table": f"A decorative header illustration for a random table themed around {title}. Mystical symbols, dice, and thematic elements for {genre_theme} setting. {theme_style}. Professional TTRPG supplement art style.",
            
            "faction": f"An emblematic scene representing a faction called {title}. {description[:100]}. Members, symbols, and headquarters visible. {theme_style}. Professional organization/faction art style.",
            
            "magic_shop": f"Interior view of a magical shop called {title} in a {genre_theme} setting. Shelves with mysterious items, magical lighting, unique atmosphere. {theme_style}. Professional RPG location art style.",
            
            "dungeon_room": f"A detailed room/location scene: {title}. {description[:100]}. Environmental hazards, secrets, and atmospheric details visible. {theme_style}. Professional dungeon/location art style."
        }
        
        base_prompt = image_prompts.get(generator_type, f"A {genre_theme} scene: {title}. {description[:100]}. {theme_style}")
        
        full_prompt = f"""{base_prompt}

Style: High-quality digital illustration, dramatic lighting, rich atmospheric details, centered composition on dark atmospheric background.
Professional TTRPG art suitable for game supplements and handouts."""

        try:
            print(f"[AI] Generating {generator_type} image for: {title}")
            
            response = self.client.images.generate(
                model="gpt-image-1",
                prompt=full_prompt,
                size="1024x1024",
                quality="medium",
                n=1
            )
            
            image_url = response.data[0].url if hasattr(response.data[0], 'url') else None
            image_b64 = response.data[0].b64_json if hasattr(response.data[0], 'b64_json') else None
            
            safe_name = "".join(c if c.isalnum() or c in "-_" else "_" for c in title.lower())[:30]
            unique_suffix = unique_id if unique_id else uuid.uuid4().hex[:8]
            p = Path(out_dir) / f"{generator_type}_{safe_name}_{unique_suffix}.png"
            p.parent.mkdir(parents=True, exist_ok=True)
            
            if image_b64:
                image_data = base64.b64decode(image_b64)
                with open(p, "wb") as f:
                    f.write(image_data)
            elif image_url:
                img_response = requests.get(image_url, timeout=30)
                img_response.raise_for_status()
                with open(p, "wb") as f:
                    f.write(img_response.content)
            else:
                print("[ERROR] No image data returned from OpenAI")
                return None
            
            print(f"[AI] {generator_type} image saved to: {p}")
            return str(p)
            
        except Exception as e:
            print(f"[ERROR] {generator_type} image generation failed: {e}")
            return None
