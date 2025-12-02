from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.database import get_db
from app import models
from app.schemas import CreatureOut
from app.utils.serializers import serialize_creature_for_api, serialize_json_field
from app.config import settings
from pydantic import BaseModel
from typing import List
import uuid

router = APIRouter(prefix="/api", tags=["advanced"])

# Lazy-load OpenAI client to avoid crashes when API key is missing
def get_openai_client():
    from openai import OpenAI
    if not settings.OPENAI_API_KEY:
        return None  # Return None instead of raising - let endpoints handle gracefully
    return OpenAI(api_key=settings.OPENAI_API_KEY)


def parse_cr_to_float(cr_value):
    """Convert CR value to float, handling numeric strings, fractional CRs like '1/2' or '1/4'. Returns None for invalid values."""
    if cr_value is None:
        return None
    
    # Handle numeric types directly
    if isinstance(cr_value, (int, float)):
        return float(cr_value)
    
    # Handle string values
    if isinstance(cr_value, str):
        cr_str = cr_value.strip()
        
        # Try fractional CR strings like "1/2", "1/4", "1/8"
        if "/" in cr_str:
            try:
                parts = cr_str.split("/")
                if len(parts) == 2:
                    return float(parts[0]) / float(parts[1])
            except (ValueError, ZeroDivisionError):
                return None
        
        # Try regular numeric strings like "1", "2.5", "0.25"
        try:
            return float(cr_str)
        except ValueError:
            return None
    
    return None


class EvolveRequest(BaseModel):
    creature1_id: str
    creature2_id: str
    system: str = "DND_5E"


class SummonRequest(BaseModel):
    description: str
    mode: str = "Monster"
    alignment: float = 0.5
    system: str = "DND_5E"
    role: str = "Beast"
    cr_value: str = "1"


@router.post("/evolve", response_model=CreatureOut)
def evolve_creatures(payload: EvolveRequest, db: Session = Depends(get_db)):
    """Combine two creatures to create an evolved hybrid creature"""
    c1 = db.get(models.Creature, payload.creature1_id)
    c2 = db.get(models.Creature, payload.creature2_id)
    
    if not c1 or not c2:
        raise HTTPException(status_code=404, detail="One or both creatures not found")
    
    # Generate hybrid creature with GPT-4
    prompt = f"""Create a hybrid evolution by combining these two creatures.

Creature 1: {c1.name} ({c1.kind})
Traits: {c1.traits[:150]}
CR: {c1.cr}

Creature 2: {c2.name} ({c2.kind})
Traits: {c2.traits[:150]}
CR: {c2.cr}

System: {payload.system}

Create a new creature that blends characteristics from both parents.
Combine their best features, merge their aesthetics, and create something unique.

Return ONLY a JSON object with this structure:
{{
  "name": "Hybrid creature name",
  "kind": "Creature type",
  "traits": "Physical description blending both creatures",
  "cr": "Challenge rating (average of parents + 1)",
  "hp": 50,
  "ac": 14,
  "stats": {{"str": 12, "dex": 14, "con": 12, "int": 10, "wis": 10, "cha": 8}},
  "abilities": ["Inherited ability 1", "Inherited ability 2", "New hybrid ability"],
  "lore": "Brief origin story of this evolution"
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
                {"role": "system", "content": "You are creating hybrid TTRPG creatures. Return ONLY valid JSON."},
                {"role": "user", "content": prompt}
            ],
            temperature=0.8,
            max_tokens=700
        )
        
        import json
        try:
            hybrid_data = json.loads(response.choices[0].message.content.strip())
        except json.JSONDecodeError as e:
            print(f"[ERROR] AI returned invalid JSON for evolution: {e}")
            raise HTTPException(status_code=500, detail="AI generated invalid response. Please try again.")
        
        # Create hybrid creature
        stats = hybrid_data.get("stats", {})
        abilities_list = hybrid_data.get("abilities", [])
        
        # Parse CR safely as float
        try:
            hybrid_cr = float(hybrid_data.get("cr", 2))
        except (ValueError, TypeError):
            hybrid_cr = 2.0
        
        hybrid = models.Creature(
            id=str(uuid.uuid4().hex),
            user_id=c1.user_id,
            source_upload_id=None,  # No source photo for evolved creatures
            parent_id=c1.id,
            name=hybrid_data.get("name", f"{c1.name}-{c2.name} Hybrid"),
            kind=hybrid_data.get("kind", "Hybrid"),
            mode=c1.mode,
            alignment=(c1.alignment + c2.alignment) / 2,
            system=payload.system,
            role="Beast",
            cr_value=hybrid_cr,
            cr=hybrid_cr,
            ac=hybrid_data.get("ac", 13),
            hp=hybrid_data.get("hp", 40),
            hp_dice="",
            speed="30 ft.",
            str=stats.get("str", 12),
            dex=stats.get("dex", 12),
            con=stats.get("con", 12),
            int=stats.get("int", 10),
            wis=stats.get("wis", 10),
            cha=stats.get("cha", 10),
            skills="",
            senses="",
            resistances="",
            features="\n".join(abilities_list),
            actions="",
            attacks="",
            spells="",
            bonus_actions="",
            legendary_actions="",
            legendary_resistance="",
            abilities="",
            traits=hybrid_data.get("traits", "A mysterious hybrid creature"),
            lore=hybrid_data.get("lore", ""),
            image_prompt="",
            portrait_path=c1.portrait_path,  # Reuse first parent's image as placeholder
            token_path=None,
            pdf_path=None,
            tags=serialize_json_field(["evolution", f"parent:{c1.id}", f"parent:{c2.id}"])
        )
        
        db.add(hybrid)
        db.commit()
        db.refresh(hybrid)
        
        print(f"[EVOLUTION] Created hybrid: {hybrid.name} from {c1.name} + {c2.name}")
        return serialize_creature_for_api(hybrid)
        
    except Exception as e:
        print(f"[ERROR] Evolution failed: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to evolve creatures: {str(e)}")


@router.post("/summon", response_model=CreatureOut)
def summon_creature(payload: SummonRequest, db: Session = Depends(get_db)):
    """Summon a creature from text description without a photo (Summoning Circle feature)"""
    # Use a default user for summoned creatures (TODO: integrate with auth system)
    user_id = "default_user"
    
    # Generate creature from description
    prompt = f"""Create a fantasy creature based on this description: "{payload.description}"

Mode: {payload.mode}
Alignment: {'Wholesome' if payload.alignment > 0.6 else 'Neutral' if payload.alignment > 0.3 else 'Evil'}
System: {payload.system}
Role: {payload.role}
CR/Level: {payload.cr_value}

Generate a complete creature with stats, abilities, and traits matching the description.

Return ONLY a JSON object with this structure:
{{
  "name": "Creature name",
  "kind": "Creature type",
  "traits": "Physical description",
  "cr": "{payload.cr_value}",
  "hp": 30,
  "ac": 13,
  "stats": {{"str": 12, "dex": 14, "con": 12, "int": 10, "wis": 10, "cha": 8}},
  "features": ["Feature 1", "Feature 2"],
  "actions": ["Action 1", "Action 2"],
  "lore": "Brief lore about this creature"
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
                {"role": "system", "content": "You are creating TTRPG creatures from descriptions. Return ONLY valid JSON."},
                {"role": "user", "content": prompt}
            ],
            temperature=0.7,
            max_tokens=800
        )
        
        import json
        try:
            creature_data = json.loads(response.choices[0].message.content.strip())
        except json.JSONDecodeError as e:
            print(f"[ERROR] AI returned invalid JSON for summoning: {e}")
            raise HTTPException(status_code=500, detail="AI generated invalid response. Please try again.")
        
        # Create summoned creature
        stats = creature_data.get("stats", {})
        
        # Parse CR safely as float using utility function
        summoned_cr = parse_cr_to_float(creature_data.get("cr", payload.cr_value))
        if summoned_cr is None:
            # Fallback if AI response and payload both fail parsing
            summoned_cr = parse_cr_to_float(payload.cr_value) or 1.0
        
        summoned = models.Creature(
            id=str(uuid.uuid4().hex),
            user_id=user_id,  # Use authenticated user
            source_upload_id=None,
            name=creature_data.get("name", "Summoned Being"),
            kind=creature_data.get("kind", "Summoned Creature"),
            mode=payload.mode,
            alignment=payload.alignment,
            system=payload.system,
            role=payload.role,
            cr_value=summoned_cr,  # Use parsed float for consistency
            cr=summoned_cr,
            ac=creature_data.get("ac", 12),
            hp=creature_data.get("hp", 30),
            hp_dice="",
            speed="30 ft.",
            str=stats.get("str", 10),
            dex=stats.get("dex", 10),
            con=stats.get("con", 10),
            int=stats.get("int", 10),
            wis=stats.get("wis", 10),
            cha=stats.get("cha", 10),
            skills="",
            senses="",
            resistances="",
            features="\n".join(creature_data.get("features", [])),
            actions="\n".join(creature_data.get("actions", [])),
            attacks="",
            spells="",
            bonus_actions="",
            legendary_actions="",
            legendary_resistance="",
            abilities="",
            traits=creature_data.get("traits", payload.description),
            lore=creature_data.get("lore", ""),
            image_prompt=payload.description,
            portrait_path="",  # No portrait for summoned creatures
            token_path=None,
            pdf_path=None,
            tags=serialize_json_field(["summoned", f"mode:{payload.mode}"])
        )
        
        db.add(summoned)
        db.commit()
        db.refresh(summoned)
        
        print(f"[SUMMON] Summoned creature: {summoned.name} from description")
        return serialize_creature_for_api(summoned)
        
    except Exception as e:
        print(f"[ERROR] Summoning failed: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to summon creature: {str(e)}")


class EncounterRequest(BaseModel):
    creature_ids: List[str]
    difficulty: str = "Medium"  # Easy, Medium, Hard, Deadly


class EncounterResponse(BaseModel):
    creatures: List[CreatureOut]
    encounter_details: dict


@router.post("/build-encounter", response_model=EncounterResponse)
def build_encounter(payload: EncounterRequest, db: Session = Depends(get_db)):
    """Create a balanced encounter from multiple creatures with tactical recommendations"""
    
    creatures = []
    for cid in payload.creature_ids:
        c = db.get(models.Creature, cid)
        if c:
            creatures.append(c)
    
    if len(creatures) < 1:
        raise HTTPException(status_code=400, detail="At least 1 creature required for encounter")
    
    # Build encounter summary
    creature_summary = "\n".join([
        f"- {c.name} (CR {c.cr}, {c.kind}): {c.traits[:100]}"
        for c in creatures
    ])
    
    # Generate encounter tactics with GPT-4
    prompt = f"""Create tactical encounter details for a {payload.difficulty} difficulty encounter.

Creatures in this encounter:
{creature_summary}

Provide:
1. **Encounter Setup**: Where/how this fight begins (2-3 sentences)
2. **Tactics**: How these creatures work together in combat
3. **Terrain**: Suggested battlefield features that make this encounter interesting
4. **Victory Conditions**: Win conditions beyond "kill everything"
5. **Treasure/Rewards**: What players might gain from this encounter

Return ONLY a JSON object with these keys."""
    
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
                {"role": "system", "content": "You are a TTRPG encounter designer. Return ONLY valid JSON."},
                {"role": "user", "content": prompt}
            ],
            temperature=0.7,
            max_tokens=600
        )
        
        import json
        try:
            encounter_data = json.loads(response.choices[0].message.content.strip())
        except json.JSONDecodeError as e:
            print(f"[ERROR] AI returned invalid JSON for encounter: {e}")
            raise HTTPException(status_code=500, detail="AI generated invalid response. Please try again.")
        
        # Sum valid CRs using module-level parse_cr_to_float, skipping None values
        total_cr = sum(cr for cr in (parse_cr_to_float(c.cr) for c in creatures) if cr is not None)
        encounter_data["total_cr"] = round(total_cr, 2)
        encounter_data["creature_count"] = len(creatures)
        encounter_data["difficulty"] = payload.difficulty
        
        print(f"[ENCOUNTER] Built {payload.difficulty} encounter with {len(creatures)} creatures (total CR: {total_cr})")
        
        return EncounterResponse(
            creatures=[serialize_creature_for_api(c) for c in creatures],
            encounter_details=encounter_data
        )
        
    except Exception as e:
        print(f"[ERROR] Encounter building failed: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to build encounter: {str(e)}")


class BattleRequest(BaseModel):
    creature1_id: str
    creature2_id: str


class BattleResponse(BaseModel):
    winner: CreatureOut
    loser: CreatureOut
    battle_log: List[str]
    summary: str


@router.post("/battle", response_model=BattleResponse)
def simulate_battle(payload: BattleRequest, db: Session = Depends(get_db)):
    """Simulate a battle between two creatures and return the narrative result"""
    
    c1 = db.get(models.Creature, payload.creature1_id)
    c2 = db.get(models.Creature, payload.creature2_id)
    
    if not c1 or not c2:
        raise HTTPException(status_code=404, detail="One or both creatures not found")
    
    # Generate battle narrative with GPT-4
    prompt = f"""Simulate an epic battle between these two creatures.

Fighter 1: {c1.name}
- Type: {c1.kind}
- CR: {c1.cr}
- HP: {c1.hp}, AC: {c1.ac}
- Abilities: {c1.features[:200]}

Fighter 2: {c2.name}
- Type: {c2.kind}
- CR: {c2.cr}
- HP: {c2.hp}, AC: {c2.ac}
- Abilities: {c2.features[:200]}

Create a 4-6 round battle narrative. Consider stats, abilities, and dramatic storytelling.
Determine a winner based on their stats and abilities.

Return ONLY a JSON object:
{{
  "winner_id": "{c1.id} or {c2.id}",
  "battle_log": ["Round 1: ...", "Round 2: ...", "Round 3: ...", "Final Round: ..."],
  "summary": "Brief summary of how the battle concluded"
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
                {"role": "system", "content": "You are narrating epic creature battles. Return ONLY valid JSON."},
                {"role": "user", "content": prompt}
            ],
            temperature=0.8,
            max_tokens=800
        )
        
        import json
        try:
            battle_data = json.loads(response.choices[0].message.content.strip())
        except json.JSONDecodeError as e:
            print(f"[ERROR] AI returned invalid JSON for battle: {e}")
            raise HTTPException(status_code=500, detail="AI generated invalid response. Please try again.")
        
        # Validate required keys
        if "winner_id" not in battle_data:
            print(f"[ERROR] AI response missing 'winner_id' key")
            raise HTTPException(status_code=500, detail="AI generated incomplete response. Please try again.")
        
        winner = c1 if battle_data["winner_id"] == c1.id else c2
        loser = c2 if winner.id == c1.id else c1
        
        print(f"[BATTLE] {c1.name} vs {c2.name} - Winner: {winner.name}")
        
        return BattleResponse(
            winner=serialize_creature_for_api(winner),
            loser=serialize_creature_for_api(loser),
            battle_log=battle_data.get("battle_log", []),
            summary=battle_data.get("summary", "")
        )
        
    except Exception as e:
        print(f"[ERROR] Battle simulation failed: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to simulate battle: {str(e)}")


@router.get("/gallery", response_model=List[CreatureOut])
def public_gallery(db: Session = Depends(get_db), limit: int = 20, system: str = None):
    """Get publicly shared creatures for the community gallery"""
    from sqlalchemy import desc
    
    query = db.query(models.Creature).filter(models.Creature.share_status == "public")
    
    if system:
        query = query.filter(models.Creature.system == system)
    
    creatures = query.order_by(desc(models.Creature.id)).limit(limit).all()
    
    print(f"[GALLERY] Retrieved {len(creatures)} public creatures")
    return [serialize_creature_for_api(c) for c in creatures]


@router.post("/creatures/{creature_id}/share")
def toggle_share_status(creature_id: str, db: Session = Depends(get_db)):
    """Toggle creature between private and public sharing"""
    from pydantic import BaseModel
    
    class ShareResponse(BaseModel):
        creature_id: str
        share_status: str
        message: str
    
    creature = db.get(models.Creature, creature_id)
    if not creature:
        raise HTTPException(status_code=404, detail="creature not found")
    
    # Toggle share status
    new_status = "public" if creature.share_status == "private" else "private"
    creature.share_status = new_status
    db.commit()
    
    print(f"[SHARE] {creature.name} is now {new_status}")
    
    return ShareResponse(
        creature_id=creature.id,
        share_status=new_status,
        message=f"Creature is now {new_status}"
    )


class ManualRequest(BaseModel):
    creature_ids: List[str]
    title: str = "Monster Manual"


@router.post("/manuals")
def generate_monster_manual(payload: ManualRequest, db: Session = Depends(get_db)):
    """Generate a multi-creature Monster Manual PDF"""
    from app.services.pdfs import creature_pdf
    from pathlib import Path
    from app.config import settings
    import uuid
    
    creatures = []
    for cid in payload.creature_ids:
        c = db.get(models.Creature, cid)
        if c:
            creatures.append(c)
    
    if len(creatures) < 1:
        raise HTTPException(status_code=400, detail="At least 1 creature required for manual")
    
    # Generate multi-creature PDF
    manual_filename = f"manual_{uuid.uuid4().hex[:8]}.pdf"
    manual_path = Path(settings.EXPORT_DIR) / manual_filename
    
    try:
        # Create PDF with multiple creatures
        from reportlab.lib.pagesizes import letter
        from reportlab.lib import colors
        from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, PageBreak
        from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
        from reportlab.lib.units import inch
        
        doc = SimpleDocTemplate(str(manual_path), pagesize=letter)
        styles = getSampleStyleSheet()
        story = []
        
        # Title page
        title_style = ParagraphStyle(
            'CustomTitle',
            parent=styles['Heading1'],
            fontSize=24,
            textColor=colors.HexColor('#8B0000'),
            spaceAfter=30,
            alignment=1  # Center
        )
        story.append(Paragraph(payload.title, title_style))
        story.append(Spacer(1, 0.5*inch))
        story.append(Paragraph(f"Contains {len(creatures)} creatures", styles['Normal']))
        story.append(PageBreak())
        
        # Add each creature
        for idx, creature in enumerate(creatures, 1):
            # Creature name
            story.append(Paragraph(f"{idx}. {creature.name}", styles['Heading2']))
            story.append(Spacer(1, 0.2*inch))
            
            # Basic stats
            stats_text = f"<b>Type:</b> {creature.kind} | <b>CR:</b> {creature.cr} | <b>AC:</b> {creature.ac} | <b>HP:</b> {creature.hp}"
            story.append(Paragraph(stats_text, styles['Normal']))
            story.append(Spacer(1, 0.1*inch))
            
            # Traits
            if creature.traits:
                story.append(Paragraph("<b>Traits:</b>", styles['Heading4']))
                story.append(Paragraph(creature.traits[:400], styles['Normal']))
                story.append(Spacer(1, 0.1*inch))
            
            # Features/Abilities
            if creature.features:
                story.append(Paragraph("<b>Features:</b>", styles['Heading4']))
                story.append(Paragraph(creature.features[:400], styles['Normal']))
                story.append(Spacer(1, 0.1*inch))
            
            # Lore
            if creature.lore:
                story.append(Paragraph("<b>Lore:</b>", styles['Heading4']))
                story.append(Paragraph(creature.lore[:400], styles['Normal']))
            
            # Page break between creatures (except last)
            if idx < len(creatures):
                story.append(PageBreak())
        
        doc.build(story)
        
        pdf_url = f"/static/exports/{manual_filename}"
        print(f"[MANUAL] Generated Monster Manual with {len(creatures)} creatures: {pdf_url}")
        
        return {
            "pdf_url": pdf_url,
            "creature_count": len(creatures),
            "title": payload.title
        }
        
    except Exception as e:
        print(f"[ERROR] Monster Manual generation failed: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to generate manual: {str(e)}")
