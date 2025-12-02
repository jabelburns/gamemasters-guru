from fastapi import APIRouter, UploadFile, File, Depends, HTTPException
from sqlalchemy.orm import Session
from app.database import get_db
from app import models
from app.schemas import UploadOut
from app.services.storage import Storage
from app.deps import get_current_user

router = APIRouter(prefix="/uploads", tags=["uploads"])
store = Storage()

@router.post("/", response_model=UploadOut)
async def upload_file(
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    user: models.User = Depends(get_current_user)
):
    content = await file.read()
    if not content:
        raise HTTPException(status_code=400, detail="empty file")
    
    if not file.filename:
        raise HTTPException(status_code=400, detail="filename is required")
    
    try:
        path = store.save_upload(file.filename, content)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=f"Invalid image file: {str(e)}")
    
    # Save as PNG content type since we convert all images to PNG
    rec = models.Upload(user_id=user.id, filename=file.filename, content_type="image/png", path=path)
    db.add(rec)
    db.commit()
    db.refresh(rec)
    return UploadOut(id=str(rec.id), filename=str(rec.filename), content_type=str(rec.content_type))
