"""
LangGraph Multi-Node State Graph Definition for Autonomous Travel Agent.
"""
from langgraph.graph import StateGraph, START, END
from app.ai.state import TravelState
from app.ai.nodes import (
    user_request_analyzer_node,
    requirement_extractor_node,
    destination_and_rag_node,
    flight_search_node,
    hotel_search_node,
    places_search_node,
    itinerary_generator_and_optimizer_node,
    validator_and_synthesizer_node
)

def build_travel_agent_graph():
    """Build and compile the LangGraph workflow."""
    workflow = StateGraph(TravelState)

    # Add Nodes
    workflow.add_node("user_request_analyzer", user_request_analyzer_node)
    workflow.add_node("requirement_extractor", requirement_extractor_node)
    workflow.add_node("destination_and_rag", destination_and_rag_node)
    workflow.add_node("flight_search", flight_search_node)
    workflow.add_node("hotel_search", hotel_search_node)
    workflow.add_node("places_search", places_search_node)
    workflow.add_node("itinerary_optimizer", itinerary_generator_and_optimizer_node)
    workflow.add_node("validator_and_synthesizer", validator_and_synthesizer_node)

    # Define Execution Pipeline
    workflow.add_edge(START, "user_request_analyzer")
    workflow.add_edge("user_request_analyzer", "requirement_extractor")
    workflow.add_edge("requirement_extractor", "destination_and_rag")
    workflow.add_edge("destination_and_rag", "flight_search")
    workflow.add_edge("flight_search", "hotel_search")
    workflow.add_edge("hotel_search", "places_search")
    workflow.add_edge("places_search", "itinerary_optimizer")
    workflow.add_edge("itinerary_optimizer", "validator_and_synthesizer")
    workflow.add_edge("validator_and_synthesizer", END)

    return workflow.compile()

travel_graph = build_travel_agent_graph()
