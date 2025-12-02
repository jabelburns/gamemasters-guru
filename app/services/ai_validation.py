"""
AI Details Validation Module
Provides robust validation for AI-generated content to ensure quality and consistency.
"""

import re
from typing import Dict, Any, Optional, List, TypedDict, Union

MAX_STRING_LENGTH = 600
MAX_ARRAY_ITEM_LENGTH = 100
MAX_ARRAY_SIZE = 5
TRUNCATION_SUFFIX = "..."

FIELD_MAX_LENGTHS: Dict[str, int] = {
    "role": 80,
    "personality": 150,
    "appearance": 150,
    "motivation": 120,
    "secret": 150,
    "voiceHint": 100,
    "hook": 150,
    "objective": 150,
    "complication": 120,
    "twist": 150,
    "situation": 150,
    "stakes": 120,
    "environment": 120,
    "foePlan": 120,
    "escalation": 120,
    "overview": 180,
    "origin": 120,
    "powers": 150,
    "history": 120,
    "quirk": 100,
    "behavior": 120,
    "habitat": 100,
    "tactics": 150,
    "weaknesses": 120,
    "roleplayHints": 120,
}


def clean_whitespace(text: str) -> str:
    """Remove excess whitespace and normalize the string."""
    if not text:
        return ""
    text = re.sub(r'\s+', ' ', text.strip())
    return text


def truncate_to_length(text: str, max_length: int) -> str:
    """Truncate text to max_length, trying to break at sentence boundaries."""
    if not text or len(text) <= max_length:
        return text
    
    truncated = text[:max_length - len(TRUNCATION_SUFFIX)]
    
    for sep in ['. ', '! ', '? ']:
        last_sep = truncated.rfind(sep)
        if last_sep > max_length * 0.5:
            return truncated[:last_sep + 1]
    
    last_space = truncated.rfind(' ')
    if last_space > max_length * 0.6:
        return truncated[:last_space] + TRUNCATION_SUFFIX
    
    return truncated + TRUNCATION_SUFFIX


def validate_string_field(value: Any, field_name: str) -> Optional[str]:
    """Validate and clean a string field."""
    if value is None:
        return None
    if not isinstance(value, str):
        return str(value) if value else None
    
    cleaned = clean_whitespace(value)
    if not cleaned:
        return None
    
    max_len = FIELD_MAX_LENGTHS.get(field_name, MAX_STRING_LENGTH)
    return truncate_to_length(cleaned, max_len)


def validate_array_field(value: Any, max_items: int = MAX_ARRAY_SIZE) -> Optional[List[str]]:
    """Validate and clean an array of strings."""
    if value is None:
        return None
    if not isinstance(value, list):
        return None
    
    result = []
    for item in value[:max_items]:
        if item is None:
            continue
        if not isinstance(item, str):
            item = str(item)
        cleaned = clean_whitespace(item)
        if cleaned:
            if len(cleaned) > MAX_ARRAY_ITEM_LENGTH:
                cleaned = truncate_to_length(cleaned, MAX_ARRAY_ITEM_LENGTH)
            result.append(cleaned)
    
    return result if result else None


def remove_fourth_wall_language(text: str) -> str:
    """Remove meta-commentary that breaks immersion."""
    if not text:
        return text
    
    fourth_wall_patterns = [
        r'\bthe players?\b',
        r'\bthe party\b',
        r'\bPCs?\b',
        r'\bthis (quest|NPC|encounter|location)\b',
        r'\byour campaign\b',
        r'\bthe GM\b',
        r'\bthe game master\b',
        r'\bthis adventure\b',
        r'\bfor (this|the) session\b',
    ]
    
    result = text
    for pattern in fourth_wall_patterns:
        result = re.sub(pattern, '', result, flags=re.IGNORECASE)
    
    result = clean_whitespace(result)
    return result


class AiNpcDetailsRequired(TypedDict):
    role: str
    personality: str
    appearance: str
    motivation: str

class AiNpcDetails(AiNpcDetailsRequired, total=False):
    secret: str
    relationships: List[str]
    voiceHint: str


def validate_ai_npc_details(data: Dict[str, Any]) -> Optional[AiNpcDetails]:
    """Validate and clean AiNpcDetails."""
    if not data or not isinstance(data, dict):
        return None
    
    result: Dict[str, Any] = {}
    
    role = validate_string_field(data.get('role'), 'role')
    if not role:
        return None
    result['role'] = role
    
    personality = validate_string_field(data.get('personality'), 'personality')
    if not personality:
        return None
    result['personality'] = personality
    
    appearance = validate_string_field(data.get('appearance'), 'appearance')
    if not appearance:
        return None
    result['appearance'] = appearance
    
    motivation = validate_string_field(data.get('motivation'), 'motivation')
    if not motivation:
        return None
    result['motivation'] = motivation
    
    secret = validate_string_field(data.get('secret'), 'secret')
    if secret:
        result['secret'] = secret
    
    relationships = validate_array_field(data.get('relationships'), max_items=4)
    if relationships:
        result['relationships'] = relationships
    
    voice_hint = validate_string_field(data.get('voiceHint'), 'voiceHint')
    if voice_hint:
        result['voiceHint'] = voice_hint
    
    return result  # type: ignore


class AiQuestDetailsRequired(TypedDict):
    hook: str
    objective: str

class AiQuestDetails(AiQuestDetailsRequired, total=False):
    complication: str
    twist: str
    rewards: List[str]
    followUps: List[str]


def validate_ai_quest_details(data: Dict[str, Any]) -> Optional[AiQuestDetails]:
    """Validate and clean AiQuestDetails."""
    if not data or not isinstance(data, dict):
        return None
    
    result: Dict[str, Any] = {}
    
    hook = validate_string_field(data.get('hook'), 'hook')
    if not hook:
        return None
    result['hook'] = hook
    
    objective = validate_string_field(data.get('objective'), 'objective')
    if not objective:
        return None
    result['objective'] = objective
    
    complication = validate_string_field(data.get('complication'), 'complication')
    if complication:
        result['complication'] = complication
    
    twist = validate_string_field(data.get('twist'), 'twist')
    if twist:
        result['twist'] = twist
    
    rewards = validate_array_field(data.get('rewards'), max_items=4)
    if rewards:
        result['rewards'] = rewards
    
    follow_ups = validate_array_field(data.get('followUps'), max_items=3)
    if follow_ups:
        result['followUps'] = follow_ups
    
    return result  # type: ignore


class AiEncounterDetailsRequired(TypedDict):
    situation: str
    stakes: str
    environment: str

class AiEncounterDetails(AiEncounterDetailsRequired, total=False):
    foePlan: str
    escalation: str
    nonCombatOptions: List[str]


def validate_ai_encounter_details(data: Dict[str, Any]) -> Optional[AiEncounterDetails]:
    """Validate and clean AiEncounterDetails."""
    if not data or not isinstance(data, dict):
        return None
    
    result: Dict[str, Any] = {}
    
    situation = validate_string_field(data.get('situation'), 'situation')
    if not situation:
        return None
    result['situation'] = situation
    
    stakes = validate_string_field(data.get('stakes'), 'stakes')
    if not stakes:
        return None
    result['stakes'] = stakes
    
    environment = validate_string_field(data.get('environment'), 'environment')
    if not environment:
        return None
    result['environment'] = environment
    
    foe_plan = validate_string_field(data.get('foePlan'), 'foePlan')
    if foe_plan:
        result['foePlan'] = foe_plan
    
    escalation = validate_string_field(data.get('escalation'), 'escalation')
    if escalation:
        result['escalation'] = escalation
    
    non_combat = validate_array_field(data.get('nonCombatOptions'), max_items=4)
    if non_combat:
        result['nonCombatOptions'] = non_combat
    
    return result  # type: ignore


class AiLocationDetailsRequired(TypedDict):
    overview: str
    sensoryDetails: List[str]
    notableFeatures: List[str]

class AiLocationDetails(AiLocationDetailsRequired, total=False):
    inhabitants: List[str]
    secrets: List[str]


def validate_ai_location_details(data: Dict[str, Any]) -> Optional[AiLocationDetails]:
    """Validate and clean AiLocationDetails."""
    if not data or not isinstance(data, dict):
        return None
    
    result: Dict[str, Any] = {}
    
    overview = validate_string_field(data.get('overview'), 'overview')
    if not overview:
        return None
    result['overview'] = overview
    
    sensory = validate_array_field(data.get('sensoryDetails'), max_items=4)
    if not sensory:
        return None
    result['sensoryDetails'] = sensory
    
    features = validate_array_field(data.get('notableFeatures'), max_items=5)
    if not features:
        return None
    result['notableFeatures'] = features
    
    inhabitants = validate_array_field(data.get('inhabitants'), max_items=3)
    if inhabitants:
        result['inhabitants'] = inhabitants
    
    secrets = validate_array_field(data.get('secrets'), max_items=3)
    if secrets:
        result['secrets'] = secrets
    
    return result  # type: ignore


class AiItemDetailsRequired(TypedDict):
    origin: str
    appearance: str
    powers: str

class AiItemDetails(AiItemDetailsRequired, total=False):
    history: str
    quirk: str
    rumors: List[str]


def validate_ai_item_details(data: Dict[str, Any]) -> Optional[AiItemDetails]:
    """Validate and clean AiItemDetails."""
    if not data or not isinstance(data, dict):
        return None
    
    result: Dict[str, Any] = {}
    
    origin = validate_string_field(data.get('origin'), 'origin')
    if not origin:
        return None
    result['origin'] = origin
    
    appearance = validate_string_field(data.get('appearance'), 'appearance')
    if not appearance:
        return None
    result['appearance'] = appearance
    
    powers = validate_string_field(data.get('powers'), 'powers')
    if not powers:
        return None
    result['powers'] = powers
    
    history = validate_string_field(data.get('history'), 'history')
    if history:
        result['history'] = history
    
    quirk = validate_string_field(data.get('quirk'), 'quirk')
    if quirk:
        result['quirk'] = quirk
    
    rumors = validate_array_field(data.get('rumors'), max_items=3)
    if rumors:
        result['rumors'] = rumors
    
    return result  # type: ignore


class AiCreatureDetailsRequired(TypedDict):
    behavior: str
    habitat: str
    tactics: str

class AiCreatureDetails(AiCreatureDetailsRequired, total=False):
    weaknesses: str
    legends: List[str]
    roleplayHints: str


def validate_ai_creature_details(data: Dict[str, Any]) -> Optional[AiCreatureDetails]:
    """Validate and clean AiCreatureDetails."""
    if not data or not isinstance(data, dict):
        return None
    
    result: Dict[str, Any] = {}
    
    behavior = validate_string_field(data.get('behavior'), 'behavior')
    if not behavior:
        return None
    result['behavior'] = behavior
    
    habitat = validate_string_field(data.get('habitat'), 'habitat')
    if not habitat:
        return None
    result['habitat'] = habitat
    
    tactics = validate_string_field(data.get('tactics'), 'tactics')
    if not tactics:
        return None
    result['tactics'] = tactics
    
    weaknesses = validate_string_field(data.get('weaknesses'), 'weaknesses')
    if weaknesses:
        result['weaknesses'] = weaknesses
    
    legends = validate_array_field(data.get('legends'), max_items=3)
    if legends:
        result['legends'] = legends
    
    roleplay_hints = validate_string_field(data.get('roleplayHints'), 'roleplayHints')
    if roleplay_hints:
        result['roleplayHints'] = roleplay_hints
    
    return result  # type: ignore


VALIDATORS = {
    "npc": validate_ai_npc_details,
    "quest": validate_ai_quest_details,
    "encounter": validate_ai_encounter_details,
    "location": validate_ai_location_details,
    "item": validate_ai_item_details,
    "creature": validate_ai_creature_details,
}


def validate_ai_details(content_type: str, data: Dict[str, Any]) -> Optional[Dict[str, Any]]:
    """
    Validate AI details based on content type.
    Returns validated and cleaned data, or None if validation fails.
    """
    validator = VALIDATORS.get(content_type.lower())
    if not validator:
        return None
    return validator(data)


def parse_ai_response(content: Optional[str]) -> Optional[Dict[str, Any]]:
    """
    Safely parse AI response JSON, handling common issues.
    Returns parsed dict or None if parsing fails.
    """
    import json
    
    if not content:
        return None
    
    content = content.strip()
    
    if content.startswith('```json'):
        content = content[7:]
    elif content.startswith('```'):
        content = content[3:]
    if content.endswith('```'):
        content = content[:-3]
    content = content.strip()
    
    try:
        return json.loads(content)
    except json.JSONDecodeError:
        pass
    
    json_match = re.search(r'\{[^{}]*\}', content, re.DOTALL)
    if json_match:
        try:
            return json.loads(json_match.group())
        except json.JSONDecodeError:
            pass
    
    return None
