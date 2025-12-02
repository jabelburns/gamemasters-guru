from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks
from sqlalchemy.orm import Session
from app.database import get_db
from app import models
from app.schemas import JobCreate, JobOut, SummonCreate
from app.deps import get_current_user
from app.services.ai import AIService
from app.services.storage import Storage
from app.services.pdfs import creature_pdf
from app.services.tokens import circular_token
from app.services.user_state import check_and_increment_generation, is_user_premium
from app.utils.object_storage import ObjectStorageService
from pathlib import Path
import os
import gc
import uuid

router = APIRouter(prefix="/generate", tags=["generate"])
ai = AIService()
store = Storage()

@router.post("/", response_model=JobOut)
def start_generation(payload: JobCreate, background: BackgroundTasks, db: Session = Depends(get_db)):
    """
    COST-OPTIMIZED: Enforces daily generation limits for free users.
    Returns 402 Payment Required when limit is reached.
    """
    upload = db.get(models.Upload, payload.upload_id)
    if not upload:
        raise HTTPException(status_code=404, detail="upload not found")

    # ATOMIC: Check limit and increment in single transaction to prevent race conditions
    limit_check = check_and_increment_generation(db, upload.user_id)
    
    if not limit_check["allowed"]:
        raise HTTPException(
            status_code=402,
            detail={
                "error": "generation_limit_reached",
                "message": "You've used all your free generations for today. Watch an ad or upgrade to premium for unlimited generations.",
                "generations_today": limit_check["generations_today"],
                "limit": limit_check["limit"],
                "is_premium": limit_check["is_premium"]
            }
        )

    # Create and queue job (counter already incremented atomically above)
    job = models.Job(
        user_id=upload.user_id, 
        upload_id=upload.id, 
        mode=payload.mode, 
        alignment=payload.alignment, 
        system=payload.system,
        role=payload.role,
        cr_value=payload.cr_value,
        genre_theme=payload.genre_theme,
        status="queued"
    )
    db.add(job)
    db.commit()
    db.refresh(job)

    background.add_task(run_job, job.id)
    return JobOut(
        id=job.id, 
        status=job.status, 
        error=None, 
        creature_id=None,
        system=job.system,
        role=job.role,
        cr_value=job.cr_value
    )

def run_job(job_id: str):
    """
    COST-OPTIMIZED Generation Pipeline:
    1. Single unified Responses API call for stats + portrait (50% cost savings)
    2. Tiered image quality based on premium status
    3. No auto-PDF generation (on-demand only)
    4. Fallback to 2-call approach if Responses API fails
    """
    from app.database import SessionLocal
    db = SessionLocal()
    try:
        job = db.get(models.Job, job_id)
        if not job:
            return
        job.status = "running"
        db.commit()

        upload = db.get(models.Upload, job.upload_id)
        
        # Check if user is premium for tiered image quality
        try:
            user_is_premium = is_user_premium(db, job.user_id)
        except ValueError as e:
            print(f"[WARNING] UserState missing for user {job.user_id}: {e}")
            print(f"[WARNING] Recreating state with conservative defaults (is_premium=False)")
            
            user_state = models.UserState(
                user_id=job.user_id,
                is_premium=False,
                last_generation_date=None,
                generations_today=0,
                generation_version=0
            )
            db.add(user_state)
            db.commit()
            user_is_premium = False
        
        print(f"[COST-OPTIMIZED] Using unified Responses API (1 API call for stats + portrait)")
        print(f"[SYSTEM] {job.system}, [ROLE] {job.role}, [CR/Level] {job.cr_value}, [THEME] {job.genre_theme or 'fantasy'}")
        print(f"[USER TIER] {'PREMIUM' if user_is_premium else 'FREE'}")
        
        # UNIFIED CALL: Single API request for stats AND portrait generation
        result = ai.unified_creature_with_image(
            img_path=upload.path,
            out_dir=store.export_dir.as_posix(),
            mode=job.mode,
            alignment=job.alignment,
            system=job.system,
            role=job.role,
            cr_value=job.cr_value,
            is_premium=user_is_premium,
            unique_id=job.id,
            genre_theme=job.genre_theme or "fantasy"
        )
        
        traits = result.get("traits", "A mysterious creature")
        block = result.get("stat_block", {})
        portrait = result.get("portrait_path")
        image_prompt = f"Fantasy {job.mode} creature"
        
        # VALIDATION: Check if AI returned incomplete stat block and fill with fallback data
        def is_empty_value(val):
            if val is None:
                return True
            if isinstance(val, str):
                return not val.strip()
            if isinstance(val, (list, dict)):
                return len(val) == 0
            return False
        
        # System-aware critical fields check
        dnd_systems = ["DND5E", "DND_5E", "PF1", "PF2", "OSR_BASIC", "OSR_ADVANCED", "GENERIC_FANTASY_SRD"]
        narrative_systems = ["GENERIC_2D6_NARRATIVE", "NARRATIVE_TAG_SYSTEM", "CINEMATIC_DESCRIPTOR_SYSTEM", "MOVES_BASED_NARRATIVE"]
        grim_systems = ["GRIM_PERIL_FANTASY"]
        
        if job.system in dnd_systems:
            critical_fields = ["actions", "attacks", "features", "lore"]
        elif job.system in narrative_systems:
            critical_fields = ["lore", "name"]
        elif job.system in grim_systems:
            critical_fields = ["lore", "name"]
        else:
            critical_fields = ["lore", "name"]
        
        has_empty_critical = any(is_empty_value(block.get(field)) for field in critical_fields)
        
        if has_empty_critical:
            print(f"[FALLBACK] AI returned incomplete stat block - filling with fallback data")
            from app.utils.statgen import base_stat_block
            fallback = base_stat_block(tags=["mysterious"], mode=job.mode, alignment=job.alignment)
            
            # Fill in any empty fields from fallback
            for key, value in fallback.items():
                if key not in block or is_empty_value(block.get(key)):
                    block[key] = value
                    print(f"[FALLBACK] Filled {key} from fallback")

        # Create creature with stat block (D&D 5e or PF2e based on system)
        # D&D 5e uses ability scores (3-20) in str/dex/con/int/wis/cha columns
        # PF2e uses ability modifiers (-2 to +5) in str_mod/dex_mod/etc. columns
        creature_data = {
            "user_id": job.user_id,
            "source_upload_id": upload.id,
            "name": block.get("name", "SnapBeast"),
            "kind": block.get("kind", "Construct"),
            "mode": job.mode,
            "alignment": job.alignment,
            "system": job.system,
            "role": job.role,
            "cr_value": job.cr_value,
            "cr": block.get("cr", job.cr_value),
            "ac": block.get("ac", 12),
            "hp": block.get("hp", 11),
            "hp_dice": block.get("hp_dice", "2d8 + 2"),
            "speed": block.get("speed", "30 ft."),
            "skills": block.get("skills", ""),
            "senses": block.get("senses", ""),
            "resistances": block.get("resistances", ""),
            "features": block.get("features", ""),
            "actions": block.get("actions", ""),
            "attacks": block.get("attacks", ""),
            "spells": block.get("spells", ""),
            "bonus_actions": block.get("bonus_actions", ""),
            "legendary_actions": block.get("legendary_actions", ""),
            "legendary_resistance": block.get("legendary_resistance", ""),
            "abilities": block.get("abilities", ""),
            "traits": traits,
            "lore": block.get("lore", ""),
            "image_prompt": image_prompt,
            "portrait_path": portrait,
            "pdf_path": None
        }
        
        # System-specific ability score/modifier handling
        if job.system == "PF2E":
            # PF2e: Normalize and write to modifier columns, leave score columns at defaults
            # AI may return "+3", "3", "+3 (trained)", etc. - extract first integer
            import re
            def normalize_modifier(value):
                if value is None:
                    return None
                if isinstance(value, (int, float)):
                    return int(value)
                if isinstance(value, str):
                    # Extract first signed integer (e.g., "+3 trained" → 3, "-2" → -2)
                    match = re.search(r'[-+]?\d+', value)
                    if match:
                        return int(match.group())
                # Return None for unparseable values to preserve data fidelity
                return None
            
            creature_data.update({
                "str_mod": normalize_modifier(block.get("str")),
                "dex_mod": normalize_modifier(block.get("dex")),
                "con_mod": normalize_modifier(block.get("con")),
                "int_mod": normalize_modifier(block.get("int")),
                "wis_mod": normalize_modifier(block.get("wis")),
                "cha_mod": normalize_modifier(block.get("cha"))
            })
        else:
            # D&D 5e: Write to score columns (traditional behavior)
            creature_data.update({
                "str": block.get("str", 10),
                "dex": block.get("dex", 10),
                "con": block.get("con", 10),
                "int": block.get("int", 10),
                "wis": block.get("wis", 10),
                "cha": block.get("cha", 10)
            })
        
        creature = models.Creature(**creature_data)
        db.add(creature)
        db.commit()
        db.refresh(creature)

        # Upload portrait to Object Storage for persistent cross-deployment storage
        if portrait and os.path.exists(portrait):
            from app.utils.object_storage import OBJECT_STORAGE_AVAILABLE
            
            if OBJECT_STORAGE_AVAILABLE:
                try:
                    storage_service = ObjectStorageService()
                    # Generate storage key: exports/creature_<id>_portrait.png
                    portrait_filename = Path(portrait).name
                    storage_key = f"exports/{portrait_filename}"
                    
                    print(f"[OBJECT_STORAGE] Uploading portrait to persistent storage: {storage_key}")
                    storage_service.upload_image(portrait, storage_key)
                    
                    # Update creature with Object Storage URL path
                    creature.portrait_path = storage_service.get_url_path_from_storage_key(storage_key)
                    db.commit()
                    db.refresh(creature)
                    print(f"[OBJECT_STORAGE] ✓ Portrait uploaded successfully, URL: {creature.portrait_path}")
                except Exception as e:
                    import traceback
                    print(f"[OBJECT_STORAGE] ❌ CRITICAL ERROR: Failed to upload portrait to Object Storage!")
                    print(f"[OBJECT_STORAGE] Error: {e}")
                    print(f"[OBJECT_STORAGE] Traceback: {traceback.format_exc()}")
                    # Don't save creature with broken path - raise error to user
                    raise HTTPException(
                        status_code=500, 
                        detail=f"Failed to save creature image to persistent storage: {str(e)}"
                    )
            else:
                # Object Storage not available - use static file path (will break on redeploy)
                portrait_filename = Path(portrait).name
                creature.portrait_path = f"/static/exports/{portrait_filename}"
                db.commit()
                db.refresh(creature)
                print(f"[STATIC] ⚠️  WARNING: Using temporary static file path (will break on redeploy): {creature.portrait_path}")

        # Generate multi-phase data for boss creatures (case-insensitive)
        if job.role and job.role.lower() == "boss":
            from app.utils.serializers import serialize_json_field
            print(f"[BOSS-PHASES] Generating multi-phase mechanics for boss creature")
            
            # Only generate phases if OpenAI is available
            if not ai.use_openai or not hasattr(ai, 'client'):
                print(f"[WARNING] Boss phase generation skipped - OpenAI API not available")
            else:
                try:
                    phase_prompt = f"""Generate multi-phase boss fight mechanics for this creature.

Creature: {creature.name} ({creature.kind})
CR/Level: {creature.cr_value}
System: {job.system}
HP: {creature.hp}
Traits: {traits[:200]}

Create 2-3 distinct phases that activate at HP thresholds (e.g., 75%, 50%, 25%).
Each phase should escalate the fight with new abilities, transformations, or mechanics.

Return ONLY a JSON array with this structure:
[
  {{
    "name": "Phase Name",
    "trigger": "HP drops below X%",
    "description": "What changes in this phase",
    "new_abilities": ["Ability 1", "Ability 2"],
    "mechanics": "Special mechanics or effects"
  }}
]"""

                    phase_response = ai.client.chat.completions.create(
                        model="gpt-4o",
                        messages=[
                            {"role": "system", "content": "You are a TTRPG encounter designer creating epic boss fight mechanics. Return ONLY valid JSON."},
                            {"role": "user", "content": phase_prompt}
                        ],
                        temperature=0.7,
                        max_tokens=600
                    )
                    
                    import json
                    try:
                        phases_data = json.loads(phase_response.choices[0].message.content.strip())
                        creature.phases = serialize_json_field(phases_data)
                        print(f"[BOSS-PHASES] Generated {len(phases_data)} phases for boss")
                    except json.JSONDecodeError as e:
                        print(f"[WARNING] AI returned invalid JSON for boss phases: {e}")
                        # Continue without phases - not a critical failure
                    
                except Exception as e:
                    print(f"[WARNING] Boss phase generation failed: {e}")
                    # Continue without phases - not a critical failure

        # token (cheap, keep it)
        token_path = Path(store.export_dir) / f"{creature.id}_token.png"
        creature.token_path = circular_token(creature.portrait_path, token_path.as_posix())
        db.commit()

        job.status = "done"
        job.creature_id = creature.id
        db.commit()
        print(f"[COST-OPTIMIZED] Generation complete. Beast ID: {creature.id}")
    except FileNotFoundError as e:
        job = db.get(models.Job, job_id)
        if job:
            job.status = "error"
            job.error = "Your photo couldn't be found. Please upload a new photo and try again."
            db.commit()
        print(f"[ERROR] File not found: {e}")
    except Exception as e:
        job = db.get(models.Job, job_id)
        if job:
            job.status = "error"
            job.error = str(e)
            db.commit()
        print(f"[ERROR] Generation failed: {e}")
    finally:
        db.close()
        # Memory cleanup after generation (success or failure)
        gc.collect()
        print("[MEMORY] Garbage collection completed after generation")

@router.get("/{job_id}", response_model=JobOut)
def get_job(job_id: str, db: Session = Depends(get_db)):
    job = db.get(models.Job, job_id)
    if not job:
        raise HTTPException(status_code=404, detail="job not found")
    return JobOut(
        id=job.id, 
        status=job.status, 
        error=job.error, 
        creature_id=job.creature_id,
        system=job.system,
        role=job.role,
        cr_value=job.cr_value
    )


@router.post("/summon", response_model=JobOut)
def start_summon(
    payload: SummonCreate, 
    background: BackgroundTasks, 
    db: Session = Depends(get_db),
    user: models.User = Depends(get_current_user)
):
    """
    Summoning Circle: Generate a random creature without a photo.
    Uses AI to generate both concept and portrait from scratch.
    """
    limit_check = check_and_increment_generation(db, user.id)
    
    if not limit_check["allowed"]:
        raise HTTPException(
            status_code=402,
            detail={
                "error": "generation_limit_reached",
                "message": "You've used all your free generations for today.",
                "generations_today": limit_check["generations_today"],
                "limit": limit_check["limit"],
                "is_premium": limit_check["is_premium"]
            }
        )

    job = models.Job(
        user_id=user.id, 
        upload_id=None,
        mode=payload.mode, 
        alignment=payload.alignment, 
        system=payload.system,
        role=payload.role,
        cr_value=payload.cr_value,
        genre_theme=payload.genre_theme,
        status="queued"
    )
    db.add(job)
    db.commit()
    db.refresh(job)

    background.add_task(run_summon_job, job.id, payload.creature_type, payload.environment)
    return JobOut(
        id=job.id, 
        status=job.status, 
        error=None, 
        creature_id=None,
        system=job.system,
        role=job.role,
        cr_value=job.cr_value
    )


def run_summon_job(job_id: str, creature_type: str, environment: str):
    """
    Summoning Circle job processor: Generates creature without source photo.
    1. AI generates creature concept and stat block
    2. AI generates portrait from concept description
    """
    from app.database import SessionLocal
    db = SessionLocal()
    try:
        job = db.get(models.Job, job_id)
        if not job:
            return
        job.status = "running"
        db.commit()
        
        try:
            user_is_premium = is_user_premium(db, job.user_id)
        except ValueError:
            user_state = models.UserState(
                user_id=job.user_id,
                is_premium=False,
                last_generation_date=None,
                generations_today=0,
                generation_version=0
            )
            db.add(user_state)
            db.commit()
            user_is_premium = False
        
        print(f"[SUMMONING CIRCLE] Generating random creature")
        print(f"[SUMMONING] Type: {creature_type}, Environment: {environment}")
        print(f"[SYSTEM] {job.system}, [ROLE] {job.role}, [CR/Level] {job.cr_value}, [THEME] {job.genre_theme or 'fantasy'}")
        
        result = ai.summon_creature(
            creature_type=creature_type,
            environment=environment,
            out_dir=store.export_dir.as_posix(),
            mode=job.mode,
            alignment=job.alignment,
            system=job.system,
            role=job.role,
            cr_value=job.cr_value,
            is_premium=user_is_premium,
            unique_id=job.id,
            genre_theme=job.genre_theme or "fantasy"
        )
        
        traits = result.get("traits", "A mysterious summoned creature")
        block = result.get("stat_block", {})
        portrait = result.get("portrait_path")
        
        def is_empty_value(val):
            if val is None:
                return True
            if isinstance(val, str):
                return not val.strip()
            if isinstance(val, (list, dict)):
                return len(val) == 0
            return False
        
        # System-aware critical fields check
        dnd_systems = ["DND5E", "DND_5E", "PF1", "PF2", "OSR_BASIC", "OSR_ADVANCED", "GENERIC_FANTASY_SRD"]
        narrative_systems = ["GENERIC_2D6_NARRATIVE", "NARRATIVE_TAG_SYSTEM", "CINEMATIC_DESCRIPTOR_SYSTEM", "MOVES_BASED_NARRATIVE"]
        grim_systems = ["GRIM_PERIL_FANTASY"]
        
        if job.system in dnd_systems:
            critical_fields = ["actions", "attacks", "features", "lore"]
        elif job.system in narrative_systems:
            critical_fields = ["lore", "name"]
        elif job.system in grim_systems:
            critical_fields = ["lore", "name"]
        else:
            critical_fields = ["lore", "name"]
        
        has_empty_critical = any(is_empty_value(block.get(field)) for field in critical_fields)
        
        if has_empty_critical:
            print(f"[FALLBACK] AI returned incomplete stat block - filling with fallback data")
            from app.utils.statgen import base_stat_block
            fallback = base_stat_block(tags=["summoned", creature_type], mode=job.mode, alignment=job.alignment)
            
            for key, value in fallback.items():
                if key not in block or is_empty_value(block.get(key)):
                    block[key] = value

        creature_data = {
            "user_id": job.user_id,
            "source_upload_id": None,
            "name": block.get("name", "Summoned Creature"),
            "kind": block.get("kind", creature_type.capitalize() if creature_type != "random" else "Unknown"),
            "mode": job.mode,
            "alignment": job.alignment,
            "system": job.system,
            "role": job.role,
            "cr_value": job.cr_value,
            "cr": block.get("cr", job.cr_value),
            "ac": block.get("ac", 12),
            "hp": block.get("hp", 11),
            "hp_dice": block.get("hp_dice", "2d8 + 2"),
            "speed": block.get("speed", "30 ft."),
            "skills": block.get("skills", ""),
            "senses": block.get("senses", ""),
            "resistances": block.get("resistances", ""),
            "features": block.get("features", ""),
            "actions": block.get("actions", ""),
            "attacks": block.get("attacks", ""),
            "spells": block.get("spells", ""),
            "bonus_actions": block.get("bonus_actions", ""),
            "legendary_actions": block.get("legendary_actions", ""),
            "legendary_resistance": block.get("legendary_resistance", ""),
            "abilities": block.get("abilities", ""),
            "traits": traits,
            "lore": block.get("lore", ""),
            "image_prompt": f"Summoned {creature_type} from {environment}",
            "portrait_path": portrait,
            "pdf_path": None
        }
        
        if job.system == "PF2E":
            import re
            def normalize_modifier(value):
                if value is None:
                    return None
                if isinstance(value, (int, float)):
                    return int(value)
                if isinstance(value, str):
                    match = re.search(r'[-+]?\d+', value)
                    if match:
                        return int(match.group())
                return None
            
            creature_data.update({
                "str_mod": normalize_modifier(block.get("str")),
                "dex_mod": normalize_modifier(block.get("dex")),
                "con_mod": normalize_modifier(block.get("con")),
                "int_mod": normalize_modifier(block.get("int")),
                "wis_mod": normalize_modifier(block.get("wis")),
                "cha_mod": normalize_modifier(block.get("cha"))
            })
        else:
            creature_data.update({
                "str": block.get("str", 10),
                "dex": block.get("dex", 10),
                "con": block.get("con", 10),
                "int": block.get("int", 10),
                "wis": block.get("wis", 10),
                "cha": block.get("cha", 10)
            })
        
        creature = models.Creature(**creature_data)
        db.add(creature)
        db.commit()
        db.refresh(creature)

        if portrait and os.path.exists(portrait):
            from app.utils.object_storage import OBJECT_STORAGE_AVAILABLE
            
            if OBJECT_STORAGE_AVAILABLE:
                try:
                    storage_service = ObjectStorageService()
                    portrait_filename = Path(portrait).name
                    storage_key = f"exports/{portrait_filename}"
                    
                    print(f"[OBJECT_STORAGE] Uploading summoned portrait: {storage_key}")
                    storage_service.upload_image(portrait, storage_key)
                    
                    creature.portrait_path = storage_service.get_url_path_from_storage_key(storage_key)
                    db.commit()
                    db.refresh(creature)
                    print(f"[OBJECT_STORAGE] Portrait uploaded: {creature.portrait_path}")
                except Exception as e:
                    print(f"[OBJECT_STORAGE] Failed to upload portrait: {e}")
                    raise HTTPException(status_code=500, detail=f"Failed to save image: {str(e)}")
            else:
                portrait_filename = Path(portrait).name
                creature.portrait_path = f"/static/exports/{portrait_filename}"
                db.commit()
                db.refresh(creature)

        token_path = Path(store.export_dir) / f"{creature.id}_token.png"
        creature.token_path = circular_token(creature.portrait_path, token_path.as_posix())
        db.commit()

        job.status = "done"
        job.creature_id = creature.id
        db.commit()
        print(f"[SUMMONING CIRCLE] Complete. Creature ID: {creature.id}")
    except Exception as e:
        job = db.get(models.Job, job_id)
        if job:
            job.status = "error"
            job.error = str(e)
            db.commit()
        print(f"[ERROR] Summoning failed: {e}")
    finally:
        db.close()
        gc.collect()
