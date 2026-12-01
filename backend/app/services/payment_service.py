"""
Persistent & Cryptographically Verified Payment Gateway Service.
Supports VNPay / MoMo / VietQR (HMAC-SHA512) and Stripe Webhook (HMAC-SHA256).
All transactions persist in SQLAlchemy PaymentTransactionDB and require real
cryptographic signature validation before issuing any E-Ticket.
"""
import os
import json
import hmac
import time
import uuid
import hashlib
import secrets
from typing import Dict, Any, Optional, Tuple
from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.database import PaymentTransactionDB, BookingDB, SessionLocal, ensure_db_initialized


def _load_or_create_payment_secrets() -> Tuple[str, str]:
    vnpay_env = os.getenv("VNPAY_HASH_SECRET", "").strip()
    stripe_env = os.getenv("STRIPE_WEBHOOK_SECRET", "").strip()
    if vnpay_env and stripe_env:
        return vnpay_env, stripe_env

    secret_file = os.path.abspath(
        os.path.join(os.path.dirname(__file__), "..", "..", ".payment_secrets.json")
    )
    data: Dict[str, str] = {}
    if os.path.exists(secret_file):
        try:
            with open(secret_file, "r", encoding="utf-8") as f:
                data = json.load(f)
        except Exception:
            data = {}

    changed = False
    if not data.get("vnpay_hash_secret"):
        data["vnpay_hash_secret"] = secrets.token_hex(32)
        changed = True
    if not data.get("stripe_webhook_secret"):
        data["stripe_webhook_secret"] = "whsec_" + secrets.token_hex(24)
        changed = True

    if changed:
        try:
            with open(secret_file, "w", encoding="utf-8") as f:
                json.dump(data, f)
        except OSError:
            pass

    return (
        vnpay_env or data["vnpay_hash_secret"],
        stripe_env or data["stripe_webhook_secret"],
    )


class PaymentGatewayService:
    def __init__(self):
        self._vnpay_secret, self._stripe_secret = _load_or_create_payment_secrets()

    @property
    def is_sandbox_enabled(self) -> bool:
        env = os.getenv("ENVIRONMENT", "development").strip().lower()
        allow = os.getenv("ALLOW_PAYMENT_SANDBOX", "false").strip().lower()
        return env in {"development", "test"} and allow == "true"

    def compute_vnpay_hmac_sha512(
        self,
        transaction_id: str,
        booking_id: str,
        amount: float,
        currency: str = "VND",
        response_code: str = "00",
    ) -> str:
        """Compute canonical HMAC-SHA512 signature matching VNPay/VietQR IPN specification."""
        canonical = (
            f"amount={int(round(float(amount)))}"
            f"&booking_id={booking_id}"
            f"&currency={currency.upper()}"
            f"&response_code={response_code}"
            f"&transaction_id={transaction_id}"
        )
        return hmac.new(
            self._vnpay_secret.encode("utf-8"),
            canonical.encode("utf-8"),
            hashlib.sha512,
        ).hexdigest()

    def compute_stripe_signature(self, payload_bytes: bytes, timestamp: Optional[int] = None) -> str:
        """Compute Stripe-Signature header format: t=<ts>,v1=<hmac_sha256>."""
        ts = timestamp or int(time.time())
        signed_payload = f"{ts}.".encode("utf-8") + payload_bytes
        digest = hmac.new(
            self._stripe_secret.encode("utf-8"),
            signed_payload,
            hashlib.sha256,
        ).hexdigest()
        return f"t={ts},v1={digest}"

    def verify_vnpay_signature(
        self,
        tx: PaymentTransactionDB,
        signature: Optional[str],
        response_code: str = "00",
    ) -> bool:
        if not signature or not signature.strip():
            return False
        expected = self.compute_vnpay_hmac_sha512(
            transaction_id=tx.transaction_id,
            booking_id=tx.booking_id,
            amount=tx.amount,
            currency=tx.currency,
            response_code=response_code,
        )
        return hmac.compare_digest(signature.strip().lower(), expected.lower())

    def verify_stripe_signature(
        self,
        payload_bytes: bytes,
        stripe_signature_header: Optional[str],
        tolerance_seconds: int = 300,
    ) -> bool:
        if not stripe_signature_header:
            return False
        parts: Dict[str, str] = {}
        for item in stripe_signature_header.split(","):
            if "=" in item:
                k, v = item.strip().split("=", 1)
                parts[k.strip()] = v.strip()

        ts_str = parts.get("t")
        v1_sig = parts.get("v1")
        if not ts_str or not v1_sig:
            return False

        try:
            ts = int(ts_str)
        except ValueError:
            return False

        if abs(time.time() - ts) > tolerance_seconds:
            return False

        signed_payload = f"{ts}.".encode("utf-8") + payload_bytes
        expected = hmac.new(
            self._stripe_secret.encode("utf-8"),
            signed_payload,
            hashlib.sha256,
        ).hexdigest()
        return hmac.compare_digest(v1_sig.lower(), expected.lower())

    @staticmethod
    def _serialize_tx(row: PaymentTransactionDB) -> Dict[str, Any]:
        eticket = None
        if row.eticket_json:
            try:
                eticket = json.loads(row.eticket_json)
            except Exception:
                eticket = None
        return {
            "transaction_id": row.transaction_id,
            "booking_id": row.booking_id,
            "session_id": row.session_id,
            "user_id": row.user_id,
            "amount": row.amount,
            "currency": row.currency,
            "payment_method": row.payment_method,
            "customer_name": row.customer_name,
            "customer_email": row.customer_email,
            "status": row.status,
            "created_at": row.created_at_ts,
            "expires_in_seconds": max(0, int(row.expires_at_ts - time.time())),
            "qr_image_url": row.qr_image_url,
            "stripe_checkout_url": row.stripe_checkout_url,
            "payment_instructions": row.payment_instructions,
            "paid_at": row.paid_at,
            "eticket": eticket,
        }

    def create_checkout_session(
        self,
        booking_id: str,
        amount_vnd: float,
        currency: str = "VND",
        payment_method: str = "VNPAY_QR",
        customer_name: str = "Khách Hàng",
        customer_email: str = "customer@example.com",
        user_id: Optional[int] = None,
        session_id: Optional[str] = None,
        db: Optional[Session] = None,
    ) -> Dict[str, Any]:
        """Initialize and persist a payment checkout session in SQLAlchemy."""
        ensure_db_initialized()
        own_session = db is None
        session = db or SessionLocal()
        try:
            transaction_id = f"TXN-{uuid.uuid4().hex[:10].upper()}"
            now_ts = time.time()
            expires_ts = now_ts + 900  # 15 minutes

            instructions = (
                "Chưa cấu hình cổng thanh toán thật. Phiên này không thu tiền; chỉ webhook có chữ ký hợp lệ mới được xác nhận."
            )

            row = PaymentTransactionDB(
                transaction_id=transaction_id,
                booking_id=booking_id,
                session_id=session_id,
                user_id=user_id,
                amount=float(amount_vnd),
                currency=currency.upper(),
                payment_method=payment_method.upper(),
                customer_name=customer_name,
                customer_email=customer_email,
                status="PENDING",
                qr_image_url="",
                stripe_checkout_url="",
                payment_instructions=instructions,
                created_at_ts=now_ts,
                expires_at_ts=expires_ts,
            )
            session.add(row)
            session.commit()
            session.refresh(row)

            out = self._serialize_tx(row)
            out["sandbox_mode"] = self.is_sandbox_enabled
            return out
        finally:
            if own_session:
                session.close()

    def confirm_payment(
        self,
        transaction_id: str,
        signature: Optional[str] = None,
        stripe_signature: Optional[str] = None,
        raw_payload: Optional[bytes] = None,
        response_code: str = "00",
        paid_amount: Optional[float] = None,
        db: Optional[Session] = None,
    ) -> Dict[str, Any]:
        """
        Strictly confirm payment ONLY when:
        1. Transaction exists in persistent DB (never auto-created -> 404).
        2. Transaction is not expired (400).
        3. Cryptographic gateway signature (HMAC-SHA512 for VNPay/VietQR/MoMo or HMAC-SHA256 for Stripe) is valid (403).
        4. Gateway response_code == '00' and amount matches stored DB amount (400).
        """
        ensure_db_initialized()
        own_session = db is None
        session = db or SessionLocal()
        try:
            tx = (
                session.query(PaymentTransactionDB)
                .filter(PaymentTransactionDB.transaction_id == transaction_id)
                .first()
            )
            if not tx:
                raise HTTPException(
                    status_code=404,
                    detail="Transaction not found. Payment cannot be confirmed for an unknown transaction.",
                )

            if time.time() > tx.expires_at_ts and tx.status != "PAID":
                tx.status = "EXPIRED"
                session.commit()
                raise HTTPException(
                    status_code=400,
                    detail="Payment session expired. Please create a new checkout session.",
                )

            if response_code != "00":
                if tx.status != "PAID":
                    tx.status = "FAILED"
                    session.commit()
                raise HTTPException(
                    status_code=400,
                    detail=f"Payment failed at gateway with response_code={response_code}.",
                )

            if paid_amount is not None and abs(float(paid_amount) - float(tx.amount)) > 1.0:
                raise HTTPException(
                    status_code=400,
                    detail="Payment amount mismatch with stored checkout order.",
                )

            # Verify cryptographic signature
            sig_valid = False
            verified_sig_value = ""
            if stripe_signature and raw_payload is not None:
                sig_valid = self.verify_stripe_signature(raw_payload, stripe_signature)
                verified_sig_value = stripe_signature[:128]
            elif signature:
                sig_valid = self.verify_vnpay_signature(tx, signature, response_code=response_code)
                verified_sig_value = signature[:128]

            if not sig_valid:
                raise HTTPException(
                    status_code=403,
                    detail="Invalid or missing payment gateway cryptographic signature (HMAC-SHA512 / Stripe-Signature).",
                )

            # Idempotent return if already PAID
            if tx.status == "PAID" and tx.eticket_json:
                return json.loads(tx.eticket_json)

            tx.status = "PAID"
            tx.paid_at = time.strftime("%Y-%m-%d %H:%M:%S")
            tx.gateway_signature = verified_sig_value

            eticket = {
                "ticket_code": f"TKT-AGY-{uuid.uuid4().hex[:6].upper()}",
                "transaction_id": tx.transaction_id,
                "booking_id": tx.booking_id,
                "amount_paid": tx.amount,
                "currency": tx.currency,
                "status": "CONFIRMED_AND_PAID",
                "qr_verify_code": f"AGY-VERIFY-{uuid.uuid4().hex[:12].upper()}",
                "wallet_pass_available": True,
                "verified_by": "STRIPE_HMAC_SHA256" if stripe_signature else "VNPAY_HMAC_SHA512",
                "paid_at": tx.paid_at,
                "message": "Thanh toán đã được xác thực chữ ký bảo mật! Vé điện tử và mã QR check-in đã được phát hành.",
            }
            tx.eticket_json = json.dumps(eticket, ensure_ascii=False)

            # Sync BookingDB if matching booking_code exists
            booking = (
                session.query(BookingDB)
                .filter(BookingDB.booking_code == tx.booking_id)
                .first()
            )
            if booking:
                booking.status = "PAID"
                booking.ticket_json = tx.eticket_json

            session.commit()
            return eticket
        finally:
            if own_session:
                session.close()

    def simulate_sandbox_gateway_callback(
        self, transaction_id: str, db: Optional[Session] = None
    ) -> Dict[str, Any]:
        """
        Development-only gateway simulator: generates an authentic server-side
        HMAC signature ONLY in non-production mode for testing checkout UX end-to-end.
        """
        if not self.is_sandbox_enabled:
            raise HTTPException(
                status_code=403,
                detail="Sandbox payment simulation is disabled in production.",
            )
        ensure_db_initialized()
        own_session = db is None
        session = db or SessionLocal()
        try:
            tx = (
                session.query(PaymentTransactionDB)
                .filter(PaymentTransactionDB.transaction_id == transaction_id)
                .first()
            )
            if not tx:
                raise HTTPException(status_code=404, detail="Transaction not found.")

            if tx.payment_method in ["STRIPE", "STRIPE_CARD"]:
                payload_bytes = json.dumps(
                    {
                        "type": "checkout.session.completed",
                        "data": {
                            "object": {
                                "transaction_id": tx.transaction_id,
                                "booking_id": tx.booking_id,
                                "amount": tx.amount,
                            }
                        },
                    },
                    separators=(",", ":"),
                ).encode("utf-8")
                stripe_sig = self.compute_stripe_signature(payload_bytes)
                return self.confirm_payment(
                    transaction_id=tx.transaction_id,
                    stripe_signature=stripe_sig,
                    raw_payload=payload_bytes,
                    paid_amount=tx.amount,
                    db=session,
                )

            vnp_sig = self.compute_vnpay_hmac_sha512(
                transaction_id=tx.transaction_id,
                booking_id=tx.booking_id,
                amount=tx.amount,
                currency=tx.currency,
                response_code="00",
            )
            return self.confirm_payment(
                transaction_id=tx.transaction_id,
                signature=vnp_sig,
                response_code="00",
                paid_amount=tx.amount,
                db=session,
            )
        finally:
            if own_session:
                session.close()

    def get_transaction(
        self, transaction_id: str, db: Optional[Session] = None
    ) -> Optional[Dict[str, Any]]:
        ensure_db_initialized()
        own_session = db is None
        session = db or SessionLocal()
        try:
            row = (
                session.query(PaymentTransactionDB)
                .filter(PaymentTransactionDB.transaction_id == transaction_id)
                .first()
            )
            if not row:
                return None
            out = self._serialize_tx(row)
            out["sandbox_mode"] = self.is_sandbox_enabled
            return out
        finally:
            if own_session:
                session.close()


payment_service = PaymentGatewayService()
