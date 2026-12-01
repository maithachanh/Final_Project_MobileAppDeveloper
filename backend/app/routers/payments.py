"""
Payment Gateway API Router supporting VNPay / MoMo QR (HMAC-SHA512),
Stripe Checkout Webhooks (HMAC-SHA256), persistent DB transactions, and E-Tickets.
"""
import json
from typing import Dict, Any, Optional
from fastapi import APIRouter, HTTPException, Depends, Request, Header
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from app.database import get_db
from app.routers.auth import get_current_user, get_current_user_optional
from app.services.payment_service import payment_service

router = APIRouter(prefix="/api/v1/payments", tags=["Payments & Checkout"])


class CheckoutSessionRequest(BaseModel):
    booking_id: str = Field(..., description="Target booking identifier")
    amount: float = Field(..., ge=1000, description="Payment amount in VND")
    currency: str = Field("VND", description="Currency code (VND, USD, GBP)")
    payment_method: str = Field("VNPAY_QR", description="VNPAY_QR, VIETQR, MOMO, or STRIPE_CARD")
    customer_name: str = Field("Nguyễn Văn A", description="Payer name")
    customer_email: str = Field("customer@example.com", description="Payer email")
    session_id: Optional[str] = Field(None, description="Client session ID")


class ConfirmPaymentRequest(BaseModel):
    transaction_id: str = Field(..., description="Transaction reference ID")
    signature: Optional[str] = Field(None, description="VNPay/MoMo HMAC-SHA512 signature")
    vnp_SecureHash: Optional[str] = Field(None, description="Alias for VNPay HMAC-SHA512 hash")
    response_code: str = Field("00", description="Gateway response code ('00' for success)")
    amount: Optional[float] = Field(None, description="Confirmed payment amount")


class SandboxSimulateRequest(BaseModel):
    transaction_id: str = Field(..., description="Pending transaction ID")


@router.post("/create-checkout")
def create_checkout_session(
    req: CheckoutSessionRequest,
    current_user: Dict[str, Any] = Depends(get_current_user_optional),
    db: Session = Depends(get_db),
) -> Dict[str, Any]:
    """Create a persistent payment checkout session with VietQR or Stripe URL."""
    return payment_service.create_checkout_session(
        booking_id=req.booking_id,
        amount_vnd=req.amount,
        currency=req.currency,
        payment_method=req.payment_method,
        customer_name=req.customer_name,
        customer_email=req.customer_email,
        user_id=current_user.get("id"),
        session_id=req.session_id,
        db=db,
    )


@router.post("/confirm")
async def confirm_payment(
    req: ConfirmPaymentRequest,
    request: Request,
    stripe_signature: Optional[str] = Header(None, alias="Stripe-Signature"),
    x_vnp_signature: Optional[str] = Header(None, alias="X-VNPay-Signature"),
    db: Session = Depends(get_db),
) -> Dict[str, Any]:
    """
    Confirm payment receipt ONLY after verifying gateway cryptographic signature
    (HMAC-SHA512 for VNPay/MoMo or Stripe-Signature HMAC-SHA256) and DB order match.
    """
    raw_body = await request.body()
    sig = req.signature or req.vnp_SecureHash or x_vnp_signature
    return payment_service.confirm_payment(
        transaction_id=req.transaction_id,
        signature=sig,
        stripe_signature=stripe_signature,
        raw_payload=raw_body,
        response_code=req.response_code,
        paid_amount=req.amount,
        db=db,
    )


@router.post("/webhook/vnpay")
def vnpay_ipn_webhook(
    req: ConfirmPaymentRequest,
    db: Session = Depends(get_db),
) -> Dict[str, Any]:
    """VNPay / VietQR server-to-server IPN webhook requiring HMAC-SHA512."""
    sig = req.signature or req.vnp_SecureHash
    return payment_service.confirm_payment(
        transaction_id=req.transaction_id,
        signature=sig,
        response_code=req.response_code,
        paid_amount=req.amount,
        db=db,
    )


@router.post("/webhook/stripe")
async def stripe_webhook(
    request: Request,
    stripe_signature: Optional[str] = Header(None, alias="Stripe-Signature"),
    db: Session = Depends(get_db),
) -> Dict[str, Any]:
    """Stripe webhook verifying Stripe-Signature HMAC-SHA256 over raw body."""
    raw_body = await request.body()
    try:
        payload = json.loads(raw_body.decode("utf-8"))
    except Exception:
        raise HTTPException(status_code=400, detail="Invalid JSON payload.")

    obj = payload.get("data", {}).get("object", payload)
    tx_id = obj.get("transaction_id") or payload.get("transaction_id")
    if not tx_id:
        raise HTTPException(status_code=400, detail="Missing transaction_id in Stripe payload.")

    return payment_service.confirm_payment(
        transaction_id=tx_id,
        stripe_signature=stripe_signature,
        raw_payload=raw_body,
        paid_amount=obj.get("amount"),
        db=db,
    )


@router.post("/sandbox/simulate-webhook")
def simulate_sandbox_payment(
    req: SandboxSimulateRequest,
    current_user: Dict[str, Any] = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> Dict[str, Any]:
    """
    Explicitly enabled development-only simulator restricted to the configured admin.
    """
    if not payment_service.is_sandbox_enabled:
        raise HTTPException(status_code=404, detail="Payment sandbox is disabled.")
    if current_user.get("email") != "admin@travel.ai":
        raise HTTPException(status_code=403, detail="Administrator access is required.")
    return payment_service.simulate_sandbox_gateway_callback(req.transaction_id, db=db)


@router.get("/{transaction_id}")
def get_transaction_status(
    transaction_id: str,
    db: Session = Depends(get_db),
) -> Dict[str, Any]:
    """Get persistent transaction status and payment details."""
    tx = payment_service.get_transaction(transaction_id, db=db)
    if not tx:
        raise HTTPException(status_code=404, detail="Transaction not found.")
    return tx
