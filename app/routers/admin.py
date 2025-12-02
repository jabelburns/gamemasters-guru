"""
Admin endpoints for maintenance operations
"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from pathlib import Path
import os

from app.database import get_db
from app.models import Creature, Upload, Job
from app.utils.object_storage import ObjectStorageService, OBJECT_STORAGE_AVAILABLE

router = APIRouter(prefix="/api/admin", tags=["admin"])


@router.post("/migrate-images")
def migrate_images_to_storage(db: Session = Depends(get_db)):
    """
    Migrate all creatures with local file paths to Object Storage.
    This endpoint helps fix creatures created before Object Storage was deployed.
    """
    
    if not OBJECT_STORAGE_AVAILABLE:
        raise HTTPException(
            status_code=500,
            detail="Object Storage not available - replit-object-storage package not installed"
        )
    
    try:
        storage_service = ObjectStorageService()
        
        # Find all creatures
        creatures = db.query(Creature).all()
        total = len(creatures)
        
        results = {
            "total": total,
            "migrated": 0,
            "skipped": 0,
            "errors": [],
            "details": []
        }
        
        for creature in creatures:
            detail = {"id": creature.id, "name": creature.name}
            
            # Check portrait path
            if not creature.portrait_path:
                detail["status"] = "skipped - no portrait"
                results["skipped"] += 1
                results["details"].append(detail)
                continue
            
            # Check if already using Object Storage
            if creature.portrait_path.startswith("/storage/"):
                detail["status"] = "skipped - already migrated"
                detail["current_path"] = creature.portrait_path
                results["skipped"] += 1
                results["details"].append(detail)
                continue
            
            # Local path detected
            detail["old_path"] = creature.portrait_path
            local_path = creature.portrait_path
            
            # Convert path to local filesystem path
            if local_path.startswith("/static/"):
                local_path = local_path[8:]
            elif local_path.startswith("static/"):
                local_path = local_path[7:]
            
            # Check multiple possible locations
            possible_paths = [
                Path(local_path),
                Path("static") / local_path,
                Path("exports") / Path(local_path).name,
                Path("static/exports") / Path(local_path).name
            ]
            
            found_path = None
            for p in possible_paths:
                if p.exists():
                    found_path = p
                    break
            
            if not found_path:
                detail["status"] = "error"
                detail["error"] = "Local file not found"
                detail["searched"] = [str(p) for p in possible_paths]
                results["errors"].append(detail)
                continue
            
            # Upload to Object Storage
            try:
                filename = found_path.name
                storage_key = f"exports/{filename}"
                
                storage_service.upload_image(str(found_path), storage_key)
                
                # Update creature with new path
                new_path = storage_service.get_url_path_from_storage_key(storage_key)
                creature.portrait_path = new_path
                db.commit()
                
                detail["status"] = "migrated"
                detail["new_path"] = new_path
                detail["storage_key"] = storage_key
                results["migrated"] += 1
                results["details"].append(detail)
                
            except Exception as e:
                db.rollback()
                detail["status"] = "error"
                detail["error"] = str(e)
                results["errors"].append(detail)
        
        return results
        
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Migration failed: {str(e)}"
        )


@router.get("/storage-status")
def check_storage_status():
    """Check if Object Storage is available and configured"""
    
    status = {
        "object_storage_available": OBJECT_STORAGE_AVAILABLE,
        "bucket_configured": False,
        "bucket_name": None
    }
    
    if OBJECT_STORAGE_AVAILABLE:
        try:
            service = ObjectStorageService()
            status["bucket_configured"] = service.client is not None
            status["bucket_name"] = service.bucket_name
        except Exception as e:
            status["error"] = str(e)
    
    return status


@router.get("/check-missing-photos")
def check_missing_photos(db: Session = Depends(get_db)):
    """
    Diagnostic endpoint to check which original photos are missing from Object Storage.
    Reports which creatures have broken upload references.
    """
    
    if not OBJECT_STORAGE_AVAILABLE:
        raise HTTPException(
            status_code=500,
            detail="Object Storage not available - replit-object-storage package not installed"
        )
    
    try:
        storage_service = ObjectStorageService()
        
        # Query creatures with their uploads (LEFT JOIN to include creatures without uploads)
        creatures = db.query(Creature).all()
        
        results = {
            "total_creatures": len(creatures),
            "with_uploads": 0,
            "missing_files": 0,
            "working_files": 0,
            "missing_details": [],
            "working_details": []
        }
        
        for creature in creatures:
            if not creature.source_upload_id:
                continue
            
            # Get the upload
            upload = db.query(Upload).filter(Upload.id == creature.source_upload_id).first()
            if not upload:
                continue
            
            results["with_uploads"] += 1
            
            # Extract storage key from path
            storage_key = upload.path
            if storage_key.startswith("/storage/"):
                storage_key = storage_key[9:]  # Remove /storage/ prefix
            elif storage_key.startswith("storage/"):
                storage_key = storage_key[8:]  # Remove storage/ prefix
            elif storage_key.startswith("/static/"):
                storage_key = storage_key[8:]  # Remove /static/ prefix (legacy paths)
            elif storage_key.startswith("static/"):
                storage_key = storage_key[7:]  # Remove static/ prefix (legacy paths)
            
            # Check if file exists in Object Storage
            exists = storage_service.exists(storage_key)
            
            detail = {
                "creature_id": creature.id,
                "creature_name": creature.name,
                "upload_id": upload.id,
                "upload_path": upload.path,
                "storage_key": storage_key
            }
            
            if exists:
                results["working_files"] += 1
                results["working_details"].append(detail)
            else:
                results["missing_files"] += 1
                results["missing_details"].append(detail)
        
        results["health_status"] = "healthy" if results["missing_files"] == 0 else "degraded"
        results["message"] = (
            f"Found {results['missing_files']} missing original photos out of "
            f"{results['with_uploads']} total. "
            f"{results['working_files']} photos are accessible in Object Storage."
        )
        
        return results
        
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to check missing photos: {str(e)}"
        )


@router.post("/clear-broken-photo-paths")
def clear_broken_photo_paths(db: Session = Depends(get_db)):
    """
    Clear source_upload_id for creatures where the upload file is missing from Object Storage.
    This maintains referential integrity while cleaning up broken upload references.
    """
    
    if not OBJECT_STORAGE_AVAILABLE:
        raise HTTPException(
            status_code=500,
            detail="Object Storage not available - replit-object-storage package not installed"
        )
    
    try:
        storage_service = ObjectStorageService()
        uploads = db.query(Upload).all()
        
        cleared_count = 0
        cleared_details = []
        affected_creatures = []
        
        for upload in uploads:
            # Extract storage key from path
            storage_key = upload.path
            if storage_key.startswith("/storage/"):
                storage_key = storage_key[9:]
            elif storage_key.startswith("storage/"):
                storage_key = storage_key[8:]
            elif storage_key.startswith("/static/"):
                storage_key = storage_key[8:]
            elif storage_key.startswith("static/"):
                storage_key = storage_key[7:]
            
            # Check if file exists
            if not storage_service.exists(storage_key):
                # Step 1: Delete all Job records referencing this upload
                jobs = db.query(Job).filter(Job.upload_id == upload.id).all()
                affected_jobs_count = len(jobs)
                for job in jobs:
                    db.delete(job)
                
                # Step 2: Find all creatures referencing this upload
                creatures = db.query(Creature).filter(Creature.source_upload_id == upload.id).all()
                
                # Step 3: Clear the source_upload_id to prevent dangling foreign keys
                for creature in creatures:
                    creature.source_upload_id = None
                    affected_creatures.append({
                        "creature_id": creature.id,
                        "creature_name": creature.name,
                        "cleared_upload_id": upload.id
                    })
                
                cleared_details.append({
                    "upload_id": upload.id,
                    "filename": upload.filename,
                    "path": upload.path,
                    "affected_creatures": len(creatures),
                    "affected_jobs": affected_jobs_count
                })
                
                # Step 4: Now safe to delete the upload
                db.delete(upload)
                cleared_count += 1
        
        db.commit()
        
        return {
            "cleared_count": cleared_count,
            "cleared_details": cleared_details,
            "affected_creatures": affected_creatures,
            "message": f"Cleared {cleared_count} broken uploads and {len(affected_creatures)} creature references"
        }
        
    except Exception as e:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail=f"Failed to clear broken paths: {str(e)}"
        )


@router.delete("/delete-broken-creatures")
def delete_broken_creatures(db: Session = Depends(get_db)):
    """
    Delete all creatures with broken local file paths.
    This removes creatures that have /static/ paths (broken) but keeps
    creatures with /storage/ paths (working Object Storage).
    """
    try:
        # Find all creatures with local file paths (not Object Storage)
        creatures = db.query(Creature).all()
        
        broken_creatures = []
        working_creatures = []
        
        for creature in creatures:
            if creature.portrait_path and not creature.portrait_path.startswith("/storage/"):
                broken_creatures.append({
                    "id": creature.id,
                    "name": creature.name,
                    "portrait_path": creature.portrait_path
                })
            else:
                working_creatures.append({
                    "id": creature.id,
                    "name": creature.name,
                    "portrait_path": creature.portrait_path
                })
        
        # Delete broken creatures
        deleted_count = 0
        for broken in broken_creatures:
            creature = db.query(Creature).filter(Creature.id == broken["id"]).first()
            if creature:
                db.delete(creature)
                deleted_count += 1
        
        db.commit()
        
        return {
            "deleted": deleted_count,
            "deleted_creatures": broken_creatures,
            "remaining": len(working_creatures),
            "remaining_creatures": working_creatures,
            "message": f"Successfully deleted {deleted_count} creatures with broken images"
        }
        
    except Exception as e:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail=f"Failed to delete broken creatures: {str(e)}"
        )
