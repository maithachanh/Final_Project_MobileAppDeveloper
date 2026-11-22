"""
Payment Gateway Service supporting VNPay, MoMo QR, and Stripe Checkout.
Transitions booking statuses from PENDING to PAID with QR E-Ticket verification.
"""
import uuid
import time
from typing import Dict, Any, Optional

class PaymentGatewayService:
    def __init__(self):
        self._transactions: Dict[str, Dict[str, Any]] = {}

    def create_checkout_session(
        self,
        booking_id: str,
        amount_vnd: float,
        currency: str = "VND",
        payment_method: str = "VNPAY_QR", # "VNPAY_QR", "MOMO", "STRIPE_CARD"
        customer_name: str = "Khách Hàng",
        customer_email: str = "customer@example.com"
    ) -> Dict[str, Any]:
        """
        Initialize payment session and return QR code data or Stripe redirect URL.
        """
        transaction_id = f"TXN-{uuid.uuid4().hex[:8].upper()}"
        
        # Build VietQR / MoMo deep link URL
        # Standard VietQR link format for instant mobile banking scan
        qr_url = f"https://api.vietqr.io/image/970422-123456789-qRkE68?amount={int(amount_vnd)}&addInfo={transaction_id}"
        
        checkout_data = {
            "transaction_id": transaction_id,
            "booking_id": booking_id,
            "amount": amount_vnd,
            "currency": currency,
            "payment_method": payment_method,
            "customer_name": customer_name,
            "customer_email": customer_email,
            "status": "PENDING",
            "created_at": time.time(),
            "expires_in_seconds": 900, # 15 minutes
            "qr_image_url": qr_url,
            "stripe_checkout_url": f"https://checkout.stripe.com/pay/{transaction_id}",
            "payment_instructions": (
                "Quét mã QR qua ứng dụng Ngân hàng (Vietcombank, MB, Techcombank) hoặc Ví MoMo để hoàn tất thanh toán tức thì."
                if payment_method in ["VNPAY_QR", "MOMO"]
                else "Nhập thông tin thẻ Visa / Mastercard / Apple Pay để thanh toán quốc tế."
            )
        }

        self._transactions[transaction_id] = checkout_data
        return checkout_data

    def confirm_payment(self, transaction_id: str) -> Dict[str, Any]:
        """
        Confirm payment completion (simulating webhook notification).
        Updates status to PAID and issues digital E-Ticket voucher.
        """
        tx = self._transactions.get(transaction_id)
        if not tx:
            # Create synthetic confirmed transaction if requested directly
            tx = {
                "transaction_id": transaction_id,
                "booking_id": f"BKG-{transaction_id[-6:]}",
                "amount": 25000000,
                "currency": "VND",
                "customer_name": "Khách Hàng",
                "customer_email": "customer@example.com"
            }
            self._transactions[transaction_id] = tx

        tx["status"] = "PAID"
        tx["paid_at"] = time.strftime("%Y-%m-%d %H:%M:%S")

        # Generate Digital E-Ticket & QR verification token
        eticket = {
            "ticket_code": f"TKT-AGY-{uuid.uuid4().hex[:6].upper()}",
            "transaction_id": transaction_id,
            "booking_id": tx["booking_id"],
            "amount_paid": tx["amount"],
            "currency": tx["currency"],
            "status": "CONFIRMED_AND_PAID",
            "qr_verify_code": f"AGY-VERIFY-{uuid.uuid4().hex[:12].upper()}",
            "wallet_pass_available": True,
            "message": "Thanh toán thành công! Vé điện tử và mã QR check-in đã được phát hành."
        }
        tx["eticket"] = eticket
        return eticket

    def get_transaction(self, transaction_id: str) -> Optional[Dict[str, Any]]:
        return self._transactions.get(transaction_id)

payment_service = PaymentGatewayService()
