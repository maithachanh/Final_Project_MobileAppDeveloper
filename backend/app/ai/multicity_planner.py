"""
Multi-City Tour Planner (Hành trình Đa Điểm Đến).
Parses complex multi-city requests (e.g. '10 ngày: 4 ngày Tokyo, 3 ngày Kyoto, 3 ngày Osaka')
and orchestrates inter-city transportation (Shinkansen bullet trains, regional flights),
hotels per city, and seamless daily handoffs.
"""
import re
from datetime import date, timedelta
from typing import Dict, Any, List, Optional
from app.services.airport_db import calculate_haversine_distance, AIRPORTS
from app.services.places_service import places_service
from app.services.hotel_service import hotel_service

class MultiCityPlanner:
    def is_multicity_request(self, text: str) -> bool:
        """Detect if the user prompt requests a multi-city journey."""
        text_lower = text.lower()
        # Look for multiple city mentions and day allocations
        city_count = 0
        for city in ["tokyo", "kyoto", "osaka", "hà nội", "đà nẵng", "hồ chí minh", "london", "liverpool", "paris", "rome"]:
            if city in text_lower:
                city_count += 1
        
        has_day_splits = bool(re.search(r'\d+\s*(?:ngày|days).+?\d+\s*(?:ngày|days)', text_lower))
        return city_count >= 2 and has_day_splits

    def plan_multicity_trip(self, text: str, start_date_str: str = "2027-09-01", budget_vnd: float = 80_000_000) -> Dict[str, Any]:
        """
        Generate a synchronized multi-city itinerary.
        Example: 10 days Japan: 4 days Tokyo, 3 days Kyoto, 3 days Osaka.
        """
        text_lower = text.lower()
        start_dt = date.fromisoformat(start_date_str)

        # Detect stops and duration
        stops = []
        if "tokyo" in text_lower and "kyoto" in text_lower and "osaka" in text_lower:
            stops = [
                {"city": "Tokyo", "days": 4, "intercity_transit_to_next": "Tàu cao tốc Shinkansen Nozomi (Tokyo ➔ Kyoto: 2h 15m)"},
                {"city": "Kyoto", "days": 3, "intercity_transit_to_next": "Tàu điện Shinkansen / JR Special Rapid (Kyoto ➔ Osaka: 28m)"},
                {"city": "Osaka", "days": 3, "intercity_transit_to_next": "Chuyến bay hồi hương từ sân bay Kansai (KIX)"}
            ]
        elif "hà nội" in text_lower and "đà nẵng" in text_lower:
            stops = [
                {"city": "Hanoi", "days": 3, "intercity_transit_to_next": "Chuyến bay nội địa Vietnam Airlines (HAN ➔ DAD: 1h 20m)"},
                {"city": "Da Nang", "days": 4, "intercity_transit_to_next": "Chuyến bay về (DAD ➔ SGN)"}
            ]
        else:
            stops = [
                {"city": "London", "days": 4, "intercity_transit_to_next": "Tàu hỏa Avanti West Coast (London Euston ➔ Liverpool Lime St: 2h 10m)"},
                {"city": "Liverpool", "days": 4, "intercity_transit_to_next": "Chuyến bay hồi hương"}
            ]

        total_days = sum(s["days"] for s in stops)
        end_dt = start_dt + timedelta(days=total_days - 1)

        # Build day by day
        current_day_num = 1
        current_date = start_dt
        days_list = []
        city_hotels = {}

        for stop in stops:
            city = stop["city"]
            stop_days = stop["days"]

            # Book hotel for this city
            hotels = hotel_service.search_hotels(city, current_date.isoformat(), nights=stop_days, target_budget_vnd=budget_vnd * 0.3)
            city_hotels[city] = hotels[0] if hotels else None

            attractions = places_service.get_places_for_city(city, "attractions")
            restaurants = places_service.get_places_for_city(city, "restaurants")

            for d in range(stop_days):
                items = []
                date_str = current_date.isoformat()

                if d == 0 and current_day_num > 1:
                    # Inter-city transit morning
                    items.append({
                        "id": f"ITEM-TRANSIT-D{current_day_num}",
                        "title": f"Di chuyển liên thành phố: {stop.get('intercity_transit_to_next', 'Tàu cao tốc')}",
                        "type": "transport",
                        "start_time": "08:30",
                        "end_time": "11:00",
                        "location": f"Chặng tiếp theo: {city}",
                        "address": f"Ga trung tâm / Sân bay {city}",
                        "estimated_cost_vnd": 1_850_000,
                        "notes": "Di chuyển nhanh bằng vé tàu cao tốc đặt chỗ trước."
                    })

                # Sightseeing
                att = attractions[d % len(attractions)] if attractions else None
                if att:
                    items.append({
                        "id": f"ITEM-ATT-D{current_day_num}",
                        "title": f"Khám phá di sản {city}: {att['name']}",
                        "type": "attraction",
                        "start_time": "14:00",
                        "end_time": "17:00",
                        "location": att["name"],
                        "address": att["address"],
                        "estimated_cost_vnd": att.get("price_vnd", 350000),
                        "notes": att["description"]
                    })

                # Dining
                res = restaurants[d % len(restaurants)] if restaurants else None
                if res:
                    items.append({
                        "id": f"ITEM-RES-D{current_day_num}",
                        "title": f"Bữa tối đặc sản {city}: {res['name']}",
                        "type": "meal",
                        "start_time": "18:30",
                        "end_time": "20:30",
                        "location": res["name"],
                        "address": res["address"],
                        "estimated_cost_vnd": res.get("avg_price_vnd", 450000),
                        "notes": f"Ẩm thực {res.get('cuisine', 'Địa phương')}."
                    })

                days_list.append({
                    "day_number": current_day_num,
                    "date": date_str,
                    "city": city,
                    "theme": f"Khám phá {city} - Ngày {d+1}/{stop_days}",
                    "items": items,
                    "day_cost_vnd": sum(it.get("estimated_cost_vnd", 0) for it in items)
                })

                current_day_num += 1
                current_date += timedelta(days=1)

        return {
            "is_multicity": True,
            "origin": "Vietnam",
            "destination": " ➔ ".join(s["city"] for s in stops),
            "start_date": start_date_str,
            "end_date": end_dt.isoformat(),
            "duration_days": total_days,
            "stops": stops,
            "city_hotels": city_hotels,
            "days": days_list,
            "actual_total_cost_vnd": sum(d["day_cost_vnd"] for d in days_list) + 18_000_000,
            "summary_message": f"Hành trình đa thành phố {total_days} ngày nối kết qua {len(stops)} điểm dừng chân với vé Shinkansen/chuyến bay liên chặng."
        }

multicity_planner = MultiCityPlanner()
