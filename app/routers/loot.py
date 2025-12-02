"""
Loot Generator API Router
Generates treasure bundles with coins, mundane items, and magic items.
"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel
from typing import Optional, List
import json

from app.database import get_db
from app import models
from app.services.ai import AIService
from app.game_config.game_systems import VALID_SYSTEM_IDS
from app.config import settings
from app.utils.object_storage import ObjectStorageService, OBJECT_STORAGE_AVAILABLE
import os

router = APIRouter(prefix="/api/loot", tags=["loot"])

DEFAULT_USER_ID = "default_user"

def ensure_default_user(db: Session) -> str:
    """Ensure default_user exists, create if not."""
    user = db.query(models.User).filter(models.User.id == DEFAULT_USER_ID).first()
    if not user:
        user = models.User(id=DEFAULT_USER_ID, anon=True)
        db.add(user)
        db.commit()
    return DEFAULT_USER_ID


class LootGenerateRequest(BaseModel):
    system: str = "DND_5E"
    tier: str = "Standard"
    party_level: int = 5
    loot_type: str = "General Treasure"
    theme: str = "General"
    associated_creature_id: Optional[str] = None
    associated_dungeon_id: Optional[str] = None
    tags: List[str] = []
    genre_theme: str = "fantasy"  # Genre/setting theme (fantasy, sci-fi, horror, etc.)


class LootResponse(BaseModel):
    id: str
    name: str
    system: str
    tier: str
    party_level: int
    loot_type: str
    theme: str
    contents: dict
    lore: str
    tags: List[str]
    created_at: str

    class Config:
        from_attributes = True


@router.post("/")
def generate_loot(request: LootGenerateRequest, db: Session = Depends(get_db)):
    """Generate a new loot bundle using AI."""
    user_id = ensure_default_user(db)
    
    creature_name = None
    dungeon_name = None
    
    if request.associated_creature_id:
        creature = db.query(models.Creature).filter(
            models.Creature.id == request.associated_creature_id
        ).first()
        if creature:
            creature_name = creature.name
    
    if request.associated_dungeon_id:
        dungeon = db.query(models.Dungeon).filter(
            models.Dungeon.id == request.associated_dungeon_id
        ).first()
        if dungeon:
            dungeon_name = dungeon.name
    
    ai = AIService()
    loot_data = ai.generate_loot(
        system=request.system,
        tier=request.tier,
        party_level=request.party_level,
        loot_type=request.loot_type,
        theme=request.theme,
        creature_name=creature_name,
        dungeon_name=dungeon_name,
        genre_theme=request.genre_theme
    )
    
    loot_name = loot_data.get("name", f"{request.theme} {request.loot_type}")
    
    # Generate image for the loot
    local_image_path, image_prompt = ai.generate_loot_image(
        loot_name=loot_name,
        theme=request.theme,
        tier=request.tier,
        loot_type=request.loot_type,
        out_dir=settings.UPLOAD_DIR,
        genre_theme=request.genre_theme
    )
    
    # Handle image upload to object storage if available
    final_image_path = None
    if local_image_path and os.path.exists(local_image_path):
        try:
            if OBJECT_STORAGE_AVAILABLE:
                storage = ObjectStorageService()
                storage_key = storage.upload_image(local_image_path, f"loot/{os.path.basename(local_image_path)}")
                if storage_key:
                    final_image_path = f"/storage/{storage_key}"
                    print(f"[LOOT] Image uploaded to storage: {final_image_path}")
                else:
                    final_image_path = f"/generated/{os.path.basename(local_image_path)}"
            else:
                final_image_path = f"/generated/{os.path.basename(local_image_path)}"
        except Exception as e:
            print(f"[WARNING] Loot image upload failed: {e}")
            final_image_path = f"/generated/{os.path.basename(local_image_path)}"
    
    loot = models.LootBundle(
        user_id=user_id,
        name=loot_name,
        system=request.system,
        tier=request.tier,
        party_level=request.party_level,
        loot_type=request.loot_type,
        theme=request.theme,
        associated_creature_id=request.associated_creature_id,
        associated_dungeon_id=request.associated_dungeon_id,
        contents=json.dumps(loot_data.get("contents", {})),
        lore=loot_data.get("lore", ""),
        tags=json.dumps(request.tags),
        image_path=final_image_path,
        image_prompt=image_prompt
    )
    
    db.add(loot)
    db.commit()
    db.refresh(loot)
    
    return {
        "id": loot.id,
        "name": loot.name,
        "system": loot.system,
        "tier": loot.tier,
        "party_level": loot.party_level,
        "loot_type": loot.loot_type,
        "theme": loot.theme,
        "contents": json.loads(loot.contents) if loot.contents else {},
        "lore": loot.lore,
        "tags": json.loads(loot.tags) if loot.tags else [],
        "associated_creature_id": loot.associated_creature_id,
        "associated_dungeon_id": loot.associated_dungeon_id,
        "image_path": loot.image_path,
        "image_prompt": loot.image_prompt,
        "created_at": loot.created_at.isoformat() if loot.created_at else None
    }


@router.get("/")
def list_loot(
    system: Optional[str] = None,
    limit: int = 50,
    offset: int = 0,
    db: Session = Depends(get_db)
):
    """List all loot bundles, optionally filtered by system."""
    user_id = ensure_default_user(db)
    
    query = db.query(models.LootBundle).filter(
        models.LootBundle.user_id == user_id
    )
    
    if system:
        query = query.filter(models.LootBundle.system == system)
    
    total = query.count()
    loot_items = query.order_by(models.LootBundle.created_at.desc()).offset(offset).limit(limit).all()
    
    return {
        "items": [
            {
                "id": loot.id,
                "name": loot.name,
                "system": loot.system,
                "tier": loot.tier,
                "party_level": loot.party_level,
                "loot_type": loot.loot_type,
                "theme": loot.theme,
                "tags": json.loads(loot.tags) if loot.tags else [],
                "image_path": loot.image_path,
                "created_at": loot.created_at.isoformat() if loot.created_at else None
            }
            for loot in loot_items
        ],
        "total": total,
        "limit": limit,
        "offset": offset
    }


@router.get("/{loot_id}")
def get_loot(loot_id: str, db: Session = Depends(get_db), shared: bool = False):
    """Get a specific loot bundle by ID. If shared=true, only returns public loot."""
    loot = db.query(models.LootBundle).filter(models.LootBundle.id == loot_id).first()
    
    if not loot:
        raise HTTPException(status_code=404, detail="Loot bundle not found")
    if shared and loot.share_status != "public":
        raise HTTPException(status_code=404, detail="Loot not found or not shared")
    
    return {
        "id": loot.id,
        "name": loot.name,
        "system": loot.system,
        "tier": loot.tier,
        "party_level": loot.party_level,
        "loot_type": loot.loot_type,
        "theme": loot.theme,
        "contents": json.loads(loot.contents) if loot.contents else {},
        "lore": loot.lore,
        "tags": json.loads(loot.tags) if loot.tags else [],
        "associated_creature_id": loot.associated_creature_id,
        "associated_dungeon_id": loot.associated_dungeon_id,
        "image_path": loot.image_path,
        "image_prompt": loot.image_prompt,
        "pdf_path": loot.pdf_path,
        "created_at": loot.created_at.isoformat() if loot.created_at else None
    }


@router.delete("/{loot_id}")
def delete_loot(loot_id: str, db: Session = Depends(get_db)):
    """Delete a loot bundle."""
    loot = db.query(models.LootBundle).filter(models.LootBundle.id == loot_id).first()
    
    if not loot:
        raise HTTPException(status_code=404, detail="Loot bundle not found")
    
    db.delete(loot)
    db.commit()
    
    return {"success": True, "message": "Loot bundle deleted"}


@router.get("/{loot_id}/pdf")
def get_loot_pdf(loot_id: str, db: Session = Depends(get_db), shared: bool = False):
    """Generate and return a PDF for a loot bundle. If shared=true, only returns public loot."""
    from fastapi.responses import FileResponse
    from app.services.pdfs import loot_pdf
    
    loot = db.query(models.LootBundle).filter(models.LootBundle.id == loot_id).first()
    
    if not loot:
        raise HTTPException(status_code=404, detail="Loot bundle not found")
    if shared and loot.share_status != "public":
        raise HTTPException(status_code=404, detail="Loot not found or not shared")
    
    loot_dict = {
        "id": loot.id,
        "name": loot.name,
        "system": loot.system,
        "tier": loot.tier,
        "party_level": loot.party_level,
        "loot_type": loot.loot_type,
        "theme": loot.theme,
        "contents": json.loads(loot.contents) if loot.contents else {},
        "lore": loot.lore
    }
    
    pdf_path = loot_pdf(loot_dict, out_dir=settings.EXPORT_DIR)
    
    loot.pdf_path = pdf_path
    db.commit()
    
    return FileResponse(
        pdf_path,
        media_type="application/pdf",
        filename=f"loot_{loot.name.replace(' ', '_')}.pdf"
    )


@router.post("/{loot_id}/share")
def toggle_loot_share(loot_id: str, db: Session = Depends(get_db)):
    """Toggle loot bundle between private and public sharing"""
    loot = db.query(models.LootBundle).filter(models.LootBundle.id == loot_id).first()
    if not loot:
        raise HTTPException(status_code=404, detail="Loot bundle not found")
    
    new_status = "public" if loot.share_status == "private" else "private"
    loot.share_status = new_status
    db.commit()
    
    return {
        "id": loot.id,
        "share_status": new_status,
        "message": f"Loot bundle is now {new_status}"
    }


class LootClonePayload(BaseModel):
    """Payload for cloning loot with optional edits"""
    name: Optional[str] = None
    loot_type: Optional[str] = None
    tier: Optional[str] = None
    contents: Optional[dict] = None
    lore: Optional[str] = None


@router.post("/{loot_id}/clone")
def clone_loot(loot_id: str, payload: LootClonePayload, db: Session = Depends(get_db)):
    """
    Clone a loot bundle with optional edits. Creates a copy that references the original.
    The original is preserved unchanged.
    """
    original = db.query(models.LootBundle).filter(models.LootBundle.id == loot_id).first()
    if not original:
        raise HTTPException(status_code=404, detail="Loot bundle not found")
    
    cloned = models.LootBundle(
        user_id=original.user_id,
        copied_from_id=original.id,
        name=payload.name if payload.name else f"{original.name} (Copy)",
        system=original.system,
        tier=payload.tier if payload.tier else original.tier,
        party_level=original.party_level,
        loot_type=payload.loot_type if payload.loot_type else original.loot_type,
        theme=original.theme,
        associated_creature_id=original.associated_creature_id,
        associated_dungeon_id=original.associated_dungeon_id,
        contents=json.dumps(payload.contents) if payload.contents else original.contents,
        lore=payload.lore if payload.lore else original.lore,
        tags=original.tags,
        image_path=original.image_path,
        image_prompt=original.image_prompt,
        share_status=original.share_status
    )
    
    db.add(cloned)
    db.commit()
    db.refresh(cloned)
    
    print(f"[LOOT] Cloned loot '{original.name}' -> '{cloned.name}' (id: {cloned.id})")
    
    return {
        "id": cloned.id,
        "name": cloned.name,
        "system": cloned.system,
        "tier": cloned.tier,
        "party_level": cloned.party_level,
        "loot_type": cloned.loot_type,
        "theme": cloned.theme,
        "contents": json.loads(cloned.contents) if cloned.contents else {},
        "lore": cloned.lore,
        "tags": json.loads(cloned.tags) if cloned.tags else [],
        "image_path": cloned.image_path,
        "created_at": cloned.created_at.isoformat() if cloned.created_at else None
    }
