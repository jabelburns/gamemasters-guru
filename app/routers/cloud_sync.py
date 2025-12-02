"""
Cloud Sync Router

Provides API endpoints for saving and loading user app state to/from cloud storage.
Supports both:
1. Legacy anonymous userId-based storage (for backward compatibility)
2. Session cookie-based authentication (for logged-in users)

When authenticated via session, uses the authenticated user's ID instead of query param.
"""

from fastapi import APIRouter, HTTPException, Depends, Query, Request
from sqlalchemy.orm import Session
from pydantic import BaseModel
from typing import Optional, Dict
from datetime import datetime
import json

from app.database import get_db
from app.models import CloudState, User


router = APIRouter(prefix="/api", tags=["cloud-sync"])


def get_effective_user_id(request: Request, userId: Optional[str], db: Session) -> str:
    from app.routers.auth import get_current_user_from_cookie
    
    user = get_current_user_from_cookie(request, db)
    if user:
        return user.id
    
    if userId and len(userId) >= 5:
        return userId
    
    raise HTTPException(status_code=400, detail="No valid user ID available")


class DynamicContentState(BaseModel):
    worldSeeds: list = []
    customTagPacks: list = []


class CampaignState(BaseModel):
    campaigns: list = []
    activeCampaignId: Optional[str] = None
    sessionEntries: list = []
    currentSessionLabel: Optional[str] = None
    currentSessionStartedAt: Optional[str] = None
    autoPinSettings: Optional[Dict[str, bool]] = None


class GMGAppState(BaseModel):
    dynamicContent: DynamicContentState
    campaign: CampaignState
    lastUpdatedAt: Optional[str] = None
    version: Optional[int] = 1


class StateResponse(BaseModel):
    state: Optional[GMGAppState] = None
    lastUpdatedAt: Optional[str] = None
    found: bool = False
    authenticated: bool = False
    userId: Optional[str] = None


class SaveStateResponse(BaseModel):
    ok: bool
    lastUpdatedAt: str
    authenticated: bool = False


@router.get("/state", response_model=StateResponse)
async def get_cloud_state(
    request: Request,
    userId: Optional[str] = Query(None, description="Anonymous user ID from browser (optional if authenticated)"),
    db: Session = Depends(get_db)
):
    """
    Load user's app state from cloud storage.
    
    If authenticated via session cookie, uses the authenticated user's ID.
    Otherwise falls back to the userId query parameter (legacy behavior).
    
    Returns null state if no saved state exists for this user.
    Fails gracefully - never throws errors that would break the app.
    """
    from app.routers.auth import get_current_user_from_cookie
    
    user = get_current_user_from_cookie(request, db)
    is_authenticated = user is not None
    effective_user_id = user.id if user else userId
    
    if not effective_user_id or len(effective_user_id) < 5:
        return StateResponse(state=None, found=False, authenticated=is_authenticated)
    
    try:
        cloud_state = db.query(CloudState).filter(CloudState.user_id == effective_user_id).first()
        
        if not cloud_state:
            return StateResponse(
                state=None, 
                found=False, 
                authenticated=is_authenticated,
                userId=effective_user_id
            )
        
        try:
            state_data = json.loads(cloud_state.state_data)
            app_state = GMGAppState(
                dynamicContent=DynamicContentState(**state_data.get("dynamicContent", {})),
                campaign=CampaignState(**state_data.get("campaign", {})),
                lastUpdatedAt=state_data.get("lastUpdatedAt"),
                version=state_data.get("version", 1)
            )
            return StateResponse(
                state=app_state,
                lastUpdatedAt=cloud_state.last_updated_at.isoformat() if cloud_state.last_updated_at else None,
                found=True,
                authenticated=is_authenticated,
                userId=effective_user_id
            )
        except (json.JSONDecodeError, TypeError, ValueError) as e:
            print(f"[CloudSync] Error parsing state for user {effective_user_id}: {e}")
            return StateResponse(state=None, found=False, authenticated=is_authenticated)
            
    except Exception as e:
        print(f"[CloudSync] Database error loading state for {effective_user_id}: {e}")
        return StateResponse(state=None, found=False, authenticated=is_authenticated)


@router.post("/state", response_model=SaveStateResponse)
async def save_cloud_state(
    request: Request,
    state: GMGAppState,
    userId: Optional[str] = Query(None, description="Anonymous user ID from browser (optional if authenticated)"),
    db: Session = Depends(get_db)
):
    """
    Save user's app state to cloud storage.
    
    If authenticated via session cookie, uses the authenticated user's ID.
    Otherwise falls back to the userId query parameter (legacy behavior).
    
    Creates a new record if none exists, otherwise updates existing.
    Uses upsert semantics for reliable saves.
    """
    from app.routers.auth import get_current_user_from_cookie
    
    user = get_current_user_from_cookie(request, db)
    is_authenticated = user is not None
    effective_user_id = user.id if user else userId
    
    if not effective_user_id or len(effective_user_id) < 5:
        raise HTTPException(status_code=400, detail="Invalid userId")
    
    try:
        now = datetime.utcnow()
        
        state_dict = state.model_dump()
        state_dict["lastUpdatedAt"] = now.isoformat()
        state_json = json.dumps(state_dict)
        
        existing = db.query(CloudState).filter(CloudState.user_id == effective_user_id).first()
        
        if existing:
            existing.state_data = state_json
            existing.last_updated_at = now
            existing.version = (existing.version or 0) + 1
        else:
            new_state = CloudState(
                user_id=effective_user_id,
                state_data=state_json,
                version=1,
                last_updated_at=now,
                created_at=now
            )
            db.add(new_state)
        
        db.commit()
        
        auth_label = "(authenticated)" if is_authenticated else "(anonymous)"
        print(f"[CloudSync] Saved state for user {effective_user_id[:12]}... {auth_label} at {now.isoformat()}")
        
        return SaveStateResponse(ok=True, lastUpdatedAt=now.isoformat(), authenticated=is_authenticated)
        
    except Exception as e:
        db.rollback()
        print(f"[CloudSync] Error saving state for {effective_user_id}: {e}")
        raise HTTPException(status_code=500, detail="Failed to save state")


@router.delete("/state")
async def delete_cloud_state(
    request: Request,
    userId: Optional[str] = Query(None, description="Anonymous user ID from browser (optional if authenticated)"),
    db: Session = Depends(get_db)
):
    """
    Delete user's cloud state (for account reset).
    
    If authenticated, uses the authenticated user's ID.
    """
    from app.routers.auth import get_current_user_from_cookie
    
    user = get_current_user_from_cookie(request, db)
    effective_user_id = user.id if user else userId
    
    if not effective_user_id or len(effective_user_id) < 5:
        raise HTTPException(status_code=400, detail="Invalid userId")
    
    try:
        result = db.query(CloudState).filter(CloudState.user_id == effective_user_id).delete()
        db.commit()
        return {"ok": True, "deleted": result > 0}
    except Exception as e:
        db.rollback()
        print(f"[CloudSync] Error deleting state for {effective_user_id}: {e}")
        raise HTTPException(status_code=500, detail="Failed to delete state")


@router.get("/state/status")
async def get_sync_status(
    request: Request,
    userId: Optional[str] = Query(None, description="Anonymous user ID from browser (optional if authenticated)"),
    db: Session = Depends(get_db)
):
    """
    Get cloud sync status for a user (quick check without full state).
    
    If authenticated, uses the authenticated user's ID.
    """
    from app.routers.auth import get_current_user_from_cookie
    
    user = get_current_user_from_cookie(request, db)
    is_authenticated = user is not None
    effective_user_id = user.id if user else userId
    
    if not effective_user_id or len(effective_user_id) < 5:
        return {
            "hasCloudState": False,
            "authenticated": is_authenticated,
            "error": "No valid user ID"
        }
    
    try:
        cloud_state = db.query(CloudState).filter(CloudState.user_id == effective_user_id).first()
        
        if cloud_state:
            return {
                "hasCloudState": True,
                "lastUpdatedAt": cloud_state.last_updated_at.isoformat() if cloud_state.last_updated_at else None,
                "version": cloud_state.version,
                "authenticated": is_authenticated,
                "userId": effective_user_id
            }
        else:
            return {
                "hasCloudState": False,
                "lastUpdatedAt": None,
                "version": 0,
                "authenticated": is_authenticated,
                "userId": effective_user_id
            }
    except Exception as e:
        print(f"[CloudSync] Error checking status for {effective_user_id}: {e}")
        return {
            "hasCloudState": False,
            "authenticated": is_authenticated,
            "error": "Database unavailable"
        }
