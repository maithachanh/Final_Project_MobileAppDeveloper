"""
Currency Exchange API Router with live rates and conversions.
"""
from fastapi import APIRouter, Query, HTTPException
from typing import Dict, Any
from app.services.currency_service import currency_service

router = APIRouter(prefix="/api/v1/currency", tags=["Currency"])

@router.get("/rate")
def get_exchange_rate(
    from_curr: str = Query("USD", alias="from"),
    to_curr: str = Query("VND", alias="to")
) -> Dict[str, Any]:
    """Get live or cached exchange rate between two currencies."""
    rate = currency_service.get_rate(from_curr, to_curr)
    return {
        "from": from_curr.upper(),
        "to": to_curr.upper(),
        "rate": round(rate, 6)
    }

@router.get("/convert")
def convert_currency(
    from_curr: str = Query("USD", alias="from"),
    to_curr: str = Query("VND", alias="to"),
    amount: float = Query(1.0, ge=0)
) -> Dict[str, Any]:
    """Convert amount from one currency to another."""
    return currency_service.convert(amount, from_curr, to_curr)

@router.get("/currencies")
def list_currencies() -> Dict[str, Any]:
    """List all supported currencies with names, flags and rates."""
    return currency_service.list_supported_currencies()
