"""
Apple Wallet & Google Wallet Pass Generator Service.
Generates standard boarding pass and hotel check-in voucher PKPass structures.
"""
from typing import Dict, Any

class WalletPassService:
    def generate_apple_wallet_pass(self, booking_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Generate Apple Wallet PKPass metadata format.
        """
        booking_code = booking_data.get("booking_code", "AGY-TRV-8821")
        dest = booking_data.get("destination", "Liverpool")
        passenger = booking_data.get("passenger_name", "NGUYEN VAN DU KHACH")

        return {
            "formatVersion": 1,
            "passTypeIdentifier": "pass.com.antigravity.travel",
            "serialNumber": booking_code,
            "teamIdentifier": "AGY998271",
            "organizationName": "Antigravity AI Travel Agent",
            "description": f"Vé máy bay & Thẻ lưu trú {dest}",
            "logoText": "AI TRAVEL PASS",
            "foregroundColor": "rgb(255, 255, 255)",
            "backgroundColor": "rgb(15, 23, 42)", # Deep Slate
            "labelColor": "rgb(56, 189, 248)",     # Sky Blue
            "barcode": {
                "message": f"https://travel.antigravity.ai/verify/{booking_code}",
                "format": "PKBarcodeFormatQR",
                "messageEncoding": "iso-8859-1",
                "altText": booking_code
            },
            "boardingPass": {
                "transitType": "PKTransitTypeAir",
                "headerFields": [
                    {"key": "class", "label": "HẠNG", "value": "ECONOMY DELUXE"}
                ],
                "primaryFields": [
                    {"key": "origin", "label": "KHỞI HÀNH", "value": booking_data.get("origin_iata", "SGN")},
                    {"key": "destination", "label": "ĐIỂM ĐẾN", "value": booking_data.get("dest_iata", "LPL")}
                ],
                "secondaryFields": [
                    {"key": "passenger", "label": "HÀNH KHÁCH", "value": passenger},
                    {"key": "flight", "label": "CHUYẾN BAY", "value": booking_data.get("flight_number", "QR-992")}
                ],
                "auxiliaryFields": [
                    {"key": "gate", "label": "CỬA", "value": "G08"},
                    {"key": "seat", "label": "CHỖ NGỒI", "value": "14A"},
                    {"key": "boarding", "label": "GIỜ LÊN MÁY BAY", "value": "07:45"}
                ]
            }
        }

wallet_service = WalletPassService()
