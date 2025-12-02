"""
Encounter Runner router - Live combat/encounter session management
"""
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from pydantic import BaseModel
from typing import Optional, List, Dict, Any
from datetime import datetime
import json
import random

from app.database import get_db
from app.models import EncounterSession, EncounterParticipant, Creature, Campaign

router = APIRouter(prefix="/api/encounters", tags=["encounters"])


class ParticipantCreate(BaseModel):
    name: str
    participant_type: str = "enemy"
    creature_id: Optional[str] = None
    initiative: int = 0
    initiative_modifier: int = 0
    max_hp: int = 10
    current_hp: Optional[int] = None
    temp_hp: int = 0
    ac: int = 10
    conditions: List[str] = []
    notes: str = ""


class ParticipantUpdate(BaseModel):
    name: Optional[str] = None
    participant_type: Optional[str] = None
    initiative: Optional[int] = None
    current_hp: Optional[int] = None
    temp_hp: Optional[int] = None
    max_hp: Optional[int] = None
    ac: Optional[int] = None
    conditions: Optional[List[str]] = None
    concentration: Optional[str] = None
    death_saves_success: Optional[int] = None
    death_saves_failure: Optional[int] = None
    is_active: Optional[bool] = None
    notes: Optional[str] = None


class EncounterCreate(BaseModel):
    name: str = "New Encounter"
    system: str = "DND_5E"
    campaign_id: Optional[str] = None
    notes: str = ""
    environment: str = ""
    participants: List[ParticipantCreate] = []


class EncounterUpdate(BaseModel):
    name: Optional[str] = None
    status: Optional[str] = None
    current_round: Optional[int] = None
    current_turn_index: Optional[int] = None
    notes: Optional[str] = None
    environment: Optional[str] = None


class DamageHealRequest(BaseModel):
    amount: int
    is_healing: bool = False
    bypass_temp_hp: bool = False


class AddConditionRequest(BaseModel):
    condition: str


def serialize_participant(p: EncounterParticipant) -> Dict:
    """Serialize a participant to dict"""
    conditions = []
    if p.conditions:
        try:
            conditions = json.loads(p.conditions) if isinstance(p.conditions, str) else p.conditions
        except:
            conditions = []
    
    return {
        "id": p.id,
        "session_id": p.session_id,
        "name": p.name,
        "participant_type": p.participant_type,
        "creature_id": p.creature_id,
        "initiative": p.initiative or 0,
        "initiative_modifier": p.initiative_modifier or 0,
        "max_hp": p.max_hp or 10,
        "current_hp": p.current_hp if p.current_hp is not None else (p.max_hp or 10),
        "temp_hp": p.temp_hp or 0,
        "ac": p.ac or 10,
        "conditions": conditions,
        "concentration": p.concentration,
        "death_saves_success": p.death_saves_success or 0,
        "death_saves_failure": p.death_saves_failure or 0,
        "is_active": p.is_active if p.is_active is not None else True,
        "sort_order": p.sort_order or 0,
        "notes": p.notes or "",
    }


def serialize_encounter(session: EncounterSession, include_participants: bool = True) -> Dict:
    """Serialize an encounter session to dict"""
    result = {
        "id": session.id,
        "user_id": session.user_id,
        "campaign_id": session.campaign_id,
        "name": session.name,
        "system": session.system,
        "status": session.status or "active",
        "current_round": session.current_round or 1,
        "current_turn_index": session.current_turn_index or 0,
        "notes": session.notes or "",
        "environment": session.environment or "",
        "created_at": session.created_at.isoformat() if session.created_at else None,
        "updated_at": session.updated_at.isoformat() if session.updated_at else None,
    }
    
    if include_participants and session.participants:
        sorted_participants = sorted(
            session.participants,
            key=lambda p: (-(p.initiative or 0), p.sort_order or 0)
        )
        result["participants"] = [serialize_participant(p) for p in sorted_participants]
    else:
        result["participants"] = []
    
    return result


@router.get("/")
def list_encounters(
    user_id: str = Query(...),
    campaign_id: Optional[str] = None,
    status: Optional[str] = None,
    limit: int = 50,
    offset: int = 0,
    db: Session = Depends(get_db)
):
    """List all encounter sessions for a user"""
    query = db.query(EncounterSession).filter(EncounterSession.user_id == user_id)
    
    if campaign_id:
        query = query.filter(EncounterSession.campaign_id == campaign_id)
    if status:
        query = query.filter(EncounterSession.status == status)
    
    total = query.count()
    sessions = query.order_by(EncounterSession.updated_at.desc()).offset(offset).limit(limit).all()
    
    return {
        "encounters": [serialize_encounter(s, include_participants=False) for s in sessions],
        "total": total,
        "limit": limit,
        "offset": offset
    }


@router.post("/")
def create_encounter(
    data: EncounterCreate,
    user_id: str = Query(...),
    db: Session = Depends(get_db)
):
    """Create a new encounter session"""
    if data.campaign_id:
        campaign = db.query(Campaign).filter(Campaign.id == data.campaign_id).first()
        if not campaign:
            raise HTTPException(status_code=404, detail="Campaign not found")
    
    session = EncounterSession(
        user_id=user_id,
        name=data.name,
        system=data.system,
        campaign_id=data.campaign_id,
        notes=data.notes,
        environment=data.environment,
        status="active",
        current_round=1,
        current_turn_index=0
    )
    db.add(session)
    db.flush()
    
    for p_data in data.participants:
        participant = EncounterParticipant(
            session_id=session.id,
            name=p_data.name,
            participant_type=p_data.participant_type,
            creature_id=p_data.creature_id,
            initiative=p_data.initiative,
            initiative_modifier=p_data.initiative_modifier,
            max_hp=p_data.max_hp,
            current_hp=p_data.current_hp if p_data.current_hp is not None else p_data.max_hp,
            temp_hp=p_data.temp_hp,
            ac=p_data.ac,
            conditions=json.dumps(p_data.conditions),
            notes=p_data.notes
        )
        db.add(participant)
    
    db.commit()
    db.refresh(session)
    
    return serialize_encounter(session)


@router.get("/{encounter_id}")
def get_encounter(
    encounter_id: str,
    user_id: str = Query(...),
    db: Session = Depends(get_db)
):
    """Get a specific encounter session with all participants"""
    session = db.query(EncounterSession).filter(
        EncounterSession.id == encounter_id,
        EncounterSession.user_id == user_id
    ).first()
    
    if not session:
        raise HTTPException(status_code=404, detail="Encounter not found")
    
    return serialize_encounter(session)


@router.patch("/{encounter_id}")
def update_encounter(
    encounter_id: str,
    data: EncounterUpdate,
    user_id: str = Query(...),
    db: Session = Depends(get_db)
):
    """Update encounter session properties"""
    session = db.query(EncounterSession).filter(
        EncounterSession.id == encounter_id,
        EncounterSession.user_id == user_id
    ).first()
    
    if not session:
        raise HTTPException(status_code=404, detail="Encounter not found")
    
    if data.name is not None:
        session.name = data.name
    if data.status is not None:
        session.status = data.status
    if data.current_round is not None:
        session.current_round = data.current_round
    if data.current_turn_index is not None:
        session.current_turn_index = data.current_turn_index
    if data.notes is not None:
        session.notes = data.notes
    if data.environment is not None:
        session.environment = data.environment
    
    db.commit()
    db.refresh(session)
    
    return serialize_encounter(session)


@router.delete("/{encounter_id}")
def delete_encounter(
    encounter_id: str,
    user_id: str = Query(...),
    db: Session = Depends(get_db)
):
    """Delete an encounter session and all participants"""
    session = db.query(EncounterSession).filter(
        EncounterSession.id == encounter_id,
        EncounterSession.user_id == user_id
    ).first()
    
    if not session:
        raise HTTPException(status_code=404, detail="Encounter not found")
    
    db.delete(session)
    db.commit()
    
    return {"status": "deleted", "id": encounter_id}


@router.post("/{encounter_id}/next-turn")
def next_turn(
    encounter_id: str,
    user_id: str = Query(...),
    db: Session = Depends(get_db)
):
    """Advance to the next turn in initiative order"""
    session = db.query(EncounterSession).filter(
        EncounterSession.id == encounter_id,
        EncounterSession.user_id == user_id
    ).first()
    
    if not session:
        raise HTTPException(status_code=404, detail="Encounter not found")
    
    active_participants = [p for p in session.participants if p.is_active]
    if not active_participants:
        return serialize_encounter(session)
    
    sorted_participants = sorted(
        active_participants,
        key=lambda p: (-(p.initiative or 0), p.sort_order or 0)
    )
    
    current_index = session.current_turn_index or 0
    next_index = current_index + 1
    
    if next_index >= len(sorted_participants):
        next_index = 0
        session.current_round = (session.current_round or 1) + 1
    
    session.current_turn_index = next_index
    db.commit()
    db.refresh(session)
    
    return serialize_encounter(session)


@router.post("/{encounter_id}/prev-turn")
def prev_turn(
    encounter_id: str,
    user_id: str = Query(...),
    db: Session = Depends(get_db)
):
    """Go back to the previous turn in initiative order"""
    session = db.query(EncounterSession).filter(
        EncounterSession.id == encounter_id,
        EncounterSession.user_id == user_id
    ).first()
    
    if not session:
        raise HTTPException(status_code=404, detail="Encounter not found")
    
    active_participants = [p for p in session.participants if p.is_active]
    if not active_participants:
        return serialize_encounter(session)
    
    current_index = session.current_turn_index or 0
    prev_index = current_index - 1
    
    if prev_index < 0:
        prev_index = len(active_participants) - 1
        if session.current_round and session.current_round > 1:
            session.current_round -= 1
    
    session.current_turn_index = prev_index
    db.commit()
    db.refresh(session)
    
    return serialize_encounter(session)


@router.post("/{encounter_id}/participants")
def add_participant(
    encounter_id: str,
    data: ParticipantCreate,
    user_id: str = Query(...),
    db: Session = Depends(get_db)
):
    """Add a new participant to an encounter"""
    session = db.query(EncounterSession).filter(
        EncounterSession.id == encounter_id,
        EncounterSession.user_id == user_id
    ).first()
    
    if not session:
        raise HTTPException(status_code=404, detail="Encounter not found")
    
    if data.creature_id:
        creature = db.query(Creature).filter(Creature.id == data.creature_id).first()
        if creature:
            if not data.name or data.name == "New Participant":
                data.name = creature.name
            if data.max_hp == 10:
                data.max_hp = creature.hp or 10
            if data.ac == 10:
                data.ac = creature.ac or 10
            dex_mod = (creature.dex - 10) // 2 if creature.dex else 0
            if data.initiative_modifier == 0:
                data.initiative_modifier = dex_mod
    
    participant = EncounterParticipant(
        session_id=session.id,
        name=data.name,
        participant_type=data.participant_type,
        creature_id=data.creature_id,
        initiative=data.initiative,
        initiative_modifier=data.initiative_modifier,
        max_hp=data.max_hp,
        current_hp=data.current_hp if data.current_hp is not None else data.max_hp,
        temp_hp=data.temp_hp,
        ac=data.ac,
        conditions=json.dumps(data.conditions),
        notes=data.notes
    )
    db.add(participant)
    db.commit()
    db.refresh(participant)
    
    return serialize_participant(participant)


@router.patch("/{encounter_id}/participants/{participant_id}")
def update_participant(
    encounter_id: str,
    participant_id: str,
    data: ParticipantUpdate,
    user_id: str = Query(...),
    db: Session = Depends(get_db)
):
    """Update a participant's properties"""
    session = db.query(EncounterSession).filter(
        EncounterSession.id == encounter_id,
        EncounterSession.user_id == user_id
    ).first()
    
    if not session:
        raise HTTPException(status_code=404, detail="Encounter not found")
    
    participant = db.query(EncounterParticipant).filter(
        EncounterParticipant.id == participant_id,
        EncounterParticipant.session_id == encounter_id
    ).first()
    
    if not participant:
        raise HTTPException(status_code=404, detail="Participant not found")
    
    if data.name is not None:
        participant.name = data.name
    if data.participant_type is not None:
        participant.participant_type = data.participant_type
    if data.initiative is not None:
        participant.initiative = data.initiative
    if data.current_hp is not None:
        participant.current_hp = data.current_hp
    if data.temp_hp is not None:
        participant.temp_hp = data.temp_hp
    if data.max_hp is not None:
        participant.max_hp = data.max_hp
    if data.ac is not None:
        participant.ac = data.ac
    if data.conditions is not None:
        participant.conditions = json.dumps(data.conditions)
    if data.concentration is not None:
        participant.concentration = data.concentration if data.concentration else None
    if data.death_saves_success is not None:
        participant.death_saves_success = data.death_saves_success
    if data.death_saves_failure is not None:
        participant.death_saves_failure = data.death_saves_failure
    if data.is_active is not None:
        participant.is_active = data.is_active
    if data.notes is not None:
        participant.notes = data.notes
    
    db.commit()
    db.refresh(participant)
    
    return serialize_participant(participant)


@router.delete("/{encounter_id}/participants/{participant_id}")
def remove_participant(
    encounter_id: str,
    participant_id: str,
    user_id: str = Query(...),
    db: Session = Depends(get_db)
):
    """Remove a participant from an encounter"""
    session = db.query(EncounterSession).filter(
        EncounterSession.id == encounter_id,
        EncounterSession.user_id == user_id
    ).first()
    
    if not session:
        raise HTTPException(status_code=404, detail="Encounter not found")
    
    participant = db.query(EncounterParticipant).filter(
        EncounterParticipant.id == participant_id,
        EncounterParticipant.session_id == encounter_id
    ).first()
    
    if not participant:
        raise HTTPException(status_code=404, detail="Participant not found")
    
    db.delete(participant)
    db.commit()
    
    return {"status": "deleted", "id": participant_id}


@router.post("/{encounter_id}/participants/{participant_id}/damage")
def apply_damage_or_healing(
    encounter_id: str,
    participant_id: str,
    data: DamageHealRequest,
    user_id: str = Query(...),
    db: Session = Depends(get_db)
):
    """Apply damage or healing to a participant"""
    session = db.query(EncounterSession).filter(
        EncounterSession.id == encounter_id,
        EncounterSession.user_id == user_id
    ).first()
    
    if not session:
        raise HTTPException(status_code=404, detail="Encounter not found")
    
    participant = db.query(EncounterParticipant).filter(
        EncounterParticipant.id == participant_id,
        EncounterParticipant.session_id == encounter_id
    ).first()
    
    if not participant:
        raise HTTPException(status_code=404, detail="Participant not found")
    
    current_hp = participant.current_hp or 0
    max_hp = participant.max_hp or 10
    temp_hp = participant.temp_hp or 0
    
    if data.is_healing:
        new_hp = min(current_hp + data.amount, max_hp)
        participant.current_hp = new_hp
        if new_hp > 0 and participant.death_saves_success > 0:
            participant.death_saves_success = 0
            participant.death_saves_failure = 0
    else:
        remaining_damage = data.amount
        
        if not data.bypass_temp_hp and temp_hp > 0:
            if temp_hp >= remaining_damage:
                participant.temp_hp = temp_hp - remaining_damage
                remaining_damage = 0
            else:
                remaining_damage -= temp_hp
                participant.temp_hp = 0
        
        if remaining_damage > 0:
            participant.current_hp = max(0, current_hp - remaining_damage)
    
    db.commit()
    db.refresh(participant)
    
    return serialize_participant(participant)


@router.post("/{encounter_id}/participants/{participant_id}/conditions")
def add_condition(
    encounter_id: str,
    participant_id: str,
    data: AddConditionRequest,
    user_id: str = Query(...),
    db: Session = Depends(get_db)
):
    """Add a condition to a participant"""
    session = db.query(EncounterSession).filter(
        EncounterSession.id == encounter_id,
        EncounterSession.user_id == user_id
    ).first()
    
    if not session:
        raise HTTPException(status_code=404, detail="Encounter not found")
    
    participant = db.query(EncounterParticipant).filter(
        EncounterParticipant.id == participant_id,
        EncounterParticipant.session_id == encounter_id
    ).first()
    
    if not participant:
        raise HTTPException(status_code=404, detail="Participant not found")
    
    conditions = []
    if participant.conditions:
        try:
            conditions = json.loads(participant.conditions)
        except:
            conditions = []
    
    if data.condition not in conditions:
        conditions.append(data.condition)
        participant.conditions = json.dumps(conditions)
        db.commit()
        db.refresh(participant)
    
    return serialize_participant(participant)


@router.delete("/{encounter_id}/participants/{participant_id}/conditions/{condition}")
def remove_condition(
    encounter_id: str,
    participant_id: str,
    condition: str,
    user_id: str = Query(...),
    db: Session = Depends(get_db)
):
    """Remove a condition from a participant"""
    session = db.query(EncounterSession).filter(
        EncounterSession.id == encounter_id,
        EncounterSession.user_id == user_id
    ).first()
    
    if not session:
        raise HTTPException(status_code=404, detail="Encounter not found")
    
    participant = db.query(EncounterParticipant).filter(
        EncounterParticipant.id == participant_id,
        EncounterParticipant.session_id == encounter_id
    ).first()
    
    if not participant:
        raise HTTPException(status_code=404, detail="Participant not found")
    
    conditions = []
    if participant.conditions:
        try:
            conditions = json.loads(participant.conditions)
        except:
            conditions = []
    
    if condition in conditions:
        conditions.remove(condition)
        participant.conditions = json.dumps(conditions)
        db.commit()
        db.refresh(participant)
    
    return serialize_participant(participant)


@router.post("/{encounter_id}/roll-all-initiative")
def roll_all_initiative(
    encounter_id: str,
    user_id: str = Query(...),
    db: Session = Depends(get_db)
):
    """Roll initiative for all participants (d20 + modifier)"""
    session = db.query(EncounterSession).filter(
        EncounterSession.id == encounter_id,
        EncounterSession.user_id == user_id
    ).first()
    
    if not session:
        raise HTTPException(status_code=404, detail="Encounter not found")
    
    for participant in session.participants:
        roll = random.randint(1, 20)
        modifier = participant.initiative_modifier or 0
        participant.initiative = roll + modifier
    
    session.current_turn_index = 0
    session.current_round = 1
    
    db.commit()
    db.refresh(session)
    
    return serialize_encounter(session)


@router.post("/{encounter_id}/participants/{participant_id}/roll-initiative")
def roll_participant_initiative(
    encounter_id: str,
    participant_id: str,
    user_id: str = Query(...),
    db: Session = Depends(get_db)
):
    """Roll initiative for a single participant"""
    session = db.query(EncounterSession).filter(
        EncounterSession.id == encounter_id,
        EncounterSession.user_id == user_id
    ).first()
    
    if not session:
        raise HTTPException(status_code=404, detail="Encounter not found")
    
    participant = db.query(EncounterParticipant).filter(
        EncounterParticipant.id == participant_id,
        EncounterParticipant.session_id == encounter_id
    ).first()
    
    if not participant:
        raise HTTPException(status_code=404, detail="Participant not found")
    
    roll = random.randint(1, 20)
    modifier = participant.initiative_modifier or 0
    participant.initiative = roll + modifier
    
    db.commit()
    db.refresh(participant)
    
    return {
        "roll": roll,
        "modifier": modifier,
        "total": participant.initiative,
        "participant": serialize_participant(participant)
    }


@router.post("/{encounter_id}/reset")
def reset_encounter(
    encounter_id: str,
    user_id: str = Query(...),
    db: Session = Depends(get_db)
):
    """Reset encounter to initial state (round 1, full HP, no conditions)"""
    session = db.query(EncounterSession).filter(
        EncounterSession.id == encounter_id,
        EncounterSession.user_id == user_id
    ).first()
    
    if not session:
        raise HTTPException(status_code=404, detail="Encounter not found")
    
    session.current_round = 1
    session.current_turn_index = 0
    session.status = "active"
    
    for participant in session.participants:
        participant.current_hp = participant.max_hp
        participant.temp_hp = 0
        participant.conditions = "[]"
        participant.concentration = None
        participant.death_saves_success = 0
        participant.death_saves_failure = 0
        participant.is_active = True
    
    db.commit()
    db.refresh(session)
    
    return serialize_encounter(session)


@router.post("/{encounter_id}/add-from-creature/{creature_id}")
def add_creature_to_encounter(
    encounter_id: str,
    creature_id: str,
    count: int = Query(1, ge=1, le=20),
    user_id: str = Query(...),
    db: Session = Depends(get_db)
):
    """Add creatures from the library to an encounter"""
    session = db.query(EncounterSession).filter(
        EncounterSession.id == encounter_id,
        EncounterSession.user_id == user_id
    ).first()
    
    if not session:
        raise HTTPException(status_code=404, detail="Encounter not found")
    
    creature = db.query(Creature).filter(Creature.id == creature_id).first()
    if not creature:
        raise HTTPException(status_code=404, detail="Creature not found")
    
    dex_mod = (creature.dex - 10) // 2 if creature.dex else 0
    
    added = []
    for i in range(count):
        name = creature.name if count == 1 else f"{creature.name} {i + 1}"
        
        participant = EncounterParticipant(
            session_id=session.id,
            name=name,
            participant_type="enemy",
            creature_id=creature.id,
            initiative=0,
            initiative_modifier=dex_mod,
            max_hp=creature.hp or 10,
            current_hp=creature.hp or 10,
            temp_hp=0,
            ac=creature.ac or 10,
            conditions="[]",
            notes=""
        )
        db.add(participant)
        db.flush()
        added.append(serialize_participant(participant))
    
    db.commit()
    
    return {"added": added, "count": len(added)}
