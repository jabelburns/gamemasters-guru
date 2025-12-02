from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session
from pydantic import BaseModel
from typing import Optional, List
from app.database import get_db
from app import models
from app.services.ai import AIService
from app.game_config.game_systems import VALID_SYSTEM_IDS
from app.services.user_state import check_and_increment_generation
from app.utils.object_storage import ObjectStorageService, OBJECT_STORAGE_AVAILABLE
import json
import os

router = APIRouter(prefix="/api/items", tags=["items"])
ai = AIService()


class ItemCreate(BaseModel):
    system: str = "DND_5E"  # DND_5E, DND_3_5E, or PF2E
    item_type: str  # Weapon, Armor, Consumable, Relic, Artifact, Other
    rarity: str  # Common, Uncommon, Rare, Very Rare, Legendary, Artifact
    theme_tags: Optional[List[str]] = []
    genre_theme: str = "fantasy"  # Genre/setting theme (fantasy, sci-fi, horror, etc.)


class ItemOut(BaseModel):
    id: str
    name: str
    system: str
    item_type: str
    rarity: str
    theme_tags: List[str]
    attunement: bool
    item_level: int
    bulk: str
    pf2e_traits: List[str]
    activation: str
    effects: str
    drawbacks: str
    flavor: str
    lore: str
    stats: dict
    image_path: Optional[str]
    image_prompt: Optional[str]
    share_status: str
    created_at: str


def serialize_item(item: models.Item) -> dict:
    """Convert Item model to API response format"""
    def parse_json_field(val, default):
        if val is None:
            return default
        if isinstance(val, (list, dict)):
            return val
        try:
            return json.loads(val)
        except:
            return default
    
    return {
        "id": item.id,
        "name": item.name,
        "system": item.system or "DND_5E",
        "item_type": item.item_type,
        "rarity": item.rarity,
        "theme_tags": parse_json_field(item.theme_tags, []),
        "attunement": item.attunement or False,
        "item_level": item.item_level or 1,
        "bulk": item.bulk or "1",
        "pf2e_traits": parse_json_field(item.pf2e_traits, []),
        "activation": item.activation or "",
        "effects": item.effects or "",
        "drawbacks": item.drawbacks or "",
        "flavor": item.flavor or "",
        "lore": item.lore or "",
        "stats": parse_json_field(item.stats, {}),
        "image_path": item.image_path,
        "image_prompt": item.image_prompt or "",
        "share_status": item.share_status or "private",
        "created_at": item.created_at.isoformat() if item.created_at else ""
    }


@router.post("/")
def create_item(payload: ItemCreate, db: Session = Depends(get_db)):
    """
    Generate a new magic item using AI.
    COST-OPTIMIZED: Uses unified Responses API for single-call generation (stats + image).
    Uses the same daily generation limit as creatures.
    """
    # For now, use anonymous user (can be enhanced with auth later)
    anon_user = db.query(models.User).filter(models.User.anon == True).first()
    if not anon_user:
        anon_user = models.User(anon=True)
        db.add(anon_user)
        db.commit()
        db.refresh(anon_user)
    
    # Check generation limits
    limit_check = check_and_increment_generation(db, anon_user.id)
    if not limit_check["allowed"]:
        raise HTTPException(
            status_code=402,
            detail={
                "error": "generation_limit_reached",
                "message": "You've used all your free generations for today.",
                "generations_today": limit_check["generations_today"],
                "limit": limit_check["limit"],
                "is_premium": limit_check["is_premium"]
            }
        )
    
    # Generate item AND image in single API call (cost-optimized)
    try:
        item_data = ai.generate_item_unified(
            system=payload.system,
            item_type=payload.item_type,
            rarity=payload.rarity,
            theme_tags=payload.theme_tags or [],
            out_dir="generated",
            genre_theme=payload.genre_theme
        )
    except Exception as e:
        print(f"[ERROR] Item generation failed: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Item generation failed: {str(e)}")
    
    # Handle image upload to object storage if available
    local_image_path = item_data.get("image_path")
    final_image_path = None
    
    if local_image_path and os.path.exists(local_image_path):
        try:
            if OBJECT_STORAGE_AVAILABLE:
                storage = ObjectStorageService()
                storage_key = storage.upload_image(local_image_path, f"items/{os.path.basename(local_image_path)}")
                if storage_key:
                    final_image_path = f"/storage/{storage_key}"
                    print(f"[ITEMS] Image uploaded to storage: {final_image_path}")
                else:
                    final_image_path = f"/generated/{os.path.basename(local_image_path)}"
            else:
                final_image_path = f"/generated/{os.path.basename(local_image_path)}"
        except Exception as e:
            print(f"[WARNING] Image upload failed, using local path: {e}")
            final_image_path = f"/generated/{os.path.basename(local_image_path)}"
    
    # Create the item in database
    item = models.Item(
        user_id=anon_user.id,
        name=item_data.get("name", "Unknown Item"),
        system=payload.system,
        item_type=payload.item_type,
        rarity=payload.rarity,
        theme_tags=json.dumps(payload.theme_tags or []),
        attunement=item_data.get("attunement", False),
        item_level=item_data.get("item_level", 1),
        bulk=item_data.get("bulk", "1"),
        pf2e_traits=json.dumps(item_data.get("pf2e_traits", [])),
        activation=item_data.get("activation", ""),
        effects=item_data.get("effects", ""),
        drawbacks=item_data.get("drawbacks", ""),
        flavor=item_data.get("flavor", ""),
        lore=item_data.get("lore", ""),
        stats=json.dumps(item_data.get("stats", {})),
        image_prompt=item_data.get("image_prompt", ""),
        image_path=final_image_path
    )
    
    db.add(item)
    db.commit()
    db.refresh(item)
    
    print(f"[API] Created item: {item.name} (unified call - 1 API request for stats + image)")
    
    return serialize_item(item)


@router.get("/")
def list_items(db: Session = Depends(get_db), system: Optional[str] = None):
    """List all items, optionally filtered by system"""
    query = db.query(models.Item)
    if system:
        query = query.filter(models.Item.system == system)
    items = query.order_by(models.Item.created_at.desc()).all()
    return [serialize_item(item) for item in items]


@router.get("/{item_id}")
def get_item(item_id: str, db: Session = Depends(get_db), shared: bool = False):
    """Get a specific item by ID. If shared=true, only returns public items."""
    item = db.get(models.Item, item_id)
    if not item:
        raise HTTPException(status_code=404, detail="Item not found")
    if shared and item.share_status != "public":
        raise HTTPException(status_code=404, detail="Item not found or not shared")
    return serialize_item(item)


@router.delete("/{item_id}")
def delete_item(item_id: str, db: Session = Depends(get_db)):
    """Delete an item"""
    item = db.get(models.Item, item_id)
    if not item:
        raise HTTPException(status_code=404, detail="Item not found")
    db.delete(item)
    db.commit()
    return {"status": "deleted", "id": item_id}


@router.get("/{item_id}/pdf")
def get_item_pdf(item_id: str, db: Session = Depends(get_db), shared: bool = False):
    """Generate and download PDF for an item. If shared=true, only returns public items."""
    from app.services.pdfs import item_pdf
    
    item = db.get(models.Item, item_id)
    if not item:
        raise HTTPException(status_code=404, detail="Item not found")
    if shared and item.share_status != "public":
        raise HTTPException(status_code=404, detail="Item not found or not shared")
    
    # Generate PDF on demand
    pdf_path = item_pdf(serialize_item(item))
    
    return FileResponse(
        pdf_path,
        media_type="application/pdf",
        filename=f"{item.name.replace(' ', '_')}_stats.pdf"
    )


@router.post("/{item_id}/share")
def toggle_item_share(item_id: str, db: Session = Depends(get_db)):
    """Toggle item between private and public sharing"""
    item = db.get(models.Item, item_id)
    if not item:
        raise HTTPException(status_code=404, detail="Item not found")
    
    new_status = "public" if item.share_status == "private" else "private"
    item.share_status = new_status
    db.commit()
    
    return {
        "id": item.id,
        "share_status": new_status,
        "message": f"Item is now {new_status}"
    }


class ItemClonePayload(BaseModel):
    """Payload for cloning an item with optional edits"""
    name: Optional[str] = None
    item_type: Optional[str] = None
    effects: Optional[str] = None
    drawbacks: Optional[str] = None
    flavor: Optional[str] = None
    lore: Optional[str] = None
    rarity: Optional[str] = None
    attunement: Optional[bool] = None
    item_level: Optional[int] = None


@router.post("/{item_id}/clone")
def clone_item(item_id: str, payload: ItemClonePayload, db: Session = Depends(get_db)):
    """
    Clone an item with optional edits. Creates a copy that references the original.
    The original is preserved unchanged.
    """
    original = db.get(models.Item, item_id)
    if not original:
        raise HTTPException(status_code=404, detail="Item not found")
    
    cloned = models.Item(
        user_id=original.user_id,
        copied_from_id=original.id,
        name=payload.name if payload.name else f"{original.name} (Copy)",
        system=original.system,
        item_type=payload.item_type if payload.item_type else original.item_type,
        rarity=payload.rarity if payload.rarity else original.rarity,
        theme_tags=original.theme_tags,
        attunement=payload.attunement if payload.attunement is not None else original.attunement,
        item_level=payload.item_level if payload.item_level else original.item_level,
        bulk=original.bulk,
        pf2e_traits=original.pf2e_traits,
        activation=original.activation,
        effects=payload.effects if payload.effects else original.effects,
        drawbacks=payload.drawbacks if payload.drawbacks else original.drawbacks,
        flavor=payload.flavor if payload.flavor else original.flavor,
        lore=payload.lore if payload.lore else original.lore,
        stats=original.stats,
        image_path=original.image_path,
        image_prompt=original.image_prompt,
        share_status=original.share_status
    )
    
    db.add(cloned)
    db.commit()
    db.refresh(cloned)
    
    print(f"[ITEMS] Cloned item '{original.name}' -> '{cloned.name}' (id: {cloned.id})")
    
    return serialize_item(cloned)
