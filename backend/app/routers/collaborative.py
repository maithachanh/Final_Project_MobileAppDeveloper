"""
Collaborative Travel, Group Expense Splitting, Voting & Wallet Pass Router.
"""
from fastapi import APIRouter, HTTPException, Body
from pydantic import BaseModel, Field
from typing import Dict, Any, List, Optional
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

# In-memory storage for votes and group trip shares
VOTE_STORE: Dict[str, Dict[str, int]] = {}
SHARE_STORE: Dict[str, Dict[str, Any]] = {}

@router.post("/expenses/calculate")
def calculate_group_split(req: ExpenseSplitRequest) -> Dict[str, Any]:
    """Calculate fair debt settlement (Splitwise algorithm) for group travel."""
    expenses_raw = [exp.model_dump() for exp in req.expenses]
    return expense_splitter.calculate_settlement(expenses_raw, req.members)

@router.post("/trips/{trip_id}/vote")
def vote_for_activity(trip_id: str, req: VoteRequest) -> Dict[str, Any]:
    """Cast an upvote or downvote for an activity in a collaborative group trip."""
    key = f"{trip_id}_{req.item_id}"
    if key not in VOTE_STORE:
        VOTE_STORE[key] = {"upvotes": 0, "downvotes": 0}
        
    if req.vote.upper() == "UP":
        VOTE_STORE[key]["upvotes"] += 1
    else:
        VOTE_STORE[key]["downvotes"] += 1

    return {
        "trip_id": trip_id,
        "item_id": req.item_id,
        "upvotes": VOTE_STORE[key]["upvotes"],
        "downvotes": VOTE_STORE[key]["downvotes"],
        "message": f"Đã ghi nhận bình chọn của {req.voter_name}!"
    }

@router.post("/trips/{trip_id}/share")
def generate_share_invite(trip_id: str) -> Dict[str, Any]:
    """Generate collaborative invite link and 6-digit code for group travel."""
    import random
    invite_code = f"TRIP-{random.randint(1000, 9999)}"
    share_url = f"https://travel.antigravity.ai/share/{invite_code}"
    
    SHARE_STORE[invite_code] = {"trip_id": trip_id, "created_at": "now"}
    
    return {
        "trip_id": trip_id,
        "invite_code": invite_code,
        "share_url": share_url,
        "message": "Đường dẫn chia sẻ và mã mời nhóm đã sẵn sàng. Gửi mã này cho bạn bè để cùng lập tour!"
    }

@router.get("/wallet/pass/{booking_id}")
def get_apple_wallet_pass(booking_id: str) -> Dict[str, Any]:
    """Download Apple Wallet / Google Wallet pass descriptor."""
    return wallet_service.generate_apple_wallet_pass({
        "booking_code": booking_id,
        "destination": "Liverpool",
        "passenger_name": "NGUYEN VAN DU KHACH",
        "origin_iata": "SGN",
        "dest_iata": "LPL",
        "flight_number": "QR-992"
    })
