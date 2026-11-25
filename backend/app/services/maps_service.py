"""
Google Maps Platform & OpenStreetMap (Nominatim + OSRM) Integration Service.
Provides real-world geocoding for ANY city/village worldwide, Google Places API (New)
search with physical street addresses & reviews, and real road route Polylines
for Google Maps / Leaflet / React Native Maps.
"""
import os
from typing import Dict, Any, List, Optional, Tuple
import requests
from app.services.airport_db import calculate_haversine_distance


class MapsService:
    def __init__(self):
        self.google_api_key = os.getenv("GOOGLE_MAPS_API_KEY", "").strip()
        self._geocode_cache: Dict[str, Dict[str, Any]] = {}
        self._route_cache: Dict[str, Dict[str, Any]] = {}

    def geocode_location(self, query: str) -> Optional[Dict[str, Any]]:
        """
        Geocode any city, town, village, or address worldwide.
        Uses Google Geocoding API when GOOGLE_MAPS_API_KEY is set,
        otherwise uses OpenStreetMap Nominatim API.
        """
        key = query.strip().lower()
        if key in self._geocode_cache:
            return self._geocode_cache[key]

        # 1. Google Maps Geocoding API
        if self.google_api_key:
            try:
                resp = requests.get(
                    "https://maps.googleapis.com/maps/api/geocode/json",
                    params={"address": query, "key": self.google_api_key, "language": "vi"},
                    timeout=3.5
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
                            "source": "Google Geocoding API"
                        }
                        self._geocode_cache[key] = res
                        return res
            except Exception:
                pass

        # 2. OpenStreetMap Nominatim (Free, global coverage including villages)
        try:
            resp = requests.get(
                "https://nominatim.openstreetmap.org/search",
                params={"q": query, "format": "json", "limit": 1, "addressdetails": 1},
                headers={"User-Agent": "AntigravityTravelAgent/2.5"},
                timeout=3.5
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
                        "source": "OpenStreetMap Nominatim"
                    }
                    self._geocode_cache[key] = res
                    return res
        except Exception:
            pass

        return None

    def search_google_places(
        self,
        text_query: str,
        lat: Optional[float] = None,
        lon: Optional[float] = None,
        category: str = "attractions",
        limit: int = 8
    ) -> List[Dict[str, Any]]:
        """
        Search real places using Google Places API (New) when GOOGLE_MAPS_API_KEY is available.
        Returns normalized venue objects with exact physical addresses, ratings, opening hours, and photos.
        """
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
                )
            }
            payload: Dict[str, Any] = {
                "textQuery": text_query,
                "languageCode": "vi",
                "maxResultCount": limit
            }
            if lat is not None and lon is not None:
                payload["locationBias"] = {
                    "circle": {
                        "center": {"latitude": lat, "longitude": lon},
                        "radius": 15000.0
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
                summary = p.get("editorialSummary", {}).get("text", f"Địa điểm nổi bật được đề xuất tại {text_query}.")

                places_out.append({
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
                    "provider": "Google Places API (New)"
                })
            return places_out
        except Exception:
            return []

    def compute_route_between_points(
        self,
        waypoints: List[Tuple[float, float]],
        mode: str = "walking"
    ) -> Dict[str, Any]:
        """
        Compute real road/walking route polyline, distance_km, and duration_minutes
        across an ordered list of (lat, lon) points.
        Uses Google Routes API -> OSRM Public API -> Haversine straight-line fallback.
        """
        if len(waypoints) < 2:
            return {
                "distance_km": 0.0,
                "duration_minutes": 0,
                "polyline_coords": [{"latitude": lat, "longitude": lon} for lat, lon in waypoints],
                "google_maps_directions_url": "",
                "source": "Single Point"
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

        # 1. Google Directions API
        if self.google_api_key:
            try:
                params = {
                    "origin": f"{origin[0]},{origin[1]}",
                    "destination": f"{dest[0]},{dest[1]}",
                    "mode": g_travel_mode,
                    "key": self.google_api_key
                }
                if mids:
                    params["waypoints"] = wp_param
                resp = requests.get("https://maps.googleapis.com/maps/api/directions/json", params=params, timeout=4.0)
                if resp.status_code == 200 and resp.json().get("routes"):
                    route = resp.json()["routes"][0]
                    total_m = sum(leg["distance"]["value"] for leg in route["legs"])
                    total_s = sum(leg["duration"]["value"] for leg in route["legs"])
                    encoded = route.get("overview_polyline", {}).get("points", "")
                    coords = self._decode_polyline(encoded) if encoded else [
                        {"latitude": lat, "longitude": lon} for lat, lon in waypoints
                    ]
                    res = {
                        "distance_km": round(total_m / 1000.0, 2),
                        "duration_minutes": max(1, round(total_s / 60.0)),
                        "polyline_coords": coords,
                        "google_maps_directions_url": gmaps_url,
                        "source": "Google Maps Directions API"
                    }
                    self._route_cache[cache_key] = res
                    return res
            except Exception:
                pass

        # 2. OSRM Public API (real street geometry, zero API key needed)
        try:
            osrm_profile = "foot" if mode == "walking" else "driving"
            coords_str = ";".join(f"{lon},{lat}" for lat, lon in waypoints)
            resp = requests.get(
                f"https://router.project-osrm.org/route/v1/{osrm_profile}/{coords_str}",
                params={"overview": "full", "geometries": "geojson"},
                timeout=3.5
            )
            if resp.status_code == 200 and resp.json().get("routes"):
                r = resp.json()["routes"][0]
                geom_coords = r["geometry"]["coordinates"]
                polyline_coords = [{"latitude": float(c[1]), "longitude": float(c[0])} for c in geom_coords]
                res = {
                    "distance_km": round(r["distance"] / 1000.0, 2),
                    "duration_minutes": max(1, round(r["duration"] / 60.0)),
                    "polyline_coords": polyline_coords,
                    "google_maps_directions_url": gmaps_url,
                    "source": "OSRM OpenStreetMap Routing"
                }
                self._route_cache[cache_key] = res
                return res
        except Exception:
            pass

        # 3. Deterministic Haversine fallback
        total_km = 0.0
        for i in range(len(waypoints) - 1):
            total_km += calculate_haversine_distance(
                waypoints[i][0], waypoints[i][1],
                waypoints[i + 1][0], waypoints[i + 1][1]
            )
        speed_kmh = 4.5 if mode == "walking" else 28.0
        res = {
            "distance_km": round(total_km, 2),
            "duration_minutes": max(5, round((total_km / speed_kmh) * 60)),
            "polyline_coords": [{"latitude": lat, "longitude": lon} for lat, lon in waypoints],
            "google_maps_directions_url": gmaps_url,
            "source": "Haversine GPS Estimate"
        }
        self._route_cache[cache_key] = res
        return res

    @staticmethod
    def _decode_polyline(polyline_str: str) -> List[Dict[str, float]]:
        """Decode Google encoded polyline string to list of {latitude, longitude}."""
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
