"""
Parallel Async Search Aggregator for Multi-Agent Travel Engine.
Executes Flight, Hotel, Activity, Restaurant, and Weather searches concurrently
using asyncio.gather and asyncio.get_running_loop().
"""
import asyncio
from typing import Dict, Any, List, Optional
from app.services.flight_service import flight_service
from app.services.hotel_service import hotel_service
from app.services.places_service import places_service
from app.services.weather_service import weather_service


async def run_flight_search_async(
    origin: str, destination: str, start_date: str, end_date: str, budget: float, travelers: int = 1
) -> Dict[str, Any]:
    loop = asyncio.get_running_loop()
    return await loop.run_in_executor(
        None,
        lambda: flight_service.search_flights(
            origin_city_or_code=origin,
            dest_city_or_code=destination,
            departure_date_str=start_date,
            return_date_str=end_date,
            travelers=travelers,
            target_budget_vnd=budget,
        ),
    )


async def run_hotel_search_async(
    destination: str, check_in: str, nights: int, budget: float
) -> List[Dict[str, Any]]:
    loop = asyncio.get_running_loop()
    return await loop.run_in_executor(
        None,
        lambda: hotel_service.search_hotels(
            city_name=destination,
            check_in_date=check_in,
            nights=nights,
            target_budget_vnd=budget,
        ),
    )


async def run_places_search_async(
    destination: str, category: str, preferences: Optional[List[str]] = None
) -> List[Dict[str, Any]]:
    loop = asyncio.get_running_loop()
    return await loop.run_in_executor(
        None,
        lambda: places_service.get_places_for_city(
            city_name=destination, category=category, preferences=preferences
        ),
    )


async def run_weather_async(
    destination: str, lat: float, lon: float, start_date: str, end_date: str
) -> Dict[str, Any]:
    loop = asyncio.get_running_loop()
    return await loop.run_in_executor(
        None,
        lambda: weather_service.get_forecast_for_trip(
            city_name=destination,
            lat=lat,
            lon=lon,
            start_date_str=start_date,
            end_date_str=end_date,
        ),
    )


async def aggregate_parallel_searches(
    origin: str,
    destination: str,
    start_date: str,
    end_date: str,
    duration_days: int,
    budget_vnd: float,
    preferences: Optional[List[str]] = None,
    travelers: int = 1,
    dest_lat: float = 8.6869,
    dest_lon: float = 106.6075,
) -> Dict[str, Any]:
    """Execute 5 independent search queries in parallel."""
    nights = max(1, duration_days - 1)

    flights, hotels, acts, rests, weather = await asyncio.gather(
        run_flight_search_async(origin, destination, start_date, end_date, budget_vnd, travelers),
        run_hotel_search_async(destination, start_date, nights, budget_vnd),
        run_places_search_async(destination, "attractions", preferences),
        run_places_search_async(destination, "restaurants", preferences),
        run_weather_async(destination, dest_lat, dest_lon, start_date, end_date),
    )

    return {
        "flight_results": flights,
        "hotel_results": hotels,
        "activity_results": acts,
        "restaurant_results": rests,
        "weather_results": weather,
    }
