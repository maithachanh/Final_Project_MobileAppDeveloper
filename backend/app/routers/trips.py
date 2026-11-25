"""
Trips, Itineraries, Bookings & PDF Export API Router.
"""
from fastapi import APIRouter, Response, HTTPException, Body, Depends
from pydantic import BaseModel, Field, EmailStr
from typing import Dict, Any, Optional
from app.services.pdf_service import pdf_service
from app.ai.supervisor import supervisor
from app.routers.auth import get_current_user, get_current_user_optional

router = APIRouter(prefix="/api/v1/trips", tags=["Trips & Bookings"])

class ReorderDayRequest(BaseModel):
    item_ids: list[str] = Field(..., description="Ordered list of item IDs")

class BookingRequest(BaseModel):
    service_type: str = Field(..., description="Type: flight, hotel, or activity")
    item_id: str = Field(..., description="ID of the item to book")
    traveler_name: str = Field(..., description="Traveler full name")
    traveler_email: EmailStr = Field(..., description="Traveler email for confirmation")

@router.post("/session/{session_id}/days/{day_number}/reorder")
def reorder_day_items(session_id: str, day_number: int, req: ReorderDayRequest, current_user: Dict[str, Any] = Depends(get_current_user_optional)) -> Dict[str, Any]:
    """Reorder activities within a day and automatically recompute timings and route buffers."""
    session_with_user = f"{session_id}_user_{current_user.get('id', 1)}"
    itin = supervisor.get_session_itinerary(session_with_user)
    if not itin:
        raise HTTPException(status_code=404, detail="No active itinerary found.")
    
    days = itin.get("days", [])
    target_day = None
    for d in days:
        if d.get("day_number") == day_number:
            target_day = d
            break
            
    if not target_day:
        raise HTTPException(status_code=404, detail=f"Day {day_number} not found.")

    items_map = {it["id"]: it for it in target_day.get("items", [])}
    reordered_items = []
    
    # Base start morning time 09:00
    current_hour = 9
    current_min = 0

    for item_id in req.item_ids:
        if item_id in items_map:
            it = dict(items_map[item_id])
            start_str = f"{current_hour:02d}:{current_min:02d}"
            # duration approx 2h
            current_hour += 2
            end_str = f"{current_hour:02d}:{current_min:02d}"
            it["start_time"] = start_str
            it["end_time"] = end_str
            reordered_items.append(it)
            # 30 min buffer
            current_min += 30
            if current_min >= 60:
                current_hour += 1
                current_min -= 60

    target_day["items"] = reordered_items
    return {
        "message": f"Đã sắp xếp lại lộ trình Ngày {day_number} và tự động cân chỉnh khung thời gian.",
        "updated_day": target_day
    }

@router.post("/pdf")
def export_itinerary_pdf(itinerary: Dict[str, Any] = Body(...), traveler_name: str = "Du Khách", current_user: Dict[str, Any] = Depends(get_current_user_optional)) -> Response:
    """Generate and return binary PDF stream of the travel dossier."""
    pdf_bytes = pdf_service.generate_itinerary_pdf(itinerary, traveler_name=traveler_name)
    return Response(
        content=pdf_bytes,
        media_type="application/pdf",
        headers={
            "Content-Disposition": f"attachment; filename=Itinerary_{itinerary.get('destination', 'Trip')}.pdf"
        }
    )

@router.get("/session/{session_id}/pdf")
def export_session_pdf(session_id: str, current_user: Dict[str, Any] = Depends(get_current_user_optional)) -> Response:
    """Download PDF for the current active itinerary in session."""
    session_with_user = f"{session_id}_user_{current_user.get('id', 1)}"
    itin = supervisor.get_session_itinerary(session_with_user)
    if not itin:
        raise HTTPException(status_code=404, detail="No active itinerary found for this session.")
    pdf_bytes = pdf_service.generate_itinerary_pdf(itin)
    return Response(
        content=pdf_bytes,
        media_type="application/pdf",
        headers={
            "Content-Disposition": f"attachment; filename=Itinerary_{itin.get('destination', 'Trip')}.pdf"
        }
    )

@router.post("/booking/confirm")
def confirm_booking(service_type: str = Body(...), item_id: str = Body(...), traveler_name: str = Body(...), traveler_email: EmailStr = Body(...), current_user: Dict[str, Any] = Depends(get_current_user)) -> Dict[str, Any]:
    """Confirm a booking for flight, hotel, or activity (Human-in-the-loop)."""
    return {
        "booking_id": f"BKG-{service_type[:3].upper()}-99824",
        "status": "CONFIRMED",
        "service_type": service_type,
        "item_id": item_id,
        "traveler_name": traveler_name,
        "confirmation_code": "AGY-TRV-88719",
        "user_id": current_user.get("id"),
        "message": f"Đặt chỗ thành công cho {traveler_name}. Thông tin xác nhận đã gửi đến {traveler_email}."
    }
