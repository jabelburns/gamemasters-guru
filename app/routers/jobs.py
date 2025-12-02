"""
Jobs Router - API endpoints for the generation job queue.

Provides endpoints to:
- List user's jobs (with filtering)
- Get job status
- Cancel pending jobs
- Enqueue new generation jobs for all types
"""

from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks
from sqlalchemy.orm import Session
from typing import Optional, List
from pydantic import BaseModel
from datetime import datetime
import json

from app.database import get_db
from app import models
from app.services import queue

router = APIRouter(prefix="/jobs", tags=["jobs"])


class JobParams(BaseModel):
    """Parameters for creating a new generation job."""
    job_type: str  # item, dungeon, loot, quest, puzzle, chaos
    params: dict = {}


class JobOut(BaseModel):
    """Response schema for job information."""
    id: str
    job_type: str
    status: str
    created_at: datetime
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    error: Optional[str] = None
    result_id: Optional[str] = None
    result_type: Optional[str] = None
    result_data: Optional[dict] = None

    class Config:
        from_attributes = True


def serialize_job(job: models.GenerationJob) -> dict:
    """Convert a GenerationJob to API response format."""
    result_id = None
    result_type = None
    result_data = None
    
    if job.status == "completed":
        if job.result_item_id:
            result_id = job.result_item_id
            result_type = "item"
        elif job.result_dungeon_id:
            result_id = job.result_dungeon_id
            result_type = "dungeon"
        elif job.result_loot_id:
            result_id = job.result_loot_id
            result_type = "loot"
        elif job.result_quest_id:
            result_id = job.result_quest_id
            result_type = "quest"
        elif job.result_puzzle_id:
            result_id = job.result_puzzle_id
            result_type = "puzzle"
        elif job.result_chaos_data:
            result_type = "chaos"
            try:
                result_data = json.loads(job.result_chaos_data)
            except:
                result_data = {}
    
    return {
        "id": job.id,
        "job_type": job.job_type,
        "status": job.status,
        "created_at": job.created_at,
        "started_at": job.started_at,
        "completed_at": job.completed_at,
        "error": job.error,
        "result_id": result_id,
        "result_type": result_type,
        "result_data": result_data
    }


@router.get("/")
def list_jobs(
    status: Optional[str] = None,
    limit: int = 20,
    db: Session = Depends(get_db)
):
    """
    List generation jobs for the current user.
    
    Query params:
    - status: Filter by status (queued, running, completed, failed, active)
    - limit: Max number of jobs to return (default 20)
    """
    user_id = queue.ensure_default_user(db)
    jobs = queue.get_user_jobs(db, user_id, status=status, limit=limit)
    return [serialize_job(job) for job in jobs]


@router.get("/{job_id}")
def get_job(job_id: str, db: Session = Depends(get_db)):
    """Get status and details of a specific job."""
    user_id = queue.ensure_default_user(db)
    job = queue.get_job(db, job_id)
    
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
    
    if job.user_id != user_id:
        raise HTTPException(status_code=404, detail="Job not found")
    
    return serialize_job(job)


@router.delete("/{job_id}")
def cancel_job(job_id: str, db: Session = Depends(get_db)):
    """
    Cancel a queued job. Only jobs with status 'queued' can be cancelled.
    """
    user_id = queue.ensure_default_user(db)
    job = queue.get_job(db, job_id)
    
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
    
    if job.user_id != user_id:
        raise HTTPException(status_code=403, detail="Not authorized to cancel this job")
    
    if job.status != "queued":
        raise HTTPException(
            status_code=400, 
            detail=f"Cannot cancel job with status '{job.status}'. Only 'queued' jobs can be cancelled."
        )
    
    success = queue.cancel_job(db, job_id, user_id)
    if not success:
        raise HTTPException(status_code=400, detail="Failed to cancel job")
    
    return {"message": "Job cancelled", "id": job_id}


@router.post("/")
def create_job(
    payload: JobParams,
    background: BackgroundTasks,
    db: Session = Depends(get_db)
):
    """
    Create a new generation job and add it to the background queue.
    
    Supported job types:
    - item: Generate a magic item
    - dungeon: Generate a dungeon
    - loot: Generate a loot bundle
    - quest: Generate a quest
    - puzzle: Generate a puzzle
    - chaos: Generate a chaos event
    
    Returns the job immediately. Poll GET /jobs/{id} for status.
    """
    valid_types = ["item", "dungeon", "loot", "quest", "puzzle", "chaos"]
    if payload.job_type not in valid_types:
        raise HTTPException(
            status_code=400, 
            detail=f"Invalid job type. Must be one of: {', '.join(valid_types)}"
        )
    
    user_id = queue.ensure_default_user(db)
    
    limit_check = queue.check_job_limit(db, user_id)
    if not limit_check["allowed"]:
        raise HTTPException(
            status_code=429,
            detail={
                "error": "job_limit_reached",
                "message": f"You have {limit_check['active_jobs']} active jobs. Maximum is {limit_check['limit']}. Wait for some to complete.",
                "active_jobs": limit_check["active_jobs"],
                "limit": limit_check["limit"]
            }
        )
    
    job = queue.create_job(
        db=db,
        user_id=user_id,
        job_type=payload.job_type,
        params=payload.params
    )
    
    background.add_task(queue.run_generation_job, job.id)
    
    return serialize_job(job)


@router.post("/item")
def create_item_job(
    background: BackgroundTasks,
    system: str = "DND_5E",
    item_type: str = "Weapon",
    rarity: str = "Uncommon",
    theme_tags: Optional[List[str]] = None,
    db: Session = Depends(get_db)
):
    """Convenience endpoint to queue an item generation job."""
    payload = JobParams(
        job_type="item",
        params={
            "system": system,
            "item_type": item_type,
            "rarity": rarity,
            "theme_tags": theme_tags or []
        }
    )
    return create_job(payload, background, db)


@router.post("/dungeon")
def create_dungeon_job(
    background: BackgroundTasks,
    system: str = "DND_5E",
    party_level: int = 1,
    party_size: int = 4,
    size: str = "small",
    theme: str = "Cavern",
    boss_creature_id: Optional[str] = None,
    db: Session = Depends(get_db)
):
    """Convenience endpoint to queue a dungeon generation job."""
    payload = JobParams(
        job_type="dungeon",
        params={
            "system": system,
            "party_level": party_level,
            "party_size": party_size,
            "size": size,
            "theme": theme,
            "boss_creature_id": boss_creature_id
        }
    )
    return create_job(payload, background, db)


@router.post("/loot")
def create_loot_job(
    background: BackgroundTasks,
    system: str = "DND_5E",
    tier: str = "Standard",
    party_level: int = 1,
    loot_type: str = "General Treasure",
    theme: str = "General",
    associated_creature_id: Optional[str] = None,
    associated_dungeon_id: Optional[str] = None,
    db: Session = Depends(get_db)
):
    """Convenience endpoint to queue a loot generation job."""
    payload = JobParams(
        job_type="loot",
        params={
            "system": system,
            "tier": tier,
            "party_level": party_level,
            "loot_type": loot_type,
            "theme": theme,
            "associated_creature_id": associated_creature_id,
            "associated_dungeon_id": associated_dungeon_id
        }
    )
    return create_job(payload, background, db)


@router.post("/quest")
def create_quest_job(
    background: BackgroundTasks,
    system: str = "DND_5E",
    scope: str = "Standard",
    tone: str = "Heroic",
    associated_creature_id: Optional[str] = None,
    associated_dungeon_id: Optional[str] = None,
    associated_loot_id: Optional[str] = None,
    db: Session = Depends(get_db)
):
    """Convenience endpoint to queue a quest generation job."""
    payload = JobParams(
        job_type="quest",
        params={
            "system": system,
            "scope": scope,
            "tone": tone,
            "associated_creature_id": associated_creature_id,
            "associated_dungeon_id": associated_dungeon_id,
            "associated_loot_id": associated_loot_id
        }
    )
    return create_job(payload, background, db)


@router.post("/puzzle")
def create_puzzle_job(
    background: BackgroundTasks,
    puzzle_type: str = "Riddle",
    difficulty: str = "Moderate",
    theme: str = "Arcane",
    associated_creature_id: Optional[str] = None,
    associated_dungeon_id: Optional[str] = None,
    associated_quest_id: Optional[str] = None,
    db: Session = Depends(get_db)
):
    """Convenience endpoint to queue a puzzle generation job."""
    payload = JobParams(
        job_type="puzzle",
        params={
            "puzzle_type": puzzle_type,
            "difficulty": difficulty,
            "theme": theme,
            "associated_creature_id": associated_creature_id,
            "associated_dungeon_id": associated_dungeon_id,
            "associated_quest_id": associated_quest_id
        }
    )
    return create_job(payload, background, db)


@router.post("/chaos")
def create_chaos_job(
    background: BackgroundTasks,
    tone: str = "Any",
    scope: str = "Party",
    db: Session = Depends(get_db)
):
    """Convenience endpoint to queue a chaos event generation job."""
    payload = JobParams(
        job_type="chaos",
        params={
            "tone": tone,
            "scope": scope
        }
    )
    return create_job(payload, background, db)
