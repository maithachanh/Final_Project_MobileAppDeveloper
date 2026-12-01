"""Global Airport & City Database with Real Geocoordinates, Accent-Insensitive Matching, and Nearest-Airport Fallback."""
import math
import re
import unicodedata
from typing import Dict, Any, Optional, Tuple


def normalize_geo_text(text: str) -> str:
    """Normalize Vietnamese/Unicode city names into clean lowercase ASCII for matching."""
    if not text:
        return ""
    replaced = text.replace("đ", "d").replace("Đ", "D")
    nfkd = unicodedata.normalize("NFKD", replaced)
    ascii_only = "".join(ch for ch in nfkd if not unicodedata.combining(ch))
    cleaned = re.sub(r"[^a-z0-9\s]", " ", ascii_only.lower())
    return re.sub(r"\s+", " ", cleaned).strip()


# Comprehensive global airport registry
AIRPORTS: Dict[str, Dict[str, Any]] = {
    # Vietnam (Domestic & International)
    "HAN": {"iata": "HAN", "name": "Noi Bai International Airport", "city": "Hanoi", "country": "Vietnam", "country_code": "VN", "lat": 21.2212, "lon": 105.8072},
    "SGN": {"iata": "SGN", "name": "Tan Son Nhat International Airport", "city": "Ho Chi Minh City", "country": "Vietnam", "country_code": "VN", "lat": 10.8188, "lon": 106.6519},
    "VCS": {"iata": "VCS", "name": "Con Dao Airport (Co Ong)", "city": "Con Dao", "country": "Vietnam", "country_code": "VN", "lat": 8.7318, "lon": 106.6290},
    "PQC": {"iata": "PQC", "name": "Phu Quoc International Airport", "city": "Phu Quoc", "country": "Vietnam", "country_code": "VN", "lat": 10.1698, "lon": 103.9931},
    "DAD": {"iata": "DAD", "name": "Da Nang International Airport", "city": "Da Nang", "country": "Vietnam", "country_code": "VN", "lat": 16.0439, "lon": 108.1994},
    "CXR": {"iata": "CXR", "name": "Cam Ranh International Airport", "city": "Nha Trang", "country": "Vietnam", "country_code": "VN", "lat": 11.9981, "lon": 109.2194},
    "DLI": {"iata": "DLI", "name": "Lien Khuong Airport", "city": "Da Lat", "country": "Vietnam", "country_code": "VN", "lat": 11.7506, "lon": 108.3736},
    "HUI": {"iata": "HUI", "name": "Phu Bai International Airport", "city": "Hue", "country": "Vietnam", "country_code": "VN", "lat": 16.4015, "lon": 107.7026},
    "UIH": {"iata": "UIH", "name": "Phu Cat Airport", "city": "Quy Nhon", "country": "Vietnam", "country_code": "VN", "lat": 13.9550, "lon": 109.0422},
    "VCA": {"iata": "VCA", "name": "Can Tho International Airport", "city": "Can Tho", "country": "Vietnam", "country_code": "VN", "lat": 10.0851, "lon": 105.7119},
    "HPH": {"iata": "HPH", "name": "Cat Bi International Airport", "city": "Hai Phong", "country": "Vietnam", "country_code": "VN", "lat": 20.8194, "lon": 106.7250},
    "VDO": {"iata": "VDO", "name": "Van Don International Airport", "city": "Ha Long", "country": "Vietnam", "country_code": "VN", "lat": 21.1178, "lon": 107.4142},
    "VII": {"iata": "VII", "name": "Vinh International Airport", "city": "Vinh", "country": "Vietnam", "country_code": "VN", "lat": 18.7376, "lon": 105.6708},
    "THD": {"iata": "THD", "name": "Tho Xuan Airport", "city": "Thanh Hoa", "country": "Vietnam", "country_code": "VN", "lat": 19.9017, "lon": 105.4678},
    "VDH": {"iata": "VDH", "name": "Dong Hoi Airport", "city": "Dong Hoi", "country": "Vietnam", "country_code": "VN", "lat": 17.5150, "lon": 106.5906},
    "PXU": {"iata": "PXU", "name": "Pleiku Airport", "city": "Pleiku", "country": "Vietnam", "country_code": "VN", "lat": 14.0045, "lon": 108.0172},
    "BMV": {"iata": "BMV", "name": "Buon Ma Thuot Airport", "city": "Buon Ma Thuot", "country": "Vietnam", "country_code": "VN", "lat": 12.6683, "lon": 108.1203},
    "TBB": {"iata": "TBB", "name": "Tuy Hoa Airport", "city": "Tuy Hoa", "country": "Vietnam", "country_code": "VN", "lat": 13.0496, "lon": 109.3337},
    "CAH": {"iata": "CAH", "name": "Ca Mau Airport", "city": "Ca Mau", "country": "Vietnam", "country_code": "VN", "lat": 9.1756, "lon": 105.1794},
    "VKG": {"iata": "VKG", "name": "Rach Gia Airport", "city": "Rach Gia", "country": "Vietnam", "country_code": "VN", "lat": 9.9597, "lon": 105.1339},
    "DIN": {"iata": "DIN", "name": "Dien Bien Phu Airport", "city": "Dien Bien Phu", "country": "Vietnam", "country_code": "VN", "lat": 21.3975, "lon": 103.0080},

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

    # Europe
    "CDG": {"iata": "CDG", "name": "Paris Charles de Gaulle Airport", "city": "Paris", "country": "France", "country_code": "FR", "lat": 49.0097, "lon": 2.5479},
    "ORY": {"iata": "ORY", "name": "Paris Orly Airport", "city": "Paris", "country": "France", "country_code": "FR", "lat": 48.7262, "lon": 2.3652},
    "NCE": {"iata": "NCE", "name": "Nice Côte d'Azur Airport", "city": "Nice", "country": "France", "country_code": "FR", "lat": 43.6584, "lon": 7.2159},
    "FCO": {"iata": "FCO", "name": "Leonardo da Vinci–Fiumicino Airport", "city": "Rome", "country": "Italy", "country_code": "IT", "lat": 41.8003, "lon": 12.2389},
    "MAD": {"iata": "MAD", "name": "Adolfo Suárez Madrid–Barajas Airport", "city": "Madrid", "country": "Spain", "country_code": "ES", "lat": 40.4839, "lon": -3.5680},
    "BCN": {"iata": "BCN", "name": "Josep Tarradellas Barcelona-El Prat", "city": "Barcelona", "country": "Spain", "country_code": "ES", "lat": 41.2974, "lon": 2.0833},
    "AMS": {"iata": "AMS", "name": "Amsterdam Airport Schiphol", "city": "Amsterdam", "country": "Netherlands", "country_code": "NL", "lat": 52.3105, "lon": 4.7683},
    "FRA": {"iata": "FRA", "name": "Frankfurt Airport", "city": "Frankfurt", "country": "Germany", "country_code": "DE", "lat": 50.0379, "lon": 8.5622},
    "ZRH": {"iata": "ZRH", "name": "Zurich Airport", "city": "Zurich", "country": "Switzerland", "country_code": "CH", "lat": 47.4647, "lon": 8.5492},

    # East & Southeast Asia
    "NRT": {"iata": "NRT", "name": "Narita International Airport", "city": "Tokyo", "country": "Japan", "country_code": "JP", "lat": 35.7720, "lon": 140.3929},
    "HND": {"iata": "HND", "name": "Tokyo Haneda Airport", "city": "Tokyo", "country": "Japan", "country_code": "JP", "lat": 35.5494, "lon": 139.7798},
    "KIX": {"iata": "KIX", "name": "Kansai International Airport", "city": "Osaka", "country": "Japan", "country_code": "JP", "lat": 34.4320, "lon": 135.2304},
    "ICN": {"iata": "ICN", "name": "Incheon International Airport", "city": "Seoul", "country": "South Korea", "country_code": "KR", "lat": 37.4602, "lon": 126.4407},
    "PUS": {"iata": "PUS", "name": "Gimhae International Airport", "city": "Busan", "country": "South Korea", "country_code": "KR", "lat": 35.1796, "lon": 128.9382},
    "SIN": {"iata": "SIN", "name": "Singapore Changi Airport", "city": "Singapore", "country": "Singapore", "country_code": "SG", "lat": 1.3644, "lon": 103.9915},
    "BKK": {"iata": "BKK", "name": "Suvarnabhumi Airport", "city": "Bangkok", "country": "Thailand", "country_code": "TH", "lat": 13.6900, "lon": 100.7501},
    "CNX": {"iata": "CNX", "name": "Chiang Mai International Airport", "city": "Chiang Mai", "country": "Thailand", "country_code": "TH", "lat": 18.7668, "lon": 98.9626},
    "HKT": {"iata": "HKT", "name": "Phuket International Airport", "city": "Phuket", "country": "Thailand", "country_code": "TH", "lat": 8.1132, "lon": 98.3169},
    "TPE": {"iata": "TPE", "name": "Taiwan Taoyuan International Airport", "city": "Taipei", "country": "Taiwan", "country_code": "TW", "lat": 25.0777, "lon": 121.2328},
    "HKG": {"iata": "HKG", "name": "Hong Kong International Airport", "city": "Hong Kong", "country": "Hong Kong", "country_code": "HK", "lat": 22.3080, "lon": 113.9185},
    "DPS": {"iata": "DPS", "name": "Ngurah Rai International Airport", "city": "Bali", "country": "Indonesia", "country_code": "ID", "lat": -8.7482, "lon": 115.1672},

    # Transit Hubs
    "DXB": {"iata": "DXB", "name": "Dubai International Airport", "city": "Dubai", "country": "United Arab Emirates", "country_code": "AE", "lat": 25.2532, "lon": 55.3657},
    "DOH": {"iata": "DOH", "name": "Hamad International Airport", "city": "Doha", "country": "Qatar", "country_code": "QA", "lat": 25.2731, "lon": 51.6081},
    "IST": {"iata": "IST", "name": "Istanbul Airport", "city": "Istanbul", "country": "Turkey", "country_code": "TR", "lat": 41.2753, "lon": 28.7519},

    # Australia
    "SYD": {"iata": "SYD", "name": "Sydney Kingsford Smith Airport", "city": "Sydney", "country": "Australia", "country_code": "AU", "lat": -33.9399, "lon": 151.1753},
    "MEL": {"iata": "MEL", "name": "Melbourne Airport", "city": "Melbourne", "country": "Australia", "country_code": "AU", "lat": -37.6690, "lon": 144.8410},
}

# Normalized (lowercase, accentless) city aliases mapped to primary IATA code
CITY_TO_AIRPORT: Dict[str, str] = {
    # Vietnam
    "ha noi": "HAN", "hanoi": "HAN", "han": "HAN", "sa pa": "HAN", "sapa": "HAN", "ninh binh": "HAN", "ha giang": "HAN", "moc chau": "HAN",
    "ho chi minh": "SGN", "ho chi minh city": "SGN", "tp hcm": "SGN", "tphcm": "SGN", "hcm": "SGN",
    "sai gon": "SGN", "saigon": "SGN", "sgn": "SGN", "vung tau": "SGN", "phan thiet": "SGN", "mui ne": "SGN",
    "con dao": "VCS", "dao con dao": "VCS", "con son": "VCS", "co ong": "VCS", "vcs": "VCS",
    "phu quoc": "PQC", "pqc": "PQC",
    "da nang": "DAD", "danang": "DAD", "dad": "DAD", "hoi an": "DAD",
    "nha trang": "CXR", "cam ranh": "CXR", "cxr": "CXR",
    "da lat": "DLI", "dalat": "DLI", "lien khuong": "DLI", "dli": "DLI",
    "hue": "HUI", "thua thien hue": "HUI", "hui": "HUI",
    "quy nhon": "UIH", "binh dinh": "UIH", "uih": "UIH",
    "can tho": "VCA", "vca": "VCA",
    "hai phong": "HPH", "cat bi": "HPH", "hph": "HPH",
    "ha long": "VDO", "vinh ha long": "VDO", "quang ninh": "VDO", "van don": "VDO", "vdo": "VDO",
    "vinh": "VII", "nghe an": "VII", "thanh hoa": "THD", "dong hoi": "VDH", "phong nha": "VDH", "quang binh": "VDH",
    "pleiku": "PXU", "gia lai": "PXU", "buon ma thuot": "BMV", "dak lak": "BMV",
    "tuy hoa": "TBB", "phu yen": "TBB", "ca mau": "CAH", "rach gia": "VKG", "dien bien": "DIN", "dien bien phu": "DIN",

    # UK
    "liverpool": "LPL", "lpl": "LPL",
    "manchester": "MAN", "man": "MAN",
    "london": "LHR", "luan don": "LHR", "greater london": "LHR", "lhr": "LHR",
    "edinburgh": "EDI", "edi": "EDI",

    # USA
    "new york": "JFK", "new york city": "JFK", "nyc": "JFK", "jfk": "JFK",
    "los angeles": "LAX", "san francisco": "SFO", "chicago": "ORD",

    # Europe
    "paris": "CDG", "pari": "CDG", "nice": "NCE",
    "rome": "FCO", "roma": "FCO", "madrid": "MAD", "barcelona": "BCN",
    "amsterdam": "AMS", "frankfurt": "FRA", "zurich": "ZRH",

    # Asia & Oceania
    "tokyo": "NRT", "dong kinh": "NRT", "osaka": "KIX", "kyoto": "KIX",
    "seoul": "ICN", "xo un": "ICN", "busan": "PUS",
    "singapore": "SIN", "bangkok": "BKK", "bang coc": "BKK",
    "chiang mai": "CNX", "phuket": "HKT",
    "taipei": "TPE", "dai bac": "TPE", "hong kong": "HKG", "bali": "DPS",
    "dubai": "DXB", "doha": "DOH", "istanbul": "IST",
    "sydney": "SYD", "melbourne": "MEL",
}


def calculate_haversine_distance(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """Calculate Great-Circle distance in kilometers between two points."""
    R = 6371.0
    phi1 = math.radians(lat1)
    phi2 = math.radians(lat2)
    delta_phi = math.radians(lat2 - lat1)
    delta_lambda = math.radians(lon2 - lon1)

    a = (
        math.sin(delta_phi / 2.0) ** 2
        + math.cos(phi1) * math.cos(phi2) * math.sin(delta_lambda / 2.0) ** 2
    )
    c = 2.0 * math.atan2(math.sqrt(a), math.sqrt(1.0 - a))
    return R * c


def find_nearest_airport(lat: float, lon: float) -> Dict[str, Any]:
    """Return the nearest known airport to the given coordinates."""
    best_apt = AIRPORTS["HAN"]
    best_dist = float("inf")
    for apt in AIRPORTS.values():
        d = calculate_haversine_distance(lat, lon, apt["lat"], apt["lon"])
        if d < best_dist:
            best_dist = d
            best_apt = apt
    return best_apt


def resolve_airport(
    city_or_iata: str,
    default: str = "HAN",
    coords: Optional[Tuple[float, float]] = None,
) -> Dict[str, Any]:
    """
    Resolve city name or IATA code accurately without false substring matches.
    If not in direct registry, uses nearest airport by coordinates when provided.
    """
    raw = (city_or_iata or "").strip()
    iata = raw.upper()
    if len(iata) == 3 and iata in AIRPORTS:
        return AIRPORTS[iata]

    norm = normalize_geo_text(raw)
    if norm in CITY_TO_AIRPORT:
        return AIRPORTS[CITY_TO_AIRPORT[norm]]

    # Word-boundary match from longest alias to shortest so multi-word cities match accurately
    for key in sorted(CITY_TO_AIRPORT.keys(), key=len, reverse=True):
        if len(key) <= 2:
            continue
        if re.search(rf"\b{re.escape(key)}\b", norm):
            return AIRPORTS[CITY_TO_AIRPORT[key]]

    if coords and len(coords) == 2:
        return find_nearest_airport(coords[0], coords[1])

    return AIRPORTS.get(default, AIRPORTS["HAN"])


def calculate_flight_time_hours(distance_km: float) -> Tuple[float, int, Optional[str]]:
    """
    Calculate realistic commercial flight duration and stops based on distance.
    Returns: (total_hours, stops, transit_hub)
    """
    if distance_km < 600:
        # Short island / domestic flight (e.g., SGN -> VCS ~230km, ~1h00m)
        hours = round(max(0.9, (distance_km / 520.0) + 0.45), 1)
        return (hours, 0, None)
    if distance_km < 1500:
        hours = round((distance_km / 780.0) + 0.6, 1)
        return (hours, 0, None)
    if distance_km < 7000:
        hours = round((distance_km / 850.0) + 0.75, 1)
        return (hours, 0, None)

    layover_hours = 4.0
    transit_hub = "DOH" if distance_km < 11000 else "ICN"
    total_time = (distance_km / 850.0) + 0.75 + layover_hours
    return (round(total_time, 1), 1, transit_hub)
