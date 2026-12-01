"""
Comprehensive Unit & Integration Tests for Travel Agent Backend.
"""
import uuid

import pytest
from fastapi.testclient import TestClient
from app.main import app
from app.ai.date_parser import extract_full_trip_requirements
from app.services.currency_service import currency_service
from app.services.flight_service import flight_service
from app.services.pdf_service import pdf_service
from app.services.payment_service import payment_service

client = TestClient(app)

def test_health_check():
    response = client.get("/api/v1/health")
    assert response.status_code == 200
    assert response.json()["status"] == "HEALTHY"

def test_currency_conversion():
    # Test 10,000 GBP to VND
    conv = currency_service.convert(10000, "GBP", "VND")
    assert conv["amount"] == 10000
    assert conv["from_currency"] == "GBP"
    assert conv["to_currency"] == "VND"
    # 10,000 GBP must be approximately 330M - 345M VND
    assert 320_000_000 <= conv["converted_amount"] <= 360_000_000
    # Must have non-empty formatted_output and rate_applied
    assert "formatted_output" in conv and len(conv["formatted_output"]) > 0
    assert "10,000 GBP =" in conv["formatted_output"]
    assert "rate_applied" in conv and conv["rate_applied"] > 30000

def test_currency_api_endpoint():
    response = client.get("/api/v1/currency/convert?from=GBP&to=VND&amount=10000")
    assert response.status_code == 200
    data = response.json()
    assert data["converted_amount"] > 320_000_000
    assert "formatted_output" in data
    assert "10,000 GBP =" in data["formatted_output"]
    assert "rate_applied" in data

def test_translation_api_endpoint():
    # Test 'Xin Chào' -> Japanese with Phonetics & Audio
    response = client.post("/api/v1/translation/translate", json={
        "text": "Xin Chào",
        "target_lang": "ja",
        "source_lang": "vi"
    })
    assert response.status_code == 200
    data = response.json()
    assert data["translated_text"] == "こんにちは"
    assert "Kon'nichiwa" in data["phonetic"]
    assert data["audio_url"].startswith("/api/v1/translation/tts?")

def test_ocr_translation_endpoint():
    # Test Image OCR endpoint with tourist sample sign
    response = client.post("/api/v1/translation/ocr-translate", json={
        "sample_type": "japanese_greeting",
        "target_lang": "vi"
    })
    assert response.status_code == 200
    data = response.json()
    assert data["extracted_text"] == "こんにちは"
    assert "Xin chào" in data["translated_text"]
    assert "Kon'nichiwa" in data["phonetic"]

def test_requirements_date_and_budget_parsing():
    query = "Tôi muốn đi từ Tp.HCM đến Liverpool từ ngày 25-7 đến 5-8, ngân sách 10000 bảng anh, thích ăn uống và văn hóa"
    reqs = extract_full_trip_requirements(query)
    assert reqs["origin"] == "Ho Chi Minh City"
    assert reqs["origin_airport"]["iata"] == "SGN"
    assert reqs["destination"] == "Liverpool"
    assert reqs["dest_airport"]["iata"] == "LPL"
    assert reqs["duration_days"] == 12
    assert reqs["currency"] == "GBP"
    assert reqs["budget"] == 10000.0
    assert reqs["budget_in_vnd"] > 300_000_000

def test_flight_duration_and_distance():
    # HAN to JFK (~13,100 km) must have realistic flight duration > 18 hours and 1 stop
    res = flight_service.search_flights("HAN", "JFK", "2026-12-01")
    outbound = res["outbound_flight"]
    assert outbound["flight_duration_hours"] >= 18.0
    assert outbound["stops"] == 1
    assert res["distance_km"] > 12000

def test_full_itinerary_and_pdf_generation():
    req = {
        "session_id": "test_pytest_session",
        "prompt": "Đi từ Tp.HCM đến Liverpool từ ngày 25-7 đến 5-8, ngân sách 10000 bảng anh"
    }
    resp = client.post("/api/v1/ai/plan-trip", json=req)
    assert resp.status_code == 200
    data = resp.json()
    assert data["type"] == "plan"
    itin = data["itinerary"]
    assert len(itin["days"]) == 12
    # Verify non-empty physical addresses for activities
    for day in itin["days"]:
        for item in day["items"]:
            assert "address" in item and len(item["address"]) > 5
    # Verify PDF generation
    pdf_resp = client.get("/api/v1/trips/session/test_pytest_session/pdf")
    assert pdf_resp.status_code == 200
    assert len(pdf_resp.content) > 10000

def test_expense_splitting_algorithm():
    payload = {
        "members": ["Nam", "Linh", "Huy"],
        "expenses": [
            {"payer": "Nam", "amount": 300000, "category": "Taxi"},
            {"payer": "Linh", "amount": 1200000, "category": "Ăn tối"}
        ]
    }
    resp = client.post("/api/v1/collaborative/expenses/calculate", json=payload)
    assert resp.status_code == 200
    res = resp.json()
    assert res["total_trip_spent"] == 1500000
    assert len(res["settlements"]) > 0

def test_payment_checkout_flow():
    payload = {
        "booking_id": "BKG-TEST-123",
        "amount": 25000000,
        "currency": "VND",
        "payment_method": "VNPAY_QR",
        "customer_name": "Test Du Khach",
        "customer_email": "test@travel.ai"
    }
    resp = client.post("/api/v1/payments/create-checkout", json=payload)
    assert resp.status_code == 200
    tx_id = resp.json()["transaction_id"]
    assert resp.json()["status"] == "PENDING"
    assert resp.json()["qr_image_url"] == ""
    assert resp.json()["stripe_checkout_url"] == ""
    
    # An unsigned request must not issue a ticket.
    conf = client.post("/api/v1/payments/confirm", json={"transaction_id": tx_id})
    assert conf.status_code == 403

    signature = payment_service.compute_vnpay_hmac_sha512(
        transaction_id=tx_id,
        booking_id=payload["booking_id"],
        amount=payload["amount"],
        currency=payload["currency"],
    )
    conf = client.post(
        "/api/v1/payments/confirm",
        json={
            "transaction_id": tx_id,
            "signature": signature,
            "amount": payload["amount"],
        },
    )
    assert conf.status_code == 200
    assert conf.json()["status"] == "CONFIRMED_AND_PAID"


def test_unknown_payment_transaction_is_not_created_or_confirmed():
    response = client.post(
        "/api/v1/payments/confirm",
        json={"transaction_id": "TXN-DOES-NOT-EXIST"},
    )
    assert response.status_code == 404

def test_auth_registration_and_login():
    email = f"newuser-{uuid.uuid4().hex}@travel.ai"
    reg_payload = {
        "email": email,
        "password": "Password123@",
        "full_name": "Nguyễn Văn Mới",
        "language": "vi",
        "currency": "VND"
    }
    reg_resp = client.post("/api/v1/auth/register", json=reg_payload)
    assert reg_resp.status_code == 200
    token = reg_resp.json()["access_token"]
    assert len(token) > 20

    # Test me
    me_resp = client.get("/api/v1/auth/me", headers={"Authorization": f"Bearer {token}"})
    assert me_resp.status_code == 200
    assert me_resp.json()["user"]["email"] == email
