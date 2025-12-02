"""
Puzzle Generator API Router
Generates puzzles with challenges, solutions, hints, and consequences.
"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel
from typing import Optional, List
import json

from app.database import get_db
from app import models
from app.services.ai import AIService
from app.config import settings
from app.utils.object_storage import ObjectStorageService, OBJECT_STORAGE_AVAILABLE
import os

router = APIRouter(prefix="/api/puzzles", tags=["puzzles"])

DEFAULT_USER_ID = "default_user"

def ensure_default_user(db: Session) -> str:
    """Ensure default_user exists, create if not."""
    user = db.query(models.User).filter(models.User.id == DEFAULT_USER_ID).first()
    if not user:
        user = models.User(id=DEFAULT_USER_ID, anon=True)
        db.add(user)
        db.commit()
    return DEFAULT_USER_ID


class PuzzleGenerateRequest(BaseModel):
    system: str = "DND_5E"  # Game system for flavor/terminology
    puzzle_type: str = "Riddle"
    difficulty: str = "Moderate"
    theme: str = "Arcane"
    genre_theme: str = "fantasy"  # Genre theme for flavor (fantasy, cyberpunk, horror-gothic, etc.)
    associated_creature_id: Optional[str] = None
    associated_dungeon_id: Optional[str] = None
    associated_quest_id: Optional[str] = None
    tags: List[str] = []


class PuzzleResponse(BaseModel):
    id: str
    title: str
    puzzle_type: str
    difficulty: str
    theme: str
    description: str
    challenge_text: str
    solution: str
    hints: List[str]
    failure_consequences: str
    success_outcome: str
    tags: List[str]
    created_at: str

    class Config:
        from_attributes = True


@router.post("/")
def generate_puzzle(request: PuzzleGenerateRequest, db: Session = Depends(get_db)):
    """Generate a new puzzle using AI."""
    user_id = ensure_default_user(db)
    
    creature_name = None
    dungeon_name = None
    quest_title = None
    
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
    
    if request.associated_quest_id:
        quest = db.query(models.Quest).filter(
            models.Quest.id == request.associated_quest_id
        ).first()
        if quest:
            quest_title = quest.title
    
    ai = AIService()
    puzzle_data = ai.generate_puzzle(
        system=request.system,
        puzzle_type=request.puzzle_type,
        difficulty=request.difficulty,
        theme=request.theme,
        genre_theme=request.genre_theme,
        creature_name=creature_name,
        dungeon_name=dungeon_name,
        quest_title=quest_title
    )
    
    puzzle_title = puzzle_data.get("title", f"The {request.theme} {request.puzzle_type}")
    
    # Generate image for the puzzle
    local_image_path, image_prompt = ai.generate_puzzle_image(
        puzzle_title=puzzle_title,
        puzzle_type=request.puzzle_type,
        theme=request.theme,
        difficulty=request.difficulty,
        out_dir=settings.UPLOAD_DIR
    )
    
    # Handle image upload to object storage if available
    final_image_path = None
    if local_image_path and os.path.exists(local_image_path):
        try:
            if OBJECT_STORAGE_AVAILABLE:
                storage = ObjectStorageService()
                storage_key = storage.upload_image(local_image_path, f"puzzles/{os.path.basename(local_image_path)}")
                if storage_key:
                    final_image_path = f"/storage/{storage_key}"
                    print(f"[PUZZLE] Image uploaded to storage: {final_image_path}")
                else:
                    final_image_path = f"/generated/{os.path.basename(local_image_path)}"
            else:
                final_image_path = f"/generated/{os.path.basename(local_image_path)}"
        except Exception as e:
            print(f"[WARNING] Puzzle image upload failed: {e}")
            final_image_path = f"/generated/{os.path.basename(local_image_path)}"
    
    puzzle = models.Puzzle(
        user_id=user_id,
        title=puzzle_title,
        puzzle_type=request.puzzle_type,
        difficulty=request.difficulty,
        theme=request.theme,
        associated_creature_id=request.associated_creature_id,
        associated_dungeon_id=request.associated_dungeon_id,
        associated_quest_id=request.associated_quest_id,
        description=puzzle_data.get("description", ""),
        challenge_text=puzzle_data.get("challenge_text", ""),
        solution=puzzle_data.get("solution", ""),
        hints=json.dumps(puzzle_data.get("hints", [])),
        failure_consequences=puzzle_data.get("failure_consequences", ""),
        success_outcome=puzzle_data.get("success_outcome", ""),
        tags=json.dumps(request.tags),
        image_path=final_image_path,
        image_prompt=image_prompt
    )
    
    db.add(puzzle)
    db.commit()
    db.refresh(puzzle)
    
    return {
        "id": puzzle.id,
        "title": puzzle.title,
        "puzzle_type": puzzle.puzzle_type,
        "difficulty": puzzle.difficulty,
        "theme": puzzle.theme,
        "description": puzzle.description,
        "challenge_text": puzzle.challenge_text,
        "solution": puzzle.solution,
        "hints": json.loads(puzzle.hints) if puzzle.hints else [],
        "failure_consequences": puzzle.failure_consequences,
        "success_outcome": puzzle.success_outcome,
        "tags": json.loads(puzzle.tags) if puzzle.tags else [],
        "associated_creature_id": puzzle.associated_creature_id,
        "associated_dungeon_id": puzzle.associated_dungeon_id,
        "associated_quest_id": puzzle.associated_quest_id,
        "image_path": puzzle.image_path,
        "image_prompt": puzzle.image_prompt,
        "created_at": puzzle.created_at.isoformat() if puzzle.created_at else None
    }


@router.get("/")
def list_puzzles(
    puzzle_type: Optional[str] = None,
    difficulty: Optional[str] = None,
    limit: int = 50,
    offset: int = 0,
    db: Session = Depends(get_db)
):
    """List all puzzles, optionally filtered by type or difficulty."""
    user_id = ensure_default_user(db)
    
    query = db.query(models.Puzzle).filter(
        models.Puzzle.user_id == user_id
    )
    
    if puzzle_type:
        query = query.filter(models.Puzzle.puzzle_type == puzzle_type)
    if difficulty:
        query = query.filter(models.Puzzle.difficulty == difficulty)
    
    total = query.count()
    puzzles = query.order_by(models.Puzzle.created_at.desc()).offset(offset).limit(limit).all()
    
    return {
        "items": [
            {
                "id": puzzle.id,
                "title": puzzle.title,
                "puzzle_type": puzzle.puzzle_type,
                "difficulty": puzzle.difficulty,
                "theme": puzzle.theme,
                "tags": json.loads(puzzle.tags) if puzzle.tags else [],
                "image_path": puzzle.image_path,
                "created_at": puzzle.created_at.isoformat() if puzzle.created_at else None
            }
            for puzzle in puzzles
        ],
        "total": total,
        "limit": limit,
        "offset": offset
    }


@router.get("/{puzzle_id}")
def get_puzzle(puzzle_id: str, db: Session = Depends(get_db), shared: bool = False):
    """Get a specific puzzle by ID. If shared=true, only returns public puzzles."""
    puzzle = db.query(models.Puzzle).filter(models.Puzzle.id == puzzle_id).first()
    
    if not puzzle:
        raise HTTPException(status_code=404, detail="Puzzle not found")
    if shared and puzzle.share_status != "public":
        raise HTTPException(status_code=404, detail="Puzzle not found or not shared")
    
    return {
        "id": puzzle.id,
        "title": puzzle.title,
        "puzzle_type": puzzle.puzzle_type,
        "difficulty": puzzle.difficulty,
        "theme": puzzle.theme,
        "description": puzzle.description,
        "challenge_text": puzzle.challenge_text,
        "solution": puzzle.solution,
        "hints": json.loads(puzzle.hints) if puzzle.hints else [],
        "failure_consequences": puzzle.failure_consequences,
        "success_outcome": puzzle.success_outcome,
        "tags": json.loads(puzzle.tags) if puzzle.tags else [],
        "associated_creature_id": puzzle.associated_creature_id,
        "associated_dungeon_id": puzzle.associated_dungeon_id,
        "associated_quest_id": puzzle.associated_quest_id,
        "image_path": puzzle.image_path,
        "image_prompt": puzzle.image_prompt,
        "pdf_path": puzzle.pdf_path,
        "created_at": puzzle.created_at.isoformat() if puzzle.created_at else None
    }


@router.delete("/{puzzle_id}")
def delete_puzzle(puzzle_id: str, db: Session = Depends(get_db)):
    """Delete a puzzle."""
    puzzle = db.query(models.Puzzle).filter(models.Puzzle.id == puzzle_id).first()
    
    if not puzzle:
        raise HTTPException(status_code=404, detail="Puzzle not found")
    
    db.delete(puzzle)
    db.commit()
    
    return {"success": True, "message": "Puzzle deleted"}


@router.get("/{puzzle_id}/pdf")
def get_puzzle_pdf(puzzle_id: str, db: Session = Depends(get_db), shared: bool = False):
    """Generate and return a PDF for a puzzle. If shared=true, only returns public puzzles."""
    from fastapi.responses import FileResponse
    from app.services.pdfs import puzzle_pdf
    
    puzzle = db.query(models.Puzzle).filter(models.Puzzle.id == puzzle_id).first()
    
    if not puzzle:
        raise HTTPException(status_code=404, detail="Puzzle not found")
    if shared and puzzle.share_status != "public":
        raise HTTPException(status_code=404, detail="Puzzle not found or not shared")
    
    puzzle_dict = {
        "id": puzzle.id,
        "title": puzzle.title,
        "puzzle_type": puzzle.puzzle_type,
        "difficulty": puzzle.difficulty,
        "theme": puzzle.theme,
        "description": puzzle.description,
        "challenge_text": puzzle.challenge_text,
        "solution": puzzle.solution,
        "hints": json.loads(puzzle.hints) if puzzle.hints else [],
        "failure_consequences": puzzle.failure_consequences,
        "success_outcome": puzzle.success_outcome
    }
    
    pdf_path = puzzle_pdf(puzzle_dict, out_dir=settings.EXPORT_DIR)
    
    puzzle.pdf_path = pdf_path
    db.commit()
    
    return FileResponse(
        pdf_path,
        media_type="application/pdf",
        filename=f"puzzle_{puzzle.title.replace(' ', '_')}.pdf"
    )


@router.post("/{puzzle_id}/share")
def toggle_puzzle_share(puzzle_id: str, db: Session = Depends(get_db)):
    """Toggle puzzle between private and public sharing"""
    puzzle = db.query(models.Puzzle).filter(models.Puzzle.id == puzzle_id).first()
    if not puzzle:
        raise HTTPException(status_code=404, detail="Puzzle not found")
    
    new_status = "public" if puzzle.share_status == "private" else "private"
    puzzle.share_status = new_status
    db.commit()
    
    return {
        "id": puzzle.id,
        "share_status": new_status,
        "message": f"Puzzle is now {new_status}"
    }


class PuzzleClonePayload(BaseModel):
    """Payload for cloning a puzzle with optional edits"""
    name: Optional[str] = None
    title: Optional[str] = None
    puzzle_type: Optional[str] = None
    difficulty: Optional[str] = None
    description: Optional[str] = None
    challenge_text: Optional[str] = None
    solution: Optional[str] = None
    hints: Optional[List[str]] = None
    failure_consequences: Optional[str] = None
    success_outcome: Optional[str] = None


@router.post("/{puzzle_id}/clone")
def clone_puzzle(puzzle_id: str, payload: PuzzleClonePayload, db: Session = Depends(get_db)):
    """
    Clone a puzzle with optional edits. Creates a copy that references the original.
    The original is preserved unchanged.
    """
    original = db.query(models.Puzzle).filter(models.Puzzle.id == puzzle_id).first()
    if not original:
        raise HTTPException(status_code=404, detail="Puzzle not found")
    
    title_value = payload.name or payload.title
    cloned = models.Puzzle(
        user_id=original.user_id,
        copied_from_id=original.id,
        title=title_value if title_value else f"{original.title} (Copy)",
        puzzle_type=payload.puzzle_type if payload.puzzle_type else original.puzzle_type,
        difficulty=payload.difficulty if payload.difficulty else original.difficulty,
        theme=original.theme,
        associated_creature_id=original.associated_creature_id,
        associated_dungeon_id=original.associated_dungeon_id,
        associated_quest_id=original.associated_quest_id,
        description=payload.description if payload.description else original.description,
        challenge_text=payload.challenge_text if payload.challenge_text else original.challenge_text,
        solution=payload.solution if payload.solution else original.solution,
        hints=json.dumps(payload.hints) if payload.hints else original.hints,
        failure_consequences=payload.failure_consequences if payload.failure_consequences else original.failure_consequences,
        success_outcome=payload.success_outcome if payload.success_outcome else original.success_outcome,
        tags=original.tags,
        image_path=original.image_path,
        image_prompt=original.image_prompt,
        share_status=original.share_status
    )
    
    db.add(cloned)
    db.commit()
    db.refresh(cloned)
    
    print(f"[PUZZLES] Cloned puzzle '{original.title}' -> '{cloned.title}' (id: {cloned.id})")
    
    return {
        "id": cloned.id,
        "title": cloned.title,
        "puzzle_type": cloned.puzzle_type,
        "difficulty": cloned.difficulty,
        "theme": cloned.theme,
        "description": cloned.description,
        "challenge_text": cloned.challenge_text,
        "solution": cloned.solution,
        "hints": json.loads(cloned.hints) if cloned.hints else [],
        "failure_consequences": cloned.failure_consequences,
        "success_outcome": cloned.success_outcome,
        "tags": json.loads(cloned.tags) if cloned.tags else [],
        "image_path": cloned.image_path,
        "created_at": cloned.created_at.isoformat() if cloned.created_at else None
    }
