from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.database import get_db
from app import models
from app.schemas import CreatureOut
from app.utils.serializers import serialize_creature_for_api
from app.config import settings
import gc

router = APIRouter(prefix="/creatures", tags=["creatures"])

# Lazy-load OpenAI client to avoid crashes when API key is missing
def get_openai_client():
    from openai import OpenAI
    if not settings.OPENAI_API_KEY:
        return None  # Return None instead of raising - let endpoints handle gracefully
    return OpenAI(api_key=settings.OPENAI_API_KEY)

@router.get("/", response_model=list[CreatureOut])
def list_user_creatures(
    user_id: str = None,
    skip: int = 0,
    limit: int = 100,
    system: str = None,
    db: Session = Depends(get_db)
):
    """Get all creatures created by a user, with optional filtering and pagination"""
    import traceback
    import time
    from sqlalchemy.exc import OperationalError
    
    # Retry logic for transient database connection errors
    max_retries = 2
    retry_delay = 0.5  # seconds
    results = []  # Initialize to empty list in case all retries fail
    
    for attempt in range(max_retries + 1):
        try:
            # Join with uploads to get original photo paths
            query = db.query(models.Creature, models.Upload).outerjoin(
                models.Upload, 
                models.Creature.source_upload_id == models.Upload.id
            )
            
            # Filter by user_id only if provided (single-user app, so default to all creatures)
            if user_id and user_id != "default_user":
                query = query.filter(models.Creature.user_id == user_id)
            
            # Filter by system if provided (DND_5E or PF2E)
            if system:
                query = query.filter(models.Creature.system == system)
            
            # Order by most recent first
            query = query.order_by(models.Creature.created_at.desc())
            
            # Apply pagination - this is where corrupt data might cause a crash
            print(f"[GALLERY] Fetching creatures (attempt {attempt + 1}/{max_retries + 1}) for user_id={user_id}, system={system}, skip={skip}, limit={limit}")
            results = query.offset(skip).limit(limit).all()
            print(f"[GALLERY] Successfully fetched {len(results)} creature records from database")
            break  # Success - exit retry loop
            
        except OperationalError as e:
            # Connection error (SSL timeout, connection closed, etc.)
            if attempt < max_retries:
                print(f"[GALLERY] Connection error on attempt {attempt + 1}, retrying in {retry_delay}s: {str(e)}")
                time.sleep(retry_delay)
                # Roll back the failed transaction before retrying
                db.rollback()
                continue
            else:
                # Final attempt failed
                print(f"[GALLERY] All retry attempts exhausted. Final error: {str(e)}")
                print(f"[ERROR] Traceback: {traceback.format_exc()}")
                return []
                
        except Exception as e:
            # Other errors (corrupt data, schema mismatch) - don't retry
            print(f"[ERROR] Gallery query failed: {str(e)}")
            print(f"[ERROR] Traceback: {traceback.format_exc()}")
            return []
    
    # Serialize with original photo paths - skip any that fail
    serialized_creatures = []
    for creature, upload in results:
        try:
            serialized = serialize_creature_for_api(creature, upload.path if upload else None)
            serialized_creatures.append(serialized)
        except Exception as e:
            # Log the problematic creature but continue processing others
            creature_id = getattr(creature, 'id', 'unknown')
            creature_name = getattr(creature, 'name', 'N/A')
            print(f"[WARNING] Skipping creature {creature_id} ({creature_name}) due to serialization error: {str(e)}")
            traceback.print_exc()
            # Continue to next creature instead of crashing
            continue
    
    print(f"[GALLERY] Successfully serialized {len(serialized_creatures)} creatures for API response")
    return serialized_creatures

@router.get("/{creature_id}", response_model=CreatureOut)
def read_creature(creature_id: str, db: Session = Depends(get_db), shared: bool = False):
    """Get a creature by ID. If shared=true, only returns public creatures."""
    c = db.get(models.Creature, creature_id)
    if not c:
        raise HTTPException(status_code=404, detail="creature not found")
    if shared and c.share_status != "public":
        raise HTTPException(status_code=404, detail="Creature not found or not shared")
    
    # Fetch original photo if available
    original_photo_path = None
    if c.source_upload_id:
        upload = db.get(models.Upload, c.source_upload_id)
        if upload:
            original_photo_path = upload.path
    
    return serialize_creature_for_api(c, original_photo_path)

@router.patch("/{creature_id}/name")
def update_creature_name(creature_id: str, new_name: str, db: Session = Depends(get_db)):
    """Update a creature's name"""
    from pydantic import BaseModel
    
    class NameUpdate(BaseModel):
        name: str
    
    creature = db.get(models.Creature, creature_id)
    if not creature:
        raise HTTPException(status_code=404, detail="Creature not found")
    
    # Update the name
    creature.name = new_name
    db.commit()
    db.refresh(creature)
    
    # Fetch original photo if available
    original_photo_path = None
    if creature.source_upload_id:
        upload = db.get(models.Upload, creature.source_upload_id)
        if upload:
            original_photo_path = upload.path
    
    return serialize_creature_for_api(creature, original_photo_path)

@router.delete("/{creature_id}")
def delete_creature(creature_id: str, db: Session = Depends(get_db)):
    """Delete a creature and its associated files and jobs"""
    from pathlib import Path
    
    creature = db.get(models.Creature, creature_id)
    if not creature:
        raise HTTPException(status_code=404, detail="Creature not found")
    
    # Delete associated jobs first (foreign key constraint)
    jobs = db.query(models.Job).filter(models.Job.creature_id == creature_id).all()
    for job in jobs:
        db.delete(job)
        print(f"[DELETE] Removed associated job: {job.id}")
    
    # Commit job deletions before deleting creature
    if jobs:
        db.commit()
    
    # Delete associated files (portrait, token, PDF)
    files_to_delete = []
    if creature.portrait_path:
        files_to_delete.append(creature.portrait_path)
    if creature.token_path:
        files_to_delete.append(creature.token_path)
    if creature.pdf_path:
        files_to_delete.append(creature.pdf_path)
    
    for file_path in files_to_delete:
        try:
            path = Path(file_path)
            if path.exists():
                path.unlink()
                print(f"[DELETE] Removed file: {file_path}")
        except Exception as e:
            print(f"[WARNING] Failed to delete file {file_path}: {e}")
    
    # Delete the creature from database
    db.delete(creature)
    db.commit()
    
    print(f"[DELETE] Deleted creature: {creature.name} ({creature_id})")
    
    return {"message": "Creature deleted successfully", "id": creature_id}

@router.post("/{creature_id}/lore", response_model=CreatureOut)
def generate_lore(creature_id: str, db: Session = Depends(get_db)):
    """Generate rich lore for a creature: origin story, habitat, behavior, adventure hooks"""
    creature = db.get(models.Creature, creature_id)
    if not creature:
        raise HTTPException(status_code=404, detail="creature not found")
    
    # Build context from existing creature data
    context = f"""Creature: {creature.name}
Type: {creature.kind}
Mode: {creature.mode}
Alignment: {'Wholesome' if creature.alignment > 0.6 else 'Neutral' if creature.alignment > 0.3 else 'Evil'}
System: {creature.system}
CR/Level: {creature.cr_value}
Traits: {creature.traits}
Existing Lore: {creature.lore}"""
    
    # Generate expanded lore with GPT-4
    prompt = f"""Generate rich, immersive lore for this fantasy creature. Include:

1. **Origin Story**: Where did this creature come from? How did it come to be?
2. **Habitat & Environment**: Where does it live? What conditions does it prefer?
3. **Behavior & Ecology**: How does it act? What are its habits and routines?
4. **Adventure Hooks** (1-2): How might adventurers encounter it? What plot hooks does it offer?

{context}

Write in an engaging, descriptive style suitable for a TTRPG sourcebook. Be specific and evocative."""
    
    try:
        client = get_openai_client()
        if not client:
            raise HTTPException(
                status_code=503, 
                detail="AI features require OpenAI API key. Please configure OPENAI_API_KEY in your secrets."
            )
        response = client.chat.completions.create(
            model="gpt-4o",
            messages=[
                {"role": "system", "content": "You are a master worldbuilder and fantasy writer creating lore for tabletop RPG creatures."},
                {"role": "user", "content": prompt}
            ],
            temperature=0.8,
            max_tokens=800
        )
        
        lore_text = response.choices[0].message.content.strip()
        
        # Update creature with generated lore
        creature.lore = lore_text
        db.commit()
        db.refresh(creature)
        
        print(f"[LORE] Generated lore for {creature.name}")
        return serialize_creature_for_api(creature)
        
    except Exception as e:
        print(f"[ERROR] Lore generation failed: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to generate lore: {str(e)}")

@router.post("/{creature_id}/habitat", response_model=CreatureOut)
def generate_habitat(creature_id: str, db: Session = Depends(get_db)):
    """Generate habitat description and environment details for a creature"""
    from app.utils.serializers import serialize_json_field, deserialize_json_field
    
    creature = db.get(models.Creature, creature_id)
    if not creature:
        raise HTTPException(status_code=404, detail="creature not found")
    
    # Build context from existing creature data
    context = f"""Creature: {creature.name}
Type: {creature.kind}
Alignment: {'Wholesome' if creature.alignment > 0.6 else 'Neutral' if creature.alignment > 0.3 else 'Evil'}
Traits: {creature.traits}
Lore: {creature.lore[:200]}...""" if creature.lore else ""
    
    # Generate habitat with GPT-4
    prompt = f"""Generate a detailed habitat description for this fantasy creature. Include:

1. **Habitat Name**: A creative name for this creature's preferred environment
2. **Environment Description**: Climate, terrain, vegetation, notable features (2-3 sentences)
3. **Encounter Hooks**: Where and how adventurers might find this creature in its habitat (1-2 sentences)

{context}

Return ONLY a JSON object with this exact structure:
{{
  "name": "Habitat Name",
  "description": "Environment description...",
  "encounter_hooks": "Where adventurers might encounter it..."
}}"""
    
    try:
        client = get_openai_client()
        if not client:
            raise HTTPException(
                status_code=503, 
                detail="AI features require OpenAI API key. Please configure OPENAI_API_KEY in your secrets."
            )
        response = client.chat.completions.create(
            model="gpt-4o",
            messages=[
                {"role": "system", "content": "You are a worldbuilder creating habitats for fantasy creatures. Return ONLY valid JSON."},
                {"role": "user", "content": prompt}
            ],
            response_format={"type": "json_object"},
            temperature=0.7,
            max_tokens=400
        )
        
        import json
        try:
            habitat_data = json.loads(response.choices[0].message.content.strip())
        except json.JSONDecodeError as e:
            print(f"[ERROR] AI returned invalid JSON for habitat: {e}")
            raise HTTPException(status_code=500, detail="AI generated invalid response. Please try again.")
        
        # Store habitat as JSON string
        creature.habitat = serialize_json_field(habitat_data)
        db.commit()
        db.refresh(creature)
        
        print(f"[HABITAT] Generated habitat '{habitat_data.get('name')}' for {creature.name}")
        return serialize_creature_for_api(creature)
        
    except HTTPException:
        raise
    except Exception as e:
        print(f"[ERROR] Habitat generation failed: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to generate habitat: {str(e)}")

@router.post("/{creature_id}/legendary", response_model=CreatureOut)
def create_legendary_variant(creature_id: str, db: Session = Depends(get_db)):
    """Create a legendary/mythic variant of an existing creature with enhanced stats and abilities"""
    from app.utils.serializers import serialize_json_field, deserialize_json_field
    import uuid
    
    base_creature = db.get(models.Creature, creature_id)
    if not base_creature:
        raise HTTPException(status_code=404, detail="creature not found")
    
    # Calculate upgraded stats
    legendary_hp = int(base_creature.hp * 1.5)
    legendary_ac = base_creature.ac + 2
    
    # Parse CR to increment it (handles fractional CRs stored as floats)
    def increment_cr(cr_value):
        # Convert to float first since database stores CR as Float
        try:
            cr_float = float(cr_value)
            # If CR < 1, it's fractional - upgrade to CR 1
            if cr_float < 1.0:
                return 1.0
            # Otherwise add 3 levels, cap at 30
            return min(cr_float + 3, 30.0)
        except (ValueError, TypeError):
            # Fallback to original value if conversion fails
            return cr_value if isinstance(cr_value, float) else 1.0
    
    new_cr = increment_cr(base_creature.cr)
    
    # Generate legendary abilities with GPT-4
    prompt = f"""Create legendary/mythic abilities for this creature upgrade.

Base Creature: {base_creature.name}
Type: {base_creature.kind}
Original CR: {base_creature.cr} → Legendary CR: {new_cr}
System: {base_creature.system}
Traits: {base_creature.traits[:200]}

Generate 2-3 legendary abilities that make this creature feel epic and memorable.
For D&D 5e, include Legendary Actions and Legendary Resistance.
For PF2e, include powerful reactions and special abilities.

Return ONLY a JSON object:
{{
  "name": "Legendary [Creature Name]",
  "abilities": ["Legendary ability 1", "Legendary ability 2", "Legendary ability 3"],
  "flavor_text": "Brief description of what makes this legendary"
}}"""
    
    try:
        client = get_openai_client()
        if not client:
            raise HTTPException(
                status_code=503, 
                detail="AI features require OpenAI API key. Please configure OPENAI_API_KEY in your secrets."
            )
        
        response = client.chat.completions.create(
            model="gpt-4o",
            messages=[
                {"role": "system", "content": "You are designing legendary TTRPG creatures. Return ONLY valid JSON."},
                {"role": "user", "content": prompt}
            ],
            response_format={"type": "json_object"},
            temperature=0.8,
            max_tokens=500
        )
        
        import json
        response_content = response.choices[0].message.content.strip()
        
        try:
            legendary_data = json.loads(response_content)
        except json.JSONDecodeError as e:
            print(f"[ERROR] AI returned invalid JSON for legendary variant: {e}")
            print(f"[ERROR] Raw response: {response_content[:200]}")
            raise HTTPException(
                status_code=500, 
                detail="AI generated invalid response. Please try again."
            )
        
        # Validate required fields
        if not isinstance(legendary_data, dict):
            raise HTTPException(
                status_code=500,
                detail="AI response was not in the expected format"
            )
        
        # Create new legendary creature (duplicate with upgrades)
        # Ensure CR is float for database consistency
        new_cr_float = float(new_cr)
        
        legendary = models.Creature(
            id=str(uuid.uuid4().hex),
            user_id=base_creature.user_id,
            source_upload_id=base_creature.source_upload_id,
            parent_id=base_creature.id,
            name=legendary_data.get("name", f"Legendary {base_creature.name}"),
            kind=base_creature.kind,
            mode=base_creature.mode,
            alignment=base_creature.alignment,
            system=base_creature.system,
            role="Boss",  # Legendary variants are always boss-tier
            cr_value=new_cr_float,
            cr=new_cr_float,
            ac=legendary_ac,
            hp=legendary_hp,
            hp_dice=base_creature.hp_dice,
            speed=base_creature.speed,
            str=base_creature.str,
            dex=base_creature.dex,
            con=min(base_creature.con + 2, 20) if base_creature.con else base_creature.con,
            int=base_creature.int,
            wis=base_creature.wis,
            cha=base_creature.cha,
            str_mod=base_creature.str_mod,
            dex_mod=base_creature.dex_mod,
            con_mod=base_creature.con_mod + 1 if base_creature.con_mod else base_creature.con_mod,
            int_mod=base_creature.int_mod,
            wis_mod=base_creature.wis_mod,
            cha_mod=base_creature.cha_mod,
            skills=base_creature.skills,
            senses=base_creature.senses,
            resistances=base_creature.resistances,
            features=base_creature.features,
            actions=base_creature.actions,
            attacks=base_creature.attacks,
            spells=base_creature.spells,
            bonus_actions=base_creature.bonus_actions,
            legendary_actions="\n".join(legendary_data.get("abilities", [])),
            legendary_resistance="Legendary Resistance (3/Day)" if base_creature.system == "DND_5E" else "",
            abilities=base_creature.abilities,
            traits=base_creature.traits + f"\n\n{legendary_data.get('flavor_text', '')}",
            lore=base_creature.lore,
            image_prompt=base_creature.image_prompt,
            portrait_path=base_creature.portrait_path,  # Reuse original portrait
            token_path=base_creature.token_path,  # Reuse original token
            pdf_path=None,
            variants=serialize_json_field([{"type": "legendary", "base_creature_id": base_creature.id}])
        )
        
        db.add(legendary)
        db.commit()
        db.refresh(legendary)
        
        # Also update base creature to track its variants
        base_variants = deserialize_json_field(base_creature.variants) or []
        base_variants.append({"type": "legendary", "variant_creature_id": legendary.id})
        base_creature.variants = serialize_json_field(base_variants)
        db.commit()
        
        print(f"[LEGENDARY] Created legendary variant: {legendary.name} (CR {new_cr})")
        return serialize_creature_for_api(legendary)
        
    except Exception as e:
        print(f"[ERROR] Legendary variant creation failed: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to create legendary variant: {str(e)}")

@router.post("/{creature_id}/mutate")
def add_mutation(creature_id: str, db: Session = Depends(get_db)):
    """Add a random mutation to a creature, modifying its abilities and appearance"""
    from app.utils.serializers import serialize_json_field, deserialize_json_field
    from pydantic import BaseModel
    from pathlib import Path
    from PIL import Image
    import base64
    from io import BytesIO
    
    class MutationResponse(BaseModel):
        creature: CreatureOut
        mutation: dict
        before: dict  # {hp, ac, portrait_path}
        after: dict   # {hp, ac, portrait_path}
        image_generated: bool  # Flag indicating if new portrait was created
    
    creature = db.get(models.Creature, creature_id)
    if not creature:
        raise HTTPException(status_code=404, detail="creature not found")
    
    # Capture BEFORE state
    before_state = {
        "hp": creature.hp,
        "ac": creature.ac,
        "portrait_path": creature.portrait_path
    }
    
    # Track if image was successfully generated
    image_generated = False
    
    # Generate mutation with GPT-4 - Improved variation
    import random
    import time
    
    # Get existing mutations to avoid duplicates
    existing_mutations = []
    if creature.tags:
        from app.utils.serializers import deserialize_json_field
        tags_list = deserialize_json_field(creature.tags, [])
        # Safely filter mutation tags (handle both strings and legacy dict formats)
        existing_mutations = [
            tag.replace('mutation:', '') 
            for tag in tags_list 
            if isinstance(tag, str) and tag.startswith('mutation:')
        ]
    
    mutation_categories = [
        "Elemental (fire, ice, lightning, acid, poison, necrotic, radiant, thunder)",
        "Crystalline/Mineral (gems, metal, stone, obsidian, amber)",
        "Anatomical (extra limbs, wings, eyes, tails, horns, claws)",
        "Size/Form (giant, tiny, ethereal, gaseous, liquid)",
        "Nature/Organic (plants, fungi, coral, bark, vines, flowers)",
        "Aberrant (tentacles, extra mouths, chitin, alien features)",
        "Undead/Necrotic (skeletal, ghostly, vampiric, zombie-like)",
        "Celestial/Infernal (angelic wings, demonic features, halos, hellfire)",
        "Mechanical/Construct (clockwork, steam-powered, magical runes)",
        "Aquatic (scales, gills, fins, bioluminescence)",
        "Draconic (scales, breath weapon, wings, horns)",
        "Shadow/Void (darkness aura, smoke, incorporeal parts)",
        "Cosmic (starlight, nebula patterns, void energy)",
        "Fey/Magical (glowing runes, sparkles, color-shifting, illusions)"
    ]
    
    selected_category = random.choice(mutation_categories)
    random_seed = int(time.time() * 1000) % 10000  # Random seed from timestamp
    
    prompt = f"""Generate a completely UNIQUE and CREATIVE mutation for this fantasy creature.

Creature: {creature.name}
Type: {creature.kind}
System: {creature.system}
Current Traits: {creature.traits[:200] if creature.traits else 'None'}
Existing Mutations: {', '.join(existing_mutations) if existing_mutations else 'None'}

MUTATION CATEGORY: {selected_category}
RANDOM SEED: {random_seed}

CRITICAL REQUIREMENTS:
1. Make it COMPLETELY UNIQUE - avoid ANY similarities to existing mutations above
2. Be HIGHLY SPECIFIC with colors, textures, patterns, and visual effects
3. Use creative, unexpected combinations within the category
4. NEVER generate generic mutations like "fire aura" or "extra wings"

Examples of CREATIVE mutations:
- "Molten Geode Heart": Chest cavity reveals crystalline magma chambers that pulse with inner light, cracks ooze golden lava, footsteps leave cooling obsidian
- "Prismatic Refraction": Iridescent rainbow scales that bend light into tangible spectral beams, creates aurora-like afterimages when moving
- "Void Tether Limbs": Shadow tentacles emerge from shoulders that can phase through matter, absorb nearby light into swirling darkness
- "Temporal Echo Shell": Body phases between multiple timelines simultaneously, appears as overlapping translucent versions, surrounded by time-warping ripples

Return a JSON object with ALL these fields:
- name: Short, UNIQUE mutation name (check it's different from existing mutations)
- description: What changed physically/magically (be highly specific)
- visual_change: Extremely detailed visual description for image generation (specific colors, textures, patterns, effects)
- stat_changes: Object with hp and/or ac changes (vary the numbers: -5 to +20 HP, -2 to +3 AC)
- new_ability: Description of new ability gained (creative and specific)

Example:
{{
  "name": "Bioluminescent Bloom",
  "description": "Glowing bioluminescent flowers and fungi sprout from the creature's body",
  "visual_change": "vibrant glowing cyan and purple flowers growing from shoulders and head, pulsing blue-green fungal patches on skin with orange spore trails, soft magical glow creating halo effect",
  "stat_changes": {{"hp": 8, "ac": -1}},
  "new_ability": "Hypnotic Spores: Creatures within 10 ft must save or be charmed for 1 round (recharge 5-6)"
}}"""
    
    try:
        client = get_openai_client()
        if not client:
            raise HTTPException(
                status_code=503, 
                detail="AI features require OpenAI API key. Please configure OPENAI_API_KEY in your secrets."
            )
        response = client.chat.completions.create(
            model="gpt-4o",
            messages=[
                {"role": "system", "content": "You are a creative TTRPG designer creating mutations. Return ONLY valid JSON."},
                {"role": "user", "content": prompt}
            ],
            response_format={"type": "json_object"},
            temperature=0.9,  # Higher temp for creative mutations
            max_tokens=400
        )
        
        import json
        try:
            mutation_data = json.loads(response.choices[0].message.content.strip())
        except json.JSONDecodeError as e:
            print(f"[ERROR] AI returned invalid JSON for mutation: {e}")
            raise HTTPException(status_code=500, detail="AI generated invalid response. Please try again.")
        
        # Validate mutation data
        if not mutation_data.get("visual_change"):
            print(f"[WARNING] No visual_change in mutation data, using description as fallback")
            mutation_data["visual_change"] = mutation_data.get("description", "mysterious transformation")
        
        # Generate mutated portrait (SEPARATE from DB transaction) if portrait exists
        new_portrait_path = None
        temp_path = None
        
        if creature.portrait_path:
            # Pre-initialize for cleanup in finally block
            img = None
            square_img = None
            mutated_image = None
            temp_source_path = Path(f"exports/temp_source_{creature_id}.png")
            
            try:
                print(f"[MUTATION] Generating mutated portrait for {mutation_data.get('name')}...")
                
                # Load current portrait - handle both Object Storage and local paths
                from app.utils.object_storage import ObjectStorageService, OBJECT_STORAGE_AVAILABLE
                
                # Download from Object Storage if needed
                if creature.portrait_path.startswith("/storage/"):
                    if not OBJECT_STORAGE_AVAILABLE:
                        raise Exception("Cannot mutate - Object Storage not available but creature uses storage path")
                    
                    print(f"[MUTATION] Downloading portrait from Object Storage: {creature.portrait_path}")
                    storage_service = ObjectStorageService()
                    storage_key = creature.portrait_path.replace("/storage/", "")
                    image_bytes = storage_service.download_image(storage_key)
                    
                    # Save to temp file
                    temp_source_path.write_bytes(image_bytes)
                    portrait_full_path = temp_source_path
                else:
                    # Local file path
                    portrait_full_path = Path(creature.portrait_path)
                    if not portrait_full_path.is_absolute():
                        portrait_full_path = Path("exports") / portrait_full_path.name
                
                if portrait_full_path.exists():
                    # Prepare image for API (must be PNG, RGBA, square)
                    # Use with block for source, then copy for downstream use
                    with Image.open(portrait_full_path) as src:
                        img = src.convert("RGBA").copy()
                    size = max(img.size)
                    square_img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
                    square_img.paste(img, ((size - img.size[0]) // 2, (size - img.size[1]) // 2))
                    square_img = square_img.resize((1024, 1024), Image.Resampling.LANCZOS)
                    
                    # Save as temporary PNG
                    temp_path = Path(f"exports/temp_mutation_{creature_id}.png")
                    square_img.save(temp_path, format="PNG")
                    
                    # Transform image using OpenAI Image Edit API
                    mutation_prompt = f"{mutation_data.get('visual_change')}. Transform the creature dramatically while keeping it recognizable."
                    
                    with open(str(temp_path), "rb") as prepared_file:
                        api_response = client.images.edit(
                            image=prepared_file,
                            prompt=mutation_prompt,
                            model="gpt-image-1",
                            size="1024x1024",
                            quality="medium",  # Mutations use medium quality
                            input_fidelity="high"
                        )
                    
                    # Save mutated portrait
                    image_b64 = api_response.data[0].b64_json
                    mutated_data = base64.b64decode(image_b64)
                    mutated_image = Image.open(BytesIO(mutated_data))
                    
                    # Save with mutation suffix
                    base_name = portrait_full_path.stem.replace("_portrait", "").replace("_mutated", "")
                    new_portrait_name = f"{base_name}_mutated.png"
                    local_portrait_path = Path("exports") / new_portrait_name
                    mutated_image.save(local_portrait_path, format="PNG")
                    
                    # Upload to Object Storage for persistence
                    from app.utils.object_storage import ObjectStorageService, OBJECT_STORAGE_AVAILABLE
                    if OBJECT_STORAGE_AVAILABLE:
                        try:
                            storage_service = ObjectStorageService()
                            storage_key = f"exports/{new_portrait_name}"
                            storage_service.upload_image(str(local_portrait_path), storage_key)
                            new_portrait_path = storage_service.get_url_path_from_storage_key(storage_key)
                            print(f"[MUTATION] Uploaded mutated portrait to Object Storage: {new_portrait_path}")
                        except Exception as storage_error:
                            print(f"[WARNING] Failed to upload to Object Storage: {storage_error}")
                            new_portrait_path = f"/static/exports/{new_portrait_name}"
                    else:
                        new_portrait_path = f"/static/exports/{new_portrait_name}"
                    
                    image_generated = True
                    print(f"[MUTATION] Generated mutated portrait: {new_portrait_path}")
                else:
                    print(f"[WARNING] Portrait file not found at {portrait_full_path}, skipping image generation")
                    
            except Exception as img_error:
                print(f"[ERROR] Failed to generate mutated portrait: {img_error}")
                print("[INFO] Continuing with stat-only mutation")
                new_portrait_path = None  # Signal that image generation failed
                
            finally:
                # Always cleanup temp files
                if temp_path and temp_path.exists():
                    temp_path.unlink(missing_ok=True)
                if temp_source_path and temp_source_path.exists():
                    temp_source_path.unlink(missing_ok=True)
                # Close all images and run garbage collection
                from app.services.ai import cleanup_memory
                cleanup_memory(img, square_img, mutated_image)
        else:
            print(f"[INFO] No portrait_path for creature {creature_id}, skipping image generation")
        
        # NOW apply ALL changes atomically in a single DB transaction
        try:
            # Track mutation chain - save original portrait before first mutation
            current_mutation_order = deserialize_json_field(creature.mutation_order) or []
            if not current_mutation_order and creature.portrait_path:
                # This is the first mutation, save the pre-mutation portrait
                creature.original_portrait_path = creature.portrait_path
                print(f"[MUTATION] Saved original portrait: {creature.original_portrait_path}")
            
            # Store complete mutation data for regeneration
            mutation_name = mutation_data.get('name')
            all_mutation_data = deserialize_json_field(creature.mutation_data) or {}
            all_mutation_data[mutation_name] = {
                'visual_change': mutation_data.get('visual_change'),
                'description': mutation_data.get('description'),
                'stat_changes': mutation_data.get('stat_changes', {}),
                'new_ability': mutation_data.get('new_ability')
            }
            creature.mutation_data = serialize_json_field(all_mutation_data)
            
            # Add this mutation to the order
            current_mutation_order.append(mutation_name)
            creature.mutation_order = serialize_json_field(current_mutation_order)
            print(f"[MUTATION] Mutation order: {current_mutation_order}")
            
            stat_changes = mutation_data.get("stat_changes", {})
            if "hp" in stat_changes:
                creature.hp = max(1, creature.hp + stat_changes["hp"])
            if "ac" in stat_changes:
                creature.ac = max(10, creature.ac + stat_changes["ac"])
            
            # Update portrait only if new one was successfully generated
            if new_portrait_path:
                creature.portrait_path = new_portrait_path
            
            # Add mutation to traits
            mutation_text = f"\n\n**{mutation_data.get('name')}**: {mutation_data.get('description')}"
            creature.traits = (creature.traits or "") + mutation_text
            
            # Add new ability to features if provided
            if mutation_data.get("new_ability"):
                ability_text = f"\n**{mutation_data.get('name')}**: {mutation_data.get('new_ability')}"
                creature.features = (creature.features or "") + ability_text
            
            # Track mutation in tags
            current_tags = deserialize_json_field(creature.tags) or []
            current_tags.append(f"mutation:{mutation_data.get('name')}")
            creature.tags = serialize_json_field(current_tags)
            
            # Commit all changes atomically
            db.commit()
            
            # Refresh from DB to get persisted state (critical for accurate after_state)
            db.refresh(creature)
            
            # Capture AFTER state from freshly-refreshed DB object
            after_state = {
                "hp": creature.hp,
                "ac": creature.ac,
                "portrait_path": creature.portrait_path
            }
            
            print(f"[MUTATION] Applied '{mutation_data.get('name')}' to {creature.name}")
            
            return MutationResponse(
                creature=serialize_creature_for_api(creature),
                mutation=mutation_data,
                before=before_state,
                after=after_state,
                image_generated=image_generated
            )
            
        except Exception as db_error:
            # Rollback DB changes on any error - creature object is now stale
            db.rollback()
            print(f"[ERROR] Failed to save mutation changes: {db_error}")
            raise HTTPException(status_code=500, detail=f"Failed to save mutation changes: {str(db_error)}")
        
    except HTTPException:
        # Re-raise HTTP exceptions (404, etc.)
        raise
    except Exception as e:
        # Catch-all for any other errors
        print(f"[ERROR] Mutation failed: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to apply mutation: {str(e)}")

def regenerate_mutated_portrait(creature, mutation_names_to_apply, db):
    """
    Helper function to regenerate a creature's portrait with specific mutations applied SEQUENTIALLY.
    Starts from original_portrait_path and applies each mutation in order, reloading the image between steps.
    Returns the new portrait path or None if regeneration fails.
    """
    from pathlib import Path
    from PIL import Image
    import base64
    from io import BytesIO
    from app.utils.serializers import deserialize_json_field
    
    if not creature.original_portrait_path or not mutation_names_to_apply:
        return None
    
    # Pre-initialize for cleanup
    from app.services.ai import cleanup_memory
    from app.utils.object_storage import ObjectStorageService, OBJECT_STORAGE_AVAILABLE
    
    current_image_path = Path(f"exports/temp_regen_current_{creature.id}.png")
    final_image = None
    temp_prepared_files = []  # Track all temp files for cleanup
    
    try:
        print(f"[MUTATION] Regenerating portrait with {len(mutation_names_to_apply)} mutations sequentially: {mutation_names_to_apply}")
        
        # Get OpenAI client
        client = get_openai_client()
        if not client:
            print("[MUTATION] OpenAI not available, skipping regeneration")
            return None
        
        # Load original portrait
        if creature.original_portrait_path.startswith("/storage/"):
            if not OBJECT_STORAGE_AVAILABLE:
                print("[MUTATION] Object Storage not available")
                return None
            
            storage_service = ObjectStorageService()
            storage_key = creature.original_portrait_path.replace("/storage/", "")
            image_bytes = storage_service.download_image(storage_key)
            current_image_path.write_bytes(image_bytes)
        else:
            # Local file
            original_path = Path(creature.original_portrait_path)
            if not original_path.is_absolute():
                original_path = Path("exports") / original_path.name
            if not original_path.exists():
                print(f"[MUTATION] Original portrait not found: {original_path}")
                return None
            current_image_path.write_bytes(original_path.read_bytes())
        
        # Get mutation details from stored mutation_data
        all_mutation_data = deserialize_json_field(creature.mutation_data) or {}
        
        # Apply mutations SEQUENTIALLY, one at a time
        for i, mutation_name in enumerate(mutation_names_to_apply):
            print(f"[MUTATION] Applying mutation {i+1}/{len(mutation_names_to_apply)}: {mutation_name}")
            
            # Pre-initialize images for this iteration
            img = None
            square_img = None
            mutated_image = None
            temp_prepared = Path(f"exports/temp_prepared_{creature.id}_{i}.png")
            temp_prepared_files.append(temp_prepared)
            
            try:
                mut_data = all_mutation_data.get(mutation_name, {})
                visual_change = mut_data.get('visual_change', f"{mutation_name} transformation")
                
                # Prepare current image for API using with block, then copy
                with Image.open(current_image_path) as src:
                    img = src.convert("RGBA").copy()
                size = max(img.size)
                square_img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
                square_img.paste(img, ((size - img.size[0]) // 2, (size - img.size[1]) // 2))
                square_img = square_img.resize((1024, 1024), Image.Resampling.LANCZOS)
                
                # Save temp prepared image
                square_img.save(temp_prepared, format="PNG")
                
                # Apply this mutation using Image Edit API
                mutation_prompt = f"{visual_change}. Transform dramatically while keeping it recognizable."
                
                with open(str(temp_prepared), "rb") as prepared_file:
                    api_response = client.images.edit(
                        image=prepared_file,
                        prompt=mutation_prompt,
                        model="gpt-image-1",
                        size="1024x1024",
                        quality="medium",
                        input_fidelity="high"
                    )
                
                # Save the result as the new current image for next iteration
                image_b64 = api_response.data[0].b64_json
                mutated_data = base64.b64decode(image_b64)
                mutated_image = Image.open(BytesIO(mutated_data))
                mutated_image.save(current_image_path, format="PNG")  # CRITICAL: Overwrite current_image_path for next iteration
                
                print(f"[MUTATION] Applied mutation {i+1}/{len(mutation_names_to_apply)}: {mutation_name}")
            finally:
                # Cleanup this iteration's temp file and images
                if temp_prepared.exists():
                    temp_prepared.unlink(missing_ok=True)
                cleanup_memory(img, square_img, mutated_image)
        
        # All mutations applied - save final result
        base_name = Path(creature.original_portrait_path).stem.replace("_portrait", "")
        import time
        timestamp = int(time.time() * 1000)
        new_portrait_name = f"{base_name}_mutated_{timestamp}.png"
        local_portrait_path = Path("exports") / new_portrait_name
        
        # Copy final result to destination using with block
        with Image.open(current_image_path) as final_src:
            final_image = final_src.copy()
        final_image.save(local_portrait_path, format="PNG")
        
        # Upload to Object Storage
        if OBJECT_STORAGE_AVAILABLE:
            storage_service = ObjectStorageService()
            storage_key = f"exports/{new_portrait_name}"
            storage_service.upload_image(str(local_portrait_path), storage_key)
            new_portrait_path = storage_service.get_url_path_from_storage_key(storage_key)
            print(f"[MUTATION] Regenerated portrait uploaded: {new_portrait_path}")
        else:
            new_portrait_path = f"/static/exports/{new_portrait_name}"
        
        return new_portrait_path
        
    except Exception as e:
        print(f"[MUTATION] Failed to regenerate portrait: {e}")
        import traceback
        traceback.print_exc()
        return None
    finally:
        # Always cleanup temp files and final image
        if current_image_path.exists():
            current_image_path.unlink(missing_ok=True)
        for temp_file in temp_prepared_files:
            if temp_file.exists():
                temp_file.unlink(missing_ok=True)
        cleanup_memory(final_image)

@router.delete("/{creature_id}/mutation/{mutation_name}")
def delete_mutation(creature_id: str, mutation_name: str, db: Session = Depends(get_db)):
    """Remove a specific mutation from a creature"""
    from app.utils.serializers import serialize_json_field, deserialize_json_field
    
    creature = db.get(models.Creature, creature_id)
    if not creature:
        raise HTTPException(status_code=404, detail="creature not found")
    
    try:
        # Remove mutation from tags
        current_tags = deserialize_json_field(creature.tags) or []
        mutation_tag = f"mutation:{mutation_name}"
        
        if mutation_tag not in current_tags:
            raise HTTPException(status_code=404, detail=f"Mutation '{mutation_name}' not found on this creature")
        
        current_tags.remove(mutation_tag)
        creature.tags = serialize_json_field(current_tags)
        
        # Remove mutation from mutation_order
        current_mutation_order = deserialize_json_field(creature.mutation_order) or []
        if mutation_name in current_mutation_order:
            current_mutation_order.remove(mutation_name)
            creature.mutation_order = serialize_json_field(current_mutation_order)
            print(f"[MUTATION] Updated mutation order: {current_mutation_order}")
        
        # Remove mutation from stored mutation_data
        all_mutation_data = deserialize_json_field(creature.mutation_data) or {}
        if mutation_name in all_mutation_data:
            del all_mutation_data[mutation_name]
            creature.mutation_data = serialize_json_field(all_mutation_data)
            print(f"[MUTATION] Removed mutation data for: {mutation_name}")
        
        # Handle portrait reversion/regeneration BEFORE committing changes
        new_portrait_path = None
        
        if not current_mutation_order:
            # No mutations left - restore original portrait
            if creature.original_portrait_path:
                new_portrait_path = creature.original_portrait_path
                creature.portrait_path = new_portrait_path
                creature.original_portrait_path = None  # Clear since we're back to original
                print(f"[MUTATION] Restored original portrait: {new_portrait_path}")
        else:
            # Mutations still remain - regenerate portrait with remaining mutations
            print(f"[MUTATION] {len(current_mutation_order)} mutations remain, regenerating portrait sequentially...")
            print(f"[MUTATION] Remaining mutations: {current_mutation_order}")
            
            new_portrait_path = regenerate_mutated_portrait(creature, current_mutation_order, db)
            if not new_portrait_path:
                # Regeneration failed - rollback all changes
                db.rollback()
                print(f"[MUTATION] ERROR: Regeneration failed, rolling back all changes")
                raise HTTPException(
                    status_code=500, 
                    detail="Failed to regenerate portrait with remaining mutations. No changes were made. Try removing all mutations first."
                )
            else:
                creature.portrait_path = new_portrait_path
                print(f"[MUTATION] Successfully regenerated portrait: {new_portrait_path}")
        
        # Remove mutation from traits
        if creature.traits:
            mutation_marker = f"**{mutation_name}**:"
            traits_lines = creature.traits.split("\n")
            new_traits = []
            skip_next = False
            
            for i, line in enumerate(traits_lines):
                if mutation_marker in line:
                    skip_next = True
                    continue
                if skip_next and line.strip():
                    skip_next = False
                    continue
                if not skip_next:
                    new_traits.append(line)
            
            creature.traits = "\n".join(new_traits).strip()
        
        # Remove mutation from features
        if creature.features:
            mutation_marker = f"**{mutation_name}**:"
            features_lines = creature.features.split("\n")
            new_features = []
            
            for line in features_lines:
                if mutation_marker not in line:
                    new_features.append(line)
            
            creature.features = "\n".join(new_features).strip()
        
        db.commit()
        db.refresh(creature)
        
        print(f"[MUTATION] Deleted '{mutation_name}' from {creature.name}")
        
        return serialize_creature_for_api(creature)
        
    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        print(f"[ERROR] Failed to delete mutation: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to delete mutation: {str(e)}")

@router.post("/{creature_id}/npc-profile")
def generate_npc_profile(creature_id: str, db: Session = Depends(get_db)):
    """Generate NPC personality, dialogue, and quest hooks for companion-mode creatures"""
    from app.utils.serializers import serialize_json_field, deserialize_json_field
    from pydantic import BaseModel
    
    class NPCProfileResponse(BaseModel):
        creature: CreatureOut
        npc_profile: dict
    
    creature = db.get(models.Creature, creature_id)
    if not creature:
        raise HTTPException(status_code=404, detail="creature not found")
    
    # Generate NPC personality and content with GPT-4
    prompt = f"""Create an NPC personality profile for this character.

Character: {creature.name}
Type: {creature.kind}
Traits: {creature.traits[:200]}
Alignment: {'Good' if creature.alignment > 0.6 else 'Neutral' if creature.alignment > 0.3 else 'Evil'}

Generate a complete NPC profile for a GM to roleplay this character:

Return ONLY a JSON object:
{{
  "personality": "3-4 word personality summary (e.g., 'Gruff but kindhearted', 'Ambitious and cunning')",
  "voice": "How they speak (accent, tone, speech patterns)",
  "motivations": ["Primary motivation", "Secondary motivation"],
  "secrets": ["A secret this NPC is hiding"],
  "sample_dialogue": ["Greeting line", "Quest offer line", "Farewell line"],
  "quest_hooks": ["Quest idea 1", "Quest idea 2"],
  "relationships": "Key relationships or affiliations"
}}"""
    
    try:
        client = get_openai_client()
        if not client:
            raise HTTPException(
                status_code=503, 
                detail="AI features require OpenAI API key. Please configure OPENAI_API_KEY in your secrets."
            )
        response = client.chat.completions.create(
            model="gpt-4o",
            messages=[
                {"role": "system", "content": "You are a TTRPG GM creating memorable NPCs. Return ONLY valid JSON."},
                {"role": "user", "content": prompt}
            ],
            response_format={"type": "json_object"},
            temperature=0.8,
            max_tokens=600
        )
        
        import json
        try:
            npc_data = json.loads(response.choices[0].message.content.strip())
        except json.JSONDecodeError as e:
            print(f"[ERROR] AI returned invalid JSON for NPC profile: {e}")
            raise HTTPException(status_code=500, detail="AI generated invalid response. Please try again.")
        
        # Update creature lore with NPC details
        npc_lore = f"""
**Personality:** {npc_data.get('personality', 'Unknown')}
**Voice:** {npc_data.get('voice', 'Unknown')}
**Motivations:** {', '.join(npc_data.get('motivations', []))}
"""
        creature.lore = (creature.lore or "") + npc_lore
        
        # Store full NPC profile in tags
        current_tags = deserialize_json_field(creature.tags) or []
        current_tags.append("npc-enhanced")
        creature.tags = serialize_json_field(current_tags)
        
        db.commit()
        db.refresh(creature)
        
        print(f"[NPC] Generated NPC profile for {creature.name}")
        
        return NPCProfileResponse(
            creature=serialize_creature_for_api(creature),
            npc_profile=npc_data
        )
        
    except Exception as e:
        print(f"[ERROR] NPC profile generation failed: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to generate NPC profile: {str(e)}")


from pydantic import BaseModel
from typing import Optional

class CreatureClonePayload(BaseModel):
    """Payload for cloning a creature with optional edits"""
    name: Optional[str] = None
    kind: Optional[str] = None
    lore: Optional[str] = None
    hp: Optional[int] = None
    ac: Optional[int] = None
    speed: Optional[str] = None
    cr: Optional[float] = None
    str: Optional[int] = None
    dex: Optional[int] = None
    con: Optional[int] = None
    int: Optional[int] = None
    wis: Optional[int] = None
    cha: Optional[int] = None
    features: Optional[str] = None
    actions: Optional[str] = None
    skills: Optional[str] = None
    senses: Optional[str] = None
    resistances: Optional[str] = None
    attacks: Optional[str] = None


@router.post("/{creature_id}/clone")
def clone_creature(creature_id: str, payload: CreatureClonePayload, db: Session = Depends(get_db)):
    """
    Clone a creature with optional edits. Creates a copy that references the original.
    The original is preserved unchanged. Image/portrait is shared with the copy.
    """
    original = db.get(models.Creature, creature_id)
    if not original:
        raise HTTPException(status_code=404, detail="Creature not found")
    
    cloned = models.Creature(
        user_id=original.user_id,
        source_upload_id=original.source_upload_id,
        copied_from_id=original.id,
        name=payload.name if payload.name else f"{original.name} (Copy)",
        kind=payload.kind if payload.kind else original.kind,
        mode=original.mode,
        alignment=original.alignment,
        system=original.system,
        role=original.role,
        cr_value=payload.cr if payload.cr else original.cr_value,
        cr=payload.cr if payload.cr else original.cr,
        ac=payload.ac if payload.ac else original.ac,
        hp=payload.hp if payload.hp else original.hp,
        hp_dice=original.hp_dice,
        speed=payload.speed if payload.speed else original.speed,
        str=getattr(payload, 'str', None) if getattr(payload, 'str', None) else original.str,
        dex=payload.dex if payload.dex else original.dex,
        con=payload.con if payload.con else original.con,
        int=getattr(payload, 'int', None) if getattr(payload, 'int', None) else original.int,
        wis=payload.wis if payload.wis else original.wis,
        cha=payload.cha if payload.cha else original.cha,
        str_mod=original.str_mod,
        dex_mod=original.dex_mod,
        con_mod=original.con_mod,
        int_mod=original.int_mod,
        wis_mod=original.wis_mod,
        cha_mod=original.cha_mod,
        skills=payload.skills if payload.skills else original.skills,
        senses=payload.senses if payload.senses else original.senses,
        resistances=payload.resistances if payload.resistances else original.resistances,
        features=payload.features if payload.features else original.features,
        actions=payload.actions if payload.actions else original.actions,
        attacks=payload.attacks if payload.attacks else original.attacks,
        spells=original.spells,
        bonus_actions=original.bonus_actions,
        legendary_actions=original.legendary_actions,
        legendary_resistance=original.legendary_resistance,
        abilities=original.abilities,
        traits=original.traits,
        lore=payload.lore if payload.lore else original.lore,
        image_prompt=original.image_prompt,
        portrait_path=original.portrait_path,
        token_path=original.token_path,
        tags=original.tags,
        habitat=original.habitat,
        battle_profile=original.battle_profile,
        phases=original.phases,
        variants=original.variants,
        share_status=original.share_status
    )
    
    db.add(cloned)
    db.commit()
    db.refresh(cloned)
    
    print(f"[CREATURES] Cloned creature '{original.name}' -> '{cloned.name}' (id: {cloned.id})")
    
    return serialize_creature_for_api(cloned)
