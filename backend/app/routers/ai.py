"""
AI Travel Planning & Chat API Router.
Uses native async handlers + persistent SessionDB isolation per device/user.
"""
from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel, Field
from typing import Dict, Any

from app.ai.supervisor import supervisor
from app.routers.auth import get_current_user_optional, resolve_scoped_session_id

router = APIRouter(prefix="/api/v1/ai", tags=["AI Agent"])


class ChatRequest(BaseModel):
    session_id: str = Field("default_user_session", description="Unique per-device/user session ID")
    message: str = Field(..., description="User message in natural language")


class PlanTripRequest(BaseModel):
    session_id: str = Field("default_user_session")
    prompt: str = Field(..., description="Prompt describing trip destination, dates, budget")


@router.post("/chat")
async def chat_with_agent(
    req: ChatRequest,
    current_user: Dict[str, Any] = Depends(get_current_user_optional),
) -> Dict[str, Any]:
    """Chat with AI Travel Agent using persistent DB memory and strict session isolation."""
    scoped_session = resolve_scoped_session_id(req.session_id, current_user)
    result = await supervisor.aprocess_message(
        scoped_session, req.message, user_id=current_user.get("id")
    )
    result["user_id"] = current_user.get("id")
    result["session_id"] = req.session_id
    return result


@router.post("/plan-trip")
async def plan_trip(
    req: PlanTripRequest,
    current_user: Dict[str, Any] = Depends(get_current_user_optional),
) -> Dict[str, Any]:
    """Directly plan a comprehensive trip from a natural language prompt."""
    scoped_session = resolve_scoped_session_id(req.session_id, current_user)
    result = await supervisor.aprocess_message(
        scoped_session, req.prompt, user_id=current_user.get("id")
    )
    result["user_id"] = current_user.get("id")
    result["session_id"] = req.session_id
    return result


@router.get("/session/{session_id}/itinerary")
def get_session_itinerary(
    session_id: str,
    current_user: Dict[str, Any] = Depends(get_current_user_optional),
) -> Dict[str, Any]:
    """Retrieve currently active itinerary from persistent SessionDB."""
    scoped_session = resolve_scoped_session_id(session_id, current_user)
    itin = supervisor.get_session_itinerary(scoped_session)
    if not itin:
        raise HTTPException(status_code=404, detail="No active itinerary found for this session.")
    return {"itinerary": itin, "user_id": current_user.get("id"), "session_id": session_id}


@router.get("/session/{session_id}/history")
def get_session_history(
    session_id: str,
    current_user: Dict[str, Any] = Depends(get_current_user_optional),
) -> Dict[str, Any]:
    """Restore persisted conversation messages and active itinerary for a session."""
    scoped_session = resolve_scoped_session_id(session_id, current_user)
    data = supervisor._load_session(scoped_session)
    return {
        "session_id": session_id,
        "messages": data.get("messages", []),
        "itinerary": data.get("current_itinerary"),
        "user_id": current_user.get("id"),
    }
