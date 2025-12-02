import json
from typing import Any, List, Dict, Optional

def serialize_json_field(value: Any) -> str:
    """Serialize Python objects to JSON string for database storage"""
    if value is None:
        return None
    if isinstance(value, str):
        # Already a string, assume it's JSON
        return value
    try:
        return json.dumps(value)
    except (TypeError, ValueError) as e:
        raise ValueError(f"Cannot serialize value to JSON: {e}")

def deserialize_json_field(field_value: Any, default: Any = None) -> Any:
    """Deserialize JSON string from database to Python objects"""
    if field_value is None:
        return default
    if not isinstance(field_value, str):
        # Already deserialized (shouldn't happen, but handle it)
        return field_value
    if field_value == "":
        return default
    try:
        return json.loads(field_value)
    except (json.JSONDecodeError, ValueError) as e:
        # Log warning but don't fail - return default
        print(f"[WARNING] Failed to deserialize JSON field: {e}, returning default")
        return default

def normalize_variants(variants_data: Any) -> List[str]:
    """Normalize variants field to always return list of strings, handling corrupt data"""
    if not variants_data or variants_data == []:
        return []
    
    # If it's already a list, ensure all elements are strings
    if isinstance(variants_data, list):
        result = []
        for item in variants_data:
            if isinstance(item, str):
                result.append(item)
            elif isinstance(item, dict) and 'variant_creature_id' in item:
                # Handle corrupt legacy format: {"type": "legendary", "variant_creature_id": "..."}
                result.append(item['variant_creature_id'])
        return result
    
    # If it's a single dict (corrupt data), try to extract the ID
    if isinstance(variants_data, dict) and 'variant_creature_id' in variants_data:
        return [variants_data['variant_creature_id']]
    
    # Unknown format - return empty list
    print(f"[WARNING] Unexpected variants format: {type(variants_data)}, returning empty list")
    return []

def _add_storage_prefix(path: Optional[str]) -> Optional[str]:
    """Add /storage/ prefix to relative paths, skip if None, absolute URL, or already prefixed"""
    if not path:
        return path
    if path.startswith('/storage/') or '://' in path:
        return path
    return f"/storage/{path}"

def serialize_creature_for_api(creature, original_photo_path: Optional[str] = None) -> Dict[str, Any]:
    """Convert a Creature ORM object to API-ready dict with proper JSON deserialization
    
    Args:
        creature: The Creature ORM object
        original_photo_path: Optional path to the original uploaded photo for before/after comparison
    """
    try:
        # Deserialize variants and normalize to list of strings
        variants_raw = deserialize_json_field(creature.variants, [])
        variants_normalized = normalize_variants(variants_raw)
        
        return {
            "id": creature.id,
            "name": creature.name or "Unknown",
            "kind": creature.kind or "Unknown",
            "mode": creature.mode or "monster",
            "alignment": creature.alignment if creature.alignment is not None else 0.5,
            "system": creature.system or "DND_5E",
            "role": creature.role or "beast",
            "cr_value": creature.cr_value if creature.cr_value is not None else (creature.cr if creature.cr is not None else 1.0),
            "parent_id": getattr(creature, 'parent_id', None),
            "cr": creature.cr if creature.cr is not None else 1.0,
            "ac": creature.ac if creature.ac is not None else 10,
            "hp": creature.hp if creature.hp is not None else 10,
            "hp_dice": creature.hp_dice or "",
            "speed": creature.speed or "",
            "str": creature.str if creature.str is not None else 10,
            "dex": creature.dex if creature.dex is not None else 10,
            "con": creature.con if creature.con is not None else 10,
            "int": creature.int if creature.int is not None else 10,
            "wis": creature.wis if creature.wis is not None else 10,
            "cha": creature.cha if creature.cha is not None else 10,
            "str_mod": creature.str_mod,
            "dex_mod": creature.dex_mod,
            "con_mod": creature.con_mod,
            "int_mod": creature.int_mod,
            "wis_mod": creature.wis_mod,
            "cha_mod": creature.cha_mod,
            # Stat block sections (all fields the AI generates)
            "skills": creature.skills or "",
            "senses": creature.senses or "",
            "resistances": creature.resistances or "",
            "features": creature.features or "",
            "actions": creature.actions or "",
            "attacks": creature.attacks or "",
            "spells": creature.spells or "",
            "bonus_actions": creature.bonus_actions or "",
            "legendary_actions": creature.legendary_actions or "",
            "legendary_resistance": creature.legendary_resistance or "",
            # Legacy fields
            "abilities": creature.abilities or "",
            "traits": creature.traits or "",
            "lore": creature.lore or "",
            # Paths
            "portrait_path": creature.portrait_path,
            "original_photo_path": _add_storage_prefix(original_photo_path),
            "token_path": _add_storage_prefix(creature.token_path),
            "pdf_path": _add_storage_prefix(creature.pdf_path),
            # Mutation chain tracking
            "original_portrait_path": creature.original_portrait_path,
            "mutation_order": deserialize_json_field(creature.mutation_order, []),
            "mutation_data": deserialize_json_field(creature.mutation_data, {}),
            # JSON fields
            "tags": deserialize_json_field(creature.tags, []),
            "habitat": deserialize_json_field(creature.habitat, None),
            "battle_profile": deserialize_json_field(creature.battle_profile, None),
            "phases": deserialize_json_field(creature.phases, None),
            "variants": variants_normalized,  # Use normalized list of strings
            "share_status": creature.share_status or "private"
        }
    except Exception as e:
        # Log the error with creature details for debugging
        print(f"[ERROR] Failed to serialize creature {creature.id if hasattr(creature, 'id') else 'unknown'}: {str(e)}")
        print(f"[ERROR] Creature name: {getattr(creature, 'name', 'N/A')}")
        # Re-raise to let FastAPI handle it
        raise
