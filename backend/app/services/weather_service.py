"""
Real-Time Weather Forecast & Seasonal Risk Service.
Integrates OpenWeatherMap API (when OPENWEATHER_API_KEY is configured),
Open-Meteo live global forecast API (zero-key real-time HTTP forecast),
and a curated seasonal climate risk matrix for dates beyond 16-day range.
"""
import os
from datetime import date, datetime
from typing import Dict, Any, List, Optional
import requests

SEASONAL_CLIMATE_MATRIX = {
    "phú quốc": {
        "risky_months": [7, 8, 9],
        "warning": "Mùa mưa bão gió Tây Nam mạnh tại Phú Quốc. Biển động, cano và lặn san hô có nguy cơ bị hủy.",
        "indoor_recommendation": "Bảo tàng Cội Nguồn, Grand World khu phố có mái che, Bảo tàng Gấu Teddy, Spa & Ẩm thực chợ đêm."
    },
    "phu quoc": {
        "risky_months": [7, 8, 9],
        "warning": "Mùa mưa bão gió Tây Nam mạnh tại Phú Quốc. Biển động, cano và lặn san hô có nguy cơ bị hủy.",
        "indoor_recommendation": "Bảo tàng Cội Nguồn, Grand World khu phố có mái che, Bảo tàng Gấu Teddy, Spa & Ẩm thực chợ đêm."
    },
    "đà nẵng": {
        "risky_months": [10, 11],
        "warning": "Mùa mưa lớn và nguy cơ bão nhiệt đới tại miền Trung.",
        "indoor_recommendation": "Bảo tàng Điêu khắc Chăm, Bảo tàng 3D Art in Paradise, mua sắm tại Chợ Hàn và ẩm thực trong nhà."
    },
    "tokyo": {
        "risky_months": [9],
        "warning": "Mùa mưa bão (Taifuu) thường xuất hiện vào tháng 9 tại Nhật Bản.",
        "indoor_recommendation": "Bảo tàng Nghệ thuật teamLab Planets, trung tâm thương mại Ginza Six, Thủy cung Sunshine Ikebukuro."
    },
    "liverpool": {
        "risky_months": [11, 12, 1, 2],
        "warning": "Mùa đông lạnh và nhiều mưa phùn gió bấc đặc trưng nước Anh.",
        "indoor_recommendation": "Bảo tàng The Beatles Story, Phòng tranh Tate Liverpool, World Museum Liverpool và St George's Hall."
    }
}


class WeatherService:
    def __init__(self):
        self.owm_api_key = os.getenv("OPENWEATHER_API_KEY", "").strip()
        self._cache: Dict[str, Dict[str, Any]] = {}

    def get_forecast_for_trip(
        self,
        city_name: str,
        lat: float,
        lon: float,
        start_date_str: str,
        end_date_str: str
    ) -> Dict[str, Any]:
        """
        Retrieve weather forecast for trip coordinates and dates.
        Tries OpenWeatherMap -> Open-Meteo Live API -> Seasonal Climate Model.
        """
        cache_key = f"{city_name}_{round(lat,2)}_{round(lon,2)}_{start_date_str}_{end_date_str}"
        if cache_key in self._cache:
            return self._cache[cache_key]

        daily_forecasts: Dict[str, Dict[str, Any]] = {}
        source = "Seasonal Climate Model"

        # 1. Try OpenWeatherMap 5-day/3h Forecast if API key is provided
        if self.owm_api_key:
            try:
                url = "https://api.openweathermap.org/data/2.5/forecast"
                resp = requests.get(
                    url,
                    params={"lat": lat, "lon": lon, "appid": self.owm_api_key, "units": "metric", "lang": "vi"},
                    timeout=3.5
                )
                if resp.status_code == 200:
                    data = resp.json()
                    for entry in data.get("list", []):
                        dt_txt = entry.get("dt_txt", "")[:10]
                        rain_3h = entry.get("rain", {}).get("3h", 0.0)
                        weather_main = entry.get("weather", [{}])[0].get("main", "Clear")
                        desc = entry.get("weather", [{}])[0].get("description", "Quang đãng")
                        temp = entry.get("main", {}).get("temp", 25.0)
                        pop = entry.get("pop", 0.0) * 100
                        is_bad = weather_main in ["Rain", "Thunderstorm", "Squall"] or rain_3h >= 2.5 or pop >= 65
                        if dt_txt not in daily_forecasts or is_bad:
                            daily_forecasts[dt_txt] = {
                                "date": dt_txt,
                                "condition": desc.capitalize(),
                                "temp_c": round(temp, 1),
                                "rain_probability": round(pop),
                                "precipitation_mm": round(rain_3h, 1),
                                "is_bad_weather": is_bad
                            }
                    if daily_forecasts:
                        source = "OpenWeatherMap Live API"
            except Exception:
                pass

        # 2. Try Open-Meteo Free Live Global API (16-day real forecast, no API key required)
        if not daily_forecasts:
            try:
                resp = requests.get(
                    "https://api.open-meteo.com/v1/forecast",
                    params={
                        "latitude": lat,
                        "longitude": lon,
                        "daily": "weathercode,temperature_2m_max,temperature_2m_min,precipitation_sum,precipitation_probability_max",
                        "timezone": "auto",
                        "forecast_days": 16
                    },
                    timeout=3.0
                )
                if resp.status_code == 200:
                    daily = resp.json().get("daily", {})
                    dates = daily.get("time", [])
                    codes = daily.get("weathercode", [])
                    tmax = daily.get("temperature_2m_max", [])
                    precip = daily.get("precipitation_sum", [])
                    probs = daily.get("precipitation_probability_max", [])
                    for idx, dt_str in enumerate(dates):
                        wcode = codes[idx] if idx < len(codes) else 0
                        rain_mm = precip[idx] if idx < len(precip) else 0.0
                        prob = probs[idx] if idx < len(probs) and probs[idx] is not None else 0
                        temp_c = tmax[idx] if idx < len(tmax) else 25.0
                        # WMO weather codes >= 51 indicate drizzle/rain/thunderstorm/snow
                        is_bad = (wcode >= 61) or (rain_mm >= 5.0) or (prob >= 70)
                        condition_str = "Mưa lớn / Giông bão" if wcode >= 80 else ("Có mưa" if wcode >= 51 else ("Nhiều mây" if wcode >= 2 else "Nắng đẹp"))
                        daily_forecasts[dt_str] = {
                            "date": dt_str,
                            "condition": condition_str,
                            "temp_c": round(float(temp_c), 1),
                            "rain_probability": int(prob),
                            "precipitation_mm": round(float(rain_mm), 1),
                            "is_bad_weather": is_bad
                        }
                    if daily_forecasts:
                        source = "Open-Meteo Live API"
            except Exception:
                pass

        # 3. Evaluate seasonal alert for target month
        seasonal_alert = None
        try:
            month = date.fromisoformat(start_date_str).month
            city_lower = city_name.lower()
            for key, risk in SEASONAL_CLIMATE_MATRIX.items():
                if key in city_lower and month in risk["risky_months"]:
                    seasonal_alert = {
                        "city": city_name,
                        "month": month,
                        "warning": risk["warning"],
                        "indoor_recommendation": risk["indoor_recommendation"]
                    }
                    break
        except Exception:
            pass

        result = {
            "city": city_name,
            "source": source,
            "daily_forecasts": daily_forecasts,
            "seasonal_alert": seasonal_alert
        }
        self._cache[cache_key] = result
        return result


weather_service = WeatherService()
