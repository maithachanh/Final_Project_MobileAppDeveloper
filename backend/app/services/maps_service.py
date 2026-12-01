"""
Google Maps Platform & OpenStreetMap (Nominatim + Overpass + OSRM) Integration Service.
Provides real-world geocoding for ANY city/island/town worldwide, real OSM/Google Places search,
and real road/walking route Polylines.
"""
import os
from typing import Dict, Any, List, Optional, Tuple
import requests
from app.services.airport_db import calculate_haversine_distance, normalize_geo_text

# Instant offline-safe coordinates for common Vietnamese & International destinations
KNOWN_GEO_COORDS: Dict[str, Dict[str, Any]] = {
    "con dao": {"name": "Côn Đảo", "formatted_address": "Đặc khu Côn Đảo, Bà Rịa - Vũng Tàu, Việt Nam", "lat": 8.6869, "lon": 106.6075, "country": "Vietnam"},
    "phu quoc": {"name": "Phú Quốc", "formatted_address": "Thành phố Phú Quốc, Kiên Giang, Việt Nam", "lat": 10.2270, "lon": 103.9570, "country": "Vietnam"},
    "da lat": {"name": "Đà Lạt", "formatted_address": "Thành phố Đà Lạt, Lâm Đồng, Việt Nam", "lat": 11.9404, "lon": 108.4583, "country": "Vietnam"},
    "da nang": {"name": "Đà Nẵng", "formatted_address": "Thành phố Đà Nẵng, Việt Nam", "lat": 16.0544, "lon": 108.2022, "country": "Vietnam"},
    "hoi an": {"name": "Hội An", "formatted_address": "Thành phố Hội An, Quảng Nam, Việt Nam", "lat": 15.8801, "lon": 108.3380, "country": "Vietnam"},
    "nha trang": {"name": "Nha Trang", "formatted_address": "Thành phố Nha Trang, Khánh Hòa, Việt Nam", "lat": 12.2388, "lon": 109.1967, "country": "Vietnam"},
    "hue": {"name": "Huế", "formatted_address": "Thành phố Huế, Thừa Thiên Huế, Việt Nam", "lat": 16.4637, "lon": 107.5909, "country": "Vietnam"},
    "quy nhon": {"name": "Quy Nhơn", "formatted_address": "Thành phố Quy Nhơn, Bình Định, Việt Nam", "lat": 13.7829, "lon": 109.2197, "country": "Vietnam"},
    "ha noi": {"name": "Hà Nội", "formatted_address": "Thủ đô Hà Nội, Việt Nam", "lat": 21.0285, "lon": 105.8542, "country": "Vietnam"},
    "hanoi": {"name": "Hà Nội", "formatted_address": "Thủ đô Hà Nội, Việt Nam", "lat": 21.0285, "lon": 105.8542, "country": "Vietnam"},
    "ho chi minh city": {"name": "TP. Hồ Chí Minh", "formatted_address": "Thành phố Hồ Chí Minh, Việt Nam", "lat": 10.7769, "lon": 106.7009, "country": "Vietnam"},
    "sa pa": {"name": "Sa Pa", "formatted_address": "Thị xã Sa Pa, Lào Cai, Việt Nam", "lat": 22.3364, "lon": 103.8438, "country": "Vietnam"},
    "sapa": {"name": "Sa Pa", "formatted_address": "Thị xã Sa Pa, Lào Cai, Việt Nam", "lat": 22.3364, "lon": 103.8438, "country": "Vietnam"},
    "ha long": {"name": "Hạ Long", "formatted_address": "Thành phố Hạ Long, Quảng Ninh, Việt Nam", "lat": 20.9599, "lon": 107.0425, "country": "Vietnam"},
    "ninh binh": {"name": "Ninh Bình", "formatted_address": "Thành phố Ninh Bình, Việt Nam", "lat": 20.2506, "lon": 105.9745, "country": "Vietnam"},
    "vung tau": {"name": "Vũng Tàu", "formatted_address": "Thành phố Vũng Tàu, Bà Rịa - Vũng Tàu, Việt Nam", "lat": 10.3460, "lon": 107.0843, "country": "Vietnam"},
    "can tho": {"name": "Cần Thơ", "formatted_address": "Thành phố Cần Thơ, Việt Nam", "lat": 10.0452, "lon": 105.7469, "country": "Vietnam"},
    "mui ne": {"name": "Mũi Né", "formatted_address": "Mũi Né, Phan Thiết, Bình Thuận, Việt Nam", "lat": 10.9333, "lon": 108.2833, "country": "Vietnam"},
    "liverpool": {"name": "Liverpool", "formatted_address": "Liverpool, Merseyside, United Kingdom", "lat": 53.4084, "lon": -2.9916, "country": "United Kingdom"},
    "london": {"name": "London", "formatted_address": "London, United Kingdom", "lat": 51.5074, "lon": -0.1278, "country": "United Kingdom"},
    "new york": {"name": "New York", "formatted_address": "New York, NY, United States", "lat": 40.7128, "lon": -74.0060, "country": "United States"},
    "tokyo": {"name": "Tokyo", "formatted_address": "Tokyo, Japan", "lat": 35.6762, "lon": 139.6503, "country": "Japan"},
    "kyoto": {"name": "Kyoto", "formatted_address": "Kyoto, Japan", "lat": 35.0116, "lon": 135.7681, "country": "Japan"},
    "osaka": {"name": "Osaka", "formatted_address": "Osaka, Japan", "lat": 34.6937, "lon": 135.5023, "country": "Japan"},
    "seoul": {"name": "Seoul", "formatted_address": "Seoul, South Korea", "lat": 37.5665, "lon": 126.9780, "country": "South Korea"},
    "singapore": {"name": "Singapore", "formatted_address": "Singapore", "lat": 1.3521, "lon": 103.8198, "country": "Singapore"},
    "bangkok": {"name": "Bangkok", "formatted_address": "Bangkok, Thailand", "country": "Thailand", "lat": 13.7563, "lon": 100.5018},
    "paris": {"name": "Paris", "formatted_address": "Paris, France", "lat": 48.8566, "lon": 2.3522, "country": "France"},
    "rome": {"name": "Rome", "formatted_address": "Rome, Italy", "lat": 41.9028, "lon": 12.4964, "country": "Italy"},
    "barcelona": {"name": "Barcelona", "formatted_address": "Barcelona, Spain", "lat": 41.3874, "lon": 2.1686, "country": "Spain"},
    "sydney": {"name": "Sydney", "formatted_address": "Sydney NSW, Australia", "lat": -33.8688, "lon": 151.2093, "country": "Australia"},
}


class MapsService:
    def __init__(self):
        self.google_api_key = os.getenv("GOOGLE_MAPS_API_KEY", "").strip()
        self._geocode_cache: Dict[str, Dict[str, Any]] = {}
        self._route_cache: Dict[str, Dict[str, Any]] = {}
        self._osm_places_cache: Dict[str, List[Dict[str, Any]]] = {}

    def geocode_location(self, query: str) -> Optional[Dict[str, Any]]:
        """Geocode any city, town, island, or address worldwide."""
        key = normalize_geo_text(query)
        if not key:
            return None

        if key in KNOWN_GEO_COORDS:
            return dict(KNOWN_GEO_COORDS[key], source="Verified Geo Registry")

        if key in self._geocode_cache:
            return self._geocode_cache[key]

        if self.google_api_key:
            try:
                resp = requests.get(
                    "https://maps.googleapis.com/maps/api/geocode/json",
                    params={"address": query, "key": self.google_api_key, "language": "vi"},
                    timeout=3.5,
                )
                if resp.status_code == 200:
                    results = resp.json().get("results", [])
                    if results:
                        loc = results[0]["geometry"]["location"]
                        res = {
                            "name": query,
                            "formatted_address": results[0].get("formatted_address", query),
                            "lat": float(loc["lat"]),
                            "lon": float(loc["lng"]),
                            "country": "",
                            "source": "Google Geocoding API",
                        }
                        self._geocode_cache[key] = res
                        return res
            except Exception:
                pass

        try:
            resp = requests.get(
                "https://nominatim.openstreetmap.org/search",
                params={"q": query, "format": "json", "limit": 1, "addressdetails": 1},
                headers={"User-Agent": "AntigravityTravelAgent/3.0"},
                timeout=3.5,
            )
            if resp.status_code == 200:
                items = resp.json()
                if items:
                    top = items[0]
                    res = {
                        "name": query,
                        "formatted_address": top.get("display_name", query),
                        "lat": float(top["lat"]),
                        "lon": float(top["lon"]),
                        "country": top.get("address", {}).get("country", ""),
                        "source": "OpenStreetMap Nominatim",
                    }
                    self._geocode_cache[key] = res
                    return res
        except Exception:
            pass

        return None

    def search_osm_places(
        self,
        city_name: str,
        lat: float,
        lon: float,
        category: str = "attractions",
        limit: int = 8,
    ) -> List[Dict[str, Any]]:
        """Query real tourist attractions or restaurants near (lat, lon) via OpenStreetMap Overpass API."""
        cache_key = f"osm_{normalize_geo_text(city_name)}_{category}"
        if cache_key in self._osm_places_cache:
            return self._osm_places_cache[cache_key]

        try:
            if category == "restaurants":
                filter_expr = 'node["amenity"~"restaurant|cafe|seafood"](around:8000,{lat},{lon});'
            else:
                filter_expr = 'node["tourism"~"attraction|museum|viewpoint"](around:10000,{lat},{lon});node["historic"](around:10000,{lat},{lon});'
            query_body = f"[out:json][timeout:4];({filter_expr.format(lat=lat, lon=lon)});out body {limit * 2};"

            resp = requests.post(
                "https://overpass-api.de/api/interpreter",
                data={"data": query_body},
                headers={"User-Agent": "AntigravityTravelAgent/3.0"},
                timeout=3.5,
            )
            if resp.status_code != 200:
                return []

            elements = resp.json().get("elements", [])
            places_out = []
            seen_names = set()
            for idx, el in enumerate(elements):
                tags = el.get("tags", {})
                name = tags.get("name") or tags.get("name:vi") or tags.get("name:en")
                if not name or name.lower() in seen_names:
                    continue
                seen_names.add(name.lower())
                elat = float(el.get("lat", lat))
                elon = float(el.get("lon", lon))
                street = tags.get("addr:street", "")
                houseno = tags.get("addr:housenumber", "")
                addr = f"{houseno} {street}".strip()
                full_addr = f"{addr}, {city_name}".strip(", ") if addr else f"Khu vực trung tâm, {city_name}"
                places_out.append(
                    {
                        "id": f"OSM-{el.get('id', idx)}",
                        "name": name,
                        "category": "restaurant" if category == "restaurants" else "attraction",
                        "address": full_addr,
                        "lat": elat,
                        "lon": elon,
                        "rating": 4.6,
                        "duration_hours": 1.5 if category == "restaurants" else 2.0,
                        "price_vnd": 350_000 if category == "restaurants" else 150_000,
                        "avg_price_vnd": 350_000,
                        "opening_hours": tags.get("opening_hours", "08:00 - 21:00"),
                        "cuisine": tags.get("cuisine", f"Ẩm thực đặc sản {city_name}"),
                        "description": f"Địa điểm thực tế tại {city_name} (OpenStreetMap).",
                        "google_maps_url": f"https://www.google.com/maps/search/?api=1&query={elat},{elon}",
                        "provider": "OpenStreetMap Overpass",
                    }
                )
                if len(places_out) >= limit:
                    break
            if places_out:
                self._osm_places_cache[cache_key] = places_out
            return places_out
        except Exception:
            return []

    def search_google_places(
        self,
        text_query: str,
        lat: Optional[float] = None,
        lon: Optional[float] = None,
        category: str = "attractions",
        limit: int = 8,
    ) -> List[Dict[str, Any]]:
        """Search real places using Google Places API (New) when GOOGLE_MAPS_API_KEY is configured."""
        if not self.google_api_key:
            return []

        try:
            url = "https://places.googleapis.com/v1/places:searchText"
            headers = {
                "Content-Type": "application/json",
                "X-Goog-Api-Key": self.google_api_key,
                "X-Goog-FieldMask": (
                    "places.id,places.displayName,places.formattedAddress,"
                    "places.location,places.rating,places.userRatingCount,"
                    "places.regularOpeningHours,places.priceLevel,places.editorialSummary"
                ),
            }
            payload: Dict[str, Any] = {
                "textQuery": text_query,
                "languageCode": "vi",
                "maxResultCount": limit,
            }
            if lat is not None and lon is not None:
                payload["locationBias"] = {
                    "circle": {
                        "center": {"latitude": lat, "longitude": lon},
                        "radius": 15000.0,
                    }
                }

            resp = requests.post(url, json=payload, headers=headers, timeout=4.5)
            if resp.status_code != 200:
                return []

            places_out = []
            for idx, p in enumerate(resp.json().get("places", [])):
                loc = p.get("location", {})
                disp = p.get("displayName", {}).get("text", "Địa điểm")
                addr = p.get("formattedAddress", "")
                hours_list = p.get("regularOpeningHours", {}).get("weekdayDescriptions", [])
                opening = hours_list[0] if hours_list else "09:00 - 21:00"
                summary = p.get("editorialSummary", {}).get(
                    "text", f"Địa điểm nổi bật được đề xuất tại {text_query}."
                )

                places_out.append(
                    {
                        "id": p.get("id", f"GPL-{idx}"),
                        "name": disp,
                        "category": "restaurant" if category == "restaurants" else "attraction",
                        "address": addr,
                        "lat": float(loc.get("latitude", lat or 0.0)),
                        "lon": float(loc.get("longitude", lon or 0.0)),
                        "rating": float(p.get("rating", 4.6)),
                        "review_count": int(p.get("userRatingCount", 120)),
                        "duration_hours": 1.5 if category == "restaurants" else 2.0,
                        "price_vnd": 450_000 if category == "restaurants" else 300_000,
                        "avg_price_vnd": 450_000,
                        "opening_hours": opening,
                        "description": summary,
                        "google_maps_url": f"https://www.google.com/maps/search/?api=1&query={loc.get('latitude')},{loc.get('longitude')}&query_place_id={p.get('id','')}",
                        "provider": "Google Places API (New)",
                    }
                )
            return places_out
        except Exception:
            return []

    def compute_route_between_points(
        self,
        waypoints: List[Tuple[float, float]],
        mode: str = "walking",
    ) -> Dict[str, Any]:
        """Compute road/walking route polyline, distance_km, and duration_minutes."""
        if len(waypoints) < 2:
            return {
                "distance_km": 0.0,
                "duration_minutes": 0,
                "polyline_coords": [
                    {"latitude": lat, "longitude": lon} for lat, lon in waypoints
                ],
                "google_maps_directions_url": "",
                "source": "Single Point",
            }

        cache_key = f"{mode}_" + "_".join(f"{round(a,4)},{round(b,4)}" for a, b in waypoints)
        if cache_key in self._route_cache:
            return self._route_cache[cache_key]

        origin = waypoints[0]
        dest = waypoints[-1]
        mids = waypoints[1:-1]
        g_travel_mode = "walking" if mode == "walking" else "driving"
        wp_param = "|".join(f"{lat},{lon}" for lat, lon in mids)
        gmaps_url = (
            f"https://www.google.com/maps/dir/?api=1"
            f"&origin={origin[0]},{origin[1]}"
            f"&destination={dest[0]},{dest[1]}"
            f"&travelmode={g_travel_mode}"
        )
        if wp_param:
            gmaps_url += f"&waypoints={wp_param}"

        if self.google_api_key:
            try:
                params = {
                    "origin": f"{origin[0]},{origin[1]}",
                    "destination": f"{dest[0]},{dest[1]}",
                    "mode": g_travel_mode,
                    "key": self.google_api_key,
                }
                if mids:
                    params["waypoints"] = wp_param
                resp = requests.get(
                    "https://maps.googleapis.com/maps/api/directions/json",
                    params=params,
                    timeout=4.0,
                )
                if resp.status_code == 200 and resp.json().get("routes"):
                    route = resp.json()["routes"][0]
                    total_m = sum(leg["distance"]["value"] for leg in route["legs"])
                    total_s = sum(leg["duration"]["value"] for leg in route["legs"])
                    encoded = route.get("overview_polyline", {}).get("points", "")
                    coords = (
                        self._decode_polyline(encoded)
                        if encoded
                        else [{"latitude": lat, "longitude": lon} for lat, lon in waypoints]
                    )
                    res = {
                        "distance_km": round(total_m / 1000.0, 2),
                        "duration_minutes": max(1, round(total_s / 60.0)),
                        "polyline_coords": coords,
                        "google_maps_directions_url": gmaps_url,
                        "source": "Google Maps Directions API",
                    }
                    self._route_cache[cache_key] = res
                    return res
            except Exception:
                pass

        try:
            osrm_profile = "foot" if mode == "walking" else "driving"
            coords_str = ";".join(f"{lon},{lat}" for lat, lon in waypoints)
            resp = requests.get(
                f"https://router.project-osrm.org/route/v1/{osrm_profile}/{coords_str}",
                params={"overview": "full", "geometries": "geojson"},
                timeout=3.5,
            )
            if resp.status_code == 200 and resp.json().get("routes"):
                r = resp.json()["routes"][0]
                geom_coords = r["geometry"]["coordinates"]
                polyline_coords = [
                    {"latitude": float(c[1]), "longitude": float(c[0])} for c in geom_coords
                ]
                res = {
                    "distance_km": round(r["distance"] / 1000.0, 2),
                    "duration_minutes": max(1, round(r["duration"] / 60.0)),
                    "polyline_coords": polyline_coords,
                    "google_maps_directions_url": gmaps_url,
                    "source": "OSRM OpenStreetMap Routing",
                }
                self._route_cache[cache_key] = res
                return res
        except Exception:
            pass

        total_km = 0.0
        for i in range(len(waypoints) - 1):
            total_km += calculate_haversine_distance(
                waypoints[i][0],
                waypoints[i][1],
                waypoints[i + 1][0],
                waypoints[i + 1][1],
            )
        speed_kmh = 4.5 if mode == "walking" else 28.0
        res = {
            "distance_km": round(total_km, 2),
            "duration_minutes": max(5, round((total_km / speed_kmh) * 60)),
            "polyline_coords": [{"latitude": lat, "longitude": lon} for lat, lon in waypoints],
            "google_maps_directions_url": gmaps_url,
            "source": "Haversine GPS Estimate",
        }
        self._route_cache[cache_key] = res
        return res

    @staticmethod
    def _decode_polyline(polyline_str: str) -> List[Dict[str, float]]:
        index, lat, lng = 0, 0, 0
        coordinates = []
        changes = {"latitude": 0, "longitude": 0}
        while index < len(polyline_str):
            for unit in ("latitude", "longitude"):
                shift, result = 0, 0
                while True:
                    byte = ord(polyline_str[index]) - 63
                    index += 1
                    result |= (byte & 0x1F) << shift
                    shift += 5
                    if not byte >= 0x20:
                        break
                changes[unit] = ~(result >> 1) if (result & 1) else (result >> 1)
            lat += changes["latitude"]
            lng += changes["longitude"]
            coordinates.append({"latitude": lat / 1e5, "longitude": lng / 1e5})
        return coordinates


maps_service = MapsService()
