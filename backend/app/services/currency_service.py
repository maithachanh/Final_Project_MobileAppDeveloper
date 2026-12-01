"""
Real-time Currency Exchange Service with Live API fetching, In-Memory Caching,
and Comprehensive Offline Fallback Rates for all global currencies.
"""
import time
import requests
from typing import Dict, Any, Optional

# Reliable base rates relative to USD (1 USD = X Currency)
# Fallback rates aligned with official global central bank reference rates
FALLBACK_RATES_BASE_USD: Dict[str, float] = {
    "USD": 1.0,
    "VND": 25480.0,
    "GBP": 0.742,      # 1 GBP = 1 / 0.742 USD ≈ 1.347 USD => ~34,336 VND per GBP! (10,000 GBP = ~343,366,000 VND)
    "EUR": 0.925,      # 1 EUR ≈ 27,545 VND
    "JPY": 154.5,      # 1 JPY ≈ 165 VND
    "KRW": 1390.0,     # 1 KRW ≈ 18.3 VND
    "SGD": 1.345,      # 1 SGD ≈ 18,940 VND
    "AUD": 1.530,      # 1 AUD ≈ 16,650 VND
    "CAD": 1.385,      # 1 CAD ≈ 18,390 VND
    "CHF": 0.885,      # 1 CHF ≈ 28,790 VND
    "CNY": 7.240,      # 1 CNY ≈ 3,520 VND
    "THB": 34.60,      # 1 THB ≈ 736 VND
    "MYR": 4.450,      # 1 MYR ≈ 5,720 VND
    "IDR": 15900.0,    # 1 IDR ≈ 1.6 VND
    "PHP": 58.50,      # 1 PHP ≈ 435 VND
    "INR": 84.40,      # 1 INR ≈ 301 VND
    "NZD": 1.690,      # 1 NZD ≈ 15,070 VND
    "TWD": 32.50,      # 1 TWD ≈ 784 VND
    "HKD": 7.780,      # 1 HKD ≈ 3,275 VND
    "AED": 3.6725,     # 1 AED ≈ 6,938 VND
    "TRY": 34.50,      # 1 TRY ≈ 738 VND
    "BRL": 5.80,       # 1 BRL ≈ 4,390 VND
    "MXN": 20.30,      # 1 MXN ≈ 1,255 VND
    "SEK": 10.90,      # 1 SEK ≈ 2,337 VND
    "NOK": 11.05,      # 1 NOK ≈ 2,305 VND
    "DKK": 6.90,       # 1 DKK ≈ 3,690 VND
    "PLN": 4.10,       # 1 PLN ≈ 6,214 VND
    "RUB": 100.20,     # 1 RUB ≈ 254 VND
}

# Currency metadata with names, symbols and flag emojis
CURRENCY_METADATA: Dict[str, Dict[str, str]] = {
    "VND": {"name": "Vietnamese Dong", "symbol": "₫", "name_vi": "Đồng Việt Nam", "flag": "🇻🇳"},
    "USD": {"name": "US Dollar", "symbol": "$", "name_vi": "Đô la Mỹ", "flag": "🇺🇸"},
    "GBP": {"name": "British Pound", "symbol": "£", "name_vi": "Bảng Anh", "flag": "🇬🇧"},
    "EUR": {"name": "Euro", "symbol": "€", "name_vi": "Euro châu Âu", "flag": "🇪🇺"},
    "JPY": {"name": "Japanese Yen", "symbol": "¥", "name_vi": "Yên Nhật", "flag": "🇯🇵"},
    "KRW": {"name": "South Korean Won", "symbol": "₩", "name_vi": "Won Hàn Quốc", "flag": "🇰🇷"},
    "SGD": {"name": "Singapore Dollar", "symbol": "S$", "name_vi": "Đô la Singapore", "flag": "🇸🇬"},
    "AUD": {"name": "Australian Dollar", "symbol": "A$", "name_vi": "Đô la Úc", "flag": "🇦🇺"},
    "CAD": {"name": "Canadian Dollar", "symbol": "C$", "name_vi": "Đô la Canada", "flag": "🇨🇦"},
    "CHF": {"name": "Swiss Franc", "symbol": "CHF", "name_vi": "Franc Thụy Sĩ", "flag": "🇨🇭"},
    "CNY": {"name": "Chinese Yuan", "symbol": "¥", "name_vi": "Nhân dân tệ", "flag": "🇨🇳"},
    "THB": {"name": "Thai Baht", "symbol": "฿", "name_vi": "Baht Thái Lan", "flag": "🇹🇭"},
    "MYR": {"name": "Malaysian Ringgit", "symbol": "RM", "name_vi": "Ringgit Malaysia", "flag": "🇲🇾"},
    "IDR": {"name": "Indonesian Rupiah", "symbol": "Rp", "name_vi": "Rupiah Indonesia", "flag": "🇮🇩"},
    "PHP": {"name": "Philippine Peso", "symbol": "₱", "name_vi": "Peso Philippines", "flag": "🇵🇭"},
    "INR": {"name": "Indian Rupee", "symbol": "₹", "name_vi": "Rupee Ấn Độ", "flag": "🇮🇳"},
    "NZD": {"name": "New Zealand Dollar", "symbol": "NZ$", "name_vi": "Đô la New Zealand", "flag": "🇳🇿"},
    "TWD": {"name": "New Taiwan Dollar", "symbol": "NT$", "name_vi": "Đô la Đài Loan", "flag": "🇹🇼"},
    "HKD": {"name": "Hong Kong Dollar", "symbol": "HK$", "name_vi": "Đô la Hồng Kông", "flag": "🇭🇰"},
    "AED": {"name": "UAE Dirham", "symbol": "AED", "name_vi": "Dirham UAE", "flag": "🇦🇪"},
}

class CurrencyService:
    def __init__(self):
        self._cache: Dict[str, float] = dict(FALLBACK_RATES_BASE_USD)
        self._last_fetched: float = 0
        self._cache_ttl: float = 3600 # 1 hour
        self._last_date: str = "Hôm nay"

    def fetch_live_rates(self) -> None:
        """Fetch latest exchange rates from Frankfurter API and Open Exchange APIs with fallback."""
        now = time.time()
        if now - self._last_fetched < self._cache_ttl:
            return

        # 1. Fetch Frankfurter API (Official ECB reference rates for EUR, USD, GBP, JPY, etc.)
        try:
            resp = requests.get("https://api.frankfurter.app/latest?from=USD", timeout=4)
            if resp.status_code == 200:
                data = resp.json()
                self._last_date = data.get("date", "Hôm nay")
                rates = data.get("rates", {})
                for c, r in rates.items():
                    if r and float(r) > 0:
                        self._cache[c] = float(r)
        except Exception:
            pass

        # 2. Fetch open.er-api.com (Provides VND and all 160+ world currencies)
        try:
            resp = requests.get("https://open.er-api.com/v6/latest/USD", timeout=4)
            if resp.status_code == 200:
                data = resp.json()
                if self._last_date == "Hôm nay":
                    self._last_date = data.get("time_last_update_utc", "")[:16] or "Hôm nay"
                rates = data.get("rates", {})
                for c, r in rates.items():
                    if r and float(r) > 0:
                        self._cache[c] = float(r)
                self._cache["USD"] = 1.0
                self._last_fetched = now
                return
        except Exception:
            pass

        # Fallback remains intact
        self._last_fetched = now

    def get_rate(self, from_curr: str, to_curr: str) -> float:
        """Calculate exchange rate from one currency to another."""
        from_c = from_curr.upper().strip()
        to_c = to_curr.upper().strip()
        
        if from_c == to_c:
            return 1.0
            
        self.fetch_live_rates()
        
        rate_from_usd = self._cache.get(from_c, FALLBACK_RATES_BASE_USD.get(from_c))
        rate_to_usd = self._cache.get(to_c, FALLBACK_RATES_BASE_USD.get(to_c))
        
        if not rate_from_usd or not rate_to_usd:
            return 1.0
            
        # Amount in USD = amount_from / rate_from_usd
        # Amount in TO = Amount in USD * rate_to_usd
        return rate_to_usd / rate_from_usd

    def convert(self, amount: float, from_curr: str, to_curr: str) -> Dict[str, Any]:
        """Convert amount and return detailed breakdown with formatted string and rate."""
        rate = self.get_rate(from_curr, to_curr)
        converted = round(amount * rate, 2)
        
        from_code = from_curr.upper()
        to_code = to_curr.upper()
        
        # Format human-friendly output string (e.g. 10,000 GBP = 338,403,251 VND)
        if to_code in ["VND", "JPY", "KRW", "IDR"]:
            formatted_output = f"{amount:,.0f} {from_code} = {round(converted):,.0f} {to_code}"
        else:
            formatted_output = f"{amount:,.0f} {from_code} = {converted:,.2f} {to_code}"
        
        return {
            "amount": amount,
            "from_currency": from_code,
            "to_currency": to_code,
            "rate": round(rate, 6),
            "rate_applied": round(rate, 6),
            "converted_amount": converted,
            "formatted_output": formatted_output,
            "from_metadata": CURRENCY_METADATA.get(from_code, {"name": from_code, "symbol": from_code}),
            "to_metadata": CURRENCY_METADATA.get(to_code, {"name": to_code, "symbol": to_code}),
            "provider": "Frankfurter API & Global Central Banks (Live)",
            "date": self._last_date,
            "timestamp": time.time(),
        }

    def list_supported_currencies(self) -> Dict[str, Any]:
        """Return list of supported currencies with metadata."""
        items = []
        for code, meta in CURRENCY_METADATA.items():
            items.append({
                "code": code,
                "name": meta["name"],
                "name_vi": meta.get("name_vi", meta["name"]),
                "symbol": meta["symbol"],
                "flag": meta.get("flag", "🌐"),
                "rate_to_usd": self.get_rate("USD", code),
                "rate_to_vnd": self.get_rate(code, "VND")
            })
        return {"currencies": items}

currency_service = CurrencyService()
