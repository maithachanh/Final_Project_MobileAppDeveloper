"""
LangGraph Multi-Node State Graph Definition for Autonomous Travel Agent.
Uses true async LangGraph nodes (await aggregate_parallel_searches) to prevent
any 'asyncio.run() cannot be called from a running event loop' crashes in FastAPI.
"""
from typing import Dict, Any
from langgraph.graph import StateGraph, START, END
from app.ai.state import TravelState
from app.ai.nodes import (
    user_request_analyzer_node,
    requirement_extractor_node,
    destination_and_rag_node,
    itinerary_generator_and_optimizer_node,
    validator_and_synthesizer_node,
)
from app.ai.parallel_search import aggregate_parallel_searches


async def parallel_search_node(state: TravelState) -> Dict[str, Any]:
    """
    Execute Flight, Hotel, Activity, Restaurant, and Weather searches concurrently
    using native await inside the running FastAPI/ASGI event loop.
    """
    origin = state.get("origin", "Ho Chi Minh City")
    dest = state.get("destination", "Côn Đảo")
    start_date = state.get("start_date", "2027-07-25")
    end_date = state.get("end_date", "2027-07-28")
    duration = state.get("duration_days", 4)
    budget_vnd = state.get("budget_in_vnd", 15_000_000)
    preferences = state.get("preferences", ["cultural", "food"])
    travelers = state.get("travelers", 1)
    coords = state.get("dest_coords") or (8.6869, 106.6075)

    results = await aggregate_parallel_searches(
        origin=origin,
        destination=dest,
        start_date=start_date,
        end_date=end_date,
        duration_days=duration,
        budget_vnd=budget_vnd,
        preferences=preferences,
        travelers=travelers,
        dest_lat=coords[0],
        dest_lon=coords[1],
    )

    return {
        "flights": results["flight_results"],
        "hotels": results["hotel_results"],
        "activities": results["activity_results"],
        "restaurants": results["restaurant_results"],
        "weather_forecast": results["weather_results"],
    }


def build_travel_agent_graph():
    """Build and compile the async-capable LangGraph workflow."""
    workflow = StateGraph(TravelState)

    workflow.add_node("user_request_analyzer", user_request_analyzer_node)
    workflow.add_node("requirement_extractor", requirement_extractor_node)
    workflow.add_node("destination_and_rag", destination_and_rag_node)
    workflow.add_node("parallel_search", parallel_search_node)
    workflow.add_node("itinerary_optimizer", itinerary_generator_and_optimizer_node)
    workflow.add_node("validator_and_synthesizer", validator_and_synthesizer_node)

    workflow.add_edge(START, "user_request_analyzer")
    workflow.add_edge("user_request_analyzer", "requirement_extractor")
    workflow.add_edge("requirement_extractor", "destination_and_rag")
    workflow.add_edge("destination_and_rag", "parallel_search")
    workflow.add_edge("parallel_search", "itinerary_optimizer")
    workflow.add_edge("itinerary_optimizer", "validator_and_synthesizer")
    workflow.add_edge("validator_and_synthesizer", END)

    return workflow.compile()


travel_graph = build_travel_agent_graph()
