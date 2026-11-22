"""
Central LangGraph Travel State definition for AI Travel Agent.
"""
from typing import Dict, Any, List, Optional, TypedDict

class TravelState(TypedDict, total=False):
    # Chat / Session
    session_id: str
    user_query: str
    messages: List[Dict[str, str]]
    
    # Requirement Extraction
    origin: str
    origin_airport: Dict[str, Any]
    destination: str
    dest_airport: Dict[str, Any]
    start_date: str
    end_date: str
    duration_days: int
    raw_budget: float
    user_currency: str
    budget_in_vnd: float
    budget_in_usd: float
    preferences: List[str]
    travelers: int

    # External Provider Candidates
    flights: Dict[str, Any]
    hotels: List[Dict[str, Any]]
    activities: List[Dict[str, Any]]
    restaurants: List[Dict[str, Any]]
    rag_knowledge: List[Dict[str, Any]]

    # Optimization & Final Output
    itinerary: Dict[str, Any]
    validation_status: str
    final_response_text: str
    replanning_needed: bool
    modified_component: Optional[str]
