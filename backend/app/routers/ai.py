"""
AI Travel Planning & Chat API Router.
"""
from fastapi import APIRouter, Body, HTTPException, Depends
from pydantic import BaseModel, Field
from typing import Dict, Any, Optional, List
from app.ai.supervisor import supervisor
from app.routers.auth import get_current_user_optional

router = APIRouter(prefix="/api/v1/ai", tags=["AI Agent"])

class ChatRequest(BaseModel):
    session_id: str = Field("default_user_session", description="Conversation session ID")
    message: str = Field(..., description="User message in natural language")

class PlanTripRequest(BaseModel):
    session_id: str = Field("default_user_session")
    prompt: str = Field(..., description="Prompt describing trip destination, dates, budget")

@router.post("/chat")
def chat_with_agent(req: ChatRequest, current_user: Dict[str, Any] = Depends(get_current_user_optional)) -> Dict[str, Any]:
    """Chat with AI Travel Agent with multi-turn memory and session thread locking."""
    # Include user context in session
    session_with_user = f"{req.session_id}_user_{current_user.get('id', 1)}"
    result = supervisor.process_message(session_with_user, req.message)
    result["user_id"] = current_user.get("id", 1)
    return result

@router.post("/plan-trip")
def plan_trip(req: PlanTripRequest, current_user: Dict[str, Any] = Depends(get_current_user_optional)) -> Dict[str, Any]:
    """Directly plan a comprehensive trip from a natural language prompt."""
    session_with_user = f"{req.session_id}_user_{current_user.get('id', 1)}"
    result = supervisor.process_message(session_with_user, req.prompt)
    result["user_id"] = current_user.get("id", 1)
    return result

@router.get("/session/{session_id}/itinerary")
def get_session_itinerary(session_id: str, current_user: Dict[str, Any] = Depends(get_current_user_optional)) -> Dict[str, Any]:
    """Retrieve currently active itinerary for a session."""
    session_with_user = f"{session_id}_user_{current_user.get('id', 1)}"
    itin = supervisor.get_session_itinerary(session_with_user)
    if not itin:
        raise HTTPException(status_code=404, detail="No active itinerary found for this session.")
    return {"itinerary": itin, "user_id": current_user.get("id", 1)}
