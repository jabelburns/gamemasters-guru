from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.database import get_db
from app import models
from app.services.merch import MerchGateway

router = APIRouter(prefix="/merch", tags=["merch"])
mg = MerchGateway()

@router.post("/{creature_id}/quote")
def quote_merch(creature_id: str, db: Session = Depends(get_db)):
    c = db.get(models.Creature, creature_id)
    if not c:
        raise HTTPException(status_code=404, detail="creature not found")
    return mg.quote(c)

@router.post("/{creature_id}/order")
def order_merch(creature_id: str, db: Session = Depends(get_db)):
    c = db.get(models.Creature, creature_id)
    if not c:
        raise HTTPException(status_code=404, detail="creature not found")
    return mg.order(c)
