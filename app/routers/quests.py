"""
Quest Generator API Router
Generates quests with hooks, objectives, steps, and rewards.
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

router = APIRouter(prefix="/api/quests", tags=["quests"])

DEFAULT_USER_ID = "default_user"

def ensure_default_user(db: Session) -> str:
    """Ensure default_user exists, create if not."""
    user = db.query(models.User).filter(models.User.id == DEFAULT_USER_ID).first()
    if not user:
        user = models.User(id=DEFAULT_USER_ID, anon=True)
        db.add(user)
        db.commit()
    return DEFAULT_USER_ID


class QuestGenerateRequest(BaseModel):
    system: str = "DND_5E"
    scope: str = "Standard"
    tone: str = "Heroic"
    associated_creature_id: Optional[str] = None
    associated_dungeon_id: Optional[str] = None
    associated_loot_id: Optional[str] = None
    tags: List[str] = []
    genre_theme: str = "fantasy"  # Genre/setting theme (fantasy, sci-fi, horror, etc.)


class QuestResponse(BaseModel):
    id: str
    title: str
    system: str
    scope: str
    tone: str
    hook: str
    objective: str
    steps: List[dict]
    rewards: str
    tags: List[str]
    created_at: str

    class Config:
        from_attributes = True


@router.post("/")
def generate_quest(request: QuestGenerateRequest, db: Session = Depends(get_db)):
    """Generate a new quest using AI."""
    user_id = ensure_default_user(db)
    
    creature_name = None
    dungeon_name = None
    loot_name = None
    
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
    
    if request.associated_loot_id:
        loot = db.query(models.LootBundle).filter(
            models.LootBundle.id == request.associated_loot_id
        ).first()
        if loot:
            loot_name = loot.name
    
    ai = AIService()
    quest_data = ai.generate_quest(
        system=request.system,
        scope=request.scope,
        tone=request.tone,
        creature_name=creature_name,
        dungeon_name=dungeon_name,
        loot_name=loot_name,
        genre_theme=request.genre_theme
    )
    
    quest_title = quest_data.get("title", f"The {request.tone} Quest")
    
    # Generate image for the quest
    local_image_path, image_prompt = ai.generate_quest_image(
        quest_title=quest_title,
        tone=request.tone,
        scope=request.scope,
        out_dir=settings.UPLOAD_DIR,
        genre_theme=request.genre_theme
    )
    
    # Handle image upload to object storage if available
    final_image_path = None
    if local_image_path and os.path.exists(local_image_path):
        try:
            if OBJECT_STORAGE_AVAILABLE:
                storage = ObjectStorageService()
                storage_key = storage.upload_image(local_image_path, f"quests/{os.path.basename(local_image_path)}")
                if storage_key:
                    final_image_path = f"/storage/{storage_key}"
                    print(f"[QUEST] Image uploaded to storage: {final_image_path}")
                else:
                    final_image_path = f"/generated/{os.path.basename(local_image_path)}"
            else:
                final_image_path = f"/generated/{os.path.basename(local_image_path)}"
        except Exception as e:
            print(f"[WARNING] Quest image upload failed: {e}")
            final_image_path = f"/generated/{os.path.basename(local_image_path)}"
    
    quest = models.Quest(
        user_id=user_id,
        title=quest_title,
        system=request.system,
        scope=request.scope,
        tone=request.tone,
        associated_creature_id=request.associated_creature_id,
        associated_dungeon_id=request.associated_dungeon_id,
        associated_loot_id=request.associated_loot_id,
        hook=quest_data.get("hook", ""),
        objective=quest_data.get("objective", ""),
        steps=json.dumps(quest_data.get("steps", [])),
        rewards=quest_data.get("rewards", ""),
        tags=json.dumps(request.tags),
        image_path=final_image_path,
        image_prompt=image_prompt
    )
    
    db.add(quest)
    db.commit()
    db.refresh(quest)
    
    return {
        "id": quest.id,
        "title": quest.title,
        "system": quest.system,
        "scope": quest.scope,
        "tone": quest.tone,
        "hook": quest.hook,
        "objective": quest.objective,
        "steps": json.loads(quest.steps) if quest.steps else [],
        "rewards": quest.rewards,
        "tags": json.loads(quest.tags) if quest.tags else [],
        "associated_creature_id": quest.associated_creature_id,
        "associated_dungeon_id": quest.associated_dungeon_id,
        "associated_loot_id": quest.associated_loot_id,
        "image_path": quest.image_path,
        "image_prompt": quest.image_prompt,
        "created_at": quest.created_at.isoformat() if quest.created_at else None
    }


@router.get("/")
def list_quests(
    system: Optional[str] = None,
    limit: int = 50,
    offset: int = 0,
    db: Session = Depends(get_db)
):
    """List all quests, optionally filtered by system."""
    user_id = ensure_default_user(db)
    
    query = db.query(models.Quest).filter(
        models.Quest.user_id == user_id
    )
    
    if system:
        query = query.filter(models.Quest.system == system)
    
    total = query.count()
    quests = query.order_by(models.Quest.created_at.desc()).offset(offset).limit(limit).all()
    
    return {
        "items": [
            {
                "id": quest.id,
                "title": quest.title,
                "system": quest.system,
                "scope": quest.scope,
                "tone": quest.tone,
                "tags": json.loads(quest.tags) if quest.tags else [],
                "image_path": quest.image_path,
                "created_at": quest.created_at.isoformat() if quest.created_at else None
            }
            for quest in quests
        ],
        "total": total,
        "limit": limit,
        "offset": offset
    }


@router.get("/{quest_id}")
def get_quest(quest_id: str, db: Session = Depends(get_db), shared: bool = False):
    """Get a specific quest by ID. If shared=true, only returns public quests."""
    quest = db.query(models.Quest).filter(models.Quest.id == quest_id).first()
    
    if not quest:
        raise HTTPException(status_code=404, detail="Quest not found")
    if shared and quest.share_status != "public":
        raise HTTPException(status_code=404, detail="Quest not found or not shared")
    
    return {
        "id": quest.id,
        "title": quest.title,
        "system": quest.system,
        "scope": quest.scope,
        "tone": quest.tone,
        "hook": quest.hook,
        "objective": quest.objective,
        "steps": json.loads(quest.steps) if quest.steps else [],
        "rewards": quest.rewards,
        "tags": json.loads(quest.tags) if quest.tags else [],
        "associated_creature_id": quest.associated_creature_id,
        "associated_dungeon_id": quest.associated_dungeon_id,
        "associated_loot_id": quest.associated_loot_id,
        "image_path": quest.image_path,
        "image_prompt": quest.image_prompt,
        "pdf_path": quest.pdf_path,
        "created_at": quest.created_at.isoformat() if quest.created_at else None
    }


@router.delete("/{quest_id}")
def delete_quest(quest_id: str, db: Session = Depends(get_db)):
    """Delete a quest."""
    quest = db.query(models.Quest).filter(models.Quest.id == quest_id).first()
    
    if not quest:
        raise HTTPException(status_code=404, detail="Quest not found")
    
    db.delete(quest)
    db.commit()
    
    return {"success": True, "message": "Quest deleted"}


@router.get("/{quest_id}/pdf")
def get_quest_pdf(quest_id: str, db: Session = Depends(get_db), shared: bool = False):
    """Generate and return a PDF for a quest. If shared=true, only returns public quests."""
    from fastapi.responses import FileResponse
    from app.services.pdfs import quest_pdf
    
    quest = db.query(models.Quest).filter(models.Quest.id == quest_id).first()
    
    if not quest:
        raise HTTPException(status_code=404, detail="Quest not found")
    if shared and quest.share_status != "public":
        raise HTTPException(status_code=404, detail="Quest not found or not shared")
    
    quest_dict = {
        "id": quest.id,
        "title": quest.title,
        "system": quest.system,
        "scope": quest.scope,
        "tone": quest.tone,
        "hook": quest.hook,
        "objective": quest.objective,
        "steps": json.loads(quest.steps) if quest.steps else [],
        "rewards": quest.rewards
    }
    
    pdf_path = quest_pdf(quest_dict, out_dir=settings.EXPORT_DIR)
    
    quest.pdf_path = pdf_path
    db.commit()
    
    return FileResponse(
        pdf_path,
        media_type="application/pdf",
        filename=f"quest_{quest.title.replace(' ', '_')}.pdf"
    )


@router.post("/{quest_id}/share")
def toggle_quest_share(quest_id: str, db: Session = Depends(get_db)):
    """Toggle quest between private and public sharing"""
    quest = db.query(models.Quest).filter(models.Quest.id == quest_id).first()
    if not quest:
        raise HTTPException(status_code=404, detail="Quest not found")
    
    new_status = "public" if quest.share_status == "private" else "private"
    quest.share_status = new_status
    db.commit()
    
    return {
        "id": quest.id,
        "share_status": new_status,
        "message": f"Quest is now {new_status}"
    }


class QuestClonePayload(BaseModel):
    """Payload for cloning a quest with optional edits"""
    title: Optional[str] = None
    quest_type: Optional[str] = None
    difficulty: Optional[str] = None
    hook: Optional[str] = None
    description: Optional[str] = None
    objective: Optional[str] = None
    steps: Optional[List[dict]] = None
    reward: Optional[str] = None
    rewards: Optional[str] = None


@router.post("/{quest_id}/clone")
def clone_quest(quest_id: str, payload: QuestClonePayload, db: Session = Depends(get_db)):
    """
    Clone a quest with optional edits. Creates a copy that references the original.
    The original is preserved unchanged.
    """
    original = db.query(models.Quest).filter(models.Quest.id == quest_id).first()
    if not original:
        raise HTTPException(status_code=404, detail="Quest not found")
    
    reward_value = payload.reward or payload.rewards
    cloned = models.Quest(
        user_id=original.user_id,
        copied_from_id=original.id,
        title=payload.title if payload.title else f"{original.title} (Copy)",
        system=original.system,
        scope=payload.difficulty if payload.difficulty else original.scope,
        tone=payload.quest_type if payload.quest_type else original.tone,
        associated_creature_id=original.associated_creature_id,
        associated_dungeon_id=original.associated_dungeon_id,
        associated_loot_id=original.associated_loot_id,
        hook=payload.hook if payload.hook else original.hook,
        objective=payload.description if payload.description else (payload.objective if payload.objective else original.objective),
        steps=json.dumps(payload.steps) if payload.steps else original.steps,
        rewards=reward_value if reward_value else original.rewards,
        tags=original.tags,
        image_path=original.image_path,
        image_prompt=original.image_prompt,
        share_status=original.share_status
    )
    
    db.add(cloned)
    db.commit()
    db.refresh(cloned)
    
    print(f"[QUESTS] Cloned quest '{original.title}' -> '{cloned.title}' (id: {cloned.id})")
    
    return {
        "id": cloned.id,
        "title": cloned.title,
        "system": cloned.system,
        "scope": cloned.scope,
        "tone": cloned.tone,
        "hook": cloned.hook,
        "objective": cloned.objective,
        "steps": json.loads(cloned.steps) if cloned.steps else [],
        "rewards": cloned.rewards,
        "tags": json.loads(cloned.tags) if cloned.tags else [],
        "image_path": cloned.image_path,
        "created_at": cloned.created_at.isoformat() if cloned.created_at else None
    }
