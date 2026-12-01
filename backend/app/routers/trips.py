"""
Trips, Itineraries, Flight/Hotel Search, Persistent Bookings & Unicode PDF Export API Router.
"""
import json
import uuid
import urllib.parse
from typing import Dict, Any, Optional, List
from fastapi import APIRouter, Response, HTTPException, Body, Depends, Query
from pydantic import BaseModel, Field, EmailStr
from sqlalchemy.orm import Session

from app.database import get_db, BookingDB
from app.services.pdf_service import pdf_service
from app.services.flight_service import flight_service
from app.services.hotel_service import hotel_service
from app.services.ota_provider import ota_service
from app.ai.supervisor import supervisor
from app.ai.critique_agent import critique_agent
from app.routers.auth import get_current_user_optional, resolve_scoped_session_id

router = APIRouter(prefix="/api/v1/trips", tags=["Trips & Bookings"])


class ReorderDayRequest(BaseModel):
    item_ids: List[str] = Field(..., description="Ordered list of item IDs")


class ItineraryItemEdit(BaseModel):
    id: Optional[str] = None
    title: str = Field(..., min_length=1)
    type: str = Field("attraction")
    start_time: str = Field("09:00")
    end_time: str = Field("11:00")
    location: str = Field("")
    address: str = Field("Trung tâm thành phố")
    latitude: Optional[float] = None
    longitude: Optional[float] = None
    estimated_cost_vnd: float = Field(0, ge=0)
    notes: str = Field("")


class UpdateDayRequest(BaseModel):
    theme: Optional[str] = None
    items: List[ItineraryItemEdit]


class FlightSearchRequest(BaseModel):
    origin: str = Field("Ho Chi Minh City")
    destination: str = Field("Côn Đảo")
    departure_date: str = Field("2027-07-25")
    return_date: Optional[str] = Field(None)
    travelers: int = Field(1, ge=1, le=20)
    budget_vnd: Optional[float] = Field(None)


class HotelSearchRequest(BaseModel):
    city: str = Field("Côn Đảo")
    check_in_date: str = Field("2027-07-25")
    nights: int = Field(3, ge=1, le=60)
    budget_vnd: Optional[float] = Field(None)


class BookingConfirmRequest(BaseModel):
    service_type: str = Field(..., description="flight, hotel, activity, or package")
    item_id: str = Field(..., description="ID of the item or trip")
    traveler_name: str = Field("Nguyễn Văn Du Khách")
    traveler_email: EmailStr = Field("traveler@example.com")
    session_id: Optional[str] = Field("default_user_session")
    destination: Optional[str] = Field("Côn Đảo")
    amount_vnd: float = Field(0, ge=0)


@router.post("/flights/search")
def search_flights(req: FlightSearchRequest) -> Dict[str, Any]:
    """Search flights using Haversine distance & realistic carrier/transit logic."""
    return flight_service.search_flights(
        origin_city_or_code=req.origin,
        dest_city_or_code=req.destination,
        departure_date_str=req.departure_date,
        return_date_str=req.return_date,
        travelers=req.travelers,
        target_budget_vnd=req.budget_vnd,
    )


@router.post("/hotels/search")
def search_hotels(req: HotelSearchRequest) -> Dict[str, Any]:
    """Search hotels by city, dates, nights, and budget."""
    hotels = hotel_service.search_hotels(
        city_name=req.city,
        check_in_date=req.check_in_date,
        nights=req.nights,
        target_budget_vnd=req.budget_vnd,
    )
    return {"city": req.city, "nights": req.nights, "hotels": hotels}


@router.post("/session/{session_id}/days/{day_number}/reorder")
def reorder_day_items(
    session_id: str,
    day_number: int,
    req: ReorderDayRequest,
    current_user: Dict[str, Any] = Depends(get_current_user_optional),
) -> Dict[str, Any]:
    """Reorder activities within a day, recompute timings, and persist to DB."""
    scoped_session = resolve_scoped_session_id(session_id, current_user)
    itin = supervisor.get_session_itinerary(scoped_session)
    if not itin:
        raise HTTPException(status_code=404, detail="No active itinerary found.")

    days = itin.get("days", [])
    target_day = next((d for d in days if d.get("day_number") == day_number), None)
    if not target_day:
        raise HTTPException(status_code=404, detail=f"Day {day_number} not found.")

    items_map = {it["id"]: it for it in target_day.get("items", [])}
    reordered_items = []
    current_hour = 8
    current_min = 30

    for item_id in req.item_ids:
        if item_id in items_map:
            it = dict(items_map[item_id])
            start_str = f"{current_hour:02d}:{current_min:02d}"
            end_hour = current_hour + 2
            end_str = f"{min(23, end_hour):02d}:{current_min:02d}"
            it["start_time"] = start_str
            it["end_time"] = end_str
            reordered_items.append(it)
            current_hour = end_hour
            current_min += 30
            if current_min >= 60:
                current_hour += 1
                current_min -= 60
            if current_hour > 21:
                current_hour = 21

    target_day["items"] = reordered_items
    target_day["day_cost_vnd"] = sum(float(x.get("estimated_cost_vnd", 0)) for x in reordered_items)
    itin["critique"] = critique_agent.critique_itinerary(itin)
    supervisor.save_session_itinerary(scoped_session, itin, user_id=current_user.get("id"))

    return {
        "message": f"Đã sắp xếp lại lộ trình Ngày {day_number} và lưu thay đổi.",
        "updated_day": target_day,
        "itinerary": itin,
    }


@router.put("/session/{session_id}/days/{day_number}")
def update_day_itinerary(
    session_id: str,
    day_number: int,
    req: UpdateDayRequest,
    current_user: Dict[str, Any] = Depends(get_current_user_optional),
) -> Dict[str, Any]:
    """Edit, add, remove, or update items in a specific itinerary day and persist to DB."""
    scoped_session = resolve_scoped_session_id(session_id, current_user)
    itin = supervisor.get_session_itinerary(scoped_session)
    if not itin:
        raise HTTPException(status_code=404, detail="No active itinerary found.")

    days = itin.get("days", [])
    target_day = next((d for d in days if d.get("day_number") == day_number), None)
    if not target_day:
        raise HTTPException(status_code=404, detail=f"Day {day_number} not found.")

    if req.theme is not None:
        target_day["theme"] = req.theme

    hotel = itin.get("hotel") or {}
    default_lat = hotel.get("lat", 8.6869)
    default_lon = hotel.get("lon", 106.6075)

    updated_items = []
    for idx, item in enumerate(req.items):
        d_item = item.model_dump()
        if not d_item.get("id"):
            d_item["id"] = f"ITEM-D{day_number}-CUSTOM-{uuid.uuid4().hex[:5].upper()}"
        if not d_item.get("location"):
            d_item["location"] = d_item["title"]
        if d_item.get("latitude") is None:
            d_item["latitude"] = default_lat
        if d_item.get("longitude") is None:
            d_item["longitude"] = default_lon
        q = urllib.parse.quote(f"{d_item['location']}, {d_item['address']}".strip(", "))
        d_item["google_maps_url"] = f"https://www.google.com/maps/search/?api=1&query={q}"
        updated_items.append(d_item)

    target_day["items"] = updated_items
    target_day["day_cost_vnd"] = sum(float(x.get("estimated_cost_vnd", 0)) for x in updated_items)

    # Recompute grand total safely
    flight_cost = float((itin.get("cost_breakdown") or {}).get("flights_vnd") or 0)
    hotel_cost = float((itin.get("cost_breakdown") or {}).get("hotels_vnd") or (hotel.get("total_stay_cost_vnd") or 0))
    day_items_total = sum(
        float(it.get("estimated_cost_vnd", 0))
        for d in days
        for it in d.get("items", [])
        if it.get("type") not in ["flight", "hotel_checkin", "hotel_checkout"]
    )
    if flight_cost == 0:
        flight_cost = sum(
            float(it.get("estimated_cost_vnd", 0))
            for d in days
            for it in d.get("items", [])
            if it.get("type") == "flight"
        )
    itin["actual_total_cost_vnd"] = round(flight_cost + hotel_cost + day_items_total)
    itin["critique"] = critique_agent.critique_itinerary(itin)
    supervisor.save_session_itinerary(scoped_session, itin, user_id=current_user.get("id"))

    return {
        "message": f"Đã cập nhật lịch trình Ngày {day_number} thành công.",
        "updated_day": target_day,
        "itinerary": itin,
    }


@router.post("/pdf")
def export_itinerary_pdf(
    itinerary: Dict[str, Any] = Body(...),
    traveler_name: str = Query("Du Khách"),
) -> Response:
    """Generate and return binary Unicode PDF stream of the travel dossier."""
    pdf_bytes = pdf_service.generate_itinerary_pdf(itinerary, traveler_name=traveler_name)
    safe_dest = urllib.parse.quote(str(itinerary.get("destination", "Trip")).replace(" ", "_"))
    return Response(
        content=pdf_bytes,
        media_type="application/pdf",
        headers={
            "Content-Disposition": f"attachment; filename*=UTF-8''Itinerary_{safe_dest}.pdf"
        },
    )


@router.get("/session/{session_id}/pdf")
def export_session_pdf(
    session_id: str,
    traveler_name: str = Query("Nguyễn Văn Du Khách"),
    current_user: Dict[str, Any] = Depends(get_current_user_optional),
) -> Response:
    """Download PDF for the active itinerary stored in SessionDB."""
    scoped_session = resolve_scoped_session_id(session_id, current_user)
    itin = supervisor.get_session_itinerary(scoped_session)
    if not itin:
        raise HTTPException(status_code=404, detail="No active itinerary found for this session.")
    pdf_bytes = pdf_service.generate_itinerary_pdf(itin, traveler_name=traveler_name)
    safe_dest = urllib.parse.quote(str(itin.get("destination", "Trip")).replace(" ", "_"))
    return Response(
        content=pdf_bytes,
        media_type="application/pdf",
        headers={
            "Content-Disposition": f"attachment; filename*=UTF-8''Itinerary_{safe_dest}.pdf"
        },
    )


@router.post("/booking/confirm")
def confirm_booking(
    req: BookingConfirmRequest,
    current_user: Dict[str, Any] = Depends(get_current_user_optional),
    db: Session = Depends(get_db),
) -> Dict[str, Any]:
    """Confirm and persist a booking in SQLAlchemy BookingDB (supports both auth & guest sessions)."""
    booking_id = f"BKG-{req.service_type[:3].upper()}-{uuid.uuid4().hex[:6].upper()}"
    creds = ota_service.issue_airline_ticket_credentials(
        {"airline": "Vietnam Airlines / Partner", "flight_number": req.item_id[:10]},
        passenger_name=req.traveler_name,
    )
    confirmation_code = creds["pnr_code"]
    ticket_meta = {
        "destination": req.destination,
        "traveler_name": req.traveler_name,
        "traveler_email": req.traveler_email,
        "pnr_code": confirmation_code,
        "eticket_number": creds["eticket_number"],
    }

    row = BookingDB(
        booking_code=booking_id,
        user_id=current_user.get("id"),
        session_id=req.session_id,
        service_type=req.service_type,
        item_id=req.item_id,
        provider="Global OTA / GDS Partner",
        pnr_or_ref=confirmation_code,
        amount_vnd=float(req.amount_vnd),
        status="CONFIRMED",
        ticket_json=json.dumps(ticket_meta, ensure_ascii=False),
    )
    db.add(row)
    db.commit()

    return {
        "booking_id": booking_id,
        "status": "CONFIRMED",
        "service_type": req.service_type,
        "item_id": req.item_id,
        "traveler_name": req.traveler_name,
        "confirmation_code": confirmation_code,
        "eticket_number": creds["eticket_number"],
        "amount_vnd": float(req.amount_vnd),
        "user_id": current_user.get("id"),
        "message": f"Đặt chỗ thành công ({booking_id}, mã PNR: {confirmation_code}) cho {req.traveler_name}.",
    }


@router.get("/bookings")
def list_bookings(
    session_id: Optional[str] = Query(None),
    current_user: Dict[str, Any] = Depends(get_current_user_optional),
    db: Session = Depends(get_db),
) -> Dict[str, Any]:
    """List persisted bookings for the authenticated user or current session."""
    query = db.query(BookingDB)
    if current_user.get("id"):
        query = query.filter(BookingDB.user_id == current_user["id"])
    elif session_id:
        query = query.filter(BookingDB.session_id == session_id)
    else:
        return {"bookings": []}

    rows = query.order_by(BookingDB.id.desc()).limit(30).all()
    bookings = []
    for r in rows:
        meta = {}
        try:
            meta = json.loads(r.ticket_json or "{}")
        except Exception:
            meta = {}
        bookings.append(
            {
                "booking_id": r.booking_code,
                "service_type": r.service_type,
                "item_id": r.item_id,
                "provider": r.provider,
                "confirmation_code": r.pnr_or_ref,
                "amount_vnd": r.amount_vnd,
                "status": r.status,
                "meta": meta,
                "created_at": r.created_at.isoformat() if r.created_at else None,
            }
        )
    return {"bookings": bookings}
