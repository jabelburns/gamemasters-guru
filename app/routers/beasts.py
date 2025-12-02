"""
On-demand beast operations:
- PDF generation (only when user requests download)
- Beast retrieval
- (Future) HD image upgrade for premium users
"""
from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session
from app.database import get_db
from app import models
from app.services.pdfs import creature_pdf
from app.services.storage import Storage
from pathlib import Path
import gc

router = APIRouter(prefix="/beasts", tags=["beasts"])
store = Storage()


@router.get("/{beast_id}")
def get_beast(beast_id: str, db: Session = Depends(get_db)):
    """Get beast details (for frontend display)"""
    creature = db.get(models.Creature, beast_id)
    if not creature:
        raise HTTPException(status_code=404, detail="Beast not found")
    
    return {
        "id": creature.id,
        "name": creature.name,
        "kind": creature.kind,
        "mode": creature.mode,
        "alignment": creature.alignment,
        "cr": creature.cr,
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
        "traits": creature.traits,
        "lore": creature.lore,
        "portrait_url": f"/static/{Path(creature.portrait_path).name}" if creature.portrait_path else None,
        "token_url": f"/static/{Path(creature.token_path).name}" if creature.token_path else None,
        "created_at": creature.created_at.isoformat()
    }


@router.get("/{beast_id}/pdf")
def generate_beast_pdf(beast_id: str, user_id: str | None = None, shared: bool = False, db: Session = Depends(get_db)):
    """
    ON-DEMAND PDF GENERATION:
    Generate PDF only when user clicks "Download PDF".
    Saves compute by not generating PDFs for every creature.
    
    If shared=true, only returns PDF for public creatures.
    """
    creature = db.get(models.Creature, beast_id)
    if not creature:
        raise HTTPException(status_code=404, detail="Beast not found")
    if shared and creature.share_status != "public":
        raise HTTPException(status_code=404, detail="Creature not found or not shared")
    
    # Check if PDF already exists (cached)
    if creature.pdf_path and Path(creature.pdf_path).exists():
        print(f"[CACHED] Serving existing PDF for beast {beast_id}")
        return FileResponse(
            creature.pdf_path,
            media_type="application/pdf",
            filename=f"snapbeast_{creature.name.replace(' ', '_')}_{beast_id[:8]}.pdf"
        )
    
    # Generate PDF on-demand
    print(f"[ON-DEMAND] Generating PDF for beast {beast_id}")
    pdf_path = Path(store.export_dir) / f"{creature.id}.pdf"
    
    creature.pdf_path = creature_pdf(
        creature={
            "name": creature.name,
            "kind": creature.kind,
            "mode": creature.mode,
            "cr": creature.cr,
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
        },
        portrait_path=creature.portrait_path,
        out_path=pdf_path.as_posix()
    )
    
    # Cache the PDF path
    db.commit()
    
    # Memory cleanup after PDF generation
    gc.collect()
    
    return FileResponse(
        creature.pdf_path,
        media_type="application/pdf",
        filename=f"snapbeast_{creature.name.replace(' ', '_')}_{beast_id[:8]}.pdf"
    )
