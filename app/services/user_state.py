"""
User state management for daily generation limits and premium status.
Implements the freemium monetization model.
"""
from sqlalchemy.orm import Session
from app import models
from app.config import settings
from datetime import date


def get_or_create_user_state(db: Session, user_id: str) -> models.UserState:
    """Get or create user state for tracking daily limits"""
    user_state = db.query(models.UserState).filter(models.UserState.user_id == user_id).first()
    
    if not user_state:
        user_state = models.UserState(user_id=user_id)
        db.add(user_state)
        db.commit()
        db.refresh(user_state)
    
    return user_state


def check_and_increment_generation(db: Session, user_id: str) -> dict:
    """
    FULLY ATOMIC with OPTIMISTIC CONCURRENCY: Uses generation_version to prevent
    all race conditions including concurrent midnight resets.
    
    Strategy:
    1. Read current state (generation_version snapshot)
    2. UPDATE with version in WHERE clause - only ONE concurrent request succeeds
    3. If rowcount=0, retry (another request won the race)
    
    Returns:
    {
        "allowed": bool,
        "is_premium": bool,
        "generations_today": int,
        "limit": int,
        "reason": str (if not allowed)
    }
    """
    from sqlalchemy import update, and_, case
    
    # Ensure user state exists
    user_state = get_or_create_user_state(db, user_id)
    today = date.today()
    free_limit = settings.FREE_MAX_GENERATIONS_PER_DAY
    
    # Retry loop for optimistic concurrency - max 3 attempts
    for attempt in range(3):
        # Snapshot current values
        current_version = user_state.generation_version
        current_date = user_state.last_generation_date
        current_count = user_state.generations_today
        is_premium = user_state.is_premium
        
        # Calculate what the new count would be
        if current_date != today:
            new_count = 1  # Reset for new day
        else:
            new_count = current_count + 1
        
        # Check limit for free tier
        if not is_premium and current_date == today and current_count >= free_limit:
            return {
                "allowed": False,
                "is_premium": False,
                "generations_today": current_count,
                "limit": free_limit,
                "reason": "daily_limit_reached"
            }
        
        # ATOMIC UPDATE with optimistic concurrency control
        # Only succeeds if generation_version hasn't changed (no other request modified it)
        stmt = (
            update(models.UserState)
            .where(and_(
                models.UserState.user_id == user_id,
                models.UserState.generation_version == current_version  # Optimistic lock
            ))
            .values(
                last_generation_date=today,
                generations_today=new_count,
                generation_version=current_version + 1  # Increment version
            )
        )
        
        result = db.execute(stmt)
        db.commit()
        
        # If update succeeded, we won the race
        if result.rowcount > 0:
            # Re-query to ensure fresh data (don't rely on refresh with session expiration)
            user_state = db.query(models.UserState).filter(models.UserState.user_id == user_id).one()
            # Use fresh is_premium value from re-queried row (not snapshot)
            return {
                "allowed": True,
                "is_premium": user_state.is_premium,
                "generations_today": user_state.generations_today,
                "limit": free_limit if not user_state.is_premium else -1,
                "reason": None
            }
        
        # Another request modified the row - re-query and retry
        user_state = db.query(models.UserState).filter(models.UserState.user_id == user_id).one()
    
    # Max retries exceeded - this should be extremely rare
    return {
        "allowed": False,
        "is_premium": user_state.is_premium,
        "generations_today": user_state.generations_today,
        "limit": free_limit if not user_state.is_premium else -1,
        "reason": "concurrency_conflict"
    }


def check_generation_limit(db: Session, user_id: str) -> dict:
    """
    DEPRECATED: Use check_and_increment_generation() instead.
    This function has a race condition and should not be used.
    """
    raise NotImplementedError("Use check_and_increment_generation() instead to prevent race conditions")


def increment_generation_count(db: Session, user_id: str) -> None:
    """
    DEPRECATED: Use check_and_increment_generation() instead.
    This function has a race condition and should not be used.
    """
    raise NotImplementedError("Use check_and_increment_generation() instead to prevent race conditions")


def is_user_premium(db: Session, user_id: str) -> bool:
    """
    Check if user has premium status.
    
    CRITICAL: Does NOT create state if missing. Raises ValueError instead.
    
    Rationale:
    - State is created by check_and_increment_generation() during HTTP request
    - By the time background job runs, state MUST exist
    - If missing, something went wrong (deleted/rolled back) = data corruption
    - Fail loudly to surface the issue rather than silently downgrade user tier
    """
    user_state = db.query(models.UserState).filter(models.UserState.user_id == user_id).one_or_none()
    
    if user_state is None:
        raise ValueError(
            f"CRITICAL: UserState missing for user {user_id} in background job. "
            f"State should have been created during limit check. Possible data corruption."
        )
    
    return user_state.is_premium
