from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime
import json

from app.database import get_db
from app import models
from app.config import settings
from app.game_config.game_systems import VALID_SYSTEM_IDS
from app.services.ai import AIService
from app.utils.object_storage import ObjectStorageService, OBJECT_STORAGE_AVAILABLE

router = APIRouter(prefix="/api/dungeons", tags=["dungeons"])

DEFAULT_USER_ID = "default_user"

def ensure_default_user_exists(db: Session) -> str:
    """Ensure the default user exists in the users table, create if needed."""
    user = db.query(models.User).filter(models.User.id == DEFAULT_USER_ID).first()
    if not user:
        user = models.User(id=DEFAULT_USER_ID)
        db.add(user)
        db.commit()
        print(f"[DUNGEON] Created default_user in users table")
    return DEFAULT_USER_ID


class DungeonRoom(BaseModel):
    number: int
    name: str
    description: str
    hazards: str = "None"
    traps: str = "None"
    creatures: str = "None"
    treasure: str = "None"
    difficulty: str = "medium"


class DungeonCreate(BaseModel):
    system: str = "DND_5E"
    party_level: int = 1
    party_size: int = 4
    size: str = "medium"
    theme: str = "Cavern"
    boss_creature_id: Optional[str] = None
    genre_theme: str = "fantasy"  # Genre/setting theme (fantasy, sci-fi, horror, etc.)
    room_count: Optional[int] = None  # Custom room count (3-50), overrides size if provided
    included_room_ids: Optional[List[str]] = None  # IDs of previously created rooms to include
    included_puzzle_ids: Optional[List[str]] = None  # IDs of previously created puzzles to include


class DungeonOut(BaseModel):
    id: str
    name: str
    system: str
    description: str
    party_level: int
    party_size: int
    size: str
    theme: str
    boss_creature_id: Optional[str]
    rooms: List[DungeonRoom]
    hooks: List[str]
    difficulty_notes: str
    map_path: Optional[str]
    pdf_path: Optional[str]
    share_status: str
    created_at: datetime

    class Config:
        from_attributes = True


def serialize_dungeon(dungeon: models.Dungeon) -> dict:
    """Convert Dungeon model to API response format."""
    rooms = json.loads(dungeon.rooms) if dungeon.rooms else []
    hooks = json.loads(dungeon.hooks) if dungeon.hooks else []
    
    map_url = None
    if dungeon.map_path:
        if dungeon.map_path.startswith("/storage/"):
            map_url = dungeon.map_path
        elif OBJECT_STORAGE_AVAILABLE:
            map_url = f"/storage/{dungeon.map_path.split('/')[-1]}"
        else:
            map_url = f"/static/exports/{dungeon.map_path.split('/')[-1]}"
    
    return {
        "id": dungeon.id,
        "name": dungeon.name,
        "system": dungeon.system,
        "description": dungeon.description or "",
        "party_level": dungeon.party_level,
        "party_size": dungeon.party_size,
        "size": dungeon.size,
        "theme": dungeon.theme,
        "boss_creature_id": dungeon.boss_creature_id,
        "rooms": rooms,
        "hooks": hooks,
        "difficulty_notes": dungeon.difficulty_notes or "",
        "map_path": map_url,
        "pdf_path": dungeon.pdf_path,
        "share_status": dungeon.share_status,
        "created_at": dungeon.created_at
    }


@router.post("/", response_model=DungeonOut)
def create_dungeon(req: DungeonCreate, db: Session = Depends(get_db)):
    """Generate a new dungeon with AI-created rooms, encounters, and map."""
    
    if req.party_level < 1 or req.party_level > 20:
        raise HTTPException(status_code=400, detail="Party level must be between 1 and 20")
    if req.party_size < 1 or req.party_size > 8:
        raise HTTPException(status_code=400, detail="Party size must be between 1 and 8")
    valid_sizes = ["tiny", "small", "medium", "large", "huge", "mega", "epic", "custom"]
    if req.size not in valid_sizes:
        raise HTTPException(status_code=400, detail=f"Size must be one of: {', '.join(valid_sizes)}")
    if req.room_count is not None and (req.room_count < 3 or req.room_count > 50):
        raise HTTPException(status_code=400, detail="Room count must be between 3 and 50")
    if req.system not in VALID_SYSTEM_IDS:
        raise HTTPException(status_code=400, detail=f"System must be one of: {', '.join(VALID_SYSTEM_IDS)}")
    
    boss_creature_name = None
    if req.boss_creature_id:
        boss_creature = db.query(models.Creature).filter(
            models.Creature.id == req.boss_creature_id
        ).first()
        if boss_creature:
            boss_creature_name = boss_creature.name
    
    # Fetch actual room content from included room IDs
    # Room IDs are formatted as "{dungeonId}-room-{idx}"
    included_rooms = []
    if req.included_room_ids:
        for room_id in req.included_room_ids:
            if "-room-" in room_id:
                parts = room_id.rsplit("-room-", 1)
                if len(parts) == 2:
                    dungeon_id, room_idx_str = parts
                    try:
                        room_idx = int(room_idx_str)
                        source_dungeon = db.query(models.Dungeon).filter(
                            models.Dungeon.id == dungeon_id
                        ).first()
                        if source_dungeon and source_dungeon.rooms:
                            source_rooms = json.loads(source_dungeon.rooms)
                            if 0 <= room_idx < len(source_rooms):
                                room = source_rooms[room_idx]
                                included_rooms.append({
                                    "name": room.get("name", f"Room {room_idx + 1}"),
                                    "description": room.get("description", ""),
                                    "hazards": room.get("hazards", "None"),
                                    "traps": room.get("traps", "None"),
                                    "creatures": room.get("creatures", "None"),
                                    "treasure": room.get("treasure", "None"),
                                    "difficulty": room.get("difficulty", "medium")
                                })
                                print(f"[DUNGEON] Including room: {room.get('name', 'Unnamed')} from {source_dungeon.name}")
                    except (ValueError, json.JSONDecodeError):
                        pass
    
    # Fetch actual puzzle content from included puzzle IDs
    included_puzzles = []
    if req.included_puzzle_ids:
        for puzzle_id in req.included_puzzle_ids:
            puzzle = db.query(models.Puzzle).filter(
                models.Puzzle.id == puzzle_id
            ).first()
            if puzzle:
                included_puzzles.append({
                    "title": puzzle.title,
                    "description": puzzle.description or "",
                    "challenge_text": puzzle.challenge_text or "",
                    "solution": puzzle.solution or "",
                    "hints": json.loads(puzzle.hints) if puzzle.hints else [],
                    "difficulty": puzzle.difficulty
                })
                print(f"[DUNGEON] Including puzzle: {puzzle.title}")
    
    ai = AIService()
    
    room_count_str = f"custom ({req.room_count} rooms)" if req.room_count else req.size
    print(f"[DUNGEON] Generating {room_count_str} {req.theme} dungeon for party level {req.party_level}...")
    dungeon_data = ai.generate_dungeon(
        system=req.system,
        party_level=req.party_level,
        party_size=req.party_size,
        size=req.size,
        theme=req.theme,
        boss_creature_name=boss_creature_name,
        genre_theme=req.genre_theme,
        room_count=req.room_count,
        included_rooms=included_rooms,
        included_puzzles=included_puzzles
    )
    
    user_id = ensure_default_user_exists(db)
    
    dungeon = models.Dungeon(
        user_id=user_id,
        name=dungeon_data.get("name", f"The {req.theme} Lair"),
        system=req.system,
        description=dungeon_data.get("description", ""),
        party_level=req.party_level,
        party_size=req.party_size,
        size=req.size,
        theme=req.theme,
        boss_creature_id=req.boss_creature_id,
        rooms=json.dumps(dungeon_data.get("rooms", [])),
        hooks=json.dumps(dungeon_data.get("hooks", [])),
        difficulty_notes=dungeon_data.get("difficulty_notes", "")
    )
    
    db.add(dungeon)
    db.flush()
    
    room_names = [r.get("name", f"Room {i+1}") for i, r in enumerate(dungeon_data.get("rooms", []))]
    
    print(f"[DUNGEON] Generating map for {dungeon.name}...")
    map_path = ai.generate_dungeon_map(
        dungeon_name=dungeon.name,
        theme=req.theme,
        size=req.size,
        room_names=room_names,
        out_dir=settings.EXPORT_DIR,
        unique_id=dungeon.id,
        genre_theme=req.genre_theme
    )
    
    if map_path:
        if OBJECT_STORAGE_AVAILABLE:
            try:
                storage = ObjectStorageService()
                storage_key = storage.upload_image(map_path, f"dungeon_map_{dungeon.id}.png")
                dungeon.map_path = f"/storage/{storage_key}"
                print(f"[DUNGEON] Map uploaded to storage: {dungeon.map_path}")
            except Exception as e:
                print(f"[WARN] Failed to upload map to storage: {e}")
                dungeon.map_path = map_path
        else:
            dungeon.map_path = map_path
    
    dungeon.map_prompt = f"{req.theme} dungeon map with {len(room_names)} rooms"
    
    db.commit()
    db.refresh(dungeon)
    
    print(f"[DUNGEON] Created dungeon: {dungeon.name} (ID: {dungeon.id})")
    
    return serialize_dungeon(dungeon)


@router.get("/", response_model=List[DungeonOut])
def list_dungeons(
    skip: int = 0, 
    limit: int = 50,
    system: Optional[str] = None,
    db: Session = Depends(get_db)
):
    """List all dungeons, optionally filtered by system."""
    query = db.query(models.Dungeon).order_by(models.Dungeon.created_at.desc())
    
    if system:
        query = query.filter(models.Dungeon.system == system)
    
    dungeons = query.offset(skip).limit(limit).all()
    
    return [serialize_dungeon(d) for d in dungeons]


@router.get("/{dungeon_id}", response_model=DungeonOut)
def get_dungeon(dungeon_id: str, db: Session = Depends(get_db), shared: bool = False):
    """Get a specific dungeon by ID. If shared=true, only returns public dungeons."""
    dungeon = db.query(models.Dungeon).filter(models.Dungeon.id == dungeon_id).first()
    
    if not dungeon:
        raise HTTPException(status_code=404, detail="Dungeon not found")
    if shared and dungeon.share_status != "public":
        raise HTTPException(status_code=404, detail="Dungeon not found or not shared")
    
    return serialize_dungeon(dungeon)


@router.delete("/{dungeon_id}")
def delete_dungeon(dungeon_id: str, db: Session = Depends(get_db)):
    """Delete a dungeon."""
    dungeon = db.query(models.Dungeon).filter(models.Dungeon.id == dungeon_id).first()
    
    if not dungeon:
        raise HTTPException(status_code=404, detail="Dungeon not found")
    
    db.delete(dungeon)
    db.commit()
    
    return {"message": "Dungeon deleted successfully"}


@router.get("/{dungeon_id}/pdf")
def get_dungeon_pdf(dungeon_id: str, db: Session = Depends(get_db), shared: bool = False):
    """Generate and return a PDF of the dungeon. If shared=true, only returns public dungeons."""
    from reportlab.lib.pagesizes import letter
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.lib.units import inch
    from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Image as RLImage, Table, TableStyle
    from reportlab.lib import colors
    from reportlab.lib.enums import TA_CENTER
    from fastapi.responses import FileResponse
    from pathlib import Path
    import os
    
    dungeon = db.query(models.Dungeon).filter(models.Dungeon.id == dungeon_id).first()
    if not dungeon:
        raise HTTPException(status_code=404, detail="Dungeon not found")
    if shared and dungeon.share_status != "public":
        raise HTTPException(status_code=404, detail="Dungeon not found or not shared")
    
    rooms = json.loads(dungeon.rooms) if dungeon.rooms else []
    hooks = json.loads(dungeon.hooks) if dungeon.hooks else []
    
    pdf_filename = f"dungeon_{dungeon.id}.pdf"
    pdf_path = Path(settings.EXPORT_DIR) / pdf_filename
    pdf_path.parent.mkdir(parents=True, exist_ok=True)
    
    doc = SimpleDocTemplate(str(pdf_path), pagesize=letter,
                           leftMargin=0.75*inch, rightMargin=0.75*inch,
                           topMargin=0.75*inch, bottomMargin=0.75*inch)
    
    styles = getSampleStyleSheet()
    title_style = ParagraphStyle(
        'DungeonTitle',
        parent=styles['Heading1'],
        fontSize=24,
        spaceAfter=12,
        alignment=TA_CENTER
    )
    heading_style = ParagraphStyle(
        'DungeonHeading',
        parent=styles['Heading2'],
        fontSize=14,
        spaceBefore=12,
        spaceAfter=6
    )
    room_name_style = ParagraphStyle(
        'RoomName',
        parent=styles['Heading3'],
        fontSize=12,
        spaceBefore=10,
        spaceAfter=4,
        textColor=colors.darkblue
    )
    body_style = styles['Normal']
    
    elements = []
    
    elements.append(Paragraph(dungeon.name, title_style))
    
    system_name = "D&D 5e (SRD)" if dungeon.system == "DND_5E" else "Pathfinder 2e"
    info_text = f"{system_name} | Party Level {dungeon.party_level} | {dungeon.party_size} Players | {dungeon.size.title()} {dungeon.theme} Dungeon"
    elements.append(Paragraph(info_text, ParagraphStyle('Info', parent=body_style, alignment=TA_CENTER)))
    elements.append(Spacer(1, 12))
    
    if dungeon.map_path:
        try:
            if dungeon.map_path.startswith("/storage/") and OBJECT_STORAGE_AVAILABLE:
                storage_key = dungeon.map_path.replace("/storage/", "")
                storage = ObjectStorageService()
                map_bytes = storage.download_image(storage_key)
                if map_bytes:
                    import io
                    map_img = RLImage(io.BytesIO(map_bytes), width=5*inch, height=5*inch)
                    elements.append(map_img)
                    elements.append(Spacer(1, 12))
            elif os.path.exists(dungeon.map_path):
                map_img = RLImage(dungeon.map_path, width=5*inch, height=5*inch)
                elements.append(map_img)
                elements.append(Spacer(1, 12))
        except Exception as e:
            print(f"[PDF] Could not include map: {e}")
    
    if dungeon.description:
        elements.append(Paragraph("<b>Overview</b>", heading_style))
        elements.append(Paragraph(dungeon.description, body_style))
        elements.append(Spacer(1, 8))
    
    if hooks:
        elements.append(Paragraph("<b>Adventure Hooks</b>", heading_style))
        for i, hook in enumerate(hooks, 1):
            elements.append(Paragraph(f"{i}. {hook}", body_style))
        elements.append(Spacer(1, 8))
    
    if rooms:
        elements.append(Paragraph("<b>Rooms & Encounters</b>", heading_style))
        
        for room in rooms:
            room_num = room.get("number", "?")
            room_name = room.get("name", "Unknown Room")
            difficulty = room.get("difficulty", "medium")
            
            diff_colors = {
                "easy": colors.green,
                "medium": colors.orange,
                "hard": colors.red,
                "deadly": colors.darkred
            }
            diff_color = diff_colors.get(difficulty, colors.gray)
            
            elements.append(Paragraph(
                f"<b>Room {room_num}: {room_name}</b> <font color='{diff_color}'>[{difficulty.upper()}]</font>",
                room_name_style
            ))
            
            elements.append(Paragraph(room.get("description", ""), body_style))
            
            details = []
            if room.get("hazards") and room.get("hazards") != "None":
                details.append(f"<b>Hazards:</b> {room['hazards']}")
            if room.get("traps") and room.get("traps") != "None":
                details.append(f"<b>Traps:</b> {room['traps']}")
            if room.get("creatures") and room.get("creatures") != "None":
                details.append(f"<b>Creatures:</b> {room['creatures']}")
            if room.get("treasure") and room.get("treasure") != "None":
                details.append(f"<b>Treasure:</b> {room['treasure']}")
            
            for detail in details:
                elements.append(Paragraph(detail, body_style))
            
            elements.append(Spacer(1, 6))
    
    if dungeon.difficulty_notes:
        elements.append(Paragraph("<b>GM Notes</b>", heading_style))
        elements.append(Paragraph(dungeon.difficulty_notes, body_style))
    
    elements.append(Spacer(1, 20))
    footer_text = f"Generated by NPC Designer | {system_name}"
    elements.append(Paragraph(footer_text, ParagraphStyle('Footer', parent=body_style, fontSize=8, textColor=colors.gray, alignment=TA_CENTER)))
    
    doc.build(elements)
    
    if OBJECT_STORAGE_AVAILABLE:
        try:
            storage = ObjectStorageService()
            storage_key = storage.upload_image(str(pdf_path), f"dungeon_pdf_{dungeon.id}.pdf")
            dungeon.pdf_path = f"/storage/{storage_key}"
            db.commit()
        except Exception as e:
            print(f"[PDF] Failed to upload to storage: {e}")
    
    return FileResponse(
        path=str(pdf_path),
        media_type="application/pdf",
        filename=f"{dungeon.name.replace(' ', '_')}_dungeon.pdf"
    )


@router.post("/{dungeon_id}/share")
def toggle_dungeon_share(dungeon_id: str, db: Session = Depends(get_db)):
    """Toggle dungeon between private and public sharing"""
    dungeon = db.query(models.Dungeon).filter(models.Dungeon.id == dungeon_id).first()
    if not dungeon:
        raise HTTPException(status_code=404, detail="Dungeon not found")
    
    new_status = "public" if dungeon.share_status == "private" else "private"
    dungeon.share_status = new_status
    db.commit()
    
    return {
        "id": dungeon.id,
        "share_status": new_status,
        "message": f"Dungeon is now {new_status}"
    }


class DungeonClonePayload(BaseModel):
    """Payload for cloning a dungeon with optional edits"""
    name: Optional[str] = None
    theme: Optional[str] = None
    size: Optional[str] = None
    description: Optional[str] = None
    rooms: Optional[List[dict]] = None
    hooks: Optional[List[str]] = None
    difficulty_notes: Optional[str] = None


@router.post("/{dungeon_id}/clone")
def clone_dungeon(dungeon_id: str, payload: DungeonClonePayload, db: Session = Depends(get_db)):
    """
    Clone a dungeon with optional edits. Creates a copy that references the original.
    The original is preserved unchanged.
    """
    original = db.query(models.Dungeon).filter(models.Dungeon.id == dungeon_id).first()
    if not original:
        raise HTTPException(status_code=404, detail="Dungeon not found")
    
    cloned = models.Dungeon(
        user_id=original.user_id,
        copied_from_id=original.id,
        name=payload.name if payload.name else f"{original.name} (Copy)",
        system=original.system,
        description=payload.description if payload.description else original.description,
        party_level=original.party_level,
        party_size=original.party_size,
        size=payload.size if payload.size else original.size,
        theme=payload.theme if payload.theme else original.theme,
        boss_creature_id=original.boss_creature_id,
        rooms=json.dumps(payload.rooms) if payload.rooms else original.rooms,
        hooks=json.dumps(payload.hooks) if payload.hooks else original.hooks,
        difficulty_notes=payload.difficulty_notes if payload.difficulty_notes else original.difficulty_notes,
        map_path=original.map_path,
        map_prompt=original.map_prompt,
        share_status=original.share_status
    )
    
    db.add(cloned)
    db.commit()
    db.refresh(cloned)
    
    print(f"[DUNGEONS] Cloned dungeon '{original.name}' -> '{cloned.name}' (id: {cloned.id})")
    
    return serialize_dungeon(cloned)
