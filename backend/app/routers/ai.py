"""
AI Travel Planning & Chat API Router.
"""
from fastapi import APIRouter, Body, HTTPException
from pydantic import BaseModel, Field
from typing import Dict, Any, Optional, List
from app.ai.supervisor import supervisor

router = APIRouter(prefix="/api/v1/ai", tags=["AI Agent"])

class ChatRequest(BaseModel):
    session_id: str = Field("default_user_session", description="Conversation session ID")
    message: str = Field(..., description="User message in natural language")

class PlanTripRequest(BaseModel):
    session_id: str = Field("default_user_session")
    prompt: str = Field(..., description="Prompt describing trip destination, dates, budget")

@router.post("/chat")
def chat_with_agent(req: ChatRequest) -> Dict[str, Any]:
    """Chat with AI Travel Agent with multi-turn memory and session thread locking."""
    result = supervisor.process_message(req.session_id, req.message)
    return result

@router.post("/plan-trip")
def plan_trip(req: PlanTripRequest) -> Dict[str, Any]:
    """Directly plan a comprehensive trip from a natural language prompt."""
    result = supervisor.process_message(req.session_id, req.prompt)
    return result

@router.get("/session/{session_id}/itinerary")
def get_session_itinerary(session_id: str) -> Dict[str, Any]:
    """Retrieve currently active itinerary for a session."""
    itin = supervisor.get_session_itinerary(session_id)
    if not itin:
        raise HTTPException(status_code=404, detail="No active itinerary found for this session.")
    return {"itinerary": itin}
