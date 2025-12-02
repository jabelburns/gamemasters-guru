"""
VTT Export Router - Export encounters and content to Virtual Tabletop formats
Supports: Foundry VTT, Roll20, and Generic JSON
"""
from fastapi import APIRouter, Depends, HTTPException, Query
from fastapi.responses import JSONResponse, StreamingResponse
from sqlalchemy.orm import Session
from typing import Optional, List, Dict, Any
from datetime import datetime
import json
import io
import zipfile
from pathlib import Path

from app.database import get_db
from app.models import EncounterSession, EncounterParticipant, Creature, MapSketch
from app.services.tokens import circular_token

router = APIRouter(prefix="/api/vtt", tags=["vtt-export"])

CONDITION_MAP_FOUNDRY = {
    "Blinded": "blind",
    "Charmed": "charmed",
    "Deafened": "deaf",
    "Exhaustion": "exhaustion",
    "Frightened": "frightened",
    "Grappled": "grappled",
    "Incapacitated": "incapacitated",
    "Invisible": "invisible",
    "Paralyzed": "paralyzed",
    "Petrified": "petrified",
    "Poisoned": "poisoned",
    "Prone": "prone",
    "Restrained": "restrained",
    "Stunned": "stunned",
    "Unconscious": "unconscious",
    "Concentrating": "concentrating",
}

CONDITION_MAP_ROLL20 = {
    "Blinded": "status_blind",
    "Charmed": "status_charm-person",
    "Deafened": "status_screaming",
    "Frightened": "status_skull",
    "Grappled": "status_grab",
    "Incapacitated": "status_interdiction",
    "Invisible": "status_ninja-mask",
    "Paralyzed": "status_pummeled",
    "Petrified": "status_padlock",
    "Poisoned": "status_radioactive",
    "Prone": "status_back-pain",
    "Restrained": "status_net",
    "Stunned": "status_lightning-helix",
    "Unconscious": "status_sleepy",
    "Concentrating": "status_purple",
}


def get_creature_stats(creature: Creature) -> Dict[str, Any]:
    """Extract creature stats for VTT export"""
    return {
        "name": creature.name,
        "type": creature.kind or "Unknown",
        "ac": creature.ac or 10,
        "hp": {
            "value": creature.hp or 10,
            "max": creature.hp or 10,
            "formula": creature.hp_dice or ""
        },
        "speed": creature.speed or "30 ft.",
        "abilities": {
            "str": creature.str or 10,
            "dex": creature.dex or 10,
            "con": creature.con or 10,
            "int": creature.int or 10,
            "wis": creature.wis or 10,
            "cha": creature.cha or 10
        },
        "cr": creature.cr or 1,
        "alignment": "neutral",
        "senses": creature.senses or "",
        "skills": creature.skills or "",
        "resistances": creature.resistances or "",
        "features": creature.features or "",
        "actions": creature.actions or "",
        "image": creature.portrait_path if hasattr(creature, 'portrait_path') else None,
        "token": creature.token_path if hasattr(creature, 'token_path') else None
    }


def serialize_participant_for_vtt(p: EncounterParticipant, creature: Optional[Creature] = None) -> Dict[str, Any]:
    """Serialize participant with optional linked creature data"""
    conditions = []
    if p.conditions:
        try:
            conditions = json.loads(p.conditions) if isinstance(p.conditions, str) else p.conditions
        except:
            conditions = []
    
    result = {
        "id": p.id,
        "name": p.name,
        "type": p.participant_type,
        "initiative": p.initiative or 0,
        "initiative_modifier": p.initiative_modifier or 0,
        "hp": {
            "value": p.current_hp if p.current_hp is not None else (p.max_hp or 10),
            "max": p.max_hp or 10,
            "temp": p.temp_hp or 0
        },
        "ac": p.ac or 10,
        "conditions": conditions,
        "concentration": p.concentration,
        "death_saves": {
            "success": p.death_saves_success or 0,
            "failure": p.death_saves_failure or 0
        },
        "is_active": p.is_active if p.is_active is not None else True,
        "notes": p.notes or ""
    }
    
    if creature:
        result["creature"] = get_creature_stats(creature)
    
    return result


def export_foundry_format(session: EncounterSession, participants_data: List[Dict], db: Session) -> Dict[str, Any]:
    """Export encounter in Foundry VTT compatible format"""
    actors = []
    combat_turns = []
    
    for idx, p_data in enumerate(participants_data):
        conditions_foundry = [CONDITION_MAP_FOUNDRY.get(c, c.lower()) for c in p_data.get("conditions", [])]
        
        actor = {
            "_id": f"actor_{p_data['id'][:8]}",
            "name": p_data["name"],
            "type": "npc" if p_data["type"] in ["enemy", "neutral"] else "character",
            "system": {
                "abilities": p_data.get("creature", {}).get("abilities", {
                    "str": {"value": 10}, "dex": {"value": 10}, "con": {"value": 10},
                    "int": {"value": 10}, "wis": {"value": 10}, "cha": {"value": 10}
                }),
                "attributes": {
                    "ac": {"value": p_data["ac"]},
                    "hp": {
                        "value": p_data["hp"]["value"],
                        "max": p_data["hp"]["max"],
                        "temp": p_data["hp"]["temp"]
                    },
                    "init": {"value": p_data["initiative_modifier"]}
                }
            },
            "prototypeToken": {
                "name": p_data["name"],
                "displayName": 20,
                "disposition": 1 if p_data["type"] == "player" else (-1 if p_data["type"] == "enemy" else 0)
            },
            "effects": [{"id": c, "icon": f"icons/svg/{c}.svg"} for c in conditions_foundry]
        }
        actors.append(actor)
        
        combat_turn = {
            "_id": f"turn_{p_data['id'][:8]}",
            "actorId": f"actor_{p_data['id'][:8]}",
            "tokenId": f"token_{p_data['id'][:8]}",
            "initiative": p_data["initiative"],
            "defeated": not p_data["is_active"]
        }
        combat_turns.append(combat_turn)
    
    return {
        "format": "foundry-vtt",
        "version": "11",
        "system": "dnd5e",
        "encounter": {
            "name": session.name,
            "environment": session.environment or "",
            "notes": session.notes or "",
            "round": session.current_round or 1,
            "turn": session.current_turn_index or 0
        },
        "actors": actors,
        "combat": {
            "_id": f"combat_{session.id[:8]}",
            "round": session.current_round or 1,
            "turn": session.current_turn_index or 0,
            "turns": sorted(combat_turns, key=lambda x: -x["initiative"])
        },
        "exported_at": datetime.utcnow().isoformat()
    }


def export_roll20_format(session: EncounterSession, participants_data: List[Dict], db: Session) -> Dict[str, Any]:
    """Export encounter in Roll20 API compatible format"""
    characters = []
    turn_order = []
    
    for idx, p_data in enumerate(participants_data):
        conditions_roll20 = [CONDITION_MAP_ROLL20.get(c, f"status_{c.lower()}") for c in p_data.get("conditions", [])]
        
        character = {
            "id": f"char_{p_data['id'][:12]}",
            "name": p_data["name"],
            "type": "character",
            "attributes": {
                "ac": p_data["ac"],
                "hp": p_data["hp"]["value"],
                "hp_max": p_data["hp"]["max"],
                "npc": 1 if p_data["type"] in ["enemy", "neutral"] else 0,
                "strength": p_data.get("creature", {}).get("abilities", {}).get("str", 10),
                "dexterity": p_data.get("creature", {}).get("abilities", {}).get("dex", 10),
                "constitution": p_data.get("creature", {}).get("abilities", {}).get("con", 10),
                "intelligence": p_data.get("creature", {}).get("abilities", {}).get("int", 10),
                "wisdom": p_data.get("creature", {}).get("abilities", {}).get("wis", 10),
                "charisma": p_data.get("creature", {}).get("abilities", {}).get("cha", 10)
            },
            "token": {
                "name": p_data["name"],
                "statusmarkers": ",".join(conditions_roll20),
                "bar1_value": p_data["hp"]["value"],
                "bar1_max": p_data["hp"]["max"],
                "bar2_value": p_data["ac"]
            }
        }
        characters.append(character)
        
        turn_order.append({
            "id": f"char_{p_data['id'][:12]}",
            "pr": p_data["initiative"],
            "custom": p_data["name"]
        })
    
    return {
        "format": "roll20",
        "version": "1.0",
        "encounter": {
            "name": session.name,
            "environment": session.environment or "",
            "notes": session.notes or "",
            "round": session.current_round or 1
        },
        "characters": characters,
        "turnorder": json.dumps(sorted(turn_order, key=lambda x: -x["pr"])),
        "exported_at": datetime.utcnow().isoformat()
    }


def export_generic_format(session: EncounterSession, participants_data: List[Dict], db: Session) -> Dict[str, Any]:
    """Export encounter in generic JSON format for universal compatibility"""
    return {
        "format": "gamemasters-guru",
        "version": "1.0",
        "encounter": {
            "id": session.id,
            "name": session.name,
            "system": session.system,
            "environment": session.environment or "",
            "notes": session.notes or "",
            "status": session.status or "active",
            "round": session.current_round or 1,
            "turn_index": session.current_turn_index or 0
        },
        "participants": sorted(participants_data, key=lambda x: -x["initiative"]),
        "metadata": {
            "exported_at": datetime.utcnow().isoformat(),
            "source": "GameMasters.guru",
            "campaign_id": session.campaign_id
        }
    }


@router.get("/encounters/{encounter_id}/export")
def export_encounter(
    encounter_id: str,
    user_id: str = Query(...),
    format: str = Query("generic", description="Export format: foundry, roll20, or generic"),
    db: Session = Depends(get_db)
):
    """Export an encounter to a VTT-compatible format"""
    session = db.query(EncounterSession).filter(
        EncounterSession.id == encounter_id,
        EncounterSession.user_id == user_id
    ).first()
    
    if not session:
        raise HTTPException(status_code=404, detail="Encounter not found")
    
    participants_data = []
    for p in session.participants:
        creature = None
        if p.creature_id:
            creature = db.query(Creature).filter(Creature.id == p.creature_id).first()
        participants_data.append(serialize_participant_for_vtt(p, creature))
    
    if format == "foundry":
        result = export_foundry_format(session, participants_data, db)
    elif format == "roll20":
        result = export_roll20_format(session, participants_data, db)
    else:
        result = export_generic_format(session, participants_data, db)
    
    return JSONResponse(
        content=result,
        headers={
            "Content-Disposition": f'attachment; filename="{session.name.replace(" ", "_")}_{format}.json"'
        }
    )


@router.post("/encounters/{encounter_id}/generate-tokens")
def batch_generate_tokens(
    encounter_id: str,
    user_id: str = Query(...),
    size: int = Query(280, description="Token size in pixels (140, 280, 420, or 560)"),
    db: Session = Depends(get_db)
):
    """Generate VTT tokens for all participants with linked creatures"""
    if size not in [140, 280, 420, 560]:
        raise HTTPException(status_code=400, detail="Size must be 140, 280, 420, or 560")
    
    session = db.query(EncounterSession).filter(
        EncounterSession.id == encounter_id,
        EncounterSession.user_id == user_id
    ).first()
    
    if not session:
        raise HTTPException(status_code=404, detail="Encounter not found")
    
    tokens_generated = []
    errors = []
    
    for p in session.participants:
        if p.creature_id:
            creature = db.query(Creature).filter(Creature.id == p.creature_id).first()
            if creature and creature.portrait_path:
                try:
                    token_filename = f"token_{p.id}_{size}.png"
                    token_path = f"exports/vtt_tokens/{token_filename}"
                    
                    Path("exports/vtt_tokens").mkdir(parents=True, exist_ok=True)
                    
                    circular_token(creature.portrait_path, token_path, size)
                    
                    tokens_generated.append({
                        "participant_id": p.id,
                        "participant_name": p.name,
                        "creature_id": creature.id,
                        "creature_name": creature.name,
                        "token_path": f"/static/{token_path}",
                        "size": size
                    })
                except Exception as e:
                    errors.append({
                        "participant_id": p.id,
                        "participant_name": p.name,
                        "error": str(e)
                    })
    
    return {
        "encounter_id": encounter_id,
        "encounter_name": session.name,
        "tokens_generated": len(tokens_generated),
        "tokens": tokens_generated,
        "errors": errors if errors else None
    }


@router.get("/encounters/{encounter_id}/tokens-zip")
def download_tokens_zip(
    encounter_id: str,
    user_id: str = Query(...),
    size: int = Query(280, description="Token size in pixels"),
    db: Session = Depends(get_db)
):
    """Download all generated tokens as a ZIP file"""
    if size not in [140, 280, 420, 560]:
        raise HTTPException(status_code=400, detail="Size must be 140, 280, 420, or 560")
    
    session = db.query(EncounterSession).filter(
        EncounterSession.id == encounter_id,
        EncounterSession.user_id == user_id
    ).first()
    
    if not session:
        raise HTTPException(status_code=404, detail="Encounter not found")
    
    zip_buffer = io.BytesIO()
    
    with zipfile.ZipFile(zip_buffer, 'w', zipfile.ZIP_DEFLATED) as zip_file:
        for p in session.participants:
            if p.creature_id:
                creature = db.query(Creature).filter(Creature.id == p.creature_id).first()
                if creature and creature.portrait_path:
                    try:
                        token_filename = f"{p.name.replace(' ', '_')}_{size}.png"
                        token_path = f"exports/vtt_tokens/temp_{p.id}_{size}.png"
                        
                        Path("exports/vtt_tokens").mkdir(parents=True, exist_ok=True)
                        circular_token(creature.portrait_path, token_path, size)
                        
                        with open(token_path, 'rb') as f:
                            zip_file.writestr(token_filename, f.read())
                        
                        Path(token_path).unlink(missing_ok=True)
                    except Exception as e:
                        print(f"[VTT] Error generating token for {p.name}: {e}")
    
    zip_buffer.seek(0)
    
    filename = f"{session.name.replace(' ', '_')}_tokens_{size}px.zip"
    
    return StreamingResponse(
        zip_buffer,
        media_type="application/zip",
        headers={"Content-Disposition": f'attachment; filename="{filename}"'}
    )


@router.get("/map-sketches/{map_id}/export")
def export_map_sketch(
    map_id: str,
    user_id: str = Query(...),
    format: str = Query("json", description="Export format: json or svg"),
    db: Session = Depends(get_db)
):
    """Export a map sketch in a structured format for VTT use"""
    map_sketch = db.query(MapSketch).filter(
        MapSketch.id == map_id,
        MapSketch.user_id == user_id
    ).first()
    
    if not map_sketch:
        raise HTTPException(status_code=404, detail="Map sketch not found")
    
    nodes = []
    connections = []
    if map_sketch.nodes:
        try:
            nodes = json.loads(map_sketch.nodes) if isinstance(map_sketch.nodes, str) else map_sketch.nodes
        except:
            nodes = []
    
    if map_sketch.connections:
        try:
            connections = json.loads(map_sketch.connections) if isinstance(map_sketch.connections, str) else map_sketch.connections
        except:
            connections = []
    
    grid_size = 50
    node_positions = {}
    
    for idx, node in enumerate(nodes):
        row = idx // 4
        col = idx % 4
        node_positions[node.get("id", f"node_{idx}")] = {
            "x": col * grid_size * 3 + grid_size,
            "y": row * grid_size * 3 + grid_size
        }
    
    result = {
        "format": "gamemasters-guru-map",
        "version": "1.0",
        "map": {
            "id": map_sketch.id,
            "title": map_sketch.title or "Untitled Map",
            "map_type": map_sketch.map_type or "dungeon",
            "theme": map_sketch.genre_theme or "fantasy",
            "overview": map_sketch.overview or "",
            "gm_notes": map_sketch.gm_notes or ""
        },
        "nodes": [
            {
                "id": node.get("id", f"node_{idx}"),
                "name": node.get("name", f"Location {idx + 1}"),
                "type": node.get("type", "room"),
                "description": node.get("description", ""),
                "secrets": node.get("secrets", ""),
                "position": node_positions.get(node.get("id", f"node_{idx}"), {"x": 0, "y": 0})
            }
            for idx, node in enumerate(nodes)
        ],
        "connections": [
            {
                "from": conn.get("from", ""),
                "to": conn.get("to", ""),
                "type": conn.get("type", "passage"),
                "description": conn.get("description", "")
            }
            for conn in connections
        ],
        "grid": {
            "size": grid_size,
            "width": max(4, (len(nodes) // 4 + 1)) * grid_size * 3,
            "height": max(4, (len(nodes) // 4 + 1)) * grid_size * 3
        },
        "ascii_diagram": map_sketch.ascii_diagram or "",
        "metadata": {
            "exported_at": datetime.utcnow().isoformat(),
            "source": "GameMasters.guru"
        }
    }
    
    return JSONResponse(
        content=result,
        headers={
            "Content-Disposition": f'attachment; filename="{(map_sketch.title or "map").replace(" ", "_")}_export.json"'
        }
    )


@router.get("/formats")
def list_export_formats():
    """List available VTT export formats and their capabilities"""
    return {
        "encounter_formats": [
            {
                "id": "foundry",
                "name": "Foundry VTT",
                "description": "Export for Foundry Virtual Tabletop v11+",
                "features": ["actors", "combat_tracker", "conditions", "initiative"]
            },
            {
                "id": "roll20",
                "name": "Roll20",
                "description": "Export for Roll20 API scripts",
                "features": ["characters", "turn_order", "status_markers", "token_bars"]
            },
            {
                "id": "generic",
                "name": "Generic JSON",
                "description": "Universal JSON format for custom integrations",
                "features": ["full_data", "creature_stats", "conditions", "metadata"]
            }
        ],
        "map_formats": [
            {
                "id": "json",
                "name": "Structured JSON",
                "description": "Node-based map data with positions",
                "features": ["nodes", "connections", "grid_layout", "ascii_diagram"]
            }
        ],
        "token_sizes": [140, 280, 420, 560],
        "token_formats": ["png"]
    }
