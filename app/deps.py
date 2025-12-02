from typing import Optional
from fastapi import Header, HTTPException, Depends
from sqlalchemy.orm import Session
from app.database import get_db
from app import models

async def get_current_user(
    db: Session = Depends(get_db),
    authorization: Optional[str] = Header(default=None)
):
    # If provided, treat token as user id; else create anon user.
    if authorization and authorization.startswith("Bearer "):
        token = authorization.split(" ", 1)[1]
        user = db.get(models.User, token)
        if user:
            return user
    # Create anon user
    user = models.User()
    db.add(user)
    db.commit()
    db.refresh(user)
    return user
