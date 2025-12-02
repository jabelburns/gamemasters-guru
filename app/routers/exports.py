from fastapi import APIRouter, Depends, HTTPException, Query
from fastapi.responses import FileResponse, Response
from sqlalchemy.orm import Session
from app.database import get_db
from app import models
from app.services.tokens import circular_token
from pathlib import Path
from PIL import Image, ImageDraw
import io

router = APIRouter(prefix="/exports", tags=["exports"])

@router.get("/{creature_id}/pdf")
def download_pdf(creature_id: str, shared: bool = False, db: Session = Depends(get_db)):
    """Download creature PDF. If shared=true, only returns PDF for public creatures."""
    c = db.get(models.Creature, creature_id)
    if not c or not c.pdf_path or not Path(c.pdf_path).exists():
        raise HTTPException(status_code=404, detail="pdf not found")
    if shared and c.share_status != "public":
        raise HTTPException(status_code=404, detail="Creature not found or not shared")
    return FileResponse(c.pdf_path, media_type="application/pdf", filename=f"{creature_id}.pdf")

@router.get("/{creature_id}/token")
def download_token(creature_id: str, db: Session = Depends(get_db)):
    c = db.get(models.Creature, creature_id)
    if not c or not c.token_path or not Path(c.token_path).exists():
        raise HTTPException(status_code=404, detail="token not found")
    return FileResponse(c.token_path, media_type="image/png", filename=f"{creature_id}.png")

@router.get("/{creature_id}/vtt-token")
def download_vtt_token(
    creature_id: str, 
    size: int = Query(default=280, description="Token size in pixels (140, 280, 420, or 560)"),
    border: bool = Query(default=True, description="Add colored border ring"),
    border_color: str = Query(default="gold", description="Border color: gold, silver, bronze, red, blue, green, purple, black"),
    db: Session = Depends(get_db)
):
    """
    Generate a VTT-ready circular token from creature portrait.
    
    Sizes:
    - 140px: Roll20 small token
    - 280px: Roll20 standard token (default)
    - 420px: Roll20 large token
    - 560px: High-res token for Foundry VTT
    """
    c = db.get(models.Creature, creature_id)
    if not c:
        raise HTTPException(status_code=404, detail="Creature not found")
    
    portrait_path = c.portrait_path
    if not portrait_path:
        raise HTTPException(status_code=404, detail="No portrait available for token generation")
    
    valid_sizes = [140, 280, 420, 560]
    if size not in valid_sizes:
        size = 280
    
    border_colors = {
        "gold": (255, 215, 0),
        "silver": (192, 192, 192),
        "bronze": (205, 127, 50),
        "red": (220, 53, 69),
        "blue": (0, 123, 255),
        "green": (40, 167, 69),
        "purple": (111, 66, 193),
        "black": (33, 37, 41)
    }
    rgb_color = border_colors.get(border_color.lower(), border_colors["gold"])
    
    try:
        temp_file = None
        actual_src_path = portrait_path
        
        if portrait_path.startswith("/storage/"):
            from app.utils.object_storage import ObjectStorageService, OBJECT_STORAGE_AVAILABLE
            if OBJECT_STORAGE_AVAILABLE:
                storage_service = ObjectStorageService()
                storage_key = portrait_path.replace("/storage/", "")
                image_bytes = storage_service.download_image(storage_key)
                
                if not image_bytes:
                    raise HTTPException(status_code=404, detail="Failed to retrieve portrait from storage")
                
                temp_file = Path(f"exports/temp_vtt_token_{creature_id[:8]}.png")
                temp_file.parent.mkdir(parents=True, exist_ok=True)
                temp_file.write_bytes(image_bytes)
                actual_src_path = str(temp_file)
            else:
                raise HTTPException(status_code=500, detail="Object Storage not available")
        
        im = Image.open(actual_src_path).convert("RGBA")
        
        from PIL import ImageOps
        im = ImageOps.fit(im, (size, size))
        
        mask = Image.new("L", (size, size), 0)
        draw = ImageDraw.Draw(mask)
        draw.ellipse((0, 0, size, size), fill=255)
        
        im.putalpha(mask)
        
        if border:
            border_width = max(3, size // 40)
            draw_img = ImageDraw.Draw(im)
            draw_img.ellipse(
                (border_width // 2, border_width // 2, size - border_width // 2 - 1, size - border_width // 2 - 1),
                outline=rgb_color + (255,),
                width=border_width
            )
        
        if temp_file and temp_file.exists():
            temp_file.unlink(missing_ok=True)
        
        img_byte_arr = io.BytesIO()
        im.save(img_byte_arr, format='PNG')
        img_byte_arr.seek(0)
        
        filename = f"{c.name.replace(' ', '_')}_token_{size}px.png"
        
        return Response(
            content=img_byte_arr.getvalue(),
            media_type="image/png",
            headers={
                "Content-Disposition": f'attachment; filename="{filename}"',
                "Cache-Control": "no-cache"
            }
        )
        
    except Exception as e:
        if temp_file and temp_file.exists():
            temp_file.unlink(missing_ok=True)
        print(f"[VTT TOKEN] Error generating token: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to generate token: {str(e)}")
