"""
Ultra-robust Travel Requirement, Date, Origin/Destination, Travelers and Budget Extractor.
Handles Vietnamese accented/accentless text, budget slang ('15 củ', '20tr'), relative dates,
all major Vietnam & international destinations (including Côn Đảo, Phú Quốc, Đà Lạt, Liverpool...),
and reports explicit vs implicit origin/destination for smart clarification.
"""
import re
import unicodedata
from datetime import date, timedelta
from typing import Dict, Any, Optional, Tuple, List

from app.services.airport_db import resolve_airport, normalize_geo_text
from app.services.currency_service import currency_service
from app.services.maps_service import maps_service

# Normalized city keys (lowercase, no accents) -> Canonical display name
CANONICAL_CITIES: Dict[str, str] = {
    # Vietnam
    "ho chi minh city": "Ho Chi Minh City",
    "ho chi minh": "Ho Chi Minh City",
    "tp hcm": "Ho Chi Minh City",
    "tphcm": "Ho Chi Minh City",
    "hcm": "Ho Chi Minh City",
    "sai gon": "Ho Chi Minh City",
    "saigon": "Ho Chi Minh City",
    "sgn": "Ho Chi Minh City",
    "ha noi": "Hanoi",
    "hanoi": "Hanoi",
    "han": "Hanoi",
    "da nang": "Da Nang",
    "danang": "Da Nang",
    "con dao": "Côn Đảo",
    "dao con dao": "Côn Đảo",
    "con son": "Côn Đảo",
    "vcs": "Côn Đảo",
    "phu quoc": "Phú Quốc",
    "pqc": "Phú Quốc",
    "da lat": "Đà Lạt",
    "dalat": "Đà Lạt",
    "nha trang": "Nha Trang",
    "hoi an": "Hội An",
    "hue": "Huế",
    "quy nhon": "Quy Nhơn",
    "sa pa": "Sa Pa",
    "sapa": "Sa Pa",
    "ha long": "Hạ Long",
    "vinh ha long": "Hạ Long",
    "ninh binh": "Ninh Bình",
    "vung tau": "Vũng Tàu",
    "can tho": "Cần Thơ",
    "mui ne": "Mũi Né",
    "phan thiet": "Phan Thiết",
    "hai phong": "Hải Phòng",
    "ha giang": "Hà Giang",
    "moc chau": "Mộc Châu",
    "phong nha": "Phong Nha",
    # International
    "liverpool": "Liverpool",
    "manchester": "Manchester",
    "london": "London",
    "luan don": "London",
    "edinburgh": "Edinburgh",
    "new york city": "New York",
    "new york": "New York",
    "nyc": "New York",
    "los angeles": "Los Angeles",
    "san francisco": "San Francisco",
    "chicago": "Chicago",
    "paris": "Paris",
    "tokyo": "Tokyo",
    "kyoto": "Kyoto",
    "osaka": "Osaka",
    "seoul": "Seoul",
    "busan": "Busan",
    "singapore": "Singapore",
    "bangkok": "Bangkok",
    "chiang mai": "Chiang Mai",
    "phuket": "Phuket",
    "sydney": "Sydney",
    "melbourne": "Melbourne",
    "rome": "Rome",
    "barcelona": "Barcelona",
    "madrid": "Madrid",
    "amsterdam": "Amsterdam",
    "zurich": "Zurich",
    "dubai": "Dubai",
    "taipei": "Taipei",
    "hong kong": "Hong Kong",
    "bali": "Bali",
}

CURRENCY_KEYWORDS = {
    "bảng anh": "GBP", "bang anh": "GBP", "bảng": "GBP", "gbp": "GBP", "pound": "GBP", "pounds": "GBP", "£": "GBP",
    "usd": "USD", "đô la": "USD", "do la": "USD", "đô": "USD", "dollar": "USD", "dollars": "USD", "$": "USD",
    "euro": "EUR", "eur": "EUR", "€": "EUR",
    "yên": "JPY", "yen": "JPY", "jpy": "JPY", "¥": "JPY",
    "won": "KRW", "krw": "KRW", "₩": "KRW",
    "sgd": "SGD", "aud": "AUD", "thb": "THB",
    "vnd": "VND", "đồng": "VND", "dong": "VND", "vnđ": "VND", "triệu": "VND", "trieu": "VND", "củ": "VND", "cu": "VND",
}


def _match_canonical_city(fragment: str) -> Optional[str]:
    norm = normalize_geo_text(fragment)
    if not norm:
        return None
    if norm in CANONICAL_CITIES:
        return CANONICAL_CITIES[norm]
    for key in sorted(CANONICAL_CITIES.keys(), key=len, reverse=True):
        if len(key) <= 2:
            continue
        if re.search(rf"\b{re.escape(key)}\b", norm):
            return CANONICAL_CITIES[key]
    return None


def parse_dates_and_duration(text: str, ref_date: Optional[date] = None) -> Tuple[Optional[date], Optional[date], int]:
    """
    Parses explicit or relative dates and calculates exact duration in days.
    Handles '25-7 đến 5-8', 'từ ngày 25 tháng 7 đến 5 tháng 8', '4 ngày 3 đêm',
    'cuối tuần này', 'cuối tuần sau', 'tuần tới', etc.
    """
    if ref_date is None:
        ref_date = date.today()

    current_year = ref_date.year
    text_lower = text.lower()

    # Pattern 1: DD-MM (or DD/MM) [YYYY] đến DD-MM (or DD/MM) [YYYY]
    range_regex = (
        r"(\d{1,2})[\/\-](\d{1,2})(?:[\/\-](\d{4}))?\s*"
        r"(?:đến|tới|den|toi|to|\-)\s*"
        r"(\d{1,2})[\/\-](\d{1,2})(?:[\/\-](\d{4}))?"
    )
    match = re.search(range_regex, text_lower)
    if match:
        d1, m1, y1, d2, m2, y2 = match.groups()
        day1, month1 = int(d1), int(m1)
        day2, month2 = int(d2), int(m2)
        year1 = int(y1) if y1 else current_year
        year2 = int(y2) if y2 else (year1 if month2 >= month1 else year1 + 1)
        try:
            start_dt = date(year1, month1, day1)
            if not y1 and start_dt < ref_date:
                year1 += 1
                year2 = year1 if month2 >= month1 else year1 + 1
                start_dt = date(year1, month1, day1)
            end_dt = date(year2, month2, day2)
            duration_days = (end_dt - start_dt).days + 1
            if duration_days > 0:
                return (start_dt, end_dt, duration_days)
        except ValueError:
            pass

    # Pattern 2: 'từ ngày D1 tháng M1 đến ngày D2 tháng M2'
    vn_text_regex = (
        r"(?:từ\s+)?(?:ngày\s+)?(\d{1,2})\s*(?:tháng|\/|\-)\s*(\d{1,2})\s*(?:năm\s*(\d{4}))?\s*"
        r"(?:đến|tới)\s*(?:ngày\s+)?(\d{1,2})\s*(?:tháng|\/|\-)\s*(\d{1,2})\s*(?:năm\s*(\d{4}))?"
    )
    vn_match = re.search(vn_text_regex, text_lower)
    if vn_match:
        d1, m1, y1, d2, m2, y2 = vn_match.groups()
        day1, month1 = int(d1), int(m1)
        day2, month2 = int(d2), int(m2)
        year1 = int(y1) if y1 else current_year
        year2 = int(y2) if y2 else (year1 if month2 >= month1 else year1 + 1)
        try:
            start_dt = date(year1, month1, day1)
            if not y1 and start_dt < ref_date:
                year1 += 1
                year2 = year1 if month2 >= month1 else year1 + 1
                start_dt = date(year1, month1, day1)
            end_dt = date(year2, month2, day2)
            duration_days = (end_dt - start_dt).days + 1
            if duration_days > 0:
                return (start_dt, end_dt, duration_days)
        except ValueError:
            pass

    # Pattern 3: Duration N days ('4 ngày 3 đêm', '3n2đ', '5 days')
    duration_match = re.search(r"(\d+)\s*(?:ngày|ngay|days|day|n\d+đ|n\d+d)", text_lower)
    days = int(duration_match.group(1)) if duration_match else 0

    # Pattern 4: Single start date ('ngày 15/12' or '15-12')
    single_date_match = re.search(r"(?:ngày|ngay|từ|tu)?\s*(\d{1,2})[\/\-](\d{1,2})(?:[\/\-](\d{4}))?", text_lower)
    if single_date_match:
        d1, m1, y1 = single_date_match.groups()
        try:
            yr = int(y1) if y1 else current_year
            start_dt = date(yr, int(m1), int(d1))
            if not y1 and start_dt < ref_date:
                start_dt = date(yr + 1, int(m1), int(d1))
            dur = max(1, days) if days > 0 else 4
            return (start_dt, start_dt + timedelta(days=dur - 1), dur)
        except ValueError:
            pass

    # Pattern 5: Relative weekend / week phrases
    if any(k in text_lower for k in ["cuối tuần này", "cuoi tuan nay"]):
        days_until_sat = (5 - ref_date.weekday()) % 7
        if days_until_sat == 0:
            days_until_sat = 7
        start_dt = ref_date + timedelta(days=days_until_sat)
        dur = max(2, days) if days > 0 else 3
        return (start_dt, start_dt + timedelta(days=dur - 1), dur)

    if any(k in text_lower for k in ["cuối tuần sau", "cuoi tuan sau", "tuần sau", "tuan sau", "tuần tới", "tuan toi"]):
        days_until_next_fri = ((4 - ref_date.weekday()) % 7) + 7
        start_dt = ref_date + timedelta(days=days_until_next_fri)
        dur = max(2, days) if days > 0 else 3
        return (start_dt, start_dt + timedelta(days=dur - 1), dur)

    if "tháng sau" in text_lower or "thang sau" in text_lower:
        next_month = ref_date.month + 1 if ref_date.month < 12 else 1
        next_year = ref_date.year if ref_date.month < 12 else ref_date.year + 1
        start_dt = date(next_year, next_month, 10)
        dur = max(2, days) if days > 0 else 4
        return (start_dt, start_dt + timedelta(days=dur - 1), dur)

    dur = max(1, days) if days > 0 else 4
    default_start = ref_date + timedelta(days=7)
    default_end = default_start + timedelta(days=dur - 1)
    return (default_start, default_end, dur)


def _clean_destination_fragment(raw_frag: str) -> str:
    cleaned = raw_frag.strip()
    stop_markers = [
        " từ ngày", " tu ngay", " vào ", " vao ", " trong ", " từ ", " tu ",
        " ngân sách", " ngan sach", " khoảng", " khoang", " chi phí", " chi phi",
        " với ", " voi ", " tầm ", " tam ", " thích", " thich", " để ", " de ",
        " nghỉ dưỡng", " nghi duong", " tháng", " thang", " cuối tuần", " cuoi tuan",
        " tuần ", " tuan ", " ngày", " ngay", " days", " day", ",", ".", "?"
    ]
    lower_c = cleaned.lower()
    for marker in stop_markers:
        idx = lower_c.find(marker)
        if idx > 0:
            cleaned = cleaned[:idx].strip()
            lower_c = cleaned.lower()
    cleaned = re.sub(r"\b\d+\s*(?:ngày|ngay|đêm|dem|days|day|củ|cu|triệu|trieu|tr)\b.*$", "", cleaned, flags=re.I).strip()
    return cleaned


def parse_origin_and_destination_detailed(text: str) -> Tuple[str, str, bool, bool]:
    """
    Extract (origin, destination, origin_explicit, destination_explicit).
    Accurately resolves both 'từ A đến B' and single-destination queries like
    'Tôi muốn đi Côn Đảo' without falling back to Liverpool/Tokyo!
    """
    text_lower = text.lower()
    norm_full = normalize_geo_text(text)

    origin: Optional[str] = None
    destination: Optional[str] = None
    origin_explicit = False
    destination_explicit = False

    # 1. Explicit 'từ [A] đến/tới/ra/vào/sang/đi [B]'
    vn_chars = r"a-zA-Z0-9\.\s_\-àáảãạăắằẳẵặâấầẩẫậèéẻẽẹêếềểễệđìíỉĩịòóỏõọôốồổỗộơớờởỡợùúủũụưứừửữựỳýỷỹỵ"
    pattern_from_to = (
        rf"(?:từ|tu|bay từ|bay tu|khởi hành từ|khoi hanh tu|from)\s+"
        rf"([{vn_chars}]+?)\s+"
        rf"(?:đến|tới|ra|vào|sang|đi|den|toi|vao|di|to)\s+"
        rf"([{vn_chars}]+)"
    )
    match = re.search(pattern_from_to, text_lower)
    if match:
        raw_origin = match.group(1).strip()
        raw_dest = _clean_destination_fragment(match.group(2))
        matched_o = _match_canonical_city(raw_origin)
        matched_d = _match_canonical_city(raw_dest)
        if matched_o:
            origin = matched_o
            origin_explicit = True
        elif raw_origin:
            origin = raw_origin.title()
            origin_explicit = True

        if matched_d:
            destination = matched_d
            destination_explicit = True
        elif raw_dest and len(raw_dest) >= 2:
            destination = raw_dest.title()
            destination_explicit = True

    # 2. Scan all known canonical cities mentioned in text by order of appearance
    if not destination:
        found_cities: List[Tuple[int, str]] = []
        occupied_spans: List[Tuple[int, int]] = []
        for key in sorted(CANONICAL_CITIES.keys(), key=len, reverse=True):
            if len(key) <= 2:
                continue
            for m in re.finditer(rf"\b{re.escape(key)}\b", norm_full):
                span = (m.start(), m.end())
                if any(not (span[1] <= s[0] or span[0] >= s[1]) for s in occupied_spans):
                    continue
                occupied_spans.append(span)
                found_cities.append((m.start(), CANONICAL_CITIES[key]))

        found_cities.sort(key=lambda x: x[0])
        unique_ordered: List[str] = []
        for _, cname in found_cities:
            if cname not in unique_ordered:
                unique_ordered.append(cname)

        if len(unique_ordered) >= 2:
            if not origin_explicit:
                origin = unique_ordered[0]
                origin_explicit = True
            destination = unique_ordered[-1] if unique_ordered[-1] != origin else unique_ordered[0]
            destination_explicit = True
        elif len(unique_ordered) == 1:
            city_only = unique_ordered[0]
            # Check whether this single city was mentioned as origin ("từ Hà Nội đi du lịch")
            if re.search(rf"(?:từ|tu|from)\s+[^\n,]*{re.escape(normalize_geo_text(city_only))}", norm_full):
                origin = city_only
                origin_explicit = True
            else:
                destination = city_only
                destination_explicit = True

    # 3. Handle unknown explicit destination after 'đi / đến / tới / bay ra / du lịch ...'
    if not destination:
        dest_phrase = re.search(
            rf"(?:muốn đi|muon di|du lịch|du lich|bay ra|bay đến|bay den|đi chơi|di choi|ghé thăm|ghe tham|đến|tới|den|toi|visit|trip to)\s+"
            rf"([{vn_chars}]{{2,40}})",
            text_lower,
        )
        if dest_phrase:
            cand = _clean_destination_fragment(dest_phrase.group(1))
            # Exclude generic phrases like "du lịch", "chơi", "nghỉ mát", "đâu", "biển"
            generic_words = {
                "du lịch", "du lich", "chơi", "choi", "đâu", "dau", "nghỉ dưỡng",
                "nghi duong", "biển", "bien", "núi", "nui", "tour", "nước ngoài", "nuoc ngoai"
            }
            norm_cand = normalize_geo_text(cand)
            if norm_cand and norm_cand not in generic_words and len(norm_cand) >= 3:
                # Verify it's not just numbers/dates
                if not re.match(r"^\d+$", norm_cand):
                    destination = _match_canonical_city(cand) or cand.title()
                    destination_explicit = True

    # 4. Smart origin default: prefer Ho Chi Minh City for Southern/island trips like Côn Đảo/Phú Quốc
    if not origin:
        if any(h in norm_full for h in ["ho chi minh", "tp hcm", "tphcm", "sai gon", "saigon", "sgn"]):
            origin = "Ho Chi Minh City"
            origin_explicit = True
        elif any(h in norm_full for h in ["da nang", "danang"]):
            origin = "Da Nang"
            origin_explicit = True
        elif any(h in norm_full for h in ["ha noi", "hanoi"]):
            origin = "Hanoi"
            origin_explicit = True
        elif destination and normalize_geo_text(destination) in ["con dao", "phu quoc", "da lat", "vung tau", "can tho", "mui ne", "phan thiet"]:
            origin = "Ho Chi Minh City"
        else:
            origin = "Ho Chi Minh City"

    if not destination:
        destination = ""

    return (origin, destination, origin_explicit, destination_explicit)


def parse_origin_and_destination(text: str) -> Tuple[str, str]:
    origin, dest, _, _ = parse_origin_and_destination_detailed(text)
    return (origin, dest or "Côn Đảo")


def parse_budget(text: str) -> Dict[str, Any]:
    """
    Extracts raw budget, currency, and converts accurately to local currency & VND.
    Supports '10000 bảng anh', '15 củ', '20 triệu', '500k', '$3500', etc.
    """
    text_lower = text.lower()
    detected_currency = "VND"
    raw_amount = 0.0

    for kw, curr in CURRENCY_KEYWORDS.items():
        if kw in text_lower:
            detected_currency = curr
            break

    # Vietnamese slang: '15 củ', '15 triệu', '15.5tr'
    trieu_match = re.search(r"(\d+(?:[\.,]\d+)?)\s*(?:triệu|trieu|củ|cu|tr)\b", text_lower)
    k_match = re.search(r"(\d+(?:[\.,]\d+)?)\s*(?:nghìn|nghin|ngàn|ngan|k)\b", text_lower)

    # Currency adjacent pattern: '10000 bảng anh', '3500 USD', '$2000'
    curr_adjacent_regex = (
        r"(\d{1,3}(?:[\.,]\d{3})*|\d+)\s*"
        r"(?:bảng\s*anh|bang\s*anh|bảng\b|gbp\b|usd\b|\$|đô\s*la\b|đô\b|euro\b|eur\b|€|yên\b|yen\b|won\b|vnd\b|đồng\b|vnđ\b|pounds?)"
    )
    adj_match = re.search(curr_adjacent_regex, text_lower)
    prefix_symbol_match = re.search(r"([\$€£¥₩])\s*(\d{1,3}(?:[\.,]\d{3})*|\d+)", text_lower)

    budget_keyword_regex = (
        r"(?:ngân sách|ngan sach|chi phí|chi phi|budget|tầm|tam|khoảng|khoang)\s*"
        r"(?:khoảng|khoang|tầm|tam)?\s*(?:[\$€£¥₩]\s*)?(\d{1,3}(?:[\.,]\d{3})*|\d+)"
    )
    budget_kw_match = re.search(budget_keyword_regex, text_lower)

    if trieu_match:
        val = float(trieu_match.group(1).replace(",", "."))
        raw_amount = val * 1_000_000
        detected_currency = "VND"
    elif adj_match:
        clean_num = adj_match.group(1).replace(",", "").replace(".", "")
        raw_amount = float(clean_num)
    elif prefix_symbol_match:
        sym = prefix_symbol_match.group(1)
        sym_map = {"$": "USD", "€": "EUR", "£": "GBP", "¥": "JPY", "₩": "KRW"}
        detected_currency = sym_map.get(sym, detected_currency)
        raw_amount = float(prefix_symbol_match.group(2).replace(",", "").replace(".", ""))
    elif k_match and any(w in text_lower for w in ["ngân sách", "ngan sach", "chi phí", "budget", "tầm", "tiền"]):
        val = float(k_match.group(1).replace(",", "."))
        raw_amount = val * 1_000
        detected_currency = "VND"
    elif budget_kw_match:
        clean_num = budget_kw_match.group(1).replace(",", "").replace(".", "")
        raw_amount = float(clean_num)
    else:
        num_matches = re.findall(r"\b(\d{1,3}(?:[\.,]\d{3})+|\d+)\b", text_lower)
        for num_str in num_matches:
            clean = num_str.replace(",", "").replace(".", "")
            try:
                val = float(clean)
                if val in range(2023, 2036) or val <= 31:
                    continue
                if val >= 50:
                    raw_amount = val
                    break
            except ValueError:
                continue

    if raw_amount <= 0:
        if detected_currency == "GBP":
            raw_amount = 2500.0
        elif detected_currency == "USD":
            raw_amount = 2000.0
        else:
            raw_amount = 15_000_000.0
            detected_currency = "VND"

    rate_to_vnd = currency_service.get_rate(detected_currency, "VND")
    amount_in_vnd = round(raw_amount * rate_to_vnd)
    rate_to_usd = currency_service.get_rate(detected_currency, "USD")
    amount_in_usd = round(raw_amount * rate_to_usd, 2)

    return {
        "raw_amount": raw_amount,
        "currency": detected_currency,
        "amount_in_vnd": amount_in_vnd,
        "amount_in_usd": amount_in_usd,
        "exchange_rate_to_vnd": rate_to_vnd,
    }


def parse_travel_preferences(text: str) -> List[str]:
    """Detect travel style and preferences from natural user text."""
    text_lower = text.lower()
    prefs = []

    mapping = {
        "food": ["ăn uống", "an uong", "ẩm thực", "am thuc", "hải sản", "hai san", "món ngon", "food", "dining", "culinary"],
        "shopping": ["mua sắm", "mua sam", "shopping", "chợ", "mall"],
        "cultural": ["văn hóa", "van hoa", "lịch sử", "lich su", "bảo tàng", "di tích", "chùa", "đền", "tâm linh", "nhà tù", "nghĩa trang", "culture", "historic"],
        "history": ["lịch sử", "lich su", "di tích", "bảo tàng", "nhà tù", "nghĩa trang", "history"],
        "spiritual": ["tâm linh", "viếng", "chùa", "miếu", "nghĩa trang", "cô sáu", "võ thị sáu"],
        "nature": ["thiên nhiên", "thien nhien", "biển", "núi", "rừng", "săn mây", "đảo", "công viên", "nature", "beach", "mountain"],
        "beach": ["biển", "bãi biển", "tắm biển", "lặn", "san hô", "đảo", "beach"],
        "relaxation": ["nghỉ dưỡng", "nghi duong", "thư giãn", "thu gian", "yên tĩnh", "yen tinh", "chill", "spa", "resort", "relax"],
        "adventure": ["khám phá", "kham pha", "mạo hiểm", "trekking", "leo núi", "adventure"],
        "luxury": ["sang trọng", "sang trong", "5 sao", "resort 5 sao", "luxury"],
        "budget": ["tiết kiệm", "tiet kiem", "phượt", "giá rẻ", "budget"],
        "family": ["gia đình", "gia dinh", "trẻ em", "trẻ nhỏ", "bố mẹ", "family"],
        "couple": ["cặp đôi", "cap doi", "người yêu", "vợ", "chồng", "lãng mạn", "couple", "honeymoon"],
    }

    for pref_key, keywords in mapping.items():
        if any(kw in text_lower for kw in keywords):
            prefs.append(pref_key)

    if not prefs:
        prefs = ["cultural", "food", "nature"]

    return prefs


def parse_travelers(text: str) -> int:
    text_lower = text.lower()
    m = re.search(r"(\d+)\s*(?:người|nguoi|khách|khach|bạn|ban|thành viên|thanh vien|adults?|people)", text_lower)
    if m:
        return max(1, min(20, int(m.group(1))))
    if any(k in text_lower for k in ["cặp đôi", "với vợ", "với chồng", "2 vợ chồng", "với bạn gái", "với bạn trai", "couple"]):
        return 2
    if "gia đình" in text_lower:
        return 4
    return 1


def extract_full_trip_requirements(text: str, ref_date: Optional[date] = None) -> Dict[str, Any]:
    """Complete analysis pipeline extracting all parameters consistently."""
    start_dt, end_dt, duration_days = parse_dates_and_duration(text, ref_date)
    origin, destination, origin_explicit, destination_explicit = parse_origin_and_destination_detailed(text)
    budget_info = parse_budget(text)
    preferences = parse_travel_preferences(text)
    travelers = parse_travelers(text)

    effective_dest = destination or "Côn Đảo"
    origin_geo = maps_service.geocode_location(origin)
    dest_geo = maps_service.geocode_location(effective_dest)

    origin_airport = resolve_airport(
        origin,
        default="SGN",
        coords=(origin_geo["lat"], origin_geo["lon"]) if origin_geo else None,
    )
    dest_airport = resolve_airport(
        effective_dest,
        default="VCS",
        coords=(dest_geo["lat"], dest_geo["lon"]) if dest_geo else None,
    )

    return {
        "origin": origin,
        "origin_explicit": origin_explicit,
        "origin_airport": origin_airport,
        "destination": destination if destination_explicit else effective_dest,
        "destination_explicit": destination_explicit,
        "dest_airport": dest_airport,
        "dest_coords": (dest_geo["lat"], dest_geo["lon"]) if dest_geo else (dest_airport["lat"], dest_airport["lon"]),
        "start_date": start_dt.isoformat() if start_dt else None,
        "end_date": end_dt.isoformat() if end_dt else None,
        "duration_days": duration_days,
        "budget": budget_info["raw_amount"],
        "currency": budget_info["currency"],
        "budget_in_vnd": budget_info["amount_in_vnd"],
        "budget_in_usd": budget_info["amount_in_usd"],
        "preferences": preferences,
        "travelers": travelers,
    }
