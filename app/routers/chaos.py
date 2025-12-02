"""
Chaos Button API Router
Generates random story twists and campaign events for GMs.
"""
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import List

from app.services.ai import AIService
from app.game_config.themes import get_world_mode_context

router = APIRouter(prefix="/api/chaos-event", tags=["chaos"])


class ChaosEventRequest(BaseModel):
    tone: str = "any"
    scope: str = "party"
    genre_theme: str = "fantasy"


class ChaosEventResponse(BaseModel):
    title: str
    description: str
    immediate_fallout: str
    long_term_hooks: List[str]


@router.post("/", response_model=ChaosEventResponse)
def generate_chaos_event(request: ChaosEventRequest):
    """Generate a random story twist/chaos event using AI."""
    ai = AIService()
    
    try:
        result = ai.generate_chaos_event(
            tone=request.tone,
            scope=request.scope,
            genre_theme=request.genre_theme
        )
        
        return ChaosEventResponse(
            title=result.get("title", "The Chaos Unfolds"),
            description=result.get("description", "Something unexpected happens..."),
            immediate_fallout=result.get("immediate_fallout", "The consequences are unclear."),
            long_term_hooks=result.get("long_term_hooks", ["The situation develops further."])
        )
    except Exception as e:
        print(f"[CHAOS] Error generating chaos event: {e}")
        raise HTTPException(status_code=500, detail="Failed to generate chaos event. Please try again.")
