"""Global Airport & City Database with Real Geocoordinates and IATA codes."""
import math
from typing import Dict, Any, Optional, Tuple

# Comprehensive global airport registry
AIRPORTS: Dict[str, Dict[str, Any]] = {
    # Vietnam
    "HAN": {"iata": "HAN", "name": "Noi Bai International Airport", "city": "Hanoi", "country": "Vietnam", "country_code": "VN", "lat": 21.2212, "lon": 105.8072},
    "SGN": {"iata": "SGN", "name": "Tan Son Nhat International Airport", "city": "Ho Chi Minh City", "country": "Vietnam", "country_code": "VN", "lat": 10.8188, "lon": 106.6519},
    "DAD": {"iata": "DAD", "name": "Da Nang International Airport", "city": "Da Nang", "country": "Vietnam", "country_code": "VN", "lat": 16.0439, "lon": 108.1994},
    "CXR": {"iata": "CXR", "name": "Cam Ranh International Airport", "city": "Nha Trang", "country": "Vietnam", "country_code": "VN", "lat": 11.9981, "lon": 109.2194},
    "PQC": {"iata": "PQC", "name": "Phu Quoc International Airport", "city": "Phu Quoc", "country": "Vietnam", "country_code": "VN", "lat": 10.1698, "lon": 103.9931},

    # United Kingdom
    "LPL": {"iata": "LPL", "name": "Liverpool John Lennon Airport", "city": "Liverpool", "country": "United Kingdom", "country_code": "GB", "lat": 53.3336, "lon": -2.8497},
    "MAN": {"iata": "MAN", "name": "Manchester Airport", "city": "Manchester", "country": "United Kingdom", "country_code": "GB", "lat": 53.3537, "lon": -2.2750},
    "LHR": {"iata": "LHR", "name": "London Heathrow Airport", "city": "London", "country": "United Kingdom", "country_code": "GB", "lat": 51.4700, "lon": -0.4543},
    "LGW": {"iata": "LGW", "name": "London Gatwick Airport", "city": "London", "country": "United Kingdom", "country_code": "GB", "lat": 51.1537, "lon": -0.1821},
    "EDI": {"iata": "EDI", "name": "Edinburgh Airport", "city": "Edinburgh", "country": "United Kingdom", "country_code": "GB", "lat": 55.9508, "lon": -3.3615},

    # United States
    "JFK": {"iata": "JFK", "name": "John F. Kennedy International Airport", "city": "New York", "country": "United States", "country_code": "US", "lat": 40.6413, "lon": -73.7781},
    "EWR": {"iata": "EWR", "name": "Newark Liberty International Airport", "city": "New York", "country": "United States", "country_code": "US", "lat": 40.6895, "lon": -74.1745},
    "LAX": {"iata": "LAX", "name": "Los Angeles International Airport", "city": "Los Angeles", "country": "United States", "country_code": "US", "lat": 33.9416, "lon": -118.4085},
    "SFO": {"iata": "SFO", "name": "San Francisco International Airport", "city": "San Francisco", "country": "United States", "country_code": "US", "lat": 37.6213, "lon": -122.3790},
    "ORD": {"iata": "ORD", "name": "O'Hare International Airport", "city": "Chicago", "country": "United States", "country_code": "US", "lat": 41.9742, "lon": -87.9073},

    # France
    "CDG": {"iata": "CDG", "name": "Paris Charles de Gaulle Airport", "city": "Paris", "country": "France", "country_code": "FR", "lat": 49.0097, "lon": 2.5479},
    "ORY": {"iata": "ORY", "name": "Paris Orly Airport", "city": "Paris", "country": "France", "country_code": "FR", "lat": 48.7262, "lon": 2.3652},
    "NCE": {"iata": "NCE", "name": "Nice Côte d'Azur Airport", "city": "Nice", "country": "France", "country_code": "FR", "lat": 43.6584, "lon": 7.2159},

    # Japan
    "NRT": {"iata": "NRT", "name": "Narita International Airport", "city": "Tokyo", "country": "Japan", "country_code": "JP", "lat": 35.7720, "lon": 140.3929},
    "HND": {"iata": "HND", "name": "Tokyo Haneda Airport", "city": "Tokyo", "country": "Japan", "country_code": "JP", "lat": 35.5494, "lon": 139.7798},
    "KIX": {"iata": "KIX", "name": "Kansai International Airport", "city": "Osaka", "country": "Japan", "country_code": "JP", "lat": 34.4320, "lon": 135.2304},

    # South Korea
    "ICN": {"iata": "ICN", "name": "Incheon International Airport", "city": "Seoul", "country": "South Korea", "country_code": "KR", "lat": 37.4602, "lon": 126.4407},

    # Singapore
    "SIN": {"iata": "SIN", "name": "Singapore Changi Airport", "city": "Singapore", "country": "Singapore", "country_code": "SG", "lat": 1.3644, "lon": 103.9915},

    # Thailand
    "BKK": {"iata": "BKK", "name": "Suvarnabhumi Airport", "city": "Bangkok", "country": "Thailand", "country_code": "TH", "lat": 13.6900, "lon": 100.7501},

    # Transit Hubs
    "DXB": {"iata": "DXB", "name": "Dubai International Airport", "city": "Dubai", "country": "United Arab Emirates", "country_code": "AE", "lat": 25.2532, "lon": 55.3657},
    "DOH": {"iata": "DOH", "name": "Hamad International Airport", "city": "Doha", "country": "Qatar", "country_code": "QA", "lat": 25.2731, "lon": 51.6081},
    "IST": {"iata": "IST", "name": "Istanbul Airport", "city": "Istanbul", "country": "Turkey", "country_code": "TR", "lat": 41.2753, "lon": 28.7519},
    "FRA": {"iata": "FRA", "name": "Frankfurt Airport", "city": "Frankfurt", "country": "Germany", "country_code": "DE", "lat": 50.0379, "lon": 8.5622},

    # Australia
    "SYD": {"iata": "SYD", "name": "Sydney Kingsford Smith Airport", "city": "Sydney", "country": "Australia", "country_code": "AU", "lat": -33.9399, "lon": 151.1753},
    "MEL": {"iata": "MEL", "name": "Melbourne Airport", "city": "Melbourne", "country": "Australia", "country_code": "AU", "lat": -37.6690, "lon": 144.8410},

    # Italy
    "FCO": {"iata": "FCO", "name": "Leonardo da Vinci–Fiumicino Airport", "city": "Rome", "country": "Italy", "country_code": "IT", "lat": 41.8003, "lon": 12.2389},

    # Spain
    "MAD": {"iata": "MAD", "name": "Adolfo Suárez Madrid–Barajas Airport", "city": "Madrid", "country": "Spain", "country_code": "ES", "lat": 40.4839, "lon": -3.5680},
    "BCN": {"iata": "BCN", "name": "Josep Tarradellas Barcelona-El Prat", "city": "Barcelona", "country": "Spain", "country_code": "ES", "lat": 41.2974, "lon": 2.0833},
}

# City name aliases (Vietnamese & English) mapped to primary IATA code
CITY_TO_AIRPORT: Dict[str, str] = {
    # Vietnam
    "hà nội": "HAN", "ha noi": "HAN", "hanoi": "HAN", "han": "HAN",
    "hồ chí minh": "SGN", "tp hcm": "SGN", "tp.hcm": "SGN", "tphcm": "SGN", "hcm": "SGN", 
    "sài gòn": "SGN", "sai gon": "SGN", "saigon": "SGN", "ho chi minh": "SGN", "sgn": "SGN",
    "đà nẵng": "DAD", "da nang": "DAD", "danang": "DAD", "dad": "DAD",
    "nha trang": "CXR", "phú quốc": "PQC", "phu quoc": "PQC",

    # UK
    "liverpool": "LPL", "lpl": "LPL",
    "manchester": "MAN",
    "london": "LHR", "luân đôn": "LHR", "luan don": "LHR", "greater london": "LHR",
    "edinburgh": "EDI",

    # USA
    "new york": "JFK", "new york city": "JFK", "nyc": "JFK", "jfk": "JFK",
    "los angeles": "LAX", "san francisco": "SFO", "chicago": "ORD",

    # France
    "paris": "CDG", "pari": "CDG", "nice": "NCE",

    # Japan
    "tokyo": "NRT", "đông kinh": "NRT", "osaka": "KIX", "kyoto": "KIX",

    # South Korea
    "seoul": "ICN", "xơ-un": "ICN", "busan": "ICN",

    # Singapore & Thailand
    "singapore": "SIN", "sing": "SIN",
    "bangkok": "BKK", "băng cốc": "BKK",

    # Australia
    "sydney": "SYD", "melbourne": "MEL",

    # Italy & Spain
    "rome": "FCO", "roma": "FCO",
    "madrid": "MAD", "barcelona": "BCN",
}

def resolve_airport(city_or_iata: str, default: str = "HAN") -> Dict[str, Any]:
    """Resolve city name or IATA code to accurate airport info."""
    clean = city_or_iata.strip().lower()
    iata = clean.upper()
    
    if iata in AIRPORTS:
        return AIRPORTS[iata]
    
    if clean in CITY_TO_AIRPORT:
        return AIRPORTS[CITY_TO_AIRPORT[clean]]
    
    for key, code in CITY_TO_AIRPORT.items():
        if key in clean or clean in key:
            return AIRPORTS[code]
            
    # Fallback to default
    return AIRPORTS.get(default, AIRPORTS["HAN"])

def calculate_haversine_distance(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """Calculate Great-Circle distance in kilometers between two points."""
    R = 6371.0 # Earth's radius in km
    phi1 = math.radians(lat1)
    phi2 = math.radians(lat2)
    delta_phi = math.radians(lat2 - lat1)
    delta_lambda = math.radians(lon2 - lon1)

    a = math.sin(delta_phi / 2.0)**2 + math.cos(phi1) * math.cos(phi2) * math.sin(delta_lambda / 2.0)**2
    c = 2.0 * math.atan2(math.sqrt(a), math.sqrt(1.0 - a))
    return R * c

def calculate_flight_time_hours(distance_km: float) -> Tuple[float, int, Optional[str]]:
    """
    Calculate realistic commercial flight duration and stops based on distance.
    Returns: (total_hours, stops, transit_hub)
    """
    CRUISE_SPEED = 850.0 # km/h
    TAKEOFF_LANDING_BUFFER = 0.75 # 45 minutes
    
    pure_air_time = (distance_km / CRUISE_SPEED) + TAKEOFF_LANDING_BUFFER
    
    if distance_km < 3500:
        # Direct flight (short/medium haul, e.g. Hanoi - Tokyo, Hanoi - Singapore)
        return (round(pure_air_time, 1), 0, None)
    elif distance_km < 7000:
        # Long haul direct or 1 stop (e.g. Hanoi - Dubai)
        return (round(pure_air_time, 1), 0, None)
    else:
        # Ultra long haul (>7000 km, e.g. Vietnam to UK ~9,500km, Vietnam to US ~13,500km)
        # Needs 1 transit stop (e.g. Doha, Dubai, Tokyo, Frankfurt) with 3.5 to 5 hours layover!
        layover_hours = 4.0
        transit_hub = "DOH" if distance_km < 11000 else "ICN"
        total_time = pure_air_time + layover_hours
        return (round(total_time, 1), 1, transit_hub)
