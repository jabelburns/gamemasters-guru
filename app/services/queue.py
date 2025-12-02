"""
Queue Manager Service for Background Generation Jobs.

Provides unified background processing for all generator types:
- creature, item, dungeon, loot, quest, puzzle, chaos

Users can queue multiple jobs and navigate away while content loads.
"""

import json
from datetime import datetime, timedelta
from typing import Optional, Dict, Any, List
from sqlalchemy.orm import Session

from app import models
from app.database import SessionLocal
from app.services.ai import AIService
from app.utils.object_storage import ObjectStorageService, OBJECT_STORAGE_AVAILABLE
from app.config import settings
import os

JOB_EXPIRY_DAYS = 7
MAX_CONCURRENT_JOBS = 3


def ensure_default_user(db: Session) -> str:
    """Get or create the default anonymous user."""
    anon_user = db.query(models.User).filter(models.User.anon == True).first()
    if not anon_user:
        anon_user = models.User(anon=True)
        db.add(anon_user)
        db.commit()
        db.refresh(anon_user)
    return anon_user.id


def check_job_limit(db: Session, user_id: str) -> Dict[str, Any]:
    """Check if user can queue more jobs (max concurrent limit)."""
    active_jobs = db.query(models.GenerationJob).filter(
        models.GenerationJob.user_id == user_id,
        models.GenerationJob.status.in_(["queued", "running"])
    ).count()
    
    return {
        "allowed": active_jobs < MAX_CONCURRENT_JOBS,
        "active_jobs": active_jobs,
        "limit": MAX_CONCURRENT_JOBS
    }


def create_job(
    db: Session,
    user_id: str,
    job_type: str,
    params: Dict[str, Any],
    priority: int = 0
) -> models.GenerationJob:
    """Create a new generation job and add to queue."""
    expires_at = datetime.utcnow() + timedelta(days=JOB_EXPIRY_DAYS)
    
    job = models.GenerationJob(
        user_id=user_id,
        job_type=job_type,
        status="queued",
        priority=priority,
        params=json.dumps(params),
        expires_at=expires_at
    )
    db.add(job)
    db.commit()
    db.refresh(job)
    
    print(f"[QUEUE] Created {job_type} job: {job.id}")
    return job


def get_user_jobs(
    db: Session,
    user_id: str,
    status: Optional[str] = None,
    limit: int = 20
) -> List[models.GenerationJob]:
    """Get jobs for a user, optionally filtered by status."""
    query = db.query(models.GenerationJob).filter(
        models.GenerationJob.user_id == user_id
    )
    
    if status:
        if status == "active":
            query = query.filter(models.GenerationJob.status.in_(["queued", "running"]))
        elif status == "incomplete":
            query = query.filter(models.GenerationJob.status.in_(["queued", "running"]))
        else:
            query = query.filter(models.GenerationJob.status == status)
    
    return query.order_by(models.GenerationJob.created_at.desc()).limit(limit).all()


def get_job(db: Session, job_id: str) -> Optional[models.GenerationJob]:
    """Get a specific job by ID."""
    return db.query(models.GenerationJob).filter(
        models.GenerationJob.id == job_id
    ).first()


def cancel_job(db: Session, job_id: str, user_id: str) -> bool:
    """Cancel a queued job (only if not already running)."""
    job = db.query(models.GenerationJob).filter(
        models.GenerationJob.id == job_id,
        models.GenerationJob.user_id == user_id,
        models.GenerationJob.status == "queued"
    ).first()
    
    if job:
        job.status = "cancelled"
        db.commit()
        print(f"[QUEUE] Cancelled job: {job_id}")
        return True
    return False


def run_generation_job(job_id: str):
    """Background task that runs the actual generation based on job type."""
    db = SessionLocal()
    try:
        job = db.query(models.GenerationJob).filter(
            models.GenerationJob.id == job_id
        ).first()
        
        if not job:
            print(f"[QUEUE] Job not found: {job_id}")
            return
        
        if job.status != "queued":
            print(f"[QUEUE] Job {job_id} not queued (status: {job.status})")
            return
        
        job.status = "running"
        job.started_at = datetime.utcnow()
        db.commit()
        
        print(f"[QUEUE] Starting {job.job_type} job: {job_id}")
        
        params = json.loads(job.params) if job.params else {}
        
        try:
            if job.job_type == "item":
                result_id = _run_item_generation(db, job.user_id, params)
                job.result_item_id = result_id
                
            elif job.job_type == "dungeon":
                result_id = _run_dungeon_generation(db, job.user_id, params)
                job.result_dungeon_id = result_id
                
            elif job.job_type == "loot":
                result_id = _run_loot_generation(db, job.user_id, params)
                job.result_loot_id = result_id
                
            elif job.job_type == "quest":
                result_id = _run_quest_generation(db, job.user_id, params)
                job.result_quest_id = result_id
                
            elif job.job_type == "puzzle":
                result_id = _run_puzzle_generation(db, job.user_id, params)
                job.result_puzzle_id = result_id
                
            elif job.job_type == "chaos":
                result_data = _run_chaos_generation(db, params)
                job.result_chaos_data = json.dumps(result_data)
                
            else:
                raise ValueError(f"Unknown job type: {job.job_type}")
            
            job.status = "completed"
            job.completed_at = datetime.utcnow()
            print(f"[QUEUE] Completed {job.job_type} job: {job_id}")
            
        except Exception as e:
            job.status = "failed"
            job.error = str(e)
            job.completed_at = datetime.utcnow()
            print(f"[QUEUE] Failed {job.job_type} job {job_id}: {e}")
        
        db.commit()
        
    except Exception as e:
        print(f"[QUEUE] Error processing job {job_id}: {e}")
    finally:
        db.close()


def _run_item_generation(db: Session, user_id: str, params: Dict) -> str:
    """Generate an item and return its ID."""
    ai = AIService()
    
    item_data = ai.generate_item_unified(
        system=params.get("system", "DND_5E"),
        item_type=params.get("item_type", "Weapon"),
        subtype=params.get("subtype"),
        rarity=params.get("rarity", "Uncommon"),
        theme_tags=params.get("theme_tags", []),
        genre_theme=params.get("genre_theme", "fantasy"),
        out_dir="generated"
    )
    
    local_image_path = item_data.get("image_path")
    final_image_path = None
    
    if local_image_path and os.path.exists(local_image_path):
        if OBJECT_STORAGE_AVAILABLE:
            storage = ObjectStorageService()
            storage_key = storage.upload_image(local_image_path, f"items/{os.path.basename(local_image_path)}")
            if storage_key:
                final_image_path = f"/storage/{storage_key}"
            else:
                final_image_path = f"/generated/{os.path.basename(local_image_path)}"
        else:
            final_image_path = f"/generated/{os.path.basename(local_image_path)}"
    
    item = models.Item(
        user_id=user_id,
        name=item_data.get("name", "Unknown Item"),
        system=params.get("system", "DND_5E"),
        item_type=params.get("item_type", "Weapon"),
        rarity=params.get("rarity", "Uncommon"),
        theme_tags=json.dumps(params.get("theme_tags", [])),
        attunement=item_data.get("attunement", False),
        item_level=item_data.get("item_level", 1),
        bulk=item_data.get("bulk", "1"),
        pf2e_traits=json.dumps(item_data.get("pf2e_traits", [])),
        activation=item_data.get("activation", ""),
        effects=item_data.get("effects", ""),
        drawbacks=item_data.get("drawbacks", ""),
        flavor=item_data.get("flavor", ""),
        lore=item_data.get("lore", ""),
        stats=json.dumps(item_data.get("stats", {})),
        image_prompt=item_data.get("image_prompt", ""),
        image_path=final_image_path
    )
    
    db.add(item)
    db.commit()
    db.refresh(item)
    
    print(f"[QUEUE] Created item: {item.name}")
    return item.id


def _run_dungeon_generation(db: Session, user_id: str, params: Dict) -> str:
    """Generate a dungeon and return its ID."""
    ai = AIService()
    
    boss_creature_name = None
    if params.get("boss_creature_id"):
        boss = db.query(models.Creature).filter(
            models.Creature.id == params["boss_creature_id"]
        ).first()
        if boss:
            boss_creature_name = boss.name
    
    dungeon_data = ai.generate_dungeon(
        system=params.get("system", "DND_5E"),
        party_level=params.get("party_level", 1),
        party_size=params.get("party_size", 4),
        size=params.get("size", "small"),
        theme=params.get("theme", "Cavern"),
        boss_creature_name=boss_creature_name,
        genre_theme=params.get("genre_theme", "fantasy")
    )
    
    dungeon = models.Dungeon(
        user_id=user_id,
        name=dungeon_data.get("name", f"The {params.get('theme', 'Unknown')} Lair"),
        system=params.get("system", "DND_5E"),
        description=dungeon_data.get("description", ""),
        party_level=params.get("party_level", 1),
        party_size=params.get("party_size", 4),
        size=params.get("size", "small"),
        theme=params.get("theme", "Cavern"),
        boss_creature_id=params.get("boss_creature_id"),
        rooms=json.dumps(dungeon_data.get("rooms", [])),
        hooks=json.dumps(dungeon_data.get("hooks", [])),
        difficulty_notes=dungeon_data.get("difficulty_notes", "")
    )
    
    db.add(dungeon)
    db.flush()
    
    room_names = [r.get("name", f"Room {i+1}") for i, r in enumerate(dungeon_data.get("rooms", []))]
    
    map_path = ai.generate_dungeon_map(
        dungeon_name=dungeon.name,
        theme=params.get("theme", "Cavern"),
        size=params.get("size", "small"),
        room_names=room_names,
        out_dir=settings.EXPORT_DIR,
        unique_id=dungeon.id
    )
    
    if map_path:
        if OBJECT_STORAGE_AVAILABLE:
            storage = ObjectStorageService()
            storage_key = storage.upload_image(map_path, f"dungeons/{os.path.basename(map_path)}")
            if storage_key:
                dungeon.map_path = f"/storage/{storage_key}"
            else:
                dungeon.map_path = f"/generated/{os.path.basename(map_path)}"
        else:
            dungeon.map_path = f"/generated/{os.path.basename(map_path)}"
    
    db.commit()
    db.refresh(dungeon)
    
    print(f"[QUEUE] Created dungeon: {dungeon.name}")
    return dungeon.id


def _run_loot_generation(db: Session, user_id: str, params: Dict) -> str:
    """Generate a loot bundle and return its ID."""
    ai = AIService()
    
    creature_name = None
    dungeon_name = None
    
    if params.get("associated_creature_id"):
        creature = db.query(models.Creature).filter(
            models.Creature.id == params["associated_creature_id"]
        ).first()
        if creature:
            creature_name = creature.name
    
    if params.get("associated_dungeon_id"):
        dungeon = db.query(models.Dungeon).filter(
            models.Dungeon.id == params["associated_dungeon_id"]
        ).first()
        if dungeon:
            dungeon_name = dungeon.name
    
    loot_data = ai.generate_loot(
        system=params.get("system", "DND_5E"),
        tier=params.get("tier", "Standard"),
        party_level=params.get("party_level", 1),
        loot_type=params.get("loot_type", "General Treasure"),
        theme=params.get("theme", "General"),
        creature_name=creature_name,
        dungeon_name=dungeon_name,
        genre_theme=params.get("genre_theme", "fantasy")
    )
    
    loot_name = loot_data.get("name", f"{params.get('theme', 'Unknown')} {params.get('loot_type', 'Treasure')}")
    
    local_image_path, image_prompt = ai.generate_loot_image(
        loot_name=loot_name,
        theme=params.get("theme", "General"),
        tier=params.get("tier", "Standard"),
        loot_type=params.get("loot_type", "General Treasure"),
        out_dir=settings.UPLOAD_DIR
    )
    
    final_image_path = None
    if local_image_path and os.path.exists(local_image_path):
        if OBJECT_STORAGE_AVAILABLE:
            storage = ObjectStorageService()
            storage_key = storage.upload_image(local_image_path, f"loot/{os.path.basename(local_image_path)}")
            if storage_key:
                final_image_path = f"/storage/{storage_key}"
            else:
                final_image_path = f"/generated/{os.path.basename(local_image_path)}"
        else:
            final_image_path = f"/generated/{os.path.basename(local_image_path)}"
    
    loot = models.LootBundle(
        user_id=user_id,
        name=loot_name,
        system=params.get("system", "DND_5E"),
        tier=params.get("tier", "Standard"),
        party_level=params.get("party_level", 1),
        loot_type=params.get("loot_type", "General Treasure"),
        theme=params.get("theme", "General"),
        associated_creature_id=params.get("associated_creature_id"),
        associated_dungeon_id=params.get("associated_dungeon_id"),
        contents=json.dumps(loot_data.get("contents", {})),
        lore=loot_data.get("lore", ""),
        tags=json.dumps(loot_data.get("tags", [])),
        image_path=final_image_path,
        image_prompt=image_prompt or ""
    )
    
    db.add(loot)
    db.commit()
    db.refresh(loot)
    
    print(f"[QUEUE] Created loot: {loot.name}")
    return loot.id


def _run_quest_generation(db: Session, user_id: str, params: Dict) -> str:
    """Generate a quest and return its ID."""
    ai = AIService()
    
    creature_name = None
    dungeon_name = None
    loot_name = None
    
    if params.get("associated_creature_id"):
        creature = db.query(models.Creature).filter(
            models.Creature.id == params["associated_creature_id"]
        ).first()
        if creature:
            creature_name = creature.name
    
    if params.get("associated_dungeon_id"):
        dungeon = db.query(models.Dungeon).filter(
            models.Dungeon.id == params["associated_dungeon_id"]
        ).first()
        if dungeon:
            dungeon_name = dungeon.name
    
    if params.get("associated_loot_id"):
        loot = db.query(models.LootBundle).filter(
            models.LootBundle.id == params["associated_loot_id"]
        ).first()
        if loot:
            loot_name = loot.name
    
    quest_data = ai.generate_quest(
        system=params.get("system", "DND_5E"),
        scope=params.get("scope", "Standard"),
        tone=params.get("tone", "Heroic"),
        quest_type=params.get("quest_type"),
        creature_name=creature_name,
        dungeon_name=dungeon_name,
        loot_name=loot_name,
        genre_theme=params.get("genre_theme", "fantasy")
    )
    
    quest_title = quest_data.get("title", f"The {params.get('tone', 'Unknown')} Quest")
    
    local_image_path, image_prompt = ai.generate_quest_image(
        quest_title=quest_title,
        tone=params.get("tone", "Heroic"),
        scope=params.get("scope", "Standard"),
        out_dir=settings.UPLOAD_DIR
    )
    
    final_image_path = None
    if local_image_path and os.path.exists(local_image_path):
        if OBJECT_STORAGE_AVAILABLE:
            storage = ObjectStorageService()
            storage_key = storage.upload_image(local_image_path, f"quests/{os.path.basename(local_image_path)}")
            if storage_key:
                final_image_path = f"/storage/{storage_key}"
            else:
                final_image_path = f"/generated/{os.path.basename(local_image_path)}"
        else:
            final_image_path = f"/generated/{os.path.basename(local_image_path)}"
    
    quest = models.Quest(
        user_id=user_id,
        title=quest_title,
        system=params.get("system", "DND_5E"),
        scope=params.get("scope", "Standard"),
        tone=params.get("tone", "Heroic"),
        associated_creature_id=params.get("associated_creature_id"),
        associated_dungeon_id=params.get("associated_dungeon_id"),
        associated_loot_id=params.get("associated_loot_id"),
        hook=quest_data.get("hook", ""),
        objective=quest_data.get("objective", ""),
        steps=json.dumps(quest_data.get("steps", [])),
        rewards=quest_data.get("rewards", ""),
        tags=json.dumps(quest_data.get("tags", [])),
        image_path=final_image_path,
        image_prompt=image_prompt or ""
    )
    
    db.add(quest)
    db.commit()
    db.refresh(quest)
    
    print(f"[QUEUE] Created quest: {quest.title}")
    return quest.id


def _run_puzzle_generation(db: Session, user_id: str, params: Dict) -> str:
    """Generate a puzzle and return its ID."""
    ai = AIService()
    
    creature_name = None
    dungeon_name = None
    quest_title = None
    
    if params.get("associated_creature_id"):
        creature = db.query(models.Creature).filter(
            models.Creature.id == params["associated_creature_id"]
        ).first()
        if creature:
            creature_name = creature.name
    
    if params.get("associated_dungeon_id"):
        dungeon = db.query(models.Dungeon).filter(
            models.Dungeon.id == params["associated_dungeon_id"]
        ).first()
        if dungeon:
            dungeon_name = dungeon.name
    
    if params.get("associated_quest_id"):
        quest = db.query(models.Quest).filter(
            models.Quest.id == params["associated_quest_id"]
        ).first()
        if quest:
            quest_title = quest.title
    
    puzzle_data = ai.generate_puzzle(
        puzzle_type=params.get("puzzle_type", "Riddle"),
        difficulty=params.get("difficulty", "Moderate"),
        theme=params.get("theme", "Arcane"),
        creature_name=creature_name,
        dungeon_name=dungeon_name,
        quest_title=quest_title,
        system=params.get("system", "DND_5E"),
        genre_theme=params.get("genre_theme", "fantasy")
    )
    
    puzzle_title = puzzle_data.get("title", f"The {params.get('theme', 'Unknown')} {params.get('puzzle_type', 'Puzzle')}")
    
    local_image_path, image_prompt = ai.generate_puzzle_image(
        puzzle_title=puzzle_title,
        puzzle_type=params.get("puzzle_type", "Riddle"),
        theme=params.get("theme", "Arcane"),
        difficulty=params.get("difficulty", "Moderate"),
        out_dir=settings.UPLOAD_DIR
    )
    
    final_image_path = None
    if local_image_path and os.path.exists(local_image_path):
        if OBJECT_STORAGE_AVAILABLE:
            storage = ObjectStorageService()
            storage_key = storage.upload_image(local_image_path, f"puzzles/{os.path.basename(local_image_path)}")
            if storage_key:
                final_image_path = f"/storage/{storage_key}"
            else:
                final_image_path = f"/generated/{os.path.basename(local_image_path)}"
        else:
            final_image_path = f"/generated/{os.path.basename(local_image_path)}"
    
    puzzle = models.Puzzle(
        user_id=user_id,
        title=puzzle_title,
        puzzle_type=params.get("puzzle_type", "Riddle"),
        difficulty=params.get("difficulty", "Moderate"),
        theme=params.get("theme", "Arcane"),
        associated_creature_id=params.get("associated_creature_id"),
        associated_dungeon_id=params.get("associated_dungeon_id"),
        associated_quest_id=params.get("associated_quest_id"),
        description=puzzle_data.get("description", ""),
        challenge_text=puzzle_data.get("challenge_text", ""),
        solution=puzzle_data.get("solution", ""),
        hints=json.dumps(puzzle_data.get("hints", [])),
        failure_consequences=puzzle_data.get("failure_consequences", ""),
        success_outcome=puzzle_data.get("success_outcome", ""),
        tags=json.dumps(puzzle_data.get("tags", [])),
        image_path=final_image_path,
        image_prompt=image_prompt or ""
    )
    
    db.add(puzzle)
    db.commit()
    db.refresh(puzzle)
    
    print(f"[QUEUE] Created puzzle: {puzzle.title}")
    return puzzle.id


def _run_chaos_generation(db: Session, params: Dict) -> Dict:
    """Generate a chaos event and return the data."""
    ai = AIService()
    
    chaos_data = ai.generate_chaos_event(
        tone=params.get("tone", "Any"),
        scope=params.get("scope", "Party")
    )
    
    print(f"[QUEUE] Created chaos event: {chaos_data.get('title', 'Unknown Event')}")
    return chaos_data


def cleanup_expired_jobs(db: Session) -> int:
    """Remove jobs that have expired. Returns count of deleted jobs."""
    now = datetime.utcnow()
    expired = db.query(models.GenerationJob).filter(
        models.GenerationJob.expires_at < now,
        models.GenerationJob.status.in_(["completed", "failed", "cancelled"])
    ).all()
    
    count = len(expired)
    for job in expired:
        db.delete(job)
    
    if count > 0:
        db.commit()
        print(f"[QUEUE] Cleaned up {count} expired jobs")
    
    return count
