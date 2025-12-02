"""
AI Enrichment Service
Provides context-aware AI enrichment for generated content using campaign and world context.
IMPORTANT: AI enrichment ONLY fills ai*Details fields - it NEVER modifies core generator data.
"""

import os
import json
import logging
from typing import Optional, Dict, Any, List
from dataclasses import dataclass
from datetime import datetime

from app.services.ai_validation import (
    validate_ai_details,
    parse_ai_response,
    clean_whitespace,
    truncate_to_length
)

logger = logging.getLogger(__name__)

DEV_MODE = os.getenv("ENVIRONMENT", "development") == "development"

MAX_PROMPT_TOKENS = 3000
AVG_CHARS_PER_TOKEN = 4
MAX_PROMPT_CHARS = MAX_PROMPT_TOKENS * AVG_CHARS_PER_TOKEN


def log_debug(message: str, **kwargs):
    """Log debug info in dev mode only."""
    if DEV_MODE:
        extra = " ".join(f"{k}={v}" for k, v in kwargs.items())
        logger.debug(f"[AI Enrich] {message} {extra}")


def log_warn(message: str, **kwargs):
    """Log warnings."""
    extra = " ".join(f"{k}={v}" for k, v in kwargs.items())
    logger.warning(f"[AI Enrich] {message} {extra}")


def check_prompt_length(prompt: str, content_type: str) -> str:
    """Check prompt length and truncate if over budget."""
    if len(prompt) > MAX_PROMPT_CHARS:
        log_warn("Prompt exceeded max length, truncating", 
                 content_type=content_type,
                 original_len=len(prompt),
                 max_len=MAX_PROMPT_CHARS)
        return prompt[:MAX_PROMPT_CHARS - 100] + "\n[Context truncated for token limit]"
    return prompt

CONTENT_SAFETY_PROMPT = """
CRITICAL CONTENT RULES - YOU MUST FOLLOW THESE:
1. Do NOT use any names or terms from published RPGs, books, movies, TV, comics, or video games.
2. Do NOT use real-world trademarks, copyrighted factions, planets, or organizations.
3. All text must be ORIGINAL, GENERIC fantasy/sci-fi/horror content.
4. No explicit adult content, hate speech, or slurs.
5. Keep content PG-13 adventure/horror/fantasy tone.
6. Avoid any recognizable IP terms (no "Cthulhu", "Hogwarts", "Jedi", etc.).
7. Use 3rd-person descriptive style - NO meta-commentary about "the players" or "this NPC".
"""

TABLE_READY_INSTRUCTIONS = """
LENGTH CONSTRAINTS (CRITICAL - strictly enforce these):
- All string fields: MAX 1-2 sentences (under 150 characters preferred)
- Array items: MAX 10 words each
- Keep content CONCISE and TABLE-READY for quick GM reference
- NO paragraphs, NO walls of text
- Use active voice and direct language
- Avoid redundant words like "very", "extremely", "quite"
"""

NO_CORE_OVERRIDE_INSTRUCTIONS = """
CRITICAL RULE - NEVER CHANGE THESE CORE FIELDS:
- You are ONLY generating ADDITIONAL details (ai*Details).
- Do NOT repeat, restate, or contradict the existing name, summary, description, or stats.
- Your output should COMPLEMENT, not replace, the base content.
- Focus on actionable details a GM can use at the table.
"""

AI_NPC_SCHEMA = """{
  "role": "string (max 80 chars) - their social/story role",
  "personality": "string (max 150 chars) - ONE sentence personality",
  "appearance": "string (max 150 chars) - ONE sentence physical description",
  "motivation": "string (max 120 chars) - what drives them NOW",
  "secret": "string (max 150 chars, optional) - hidden twist or hidden agenda",
  "relationships": ["array of 2-4 short strings - key connections"],
  "voiceHint": "string (max 100 chars, optional) - how to portray them"
}"""

AI_QUEST_SCHEMA = """{
  "hook": "string (max 150 chars) - why PCs get involved",
  "objective": "string (max 150 chars) - what success looks like",
  "complication": "string (max 120 chars, optional) - what might go wrong",
  "twist": "string (max 150 chars, optional) - surprise reveal",
  "rewards": ["array of 2-4 short strings - tangible rewards"],
  "followUps": ["array of 2-3 short strings - future consequences"]
}"""

AI_ENCOUNTER_SCHEMA = """{
  "situation": "string (max 150 chars) - what's happening as PCs arrive",
  "stakes": "string (max 120 chars) - why it matters",
  "environment": "string (max 120 chars) - terrain, conditions",
  "foePlan": "string (max 120 chars, optional) - enemy goal",
  "escalation": "string (max 120 chars, optional) - how it gets worse",
  "nonCombatOptions": ["array of 2-4 short strings - non-combat solutions"]
}"""

AI_LOCATION_SCHEMA = """{
  "overview": "string (max 180 chars) - 1-2 sentence summary",
  "sensoryDetails": ["array of 3-4 short strings - sights, sounds, smells"],
  "notableFeatures": ["array of 3-5 short strings - interesting things"],
  "inhabitants": ["array of 2-3 short strings (optional) - who's here"],
  "secrets": ["array of 2-3 short strings (optional) - hidden things"]
}"""

AI_ITEM_SCHEMA = """{
  "origin": "string (max 120 chars) - where it came from",
  "appearance": "string (max 120 chars) - visual description",
  "powers": "string (max 150 chars) - what it does",
  "history": "string (max 120 chars, optional) - notable past",
  "quirk": "string (max 100 chars, optional) - unusual property",
  "rumors": ["array of 2-3 short strings (optional) - what people say"]
}"""

AI_CREATURE_SCHEMA = """{
  "behavior": "string (max 120 chars) - how it acts",
  "habitat": "string (max 100 chars) - where it lives",
  "tactics": "string (max 150 chars) - how it fights/hunts",
  "weaknesses": "string (max 120 chars, optional) - vulnerabilities",
  "legends": ["array of 2-3 short strings (optional) - folk tales"],
  "roleplayHints": "string (max 120 chars, optional) - how to voice it"
}"""

MAX_PROMPT_LENGTH = 8000
MAX_CONTEXT_LENGTH = 2000


@dataclass
class RegionContext:
    """Context from a region in the campaign map."""
    id: Optional[str] = None
    name: Optional[str] = None
    biome: Optional[str] = None
    danger_level: Optional[int] = None
    description: Optional[str] = None
    tags: Optional[List[str]] = None


def build_context_summary(
    campaign: Optional[Dict[str, Any]] = None,
    world_seed: Optional[Dict[str, Any]] = None,
    pinned_entries: Optional[List[Dict[str, Any]]] = None,
    region: Optional[RegionContext] = None,
    refine_instruction: Optional[str] = None
) -> str:
    """
    Build a compact context summary string from campaign, world, region, and pinned entries.
    Enforces maximum length to prevent prompt bloat.
    """
    lines = []
    total_len = 0
    
    if campaign:
        camp_line = f"CAMPAIGN: {campaign.get('name', 'Unnamed')}"
        if campaign.get('primarySystemId'):
            camp_line += f" ({campaign['primarySystemId']})"
        if campaign.get('primaryThemeId'):
            camp_line += f" | Theme: {campaign['primaryThemeId']}"
        lines.append(camp_line)
        total_len += len(camp_line)
        
        if campaign.get('notes') and total_len < MAX_CONTEXT_LENGTH:
            notes = truncate_to_length(campaign['notes'], 150)
            lines.append(f"Campaign Notes: {notes}")
            total_len += len(notes) + 20
    
    if world_seed and total_len < MAX_CONTEXT_LENGTH:
        world_line = f"WORLD: {world_seed.get('name', 'Unnamed')}"
        lines.append(world_line)
        total_len += len(world_line)
        
        if world_seed.get('summary') and total_len < MAX_CONTEXT_LENGTH:
            summary = truncate_to_length(world_seed['summary'], 200)
            lines.append(f"  {summary}")
            total_len += len(summary) + 2
        
        if world_seed.get('themes') and total_len < MAX_CONTEXT_LENGTH:
            themes_str = ', '.join(world_seed['themes'][:3])
            lines.append(f"  Themes: {themes_str}")
            total_len += len(themes_str) + 12
    
    if region and total_len < MAX_CONTEXT_LENGTH:
        region_name = region.name or "Unknown"
        region_biome = region.biome or "varied"
        danger_str = f"danger {region.danger_level}" if region.danger_level else "unknown danger"
        region_line = f"REGION: {region_name} ({region_biome}, {danger_str})"
        lines.append(region_line)
        total_len += len(region_line)
        
        if region.description and total_len < MAX_CONTEXT_LENGTH:
            desc = truncate_to_length(region.description, 100)
            lines.append(f"  {desc}")
            total_len += len(desc) + 2
        
        if region.tags and total_len < MAX_CONTEXT_LENGTH:
            tags_str = ", ".join(region.tags[:5])
            lines.append(f"  Tags: {tags_str}")
            total_len += len(tags_str) + 10
    
    if pinned_entries and total_len < MAX_CONTEXT_LENGTH:
        lines.append("KEY CONTENT:")
        for entry in pinned_entries[:3]:
            if total_len >= MAX_CONTEXT_LENGTH:
                break
            entry_type = entry.get('type', 'Unknown')
            label = entry.get('label', 'Unnamed')
            result = entry.get('result', {})
            name = result.get('name', label) if isinstance(result, dict) else label
            entry_line = f"  [{entry_type}] {name}"
            if isinstance(result, dict) and result.get('summary'):
                summary = truncate_to_length(result['summary'], 60)
                entry_line += f": {summary}"
            lines.append(entry_line)
            total_len += len(entry_line)
    
    if refine_instruction:
        lines.append(f"\nREFINEMENT: {truncate_to_length(refine_instruction, 200)}")
    
    return "\n".join(lines) if lines else "No campaign context available."


def get_openai_client():
    """Get OpenAI client with API key from environment."""
    from openai import OpenAI
    
    api_key = os.environ.get("OPENAI_API_KEY") or os.environ.get("AI_INTEGRATIONS_OPENAI_API_KEY")
    if not api_key:
        raise ValueError("OpenAI API key not configured")
    
    return OpenAI(api_key=api_key)


def build_base_info(content_type: str, generator_result: Dict[str, Any]) -> str:
    """Build a compact representation of the base generator result."""
    lines = [f"{content_type.upper()} BASE DATA (DO NOT CHANGE):"]
    
    if generator_result.get('name'):
        lines.append(f"- Name: {generator_result['name']}")
    
    if generator_result.get('summary'):
        summary = truncate_to_length(generator_result['summary'], 200)
        lines.append(f"- Summary: {summary}")
    elif generator_result.get('description'):
        desc = truncate_to_length(generator_result['description'], 200)
        lines.append(f"- Description: {desc}")
    
    if generator_result.get('tags'):
        tags = generator_result['tags'][:6]
        lines.append(f"- Tags: {', '.join(tags)}")
    
    stats = generator_result.get('stats', {})
    if stats:
        stat_items = []
        for key, val in list(stats.items())[:5]:
            if val is not None:
                stat_items.append(f"{key}: {val}")
        if stat_items:
            lines.append(f"- Stats: {', '.join(stat_items)}")
    
    if generator_result.get('role'):
        lines.append(f"- Role: {generator_result['role']}")
    
    if generator_result.get('personality'):
        lines.append(f"- Personality: {truncate_to_length(generator_result['personality'], 100)}")
    
    return "\n".join(lines)


def check_prompt_length(prompt: str) -> str:
    """Check prompt length and truncate if necessary."""
    if len(prompt) > MAX_PROMPT_LENGTH:
        truncated = prompt[:MAX_PROMPT_LENGTH - 100]
        return truncated + "\n\n[Context truncated for brevity]"
    return prompt


async def enrich_npc(
    generator_result: Dict[str, Any],
    campaign: Optional[Dict[str, Any]] = None,
    world_seed: Optional[Dict[str, Any]] = None,
    pinned_entries: Optional[List[Dict[str, Any]]] = None,
    region: Optional[RegionContext] = None,
    refine_instruction: Optional[str] = None
) -> Optional[Dict[str, Any]]:
    """
    Enrich an NPC with AI-generated details based on campaign context.
    Returns ONLY ai details - never modifies core NPC data.
    """
    try:
        client = get_openai_client()
        context = build_context_summary(campaign, world_seed, pinned_entries, region, refine_instruction)
        base_info = build_base_info("NPC", generator_result)
        
        user_prompt = f"""Based on the context and NPC data below, create ADDITIONAL details.

{context}

{base_info}

Create a JSON object matching this exact schema:
{AI_NPC_SCHEMA}

RETURN ONLY VALID JSON. No markdown, no explanation."""

        user_prompt = check_prompt_length(user_prompt)

        system_prompt = f"""You are a TTRPG assistant creating rich NPC details.
{TABLE_READY_INSTRUCTIONS}
{NO_CORE_OVERRIDE_INSTRUCTIONS}
{CONTENT_SAFETY_PROMPT}"""

        response = client.chat.completions.create(
            model="gpt-4o",
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt}
            ],
            temperature=0.7,
            max_tokens=800,
            response_format={"type": "json_object"}
        )
        
        content = response.choices[0].message.content
        parsed = parse_ai_response(content)
        if not parsed:
            print("[AI Enrichment] NPC: Failed to parse response")
            return None
        
        validated = validate_ai_details("npc", parsed)
        if not validated:
            print("[AI Enrichment] NPC: Validation failed")
            return None
        
        return validated
        
    except Exception as e:
        print(f"[AI Enrichment] NPC enrichment failed: {str(e)}")
        return None


async def enrich_quest(
    generator_result: Dict[str, Any],
    campaign: Optional[Dict[str, Any]] = None,
    world_seed: Optional[Dict[str, Any]] = None,
    pinned_entries: Optional[List[Dict[str, Any]]] = None,
    region: Optional[RegionContext] = None,
    refine_instruction: Optional[str] = None
) -> Optional[Dict[str, Any]]:
    """
    Enrich a quest with AI-generated details based on campaign context.
    Returns ONLY ai details - never modifies core quest data.
    """
    try:
        client = get_openai_client()
        context = build_context_summary(campaign, world_seed, pinned_entries, region, refine_instruction)
        base_info = build_base_info("Quest", generator_result)
        
        user_prompt = f"""Based on the context and quest data below, create ADDITIONAL details.

{context}

{base_info}

Create a JSON object matching this exact schema:
{AI_QUEST_SCHEMA}

RETURN ONLY VALID JSON. No markdown, no explanation."""

        user_prompt = check_prompt_length(user_prompt)

        system_prompt = f"""You are a TTRPG assistant creating compelling quest details.
{TABLE_READY_INSTRUCTIONS}
{NO_CORE_OVERRIDE_INSTRUCTIONS}
{CONTENT_SAFETY_PROMPT}"""

        response = client.chat.completions.create(
            model="gpt-4o",
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt}
            ],
            temperature=0.7,
            max_tokens=800,
            response_format={"type": "json_object"}
        )
        
        content = response.choices[0].message.content
        parsed = parse_ai_response(content)
        if not parsed:
            print("[AI Enrichment] Quest: Failed to parse response")
            return None
        
        validated = validate_ai_details("quest", parsed)
        if not validated:
            print("[AI Enrichment] Quest: Validation failed")
            return None
        
        return validated
        
    except Exception as e:
        print(f"[AI Enrichment] Quest enrichment failed: {str(e)}")
        return None


async def enrich_encounter(
    generator_result: Dict[str, Any],
    campaign: Optional[Dict[str, Any]] = None,
    world_seed: Optional[Dict[str, Any]] = None,
    pinned_entries: Optional[List[Dict[str, Any]]] = None,
    region: Optional[RegionContext] = None,
    refine_instruction: Optional[str] = None
) -> Optional[Dict[str, Any]]:
    """
    Enrich an encounter with AI-generated details based on campaign context.
    Returns ONLY ai details - never modifies core encounter data.
    """
    try:
        client = get_openai_client()
        context = build_context_summary(campaign, world_seed, pinned_entries, region, refine_instruction)
        base_info = build_base_info("Encounter", generator_result)
        
        user_prompt = f"""Based on the context and encounter data below, create ADDITIONAL details.

{context}

{base_info}

Create a JSON object matching this exact schema:
{AI_ENCOUNTER_SCHEMA}

RETURN ONLY VALID JSON. No markdown, no explanation."""

        user_prompt = check_prompt_length(user_prompt)

        system_prompt = f"""You are a TTRPG assistant creating dynamic encounter details.
Focus on tactical situations with multiple resolution paths.
{TABLE_READY_INSTRUCTIONS}
{NO_CORE_OVERRIDE_INSTRUCTIONS}
{CONTENT_SAFETY_PROMPT}"""

        response = client.chat.completions.create(
            model="gpt-4o",
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt}
            ],
            temperature=0.7,
            max_tokens=800,
            response_format={"type": "json_object"}
        )
        
        content = response.choices[0].message.content
        parsed = parse_ai_response(content)
        if not parsed:
            print("[AI Enrichment] Encounter: Failed to parse response")
            return None
        
        validated = validate_ai_details("encounter", parsed)
        if not validated:
            print("[AI Enrichment] Encounter: Validation failed")
            return None
        
        return validated
        
    except Exception as e:
        print(f"[AI Enrichment] Encounter enrichment failed: {str(e)}")
        return None


async def enrich_location(
    generator_result: Dict[str, Any],
    campaign: Optional[Dict[str, Any]] = None,
    world_seed: Optional[Dict[str, Any]] = None,
    pinned_entries: Optional[List[Dict[str, Any]]] = None,
    region: Optional[RegionContext] = None,
    refine_instruction: Optional[str] = None
) -> Optional[Dict[str, Any]]:
    """
    Enrich a location with AI-generated details based on campaign context.
    Returns ONLY ai details - never modifies core location data.
    """
    try:
        client = get_openai_client()
        context = build_context_summary(campaign, world_seed, pinned_entries, region, refine_instruction)
        base_info = build_base_info("Location", generator_result)
        
        user_prompt = f"""Based on the context and location data below, create ADDITIONAL details.

{context}

{base_info}

Create a JSON object matching this exact schema:
{AI_LOCATION_SCHEMA}

RETURN ONLY VALID JSON. No markdown, no explanation."""

        user_prompt = check_prompt_length(user_prompt)

        system_prompt = f"""You are a TTRPG assistant creating immersive location details.
Focus on sensory details and explorable features.
{TABLE_READY_INSTRUCTIONS}
{NO_CORE_OVERRIDE_INSTRUCTIONS}
{CONTENT_SAFETY_PROMPT}"""

        response = client.chat.completions.create(
            model="gpt-4o",
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt}
            ],
            temperature=0.7,
            max_tokens=800,
            response_format={"type": "json_object"}
        )
        
        content = response.choices[0].message.content
        parsed = parse_ai_response(content)
        if not parsed:
            print("[AI Enrichment] Location: Failed to parse response")
            return None
        
        validated = validate_ai_details("location", parsed)
        if not validated:
            print("[AI Enrichment] Location: Validation failed")
            return None
        
        return validated
        
    except Exception as e:
        print(f"[AI Enrichment] Location enrichment failed: {str(e)}")
        return None


async def enrich_item(
    generator_result: Dict[str, Any],
    campaign: Optional[Dict[str, Any]] = None,
    world_seed: Optional[Dict[str, Any]] = None,
    pinned_entries: Optional[List[Dict[str, Any]]] = None,
    region: Optional[RegionContext] = None,
    refine_instruction: Optional[str] = None
) -> Optional[Dict[str, Any]]:
    """
    Enrich an item with AI-generated details based on campaign context.
    Returns ONLY ai details - never modifies core item data.
    """
    try:
        client = get_openai_client()
        context = build_context_summary(campaign, world_seed, pinned_entries, region, refine_instruction)
        base_info = build_base_info("Item", generator_result)
        
        user_prompt = f"""Based on the context and item data below, create ADDITIONAL details.

{context}

{base_info}

Create a JSON object matching this exact schema:
{AI_ITEM_SCHEMA}

RETURN ONLY VALID JSON. No markdown, no explanation."""

        user_prompt = check_prompt_length(user_prompt)

        system_prompt = f"""You are a TTRPG assistant creating memorable item details.
Make items feel like artifacts with history and personality.
{TABLE_READY_INSTRUCTIONS}
{NO_CORE_OVERRIDE_INSTRUCTIONS}
{CONTENT_SAFETY_PROMPT}"""

        response = client.chat.completions.create(
            model="gpt-4o",
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt}
            ],
            temperature=0.7,
            max_tokens=800,
            response_format={"type": "json_object"}
        )
        
        content = response.choices[0].message.content
        parsed = parse_ai_response(content)
        if not parsed:
            print("[AI Enrichment] Item: Failed to parse response")
            return None
        
        validated = validate_ai_details("item", parsed)
        if not validated:
            print("[AI Enrichment] Item: Validation failed")
            return None
        
        return validated
        
    except Exception as e:
        print(f"[AI Enrichment] Item enrichment failed: {str(e)}")
        return None


async def enrich_creature(
    generator_result: Dict[str, Any],
    campaign: Optional[Dict[str, Any]] = None,
    world_seed: Optional[Dict[str, Any]] = None,
    pinned_entries: Optional[List[Dict[str, Any]]] = None,
    region: Optional[RegionContext] = None,
    refine_instruction: Optional[str] = None
) -> Optional[Dict[str, Any]]:
    """
    Enrich a creature with AI-generated details based on campaign context.
    Returns ONLY ai details - never modifies core creature data.
    """
    try:
        client = get_openai_client()
        context = build_context_summary(campaign, world_seed, pinned_entries, region, refine_instruction)
        base_info = build_base_info("Creature", generator_result)
        
        user_prompt = f"""Based on the context and creature data below, create ADDITIONAL details.

{context}

{base_info}

Create a JSON object matching this exact schema:
{AI_CREATURE_SCHEMA}

RETURN ONLY VALID JSON. No markdown, no explanation."""

        user_prompt = check_prompt_length(user_prompt)

        system_prompt = f"""You are a TTRPG assistant creating memorable creature details.
Make creatures feel like living beings with ecology and behavior.
{TABLE_READY_INSTRUCTIONS}
{NO_CORE_OVERRIDE_INSTRUCTIONS}
{CONTENT_SAFETY_PROMPT}"""

        response = client.chat.completions.create(
            model="gpt-4o",
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt}
            ],
            temperature=0.7,
            max_tokens=800,
            response_format={"type": "json_object"}
        )
        
        content = response.choices[0].message.content
        parsed = parse_ai_response(content)
        if not parsed:
            print("[AI Enrichment] Creature: Failed to parse response")
            return None
        
        validated = validate_ai_details("creature", parsed)
        if not validated:
            print("[AI Enrichment] Creature: Validation failed")
            return None
        
        return validated
        
    except Exception as e:
        print(f"[AI Enrichment] Creature enrichment failed: {str(e)}")
        return None


ENRICHMENT_FUNCTIONS = {
    "npc": enrich_npc,
    "quest": enrich_quest,
    "encounter": enrich_encounter,
    "location": enrich_location,
    "item": enrich_item,
    "creature": enrich_creature
}


async def enrich_content(
    content_type: str,
    generator_result: Dict[str, Any],
    campaign: Optional[Dict[str, Any]] = None,
    world_seed: Optional[Dict[str, Any]] = None,
    pinned_entries: Optional[List[Dict[str, Any]]] = None,
    region_context: Optional[Dict[str, Any]] = None,
    refine_instruction: Optional[str] = None
) -> Optional[Dict[str, Any]]:
    """
    Generic content enrichment function that dispatches to the appropriate enricher.
    Returns validated, table-ready AI details.
    
    IMPORTANT: This function returns ONLY the ai*Details object.
    It is the caller's responsibility to merge this into the appropriate field
    (e.g., result.aiNpcDetails = ai_details) without modifying core data.
    """
    enricher = ENRICHMENT_FUNCTIONS.get(content_type.lower())
    if not enricher:
        print(f"[AI Enrichment] Unknown content type: {content_type}")
        return None
    
    region = None
    if region_context:
        region = RegionContext(
            name=region_context.get('name', 'Unknown'),
            biome=region_context.get('biome', 'unknown'),
            danger_level=region_context.get('dangerLevel', 'moderate'),
            description=region_context.get('description'),
            tags=region_context.get('tags')
        )
    
    result = await enricher(
        generator_result=generator_result,
        campaign=campaign,
        world_seed=world_seed,
        pinned_entries=pinned_entries,
        region=region,
        refine_instruction=refine_instruction
    )
    
    return result


AI_DETAIL_KEYS = {
    "npc": "aiNpcDetails",
    "quest": "aiQuestDetails",
    "encounter": "aiEncounterDetails",
    "location": "aiLocationDetails",
    "item": "aiItemDetails",
    "creature": "aiCreatureDetails"
}

PROTECTED_FIELDS = frozenset([
    "name", "title", "summary", "description", "stats", "tags",
    "systemBlock", "flavor", "extra", "id", "generatorType",
    "role", "personality", "appearance", "hook", "objective",
    "situation", "foes", "nonCombatOptions", "difficulty",
    "features", "dangers", "secrets", "inhabitants", "atmosphere"
])


def merge_ai_details(
    base_result: Dict[str, Any],
    content_type: str,
    ai_details: Optional[Dict[str, Any]]
) -> Dict[str, Any]:
    """
    Safely merge AI details into a generator result.
    
    RULES:
    1. ONLY sets the ai*Details field (e.g., aiNpcDetails)
    2. NEVER modifies any protected core fields
    3. Updates aiEnrichmentMeta with status and timestamp
    
    Returns a new dict - does not mutate the original.
    """
    if not ai_details:
        return {
            **base_result,
            "aiEnrichmentMeta": {
                "status": "error",
                "errorMessage": "AI enrichment returned no content",
                "enrichedAt": datetime.now().isoformat()
            }
        }
    
    detail_key = AI_DETAIL_KEYS.get(content_type.lower())
    if not detail_key:
        return base_result
    
    current_revision = 0
    if base_result.get("aiEnrichmentMeta"):
        current_revision = base_result["aiEnrichmentMeta"].get("revisionCount", 0)
    
    merged = {**base_result}
    merged[detail_key] = ai_details
    merged["aiEnrichmentMeta"] = {
        "status": "enriched",
        "enrichedAt": datetime.now().isoformat(),
        "revisionCount": current_revision + 1
    }
    
    return merged
