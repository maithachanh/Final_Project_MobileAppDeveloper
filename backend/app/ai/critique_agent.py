"""
Travel Fatigue & Seasonal Weather Critique Agent.
Audits generated itineraries for excessive walking distance, activity congestion,
and adverse seasonal weather, providing automated critique and adjustments.
"""
from typing import Dict, Any, List, Optional
from datetime import datetime, date
from app.services.airport_db import calculate_haversine_distance

# Seasonal Weather High-Risk Matrix
SEASONAL_WEATHER_RISKS = {
    "phú quốc": {
        "risky_months": [7, 8, 9],
        "warning": "Mùa mưa bão gió Tây Nam mạnh tại Phú Quốc. Biển động, cano và lặn san hô có nguy cơ bị hủy.",
        "indoor_recommendation": "Bảo tàng Cội Nguồn, Grand World khu phố có mái che, trải nghiệm ẩm thực hải sản chợ đêm và Spa trị liệu."
    },
    "đà nẵng": {
        "risky_months": [10, 11],
        "warning": "Mùa mưa lớn và nguy cơ bão nhiệt đới tại miền Trung.",
        "indoor_recommendation": "Bảo tàng Điêu khắc Chăm, Cầu Rồng xem trình diễn cuối tuần, khu vui chơi Sun World trong nhà."
    },
    "tokyo": {
        "risky_months": [9],
        "warning": "Mùa mưa bão (Taifuu) thường xuất hiện vào tháng 9 tại Nhật Bản.",
        "indoor_recommendation": "Bảo tàng Nghệ thuật teamLab Planets, trung tâm thương mại Ginza Six, Thủy cung Sunshine Ikebukuro."
    },
    "liverpool": {
        "risky_months": [11, 12, 1, 2],
        "warning": "Mùa đông lạnh và nhiều mưa phùn gió bấc đặc trưng nước Anh.",
        "indoor_recommendation": "Bảo tàng The Beatles Story, Phòng tranh Tate Liverpool, Tòa nhà St George's Hall và quán pub truyền thống ấm cúng."
    }
}

class TravelCritiqueAgent:
    def critique_itinerary(self, itinerary: Dict[str, Any]) -> Dict[str, Any]:
        """
        Critique the itinerary for travel fatigue and weather risks.
        Returns: {has_warnings, warnings, suggestions, fatigue_score, weather_critique}
        """
        dest_lower = itinerary.get("destination", "").lower()
        start_date_str = itinerary.get("start_date", "")
        days = itinerary.get("days", [])

        warnings = []
        suggestions = []
        fatigue_by_day = []

        # 1. Travel Fatigue Analysis
        for day in days:
            day_num = day.get("day_number", 1)
            items = day.get("items", [])
            
            # Calculate distance between consecutive ground locations (skip flights)
            ground_items = [it for it in items if it.get("type") not in ["flight"]]
            total_day_dist_km = 0.0
            for i in range(len(ground_items) - 1):
                lat1 = ground_items[i].get("latitude")
                lon1 = ground_items[i].get("longitude")
                lat2 = ground_items[i+1].get("latitude")
                lon2 = ground_items[i+1].get("longitude")
                if lat1 and lon1 and lat2 and lon2:
                    dist = calculate_haversine_distance(lat1, lon1, lat2, lon2)
                    total_day_dist_km += dist

            # Count activities
            activity_count = sum(1 for it in items if it.get("type") in ["attraction", "activity"])
            fatigue_by_day.append({
                "day_number": day_num,
                "total_km": round(total_day_dist_km, 1),
                "activity_count": activity_count
            })

            # Check threshold: if walking/transit > 12km or > 3 heavy activities
            if total_day_dist_km > 12.0 or activity_count >= 4:
                warnings.append(
                    f"⚠️ [Thể lực - Ngày {day_num}]: Quãng đường di chuyển trong ngày khoảng {round(total_day_dist_km, 1)} km với {activity_count} hoạt động."
                )
                suggestions.append(
                    f"💡 [Đề xuất Ngày {day_num}]: Nên giảm bớt 1 điểm tham quan hoặc bổ sung 45 phút nghỉ chân thưởng thức cà phê/trà chiều để tránh kiệt sức."
                )

        # 2. Weather & Seasonal Analysis
        weather_alert = None
        if start_date_str:
            try:
                travel_month = date.fromisoformat(start_date_str).month
                for city_key, risk_info in SEASONAL_WEATHER_RISKS.items():
                    if city_key in dest_lower:
                        if travel_month in risk_info["risky_months"]:
                            weather_alert = {
                                "city": city_key.title(),
                                "month": travel_month,
                                "warning": risk_info["warning"],
                                "indoor_alternative": risk_info["indoor_recommendation"]
                            }
                            warnings.append(f"🌧️ [Thời tiết mùa mưa/bão]: {risk_info['warning']}")
                            suggestions.append(f"🏛️ [Giải pháp trong nhà]: {risk_info['indoor_recommendation']}")
                            break
            except Exception:
                pass

        return {
            "has_warnings": len(warnings) > 0,
            "warnings": warnings,
            "suggestions": suggestions,
            "fatigue_by_day": fatigue_by_day,
            "weather_alert": weather_alert,
            "overall_health_score": max(70, 100 - (len(warnings) * 10))
        }

critique_agent = TravelCritiqueAgent()
