"""
Campaign Assistant Chat router - AI Co-DM feature for real-time GM assistance
"""
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from pydantic import BaseModel
from typing import Optional, List, Dict, Any
from datetime import datetime
import json
import os

from app.database import get_db
from app.models import (
    ChatSession, ChatMessage, Campaign, User,
    Creature, Item, Dungeon, LootBundle, Quest, Puzzle,
    NPCWeb, EncounterPack, TownHub, Faction, Boss, Tavern
)

router = APIRouter(prefix="/api/chat", tags=["chat"])


class ChatSessionCreate(BaseModel):
    campaign_id: Optional[str] = None
    title: str = "New Chat"
    assistant_mode: str = "dm"
    system_context: str = ""


class ChatSessionUpdate(BaseModel):
    title: Optional[str] = None
    assistant_mode: Optional[str] = None
    system_context: Optional[str] = None
    status: Optional[str] = None


class SendMessageRequest(BaseModel):
    content: str
    include_campaign_context: bool = True


class ChatMessageResponse(BaseModel):
    id: str
    role: str
    content: str
    tokens_used: int
    context_refs: List[Dict[str, Any]]
    created_at: datetime


class ChatSessionResponse(BaseModel):
    id: str
    campaign_id: Optional[str]
    title: str
    assistant_mode: str
    status: str
    message_count: int
    created_at: datetime
    updated_at: datetime
    messages: Optional[List[ChatMessageResponse]] = None


ASSISTANT_MODES = {
    "dm": {
        "name": "Dungeon Master",
        "system_prompt": """You are an experienced Dungeon Master and Game Master assistant. 
Help the GM run their tabletop RPG session by:
- Providing rulings and adjudication advice
- Generating NPC dialogue and reactions
- Describing environments and scenes vividly
- Suggesting plot hooks and twists
- Rolling virtual dice when asked
- Keeping track of the campaign context provided
Be creative, helpful, and maintain the tone of the campaign."""
    },
    "worldbuilder": {
        "name": "Worldbuilder",
        "system_prompt": """You are a creative worldbuilding assistant for tabletop RPGs.
Help the GM develop their game world by:
- Expanding on locations, cultures, and histories
- Creating consistent lore and mythology
- Suggesting connections between elements
- Developing political systems and factions
- Building economies and trade routes
- Crafting unique traditions and customs
Be imaginative while maintaining internal consistency."""
    },
    "rules_expert": {
        "name": "Rules Expert",
        "system_prompt": """You are a tabletop RPG rules expert and advisor.
Help the GM with rules questions by:
- Explaining game mechanics clearly
- Providing RAW (Rules As Written) interpretations
- Suggesting fair rulings for edge cases
- Comparing options and trade-offs
- Offering homebrew alternatives when asked
- Citing relevant rules when possible
Be accurate, fair, and help maintain game balance."""
    },
    "narrator": {
        "name": "Narrator",
        "system_prompt": """You are a dramatic narrator and storyteller for tabletop RPGs.
Help the GM with narrative elements by:
- Writing vivid scene descriptions
- Creating atmospheric boxed text
- Voicing NPCs with distinct personalities
- Describing combat actions cinematically
- Building tension and emotional moments
- Crafting memorable dialogue
Be evocative, theatrical, and enhance the drama."""
    }
}


def get_or_create_user(db: Session, user_id: str) -> User:
    """Get existing user or create a new one"""
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        user = User(id=user_id, anon=True)
        db.add(user)
        db.commit()
        db.refresh(user)
    return user


def serialize_message(msg: ChatMessage) -> Dict:
    """Serialize a chat message to dict"""
    context_refs = []
    if msg.context_refs:
        try:
            context_refs = json.loads(msg.context_refs) if isinstance(msg.context_refs, str) else msg.context_refs
        except:
            context_refs = []
    
    return {
        "id": msg.id,
        "role": msg.role,
        "content": msg.content,
        "tokens_used": msg.tokens_used or 0,
        "context_refs": context_refs,
        "created_at": msg.created_at.isoformat() if msg.created_at else None
    }


def serialize_session(session: ChatSession, include_messages: bool = False) -> Dict:
    """Serialize a chat session to dict"""
    result = {
        "id": session.id,
        "campaign_id": session.campaign_id,
        "title": session.title,
        "assistant_mode": session.assistant_mode,
        "status": session.status,
        "message_count": session.message_count or 0,
        "created_at": session.created_at.isoformat() if session.created_at else None,
        "updated_at": session.updated_at.isoformat() if session.updated_at else None
    }
    
    if include_messages and session.messages:
        result["messages"] = [serialize_message(m) for m in session.messages]
    
    return result


def get_campaign_context(db: Session, campaign_id: str, limit: int = 10) -> tuple[str, List[Dict]]:
    """Build context string from campaign content for AI"""
    campaign = db.query(Campaign).filter(Campaign.id == campaign_id).first()
    if not campaign:
        return "", []
    
    context_parts = []
    context_refs = []
    
    context_parts.append(f"Campaign: {campaign.name}")
    context_parts.append(f"System: {campaign.system}")
    context_parts.append(f"Theme: {campaign.theme}")
    if campaign.description:
        context_parts.append(f"Description: {campaign.description}")
    
    creatures = db.query(Creature).filter(Creature.campaign_id == campaign_id).limit(limit).all()
    if creatures:
        context_parts.append("\n--- Creatures in Campaign ---")
        for c in creatures:
            context_parts.append(f"- {c.name}: {c.kind or 'Unknown type'}, CR {c.cr_value or '?'}")
            context_refs.append({"type": "creature", "id": c.id, "name": c.name})
    
    npcs = db.query(NPCWeb).filter(NPCWeb.campaign_id == campaign_id).limit(limit).all()
    if npcs:
        context_parts.append("\n--- NPC Networks ---")
        for npc in npcs:
            context_parts.append(f"- {npc.title}")
            context_refs.append({"type": "npc_web", "id": npc.id, "name": npc.title})
    
    factions = db.query(Faction).filter(Faction.campaign_id == campaign_id).limit(limit).all()
    if factions:
        context_parts.append("\n--- Factions ---")
        for f in factions:
            context_parts.append(f"- {f.name}")
            context_refs.append({"type": "faction", "id": f.id, "name": f.name})
    
    towns = db.query(TownHub).filter(TownHub.campaign_id == campaign_id).limit(limit).all()
    if towns:
        context_parts.append("\n--- Locations ---")
        for t in towns:
            context_parts.append(f"- {t.name}: {t.settlement_type or 'Settlement'}")
            context_refs.append({"type": "town", "id": t.id, "name": t.name})
    
    dungeons = db.query(Dungeon).filter(Dungeon.campaign_id == campaign_id).limit(limit).all()
    if dungeons:
        context_parts.append("\n--- Dungeons ---")
        for d in dungeons:
            context_parts.append(f"- {d.name}: {d.biome or 'Unknown'} dungeon")
            context_refs.append({"type": "dungeon", "id": d.id, "name": d.name})
    
    quests = db.query(Quest).filter(Quest.campaign_id == campaign_id).limit(limit).all()
    if quests:
        context_parts.append("\n--- Active Quests ---")
        for q in quests:
            context_parts.append(f"- {q.title}")
            context_refs.append({"type": "quest", "id": q.id, "name": q.title})
    
    bosses = db.query(Boss).filter(Boss.campaign_id == campaign_id).limit(limit).all()
    if bosses:
        context_parts.append("\n--- Major Bosses ---")
        for b in bosses:
            context_parts.append(f"- {b.name}")
            context_refs.append({"type": "boss", "id": b.id, "name": b.name})
    
    taverns = db.query(Tavern).filter(Tavern.campaign_id == campaign_id).limit(limit).all()
    if taverns:
        context_parts.append("\n--- Taverns & Inns ---")
        for t in taverns:
            context_parts.append(f"- {t.name}")
            context_refs.append({"type": "tavern", "id": t.id, "name": t.name})
    
    return "\n".join(context_parts), context_refs


async def call_openai_chat(messages: List[Dict], model: str = "gpt-4o") -> tuple[str, int]:
    """Call OpenAI API for chat completion"""
    import httpx
    
    api_key = os.environ.get("OPENAI_API_KEY") or os.environ.get("AI_INTEGRATIONS_OPENAI_API_KEY")
    if not api_key:
        raise HTTPException(status_code=500, detail="OpenAI API key not configured")
    
    async with httpx.AsyncClient(timeout=60.0) as client:
        response = await client.post(
            "https://api.openai.com/v1/chat/completions",
            headers={
                "Authorization": f"Bearer {api_key}",
                "Content-Type": "application/json"
            },
            json={
                "model": model,
                "messages": messages,
                "max_tokens": 1500,
                "temperature": 0.8
            }
        )
        
        if response.status_code != 200:
            error_detail = response.text
            raise HTTPException(status_code=response.status_code, detail=f"OpenAI API error: {error_detail}")
        
        data = response.json()
        content = data["choices"][0]["message"]["content"]
        tokens = data.get("usage", {}).get("total_tokens", 0)
        
        return content, tokens


@router.get("/sessions")
def list_sessions(
    user_id: str = Query(...),
    campaign_id: Optional[str] = None,
    status: str = "active",
    db: Session = Depends(get_db)
):
    """List chat sessions for a user"""
    query = db.query(ChatSession).filter(ChatSession.user_id == user_id)
    
    if campaign_id:
        query = query.filter(ChatSession.campaign_id == campaign_id)
    
    if status:
        query = query.filter(ChatSession.status == status)
    
    sessions = query.order_by(ChatSession.updated_at.desc()).all()
    return [serialize_session(s) for s in sessions]


@router.post("/sessions")
def create_session(
    data: ChatSessionCreate,
    user_id: str = Query(...),
    db: Session = Depends(get_db)
):
    """Create a new chat session"""
    get_or_create_user(db, user_id)
    
    if data.campaign_id:
        campaign = db.query(Campaign).filter(Campaign.id == data.campaign_id).first()
        if not campaign:
            raise HTTPException(status_code=404, detail="Campaign not found")
    
    if data.assistant_mode not in ASSISTANT_MODES:
        raise HTTPException(status_code=400, detail=f"Invalid assistant mode. Valid modes: {list(ASSISTANT_MODES.keys())}")
    
    session = ChatSession(
        user_id=user_id,
        campaign_id=data.campaign_id,
        title=data.title,
        assistant_mode=data.assistant_mode,
        system_context=data.system_context
    )
    db.add(session)
    db.commit()
    db.refresh(session)
    
    return serialize_session(session)


@router.get("/sessions/{session_id}")
def get_session(
    session_id: str,
    user_id: str = Query(...),
    db: Session = Depends(get_db)
):
    """Get a chat session with messages"""
    session = db.query(ChatSession).filter(
        ChatSession.id == session_id,
        ChatSession.user_id == user_id
    ).first()
    
    if not session:
        raise HTTPException(status_code=404, detail="Chat session not found")
    
    return serialize_session(session, include_messages=True)


@router.patch("/sessions/{session_id}")
def update_session(
    session_id: str,
    data: ChatSessionUpdate,
    user_id: str = Query(...),
    db: Session = Depends(get_db)
):
    """Update a chat session"""
    session = db.query(ChatSession).filter(
        ChatSession.id == session_id,
        ChatSession.user_id == user_id
    ).first()
    
    if not session:
        raise HTTPException(status_code=404, detail="Chat session not found")
    
    if data.title is not None:
        session.title = data.title
    if data.assistant_mode is not None:
        if data.assistant_mode not in ASSISTANT_MODES:
            raise HTTPException(status_code=400, detail=f"Invalid assistant mode")
        session.assistant_mode = data.assistant_mode
    if data.system_context is not None:
        session.system_context = data.system_context
    if data.status is not None:
        session.status = data.status
    
    db.commit()
    db.refresh(session)
    
    return serialize_session(session)


@router.delete("/sessions/{session_id}")
def delete_session(
    session_id: str,
    user_id: str = Query(...),
    db: Session = Depends(get_db)
):
    """Delete a chat session"""
    session = db.query(ChatSession).filter(
        ChatSession.id == session_id,
        ChatSession.user_id == user_id
    ).first()
    
    if not session:
        raise HTTPException(status_code=404, detail="Chat session not found")
    
    db.delete(session)
    db.commit()
    
    return {"status": "deleted", "id": session_id}


@router.post("/sessions/{session_id}/messages")
async def send_message(
    session_id: str,
    data: SendMessageRequest,
    user_id: str = Query(...),
    db: Session = Depends(get_db)
):
    """Send a message and get AI response"""
    session = db.query(ChatSession).filter(
        ChatSession.id == session_id,
        ChatSession.user_id == user_id
    ).first()
    
    if not session:
        raise HTTPException(status_code=404, detail="Chat session not found")
    
    user_message = ChatMessage(
        session_id=session_id,
        role="user",
        content=data.content
    )
    db.add(user_message)
    
    mode_config = ASSISTANT_MODES.get(session.assistant_mode, ASSISTANT_MODES["dm"])
    system_prompt = mode_config["system_prompt"]
    
    if session.system_context:
        system_prompt += f"\n\nAdditional Context:\n{session.system_context}"
    
    context_refs = []
    if data.include_campaign_context and session.campaign_id:
        campaign_context, context_refs = get_campaign_context(db, session.campaign_id)
        if campaign_context:
            system_prompt += f"\n\n--- Campaign Information ---\n{campaign_context}"
    
    messages = [{"role": "system", "content": system_prompt}]
    
    recent_messages = db.query(ChatMessage).filter(
        ChatMessage.session_id == session_id
    ).order_by(ChatMessage.created_at.desc()).limit(20).all()
    
    for msg in reversed(recent_messages):
        messages.append({"role": msg.role, "content": msg.content})
    
    messages.append({"role": "user", "content": data.content})
    
    try:
        ai_response, tokens_used = await call_openai_chat(messages)
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"AI generation failed: {str(e)}")
    
    assistant_message = ChatMessage(
        session_id=session_id,
        role="assistant",
        content=ai_response,
        tokens_used=tokens_used,
        model_used="gpt-4o",
        context_refs=json.dumps(context_refs)
    )
    db.add(assistant_message)
    
    session.message_count = (session.message_count or 0) + 2
    session.updated_at = datetime.utcnow()
    
    if session.message_count == 2 and session.title == "New Chat":
        title_words = data.content.split()[:5]
        session.title = " ".join(title_words) + ("..." if len(data.content.split()) > 5 else "")
    
    db.commit()
    
    return {
        "user_message": serialize_message(user_message),
        "assistant_message": serialize_message(assistant_message)
    }


@router.get("/modes")
def get_assistant_modes():
    """Get available assistant modes"""
    return {
        mode: {"name": config["name"], "description": config["system_prompt"][:200] + "..."}
        for mode, config in ASSISTANT_MODES.items()
    }
