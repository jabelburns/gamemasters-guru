"""
Sharing Router for GameMasters.guru

Provides public sharing functionality for campaigns and individual entities.
Supports:
1. Campaign sharing with player-safe filtering (hides GM notes, secrets)
2. Individual entity sharing (creatures, NPCs, items, etc.)
3. Shareable slug-based URLs
4. Optional expiration dates
5. Public/private visibility controls
"""

from fastapi import APIRouter, Depends, HTTPException, Request, Query
from fastapi.responses import HTMLResponse
from sqlalchemy.orm import Session
from pydantic import BaseModel
from typing import Optional, List, Dict, Any
from datetime import datetime, timedelta
import secrets
import string

from app.database import get_db
from app import models
from app.routers.auth import get_current_user_required, get_current_user_optional

router = APIRouter(prefix="/api/share", tags=["sharing"])


def generate_slug(length: int = 8) -> str:
    chars = string.ascii_lowercase + string.digits
    return ''.join(secrets.choice(chars) for _ in range(length))


GM_SECRET_FIELDS_LOWER = {
    "gmnotes", "gm_notes", "gmNotes",
    "secret", "secrets",
    "secretmotivation", "secret_motivation",
    "hiddeninfo", "hidden_info",
    "aisecrets", "ai_secrets",
    "privatenotes", "private_notes",
    "dmnotes", "dm_notes",
    "hiddenplot", "hidden_plot",
    "trueidentity", "true_identity",
    "hiddenagenda", "hidden_agenda",
    "secretbackstory", "secret_backstory",
    "motivation", "motivations",
    "hiddentraits", "hidden_traits",
    "trueform", "true_form",
    "realname", "real_name",
    "internalplan", "internal_plan",
    "gmonly", "gm_only",
    "privateinfo", "private_info",
}

GM_SECRET_PREFIXES = ("secret", "hidden", "private", "gm", "dm", "_")


def filter_gm_secrets(data: Any, recursive: bool = True) -> Any:
    if isinstance(data, dict):
        filtered = {}
        for key, value in data.items():
            key_lower = key.lower()
            if key_lower in GM_SECRET_FIELDS_LOWER:
                continue
            if key.startswith("_"):
                continue
            if any(key_lower.startswith(prefix) for prefix in GM_SECRET_PREFIXES):
                continue
            if recursive and isinstance(value, (dict, list)):
                filtered[key] = filter_gm_secrets(value, recursive=True)
            else:
                filtered[key] = value
        return filtered
    elif isinstance(data, list):
        return [filter_gm_secrets(item, recursive=True) for item in data]
    else:
        return data


def filter_session_entries(entries: List[Dict], is_owner: bool = False) -> List[Dict]:
    if is_owner:
        return entries
    
    filtered = []
    for entry in entries:
        if not entry.get("isPinned", False):
            continue
        
        filtered_entry = {
            "id": entry.get("id"),
            "type": entry.get("type"),
            "label": entry.get("label"),
            "content": filter_gm_secrets(entry.get("content", {})),
            "createdAt": entry.get("createdAt"),
            "isPinned": entry.get("isPinned"),
        }
        filtered.append(filtered_entry)
    
    return filtered


class CreateShareLinkRequest(BaseModel):
    entity_type: str
    entity_id: str
    campaign_id: Optional[str] = None
    label: Optional[str] = None
    expires_in_days: Optional[int] = None


class CreateShareLinkResponse(BaseModel):
    ok: bool
    slug: str
    share_url: str
    expires_at: Optional[str] = None


class ShareLinkInfo(BaseModel):
    slug: str
    entity_type: str
    entity_id: str
    campaign_id: Optional[str]
    label: Optional[str]
    created_at: str
    expires_at: Optional[str]
    view_count: int
    share_url: str


class ListShareLinksResponse(BaseModel):
    ok: bool
    shares: List[ShareLinkInfo]


@router.post("/create", response_model=CreateShareLinkResponse)
async def create_share_link(
    request: Request,
    data: CreateShareLinkRequest,
    db: Session = Depends(get_db)
):
    user = get_current_user_required(request, db)
    
    while True:
        slug = generate_slug(8)
        existing = db.query(models.SharedLink).filter(models.SharedLink.slug == slug).first()
        if not existing:
            break
    
    expires_at = None
    if data.expires_in_days and data.expires_in_days > 0:
        expires_at = datetime.utcnow() + timedelta(days=data.expires_in_days)
    
    share = models.SharedLink(
        slug=slug,
        user_id=user.id,
        entity_type=data.entity_type,
        entity_id=data.entity_id,
        campaign_id=data.campaign_id,
        label=data.label or f"Shared {data.entity_type}",
        expires_at=expires_at
    )
    db.add(share)
    db.commit()
    db.refresh(share)
    
    host = request.headers.get("host", "localhost:5000")
    protocol = "https" if "replit" in host or request.headers.get("x-forwarded-proto") == "https" else "http"
    share_url = f"{protocol}://{host}/s/{slug}"
    
    return CreateShareLinkResponse(
        ok=True,
        slug=slug,
        share_url=share_url,
        expires_at=expires_at.isoformat() if expires_at else None
    )


@router.get("/list", response_model=ListShareLinksResponse)
async def list_share_links(
    request: Request,
    db: Session = Depends(get_db)
):
    user = get_current_user_required(request, db)
    
    shares = db.query(models.SharedLink).filter(
        models.SharedLink.user_id == user.id
    ).order_by(models.SharedLink.created_at.desc()).all()
    
    host = request.headers.get("host", "localhost:5000")
    protocol = "https" if "replit" in host or request.headers.get("x-forwarded-proto") == "https" else "http"
    
    share_infos = []
    for share in shares:
        share_infos.append(ShareLinkInfo(
            slug=share.slug,
            entity_type=share.entity_type,
            entity_id=share.entity_id,
            campaign_id=share.campaign_id,
            label=share.label,
            created_at=share.created_at.isoformat() if share.created_at else None,
            expires_at=share.expires_at.isoformat() if share.expires_at else None,
            view_count=share.view_count or 0,
            share_url=f"{protocol}://{host}/s/{share.slug}"
        ))
    
    return ListShareLinksResponse(ok=True, shares=share_infos)


@router.delete("/{slug}")
async def delete_share_link(
    request: Request,
    slug: str,
    db: Session = Depends(get_db)
):
    user = get_current_user_required(request, db)
    
    share = db.query(models.SharedLink).filter(
        models.SharedLink.slug == slug,
        models.SharedLink.user_id == user.id
    ).first()
    
    if not share:
        raise HTTPException(status_code=404, detail="Share link not found")
    
    db.delete(share)
    db.commit()
    
    return {"ok": True, "message": "Share link deleted"}


@router.get("/public/{slug}")
async def get_shared_content(
    request: Request,
    slug: str,
    db: Session = Depends(get_db)
):
    share = db.query(models.SharedLink).filter(models.SharedLink.slug == slug).first()
    
    if not share:
        raise HTTPException(status_code=404, detail="Share not found")
    
    if share.expires_at and share.expires_at < datetime.utcnow():
        raise HTTPException(status_code=410, detail="This share link has expired")
    
    share.view_count = (share.view_count or 0) + 1
    share.last_viewed_at = datetime.utcnow()
    db.commit()
    
    current_user = get_current_user_optional(request, db)
    is_owner = current_user and current_user.id == share.user_id
    
    content = None
    entity_type = share.entity_type.lower()
    
    if entity_type == "campaign":
        cloud_state = db.query(models.CloudState).filter(
            models.CloudState.user_id == share.user_id
        ).first()
        
        if cloud_state:
            import json
            state_data = json.loads(cloud_state.state_data)
            campaigns = state_data.get("campaign", {}).get("campaigns", [])
            
            for campaign in campaigns:
                if campaign.get("id") == share.entity_id:
                    content = {
                        "id": campaign.get("id"),
                        "name": campaign.get("name"),
                        "description": campaign.get("description"),
                        "system": campaign.get("system"),
                        "genreTheme": campaign.get("genreTheme"),
                        "createdAt": campaign.get("createdAt"),
                        "worldSeed": filter_gm_secrets(campaign.get("worldSeed")) if not is_owner else campaign.get("worldSeed"),
                    }
                    
                    session_entries = state_data.get("campaign", {}).get("sessionEntries", [])
                    campaign_entries = [e for e in session_entries if e.get("campaignId") == share.entity_id]
                    content["entries"] = filter_session_entries(campaign_entries, is_owner)
                    break
    
    elif entity_type == "creature":
        creature = db.query(models.Creature).filter(models.Creature.id == share.entity_id).first()
        if creature:
            content = {
                "id": creature.id,
                "name": creature.name,
                "kind": creature.kind,
                "mode": creature.mode,
                "system": creature.system,
                "role": creature.role,
                "cr": creature.cr,
                "cr_value": creature.cr_value,
                "ac": creature.ac,
                "hp": creature.hp,
                "hp_dice": creature.hp_dice,
                "speed": creature.speed,
                "str": creature.str,
                "dex": creature.dex,
                "con": creature.con,
                "int": creature.int,
                "wis": creature.wis,
                "cha": creature.cha,
                "abilities": creature.abilities,
                "traits": creature.traits,
                "skills": creature.skills,
                "senses": creature.senses,
                "resistances": creature.resistances,
                "features": creature.features,
                "actions": creature.actions,
                "attacks": creature.attacks,
                "spells": creature.spells,
                "bonus_actions": creature.bonus_actions,
                "legendary_actions": creature.legendary_actions,
                "legendary_resistance": creature.legendary_resistance,
                "lore": creature.lore,
                "portrait_path": creature.portrait_path,
                "token_path": creature.token_path,
            }
    
    elif entity_type == "item":
        item = db.query(models.Item).filter(models.Item.id == share.entity_id).first()
        if item:
            content = {
                "id": item.id,
                "name": item.name,
                "type": item.type,
                "rarity": item.rarity,
                "system": item.system,
                "description": item.description,
                "mechanics": item.mechanics,
                "lore": item.lore,
                "value": item.value,
                "image_path": item.image_path,
            }
    
    elif entity_type == "session_entry":
        cloud_state = db.query(models.CloudState).filter(
            models.CloudState.user_id == share.user_id
        ).first()
        
        if cloud_state:
            import json
            state_data = json.loads(cloud_state.state_data)
            session_entries = state_data.get("campaign", {}).get("sessionEntries", [])
            
            for entry in session_entries:
                if entry.get("id") == share.entity_id:
                    if is_owner:
                        content = entry
                    else:
                        content = {
                            "id": entry.get("id"),
                            "type": entry.get("type"),
                            "label": entry.get("label"),
                            "content": filter_gm_secrets(entry.get("content", {})),
                            "createdAt": entry.get("createdAt"),
                        }
                    break
    
    if content is None:
        raise HTTPException(status_code=404, detail="Shared content not found")
    
    return {
        "ok": True,
        "entity_type": share.entity_type,
        "label": share.label,
        "content": content,
        "created_at": share.created_at.isoformat() if share.created_at else None,
        "is_owner": is_owner,
        "owner_display_name": share.user.display_name if share.user else None
    }
