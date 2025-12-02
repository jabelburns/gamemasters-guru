"""
Campaign management router - CRUD operations and content aggregation
"""
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from pydantic import BaseModel
from typing import Optional, List, Dict, Any
from datetime import datetime
import json

from app.database import get_db
from app.models import (
    Campaign, Creature, Item, Dungeon, LootBundle, Quest, Puzzle,
    NPCWeb, EncounterPack, TownHub, FullQuestOutline, CreatureTemplate,
    D100Table, Faction, MagicShop, DungeonRoom, Boss, MapSketch, Spell, Calendar, Tavern
)

router = APIRouter(prefix="/api/campaigns", tags=["campaigns"])


class CampaignCreate(BaseModel):
    name: str
    system: str = "DND_5E"
    theme: str = "fantasy"
    description: str = ""
    world_notes: Optional[Dict[str, Any]] = None


class CampaignUpdate(BaseModel):
    name: Optional[str] = None
    system: Optional[str] = None
    theme: Optional[str] = None
    description: Optional[str] = None
    world_notes: Optional[Dict[str, Any]] = None


class CampaignResponse(BaseModel):
    id: str
    name: str
    system: str
    theme: str
    description: str
    world_notes: Dict[str, Any]
    created_at: datetime
    updated_at: datetime
    content_counts: Optional[Dict[str, int]] = None


class LinkEntitiesRequest(BaseModel):
    entity_type: str
    entity_ids: List[str]


ENTITY_TYPES = {
    "creature": Creature,
    "item": Item,
    "dungeon": Dungeon,
    "loot": LootBundle,
    "quest": Quest,
    "puzzle": Puzzle,
    "npc_web": NPCWeb,
    "encounter_pack": EncounterPack,
    "town": TownHub,
    "full_quest": FullQuestOutline,
    "creature_template": CreatureTemplate,
    "d100_table": D100Table,
    "faction": Faction,
    "magic_shop": MagicShop,
    "dungeon_room": DungeonRoom,
    "boss": Boss,
    "map_sketch": MapSketch,
    "spell": Spell,
    "calendar": Calendar,
    "tavern": Tavern,
}


def get_content_counts(db: Session, campaign_id: str) -> Dict[str, int]:
    """Get counts of all entity types linked to a campaign"""
    counts = {}
    for entity_type, model in ENTITY_TYPES.items():
        count = db.query(model).filter(model.campaign_id == campaign_id).count()
        if count > 0:
            counts[entity_type] = count
    return counts


def serialize_campaign(campaign: Campaign, db: Session, include_counts: bool = False) -> Dict:
    """Serialize campaign to dict"""
    world_notes = {}
    if campaign.world_notes:
        try:
            world_notes = json.loads(campaign.world_notes) if isinstance(campaign.world_notes, str) else campaign.world_notes
        except:
            world_notes = {}
    
    result = {
        "id": campaign.id,
        "name": campaign.name,
        "system": campaign.system,
        "theme": campaign.theme,
        "description": campaign.description or "",
        "world_notes": world_notes,
        "created_at": campaign.created_at.isoformat() if campaign.created_at else None,
        "updated_at": campaign.updated_at.isoformat() if campaign.updated_at else None,
    }
    
    if include_counts:
        result["content_counts"] = get_content_counts(db, campaign.id)
    
    return result


@router.post("/")
def create_campaign(
    data: CampaignCreate,
    user_id: str = Query(...),
    db: Session = Depends(get_db)
):
    """Create a new campaign"""
    campaign = Campaign(
        user_id=user_id,
        name=data.name,
        system=data.system,
        theme=data.theme,
        description=data.description,
        world_notes=json.dumps(data.world_notes or {})
    )
    db.add(campaign)
    db.commit()
    db.refresh(campaign)
    
    return serialize_campaign(campaign, db, include_counts=True)


@router.get("/")
def list_campaigns(
    user_id: str = Query(...),
    system: Optional[str] = None,
    theme: Optional[str] = None,
    db: Session = Depends(get_db)
):
    """List all campaigns for a user"""
    query = db.query(Campaign).filter(Campaign.user_id == user_id)
    
    if system:
        query = query.filter(Campaign.system == system)
    if theme:
        query = query.filter(Campaign.theme == theme)
    
    campaigns = query.order_by(Campaign.updated_at.desc()).all()
    
    return [serialize_campaign(c, db, include_counts=True) for c in campaigns]


@router.get("/{campaign_id}")
def get_campaign(
    campaign_id: str,
    user_id: str = Query(...),
    db: Session = Depends(get_db)
):
    """Get a specific campaign with content counts"""
    campaign = db.query(Campaign).filter(
        Campaign.id == campaign_id,
        Campaign.user_id == user_id
    ).first()
    
    if not campaign:
        raise HTTPException(status_code=404, detail="Campaign not found")
    
    return serialize_campaign(campaign, db, include_counts=True)


@router.put("/{campaign_id}")
def update_campaign(
    campaign_id: str,
    data: CampaignUpdate,
    user_id: str = Query(...),
    db: Session = Depends(get_db)
):
    """Update a campaign"""
    campaign = db.query(Campaign).filter(
        Campaign.id == campaign_id,
        Campaign.user_id == user_id
    ).first()
    
    if not campaign:
        raise HTTPException(status_code=404, detail="Campaign not found")
    
    if data.name is not None:
        campaign.name = data.name
    if data.system is not None:
        campaign.system = data.system
    if data.theme is not None:
        campaign.theme = data.theme
    if data.description is not None:
        campaign.description = data.description
    if data.world_notes is not None:
        campaign.world_notes = json.dumps(data.world_notes)
    
    db.commit()
    db.refresh(campaign)
    
    return serialize_campaign(campaign, db, include_counts=True)


@router.delete("/{campaign_id}")
def delete_campaign(
    campaign_id: str,
    user_id: str = Query(...),
    unlink_content: bool = Query(default=True),
    db: Session = Depends(get_db)
):
    """Delete a campaign. By default, content is unlinked (not deleted)."""
    campaign = db.query(Campaign).filter(
        Campaign.id == campaign_id,
        Campaign.user_id == user_id
    ).first()
    
    if not campaign:
        raise HTTPException(status_code=404, detail="Campaign not found")
    
    if unlink_content:
        for entity_type, model in ENTITY_TYPES.items():
            db.query(model).filter(model.campaign_id == campaign_id).update(
                {"campaign_id": None}
            )
    
    db.delete(campaign)
    db.commit()
    
    return {"success": True, "message": "Campaign deleted"}


@router.get("/{campaign_id}/contents")
def get_campaign_contents(
    campaign_id: str,
    user_id: str = Query(...),
    entity_types: Optional[str] = Query(default=None, description="Comma-separated list of entity types to include"),
    db: Session = Depends(get_db)
):
    """Get all content linked to a campaign, grouped by type"""
    campaign = db.query(Campaign).filter(
        Campaign.id == campaign_id,
        Campaign.user_id == user_id
    ).first()
    
    if not campaign:
        raise HTTPException(status_code=404, detail="Campaign not found")
    
    types_to_fetch = entity_types.split(",") if entity_types else list(ENTITY_TYPES.keys())
    
    contents = {}
    for entity_type in types_to_fetch:
        if entity_type not in ENTITY_TYPES:
            continue
        
        model = ENTITY_TYPES[entity_type]
        items = db.query(model).filter(model.campaign_id == campaign_id).all()
        
        if items:
            contents[entity_type] = [serialize_entity(item, entity_type) for item in items]
    
    return {
        "campaign": serialize_campaign(campaign, db),
        "contents": contents
    }


def serialize_entity(entity, entity_type: str) -> Dict:
    """Serialize an entity based on its type"""
    base = {
        "id": entity.id,
        "campaign_id": entity.campaign_id,
        "created_at": entity.created_at.isoformat() if entity.created_at else None,
    }
    
    if entity_type == "creature":
        base.update({
            "name": entity.name,
            "kind": entity.kind,
            "cr": entity.cr,
            "hp": entity.hp,
            "system": entity.system,
            "portrait_path": entity.portrait_path,
        })
    elif entity_type == "item":
        base.update({
            "name": entity.name,
            "item_type": entity.item_type,
            "rarity": entity.rarity,
            "system": entity.system,
            "image_path": entity.image_path,
        })
    elif entity_type == "dungeon":
        base.update({
            "name": entity.name,
            "theme": entity.theme,
            "size": entity.size,
            "system": entity.system,
            "map_path": entity.map_path,
        })
    elif entity_type == "quest":
        base.update({
            "title": entity.title,
            "scope": entity.scope,
            "tone": entity.tone,
            "system": entity.system,
            "image_path": entity.image_path,
        })
    elif entity_type == "puzzle":
        base.update({
            "title": entity.title,
            "puzzle_type": entity.puzzle_type,
            "difficulty": entity.difficulty,
            "image_path": entity.image_path,
        })
    elif entity_type == "npc_web":
        base.update({
            "title": entity.title,
            "system": entity.system,
            "genre_theme": entity.genre_theme,
        })
    elif entity_type == "encounter_pack":
        base.update({
            "title": entity.title,
            "difficulty": entity.difficulty,
            "party_level": entity.party_level,
            "system": entity.system,
        })
    elif entity_type == "town":
        base.update({
            "name": entity.name,
            "settlement_type": entity.settlement_type,
            "size": entity.size,
            "system": entity.system,
            "image_path": entity.image_path,
        })
    elif entity_type == "full_quest":
        base.update({
            "title": entity.title,
            "length": entity.length,
            "focus": entity.focus,
            "system": entity.system,
        })
    elif entity_type == "creature_template":
        base.update({
            "template_name": entity.template_name,
            "template_type": entity.template_type,
            "system": entity.system,
        })
    elif entity_type == "d100_table":
        base.update({
            "title": entity.title,
            "table_type": entity.table_type,
            "system": entity.system,
        })
    elif entity_type == "faction":
        base.update({
            "name": entity.name,
            "faction_type": entity.faction_type,
            "scale": entity.scale,
            "system": entity.system,
            "image_path": entity.image_path,
        })
    elif entity_type == "magic_shop":
        base.update({
            "name": entity.name,
            "shop_tier": entity.shop_tier,
            "system": entity.system,
            "image_path": entity.image_path,
        })
    elif entity_type == "dungeon_room":
        base.update({
            "title": entity.title,
            "room_type": entity.room_type,
            "system": entity.system,
            "image_path": entity.image_path,
        })
    elif entity_type == "boss":
        base.update({
            "name": entity.name,
            "title": entity.title,
            "boss_type": entity.boss_type,
            "system": entity.system,
            "image_path": entity.image_path,
        })
    elif entity_type == "map_sketch":
        base.update({
            "title": entity.title,
            "map_type": entity.map_type,
            "complexity": entity.complexity,
            "system": entity.system,
            "image_path": entity.image_path,
        })
    elif entity_type == "spell":
        base.update({
            "name": entity.name,
            "spell_level": entity.spell_level,
            "school": entity.school,
            "system": entity.system,
            "image_path": entity.image_path,
        })
    elif entity_type == "calendar":
        base.update({
            "calendar_name": entity.calendar_name,
            "scope": entity.scope,
            "span": entity.span,
            "system": entity.system,
        })
    elif entity_type == "tavern":
        base.update({
            "name": entity.name,
            "establishment_type": entity.establishment_type,
            "reputation": entity.reputation,
            "system": entity.system,
            "image_path": entity.image_path,
        })
    elif entity_type == "loot":
        base.update({
            "name": entity.name,
            "tier": entity.tier,
            "loot_type": entity.loot_type,
            "system": entity.system,
            "image_path": entity.image_path,
        })
    
    return base


@router.post("/{campaign_id}/link")
def link_entities_to_campaign(
    campaign_id: str,
    data: LinkEntitiesRequest,
    user_id: str = Query(...),
    db: Session = Depends(get_db)
):
    """Link existing entities to a campaign"""
    campaign = db.query(Campaign).filter(
        Campaign.id == campaign_id,
        Campaign.user_id == user_id
    ).first()
    
    if not campaign:
        raise HTTPException(status_code=404, detail="Campaign not found")
    
    if data.entity_type not in ENTITY_TYPES:
        raise HTTPException(status_code=400, detail=f"Invalid entity type: {data.entity_type}")
    
    model = ENTITY_TYPES[data.entity_type]
    linked_count = 0
    
    for entity_id in data.entity_ids:
        entity = db.query(model).filter(
            model.id == entity_id,
            model.user_id == user_id
        ).first()
        
        if entity:
            entity.campaign_id = campaign_id
            linked_count += 1
    
    db.commit()
    
    return {
        "success": True,
        "linked_count": linked_count,
        "entity_type": data.entity_type
    }


@router.post("/{campaign_id}/unlink")
def unlink_entities_from_campaign(
    campaign_id: str,
    data: LinkEntitiesRequest,
    user_id: str = Query(...),
    db: Session = Depends(get_db)
):
    """Unlink entities from a campaign"""
    campaign = db.query(Campaign).filter(
        Campaign.id == campaign_id,
        Campaign.user_id == user_id
    ).first()
    
    if not campaign:
        raise HTTPException(status_code=404, detail="Campaign not found")
    
    if data.entity_type not in ENTITY_TYPES:
        raise HTTPException(status_code=400, detail=f"Invalid entity type: {data.entity_type}")
    
    model = ENTITY_TYPES[data.entity_type]
    unlinked_count = 0
    
    for entity_id in data.entity_ids:
        entity = db.query(model).filter(
            model.id == entity_id,
            model.campaign_id == campaign_id
        ).first()
        
        if entity:
            entity.campaign_id = None
            unlinked_count += 1
    
    db.commit()
    
    return {
        "success": True,
        "unlinked_count": unlinked_count,
        "entity_type": data.entity_type
    }


@router.get("/{campaign_id}/unlinked")
def get_unlinked_entities(
    campaign_id: str,
    user_id: str = Query(...),
    entity_types: Optional[str] = Query(default=None),
    db: Session = Depends(get_db)
):
    """Get entities owned by user that are NOT linked to any campaign"""
    campaign = db.query(Campaign).filter(
        Campaign.id == campaign_id,
        Campaign.user_id == user_id
    ).first()
    
    if not campaign:
        raise HTTPException(status_code=404, detail="Campaign not found")
    
    types_to_fetch = entity_types.split(",") if entity_types else list(ENTITY_TYPES.keys())
    
    unlinked = {}
    for entity_type in types_to_fetch:
        if entity_type not in ENTITY_TYPES:
            continue
        
        model = ENTITY_TYPES[entity_type]
        items = db.query(model).filter(
            model.user_id == user_id,
            model.campaign_id == None
        ).order_by(model.created_at.desc()).limit(50).all()
        
        if items:
            unlinked[entity_type] = [serialize_entity(item, entity_type) for item in items]
    
    return unlinked
