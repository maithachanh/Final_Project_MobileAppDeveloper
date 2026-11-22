"""
Payment Gateway API Router supporting VNPay, MoMo QR, and Stripe Checkout.
"""
from fastapi import APIRouter, HTTPException, Body
from pydantic import BaseModel, Field
from typing import Dict, Any, Optional
from app.services.payment_service import payment_service

router = APIRouter(prefix="/api/v1/payments", tags=["Payments & Checkout"])

class CheckoutSessionRequest(BaseModel):
    booking_id: str = Field(..., description="Target booking identifier")
    amount: float = Field(..., ge=1000, description="Payment amount in VND")
    currency: str = Field("VND", description="Currency code (VND, USD, GBP)")
    payment_method: str = Field("VNPAY_QR", description="VNPAY_QR, MOMO, or STRIPE_CARD")
    customer_name: str = Field("Nguyễn Văn A", description="Payer name")
    customer_email: str = Field("customer@example.com", description="Payer email")

class ConfirmPaymentRequest(BaseModel):
    transaction_id: str = Field(..., description="Transaction reference ID")

@router.post("/create-checkout")
def create_checkout_session(req: CheckoutSessionRequest) -> Dict[str, Any]:
    """Create a new payment checkout session with QR Code or Stripe URL."""
    return payment_service.create_checkout_session(
        booking_id=req.booking_id,
        amount_vnd=req.amount,
        currency=req.currency,
        payment_method=req.payment_method,
        customer_name=req.customer_name,
        customer_email=req.customer_email
    )

@router.post("/confirm")
def confirm_payment(req: ConfirmPaymentRequest) -> Dict[str, Any]:
    """Confirm payment receipt and issue digital QR e-ticket voucher."""
    return payment_service.confirm_payment(req.transaction_id)

@router.get("/{transaction_id}")
def get_transaction_status(transaction_id: str) -> Dict[str, Any]:
    """Get live transaction status and payment details."""
    tx = payment_service.get_transaction(transaction_id)
    if not tx:
        raise HTTPException(status_code=404, detail="Transaction not found.")
    return tx
