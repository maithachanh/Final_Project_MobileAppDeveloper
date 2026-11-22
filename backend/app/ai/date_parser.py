"""
Ultra-robust Travel Requirement, Date, Origin/Destination and Budget Extractor.
Designed specifically to prevent common LLM misinterpretations of dates,
cross-month intervals, airport geography, and multi-currency budgets.
"""
import re
from datetime import datetime, date, timedelta
from typing import Dict, Any, Optional, Tuple, List
from app.services.airport_db import CITY_TO_AIRPORT, AIRPORTS, resolve_airport
from app.services.currency_service import currency_service

# Normalized city canonical names
CANONICAL_CITIES = {
    "hcm": "Ho Chi Minh City", "tp hcm": "Ho Chi Minh City", "tp.hcm": "Ho Chi Minh City",
    "tphcm": "Ho Chi Minh City", "sài gòn": "Ho Chi Minh City", "sai gon": "Ho Chi Minh City",
    "ho chi minh": "Ho Chi Minh City", "hồ chí minh": "Ho Chi Minh City",
    "hà nội": "Hanoi", "ha noi": "Hanoi", "hanoi": "Hanoi",
    "đà nẵng": "Da Nang", "da nang": "Da Nang", "danang": "Da Nang",
    "liverpool": "Liverpool", "manchester": "Manchester", "london": "London",
    "new york": "New York", "new york city": "New York", "nyc": "New York",
    "paris": "Paris", "tokyo": "Tokyo", "seoul": "Seoul", "singapore": "Singapore",
    "bangkok": "Bangkok", "sydney": "Sydney", "rome": "Rome", "barcelona": "Barcelona",
    "madrid": "Madrid", "los angeles": "Los Angeles", "san francisco": "San Francisco",
    "chicago": "Chicago", "edinburgh": "Edinburgh", "dubai": "Dubai"
}

CURRENCY_KEYWORDS = {
    "bảng anh": "GBP", "bang anh": "GBP", "bảng": "GBP", "gbp": "GBP", "pound": "GBP", "pounds": "GBP", "£": "GBP",
    "usd": "USD", "đô": "USD", "do la": "USD", "đô la": "USD", "dollar": "USD", "dollars": "USD", "$": "USD",
    "euro": "EUR", "eur": "EUR", "€": "EUR",
    "yên": "JPY", "yen": "JPY", "jpy": "JPY", "¥": "JPY",
    "won": "KRW", "krw": "KRW", "₩": "KRW",
    "sgd": "SGD", "sing": "SGD",
    "vnd": "VND", "đồng": "VND", "dong": "VND", "đ": "VND", "vnđ": "VND", "triệu": "VND", "tr": "VND"
}

def parse_dates_and_duration(text: str, ref_date: Optional[date] = None) -> Tuple[Optional[date], Optional[date], int]:
    """
    Parses dates and calculates exact duration in days.
    Handles '25-7 đến 5-8', '25/07 đến 05/08', 'từ 25/7 đến 5/8/2027', etc.
    Correctly computes span across month boundaries (e.g. July 25 to Aug 5 = 12 days).
    """
    if ref_date is None:
        ref_date = date.today()
        
    current_year = ref_date.year
    text_lower = text.lower()

    # Pattern 1: DD-MM (or DD/MM) [YYYY] đến DD-MM (or DD/MM) [YYYY]
    range_regex = r'(\d{1,2})[\/\-](\d{1,2})(?:[\/\-](\d{4}))?\s*(?:đến|tới|den|toi|to|\-)\s*(\d{1,2})[\/\-](\d{1,2})(?:[\/\-](\d{4}))?'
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
    vn_text_regex = r'(?:từ\s+)?(?:ngày\s+)?(\d{1,2})\s*(?:tháng|\/|\-)\s*(\d{1,2})\s*(?:năm\s*(\d{4}))?\s*(?:đến|tới)\s*(?:ngày\s+)?(\d{1,2})\s*(?:tháng|\/|\-)\s*(\d{1,2})\s*(?:năm\s*(\d{4}))?'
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

    # Pattern 3: Explicit N days duration ("5 ngày", "5 days", "4 ngày 3 đêm")
    duration_match = re.search(r'(\d+)\s*(?:ngày|ngay|days|day)', text_lower)
    days = int(duration_match.group(1)) if duration_match else 5
    
    default_start = ref_date + timedelta(days=14)
    default_end = default_start + timedelta(days=days - 1)
    return (default_start, default_end, days)

def parse_origin_and_destination(text: str) -> Tuple[str, str]:
    """
    Extracts origin and destination accurately.
    Example: 'từ Tp.HCM đến Liverpool' -> ('Ho Chi Minh City', 'Liverpool')
    """
    text_lower = text.lower()
    
    # Check for 'từ [A] đến/tới [B]'
    pattern_from_to = r'(?:từ|tu|from)\s+([a-zA-Z0-9\.\s_àáảãạăắằẳẵặâấầẩẫậèéẻẽẹêếềểễệđìíỉĩịòóỏõọôốồổỗộơớờởỡợùúủũụưứừửữựỳýỷỹỵ]+?)\s+(?:đến|tới|den|toi|to)\s+([a-zA-Z0-9\.\s_àáảãạăắằẳẵặâấầẩẫậèéẻẽẹêếềểễệđìíỉĩịòóỏõọôốồổỗộơớờởỡợùúủũụưứừửữựỳýỷỹỵ]+)'
    match = re.search(pattern_from_to, text_lower)
    
    origin = None
    destination = None
    
    if match:
        raw_origin = match.group(1).strip()
        raw_dest = match.group(2).strip()
        
        for splitter in ["vào", "vao", "trong", "ngân sách", "ngan sach", "khoảng", "khoang", "chi phí", "với", "5 ngày", "tháng"]:
            if splitter in raw_dest:
                raw_dest = raw_dest.split(splitter)[0].strip()
                
        for k, v in CANONICAL_CITIES.items():
            if k in raw_origin:
                origin = v
                break
        if not origin:
            origin = raw_origin.title()

        for k, v in CANONICAL_CITIES.items():
            if k in raw_dest:
                destination = v
                break
        if not destination:
            destination = raw_dest.title()

    if not destination:
        for k, v in CANONICAL_CITIES.items():
            if k in text_lower:
                destination = v
                break
                
    if not origin:
        if any(h in text_lower for h in ["hồ chí minh", "tp hcm", "tp.hcm", "tphcm", "sài gòn", "saigon", "sgn"]):
            origin = "Ho Chi Minh City"
        elif any(h in text_lower for h in ["đà nẵng", "da nang", "danang"]):
            origin = "Da Nang"
        else:
            origin = "Hanoi"

    if not destination:
        destination = "Tokyo"

    return (origin, destination)

def parse_budget(text: str) -> Dict[str, Any]:
    """
    Extracts raw budget, currency, and converts accurately to both local currency and VND.
    Handles '10000 bảng anh', '10,000 GBP', '30 triệu vnd', '$2000', etc.
    Avoids confusion with date numbers like 25-7 or 5-8.
    """
    text_lower = text.lower()
    
    detected_currency = "VND"
    raw_amount = 0.0
    
    # 1. Identify currency if specified
    for kw, curr in CURRENCY_KEYWORDS.items():
        if kw in text_lower:
            detected_currency = curr
            break

    # 2. Check for Vietnamese "triệu" / "tr" (e.g. "30 triệu")
    trieu_match = re.search(r'(\d+(?:[\.,]\d+)?)\s*(?:triệu|tr)\b', text_lower)
    
    # 3. Match pattern: NUMBER directly preceding currency keyword with word boundary
    # e.g., '10000 bảng anh', '10.000 gbp', '3000 usd', '$2500'
    curr_adjacent_regex = r'(\d{1,3}(?:[\.,]\d{3})*|\d+)\s*(?:bảng\s*anh|bang\s*anh|bảng\b|gbp\b|usd\b|\$|đô\b|euro\b|eur\b|€|yên\b|yen\b|won\b|vnd\b|đồng\b|vnđ\b|\bđ\b|pounds?)'
    adj_match = re.search(curr_adjacent_regex, text_lower)
    
    # 4. Match pattern: "ngân sách [khoảng] NUMBER"
    budget_keyword_regex = r'(?:ngân sách|ngan sach|chi phí|budget)\s*(?:khoảng|khoang)?\s*(?:[\$€£¥₩]\s*)?(\d{1,3}(?:[\.,]\d{3})*|\d+)'
    budget_kw_match = re.search(budget_keyword_regex, text_lower)
    
    if trieu_match:
        val = float(trieu_match.group(1).replace(',', '.'))
        raw_amount = val * 1_000_000
        detected_currency = "VND"
    elif adj_match:
        clean_num = adj_match.group(1).replace(',', '').replace('.', '')
        raw_amount = float(clean_num)
    elif budget_kw_match:
        clean_num = budget_kw_match.group(1).replace(',', '').replace('.', '')
        raw_amount = float(clean_num)
    else:
        # Fallback to any standalone number > 100 that is not a year (2023-2035) or date (1-31)
        num_matches = re.findall(r'\b(\d{1,3}(?:[\.,]\d{3})+|\d+)\b', text_lower)
        for num_str in num_matches:
            clean = num_str.replace(',', '').replace('.', '')
            try:
                val = float(clean)
                if val in range(2023, 2035) or val <= 31: # skip dates and years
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
            raw_amount = 3000.0
        else:
            raw_amount = 30_000_000.0
            detected_currency = "VND"

    # Accurate real-time conversion
    rate_to_vnd = currency_service.get_rate(detected_currency, "VND")
    amount_in_vnd = round(raw_amount * rate_to_vnd)
    
    rate_to_usd = currency_service.get_rate(detected_currency, "USD")
    amount_in_usd = round(raw_amount * rate_to_usd, 2)

    return {
        "raw_amount": raw_amount,
        "currency": detected_currency,
        "amount_in_vnd": amount_in_vnd,
        "amount_in_usd": amount_in_usd,
        "exchange_rate_to_vnd": rate_to_vnd
    }

def parse_travel_preferences(text: str) -> List[str]:
    """Detect travel style and preferences from user text."""
    text_lower = text.lower()
    prefs = []
    
    mapping = {
        "food": ["ăn uống", "an uong", "ẩm thực", "am thuc", "món ngon", "food", "dining", "culinary"],
        "shopping": ["mua sắm", "mua sam", "shopping", "chợ", "mall"],
        "cultural": ["văn hóa", "van hoa", "lịch sử", "lich su", "bảo tàng", "di tích", "chùa", "đền", "culture", "historic"],
        "nature": ["thiên nhiên", "thien nhien", "biển", "núi", "công viên", "nature", "beach", "mountain"],
        "relaxation": ["nghỉ dưỡng", "nghi duong", "thư giãn", "thu gian", "spa", "resort", "relax"],
        "adventure": ["khám phá", "kham pha", "mạo hiểm", "trekking", "leo núi", "adventure"],
        "luxury": ["sang trọng", "sang trong", "5 sao", "resort 5 sao", "luxury"],
        "budget": ["tiết kiệm", "tiet kiem", "phượt", "giá rẻ", "budget"],
        "family": ["gia đình", "gia dinh", "trẻ em", "family"],
        "couple": ["cặp đôi", "cap doi", "người yêu", "lãng mạn", "couple", "honeymoon"]
    }
    
    for pref_key, keywords in mapping.items():
        if any(kw in text_lower for kw in keywords):
            prefs.append(pref_key)
            
    if not prefs:
        prefs = ["cultural", "food", "sightseeing"]
        
    return prefs

def extract_full_trip_requirements(text: str, ref_date: Optional[date] = None) -> Dict[str, Any]:
    """
    Complete analysis pipeline extracting all parameters consistently.
    """
    start_dt, end_dt, duration_days = parse_dates_and_duration(text, ref_date)
    origin, destination = parse_origin_and_destination(text)
    budget_info = parse_budget(text)
    preferences = parse_travel_preferences(text)
    
    origin_airport = resolve_airport(origin, default="HAN")
    dest_airport = resolve_airport(destination, default="LHR")

    return {
        "origin": origin,
        "origin_airport": origin_airport,
        "destination": destination,
        "dest_airport": dest_airport,
        "start_date": start_dt.isoformat() if start_dt else None,
        "end_date": end_dt.isoformat() if end_dt else None,
        "duration_days": duration_days,
        "budget": budget_info["raw_amount"],
        "currency": budget_info["currency"],
        "budget_in_vnd": budget_info["amount_in_vnd"],
        "budget_in_usd": budget_info["amount_in_usd"],
        "preferences": preferences,
        "travelers": 1
    }
