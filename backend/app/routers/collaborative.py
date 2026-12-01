"""
Collaborative Travel, Group Expense Splitting, Persistent Voting & Wallet Pass Router.
"""
import random
from typing import Dict, Any, List, Optional
from fastapi import APIRouter, Depends
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from app.database import get_db, CollaborativeVoteDB, TripShareDB, BookingDB
from app.services.expense_splitter import expense_splitter
from app.services.wallet_service import wallet_service

router = APIRouter(prefix="/api/v1/collaborative", tags=["Collaborative & Group Travel"])


class ExpenseItem(BaseModel):
    payer: str = Field(..., description="Name of person who paid")
    amount: float = Field(..., ge=1, description="Amount paid in VND")
    category: str = Field("Ăn uống", description="Taxi, Hotel, Dining, Ticket")
    split_with: Optional[List[str]] = Field(None, description="People sharing this expense")


class ExpenseSplitRequest(BaseModel):
    members: List[str] = Field(..., description="List of all group members")
    expenses: List[ExpenseItem] = Field(..., description="List of all expenses incurred")


class VoteRequest(BaseModel):
    item_id: str = Field(..., description="Attraction or Restaurant ID")
    voter_name: str = Field(..., description="Voter name")
    vote: str = Field("UP", description="'UP' for upvote or 'DOWN' for downvote")


@router.post("/expenses/calculate")
def calculate_group_split(req: ExpenseSplitRequest) -> Dict[str, Any]:
    """Calculate fair debt settlement (Splitwise algorithm) for group travel."""
    expenses_raw = [exp.model_dump() for exp in req.expenses]
    return expense_splitter.calculate_settlement(expenses_raw, req.members)


@router.post("/trips/{trip_id}/vote")
def vote_for_activity(
    trip_id: str,
    req: VoteRequest,
    db: Session = Depends(get_db),
) -> Dict[str, Any]:
    """Cast a persistent upvote or downvote for an activity in a collaborative group trip."""
    normalized_vote = "UP" if req.vote.upper() == "UP" else "DOWN"
    vote_row = CollaborativeVoteDB(
        trip_key=str(trip_id),
        item_id=req.item_id,
        voter_name=req.voter_name,
        vote=normalized_vote,
    )
    db.add(vote_row)
    db.commit()

    upvotes = (
        db.query(CollaborativeVoteDB)
        .filter(
            CollaborativeVoteDB.trip_key == str(trip_id),
            CollaborativeVoteDB.item_id == req.item_id,
            CollaborativeVoteDB.vote == "UP",
        )
        .count()
    )
    downvotes = (
        db.query(CollaborativeVoteDB)
        .filter(
            CollaborativeVoteDB.trip_key == str(trip_id),
            CollaborativeVoteDB.item_id == req.item_id,
            CollaborativeVoteDB.vote == "DOWN",
        )
        .count()
    )

    return {
        "trip_id": trip_id,
        "item_id": req.item_id,
        "upvotes": upvotes,
        "downvotes": downvotes,
        "message": f"Đã ghi nhận bình chọn của {req.voter_name}!",
    }


@router.post("/trips/{trip_id}/share")
def generate_share_invite(trip_id: str, db: Session = Depends(get_db)) -> Dict[str, Any]:
    """Generate and persist collaborative invite link and 4-digit code."""
    for _ in range(5):
        invite_code = f"TRIP-{random.randint(1000, 9999)}"
        exists = db.query(TripShareDB).filter(TripShareDB.invite_code == invite_code).first()
        if not exists:
            share_url = f"https://travel.antigravity.ai/share/{invite_code}"
            db.add(
                TripShareDB(
                    invite_code=invite_code,
                    trip_id=str(trip_id),
                    share_url=share_url,
                )
            )
            db.commit()
            return {
                "trip_id": trip_id,
                "invite_code": invite_code,
                "share_url": share_url,
                "message": "Đường dẫn chia sẻ và mã mời nhóm đã sẵn sàng. Gửi mã này cho bạn bè để cùng lập tour!",
            }

    invite_code = f"TRIP-{random.randint(10000, 99999)}"
    share_url = f"https://travel.antigravity.ai/share/{invite_code}"
    db.add(TripShareDB(invite_code=invite_code, trip_id=str(trip_id), share_url=share_url))
    db.commit()
    return {
        "trip_id": trip_id,
        "invite_code": invite_code,
        "share_url": share_url,
        "message": "Đường dẫn chia sẻ và mã mời nhóm đã sẵn sàng.",
    }


@router.get("/wallet/pass/{booking_id}")
def get_apple_wallet_pass(booking_id: str, db: Session = Depends(get_db)) -> Dict[str, Any]:
    """Download Apple Wallet / Google Wallet pass descriptor backed by DB booking."""
    booking = db.query(BookingDB).filter(BookingDB.booking_code == booking_id).first()
    if booking:
        import json

        ticket_info = {}
        try:
            ticket_info = json.loads(booking.ticket_json or "{}")
        except Exception:
            ticket_info = {}
        return wallet_service.generate_apple_wallet_pass(
            {
                "booking_code": booking.booking_code,
                "destination": ticket_info.get("destination", booking.item_id),
                "passenger_name": ticket_info.get("traveler_name", "DU KHACH"),
                "origin_iata": ticket_info.get("origin_iata", "SGN"),
                "dest_iata": ticket_info.get("dest_iata", "VCS"),
                "flight_number": ticket_info.get("flight_number", booking.pnr_or_ref or "VN-102"),
            }
        )

    return wallet_service.generate_apple_wallet_pass(
        {
            "booking_code": booking_id,
            "destination": "Vietnam / International",
            "passenger_name": "NGUYEN VAN DU KHACH",
            "origin_iata": "SGN",
            "dest_iata": "VCS",
            "flight_number": "VN-102",
        }
    )
