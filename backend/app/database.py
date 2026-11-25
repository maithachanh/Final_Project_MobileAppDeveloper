"""
Persistent Relational Database Layer using SQLAlchemy 2.x.
Uses PostgreSQL when DATABASE_URL is configured (Docker/Production),
and automatically falls back to persistent local SQLite (travel_agent.db)
so all users, trips, bookings, votes, and group expenses persist across restarts.
"""
import os
import json
from datetime import datetime, timezone
from typing import Generator
from sqlalchemy import (
    create_engine, Column, Integer, String, Float, Text, DateTime, ForeignKey, Boolean
)
from sqlalchemy.orm import declarative_base, sessionmaker, Session

DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./travel_agent.db")

connect_args = {"check_same_thread": False} if DATABASE_URL.startswith("sqlite") else {}
engine = create_engine(DATABASE_URL, connect_args=connect_args)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()


class UserDB(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True, index=True)
    email = Column(String(255), unique=True, index=True, nullable=False)
    hashed_password = Column(String(255), nullable=False)
    full_name = Column(String(255), nullable=False)
    language = Column(String(16), default="vi")
    currency = Column(String(16), default="VND")
    timezone_str = Column(String(64), default="Asia/Ho_Chi_Minh")
    preferences_json = Column(Text, default='["cultural","food"]')
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))


class TripDB(Base):
    __tablename__ = "trips"
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    session_id = Column(String(128), index=True, nullable=False)
    share_token = Column(String(64), unique=True, index=True, nullable=False)
    invite_code = Column(String(32), unique=True, index=True, nullable=False)
    title = Column(String(255), default="")
    origin = Column(String(128), default="Ho Chi Minh City")
    destination = Column(String(128), default="")
    start_date = Column(String(32), default="")
    end_date = Column(String(32), default="")
    duration_days = Column(Integer, default=1)
    budget_vnd = Column(Float, default=0.0)
    currency = Column(String(16), default="VND")
    status = Column(String(32), default="PLANNING")
    version = Column(Integer, default=1)
    itinerary_json = Column(Text, nullable=False)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))
    updated_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))


class TripMemberDB(Base):
    __tablename__ = "trip_members"
    id = Column(Integer, primary_key=True, index=True)
    trip_id = Column(Integer, ForeignKey("trips.id"), nullable=False, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    member_name = Column(String(128), nullable=False)
    role = Column(String(32), default="MEMBER")


class BookingDB(Base):
    __tablename__ = "bookings"
    id = Column(Integer, primary_key=True, index=True)
    booking_code = Column(String(64), unique=True, index=True, nullable=False)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    trip_id = Column(Integer, ForeignKey("trips.id"), nullable=True, index=True)
    service_type = Column(String(32), nullable=False)
    item_id = Column(String(128), nullable=False)
    provider = Column(String(128), default="OTA Partner")
    pnr_or_ref = Column(String(64), default="")
    amount_vnd = Column(Float, default=0.0)
    status = Column(String(32), default="PENDING")
    ticket_json = Column(Text, default="{}")
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))


class GroupExpenseDB(Base):
    __tablename__ = "group_expenses"
    id = Column(Integer, primary_key=True, index=True)
    trip_id = Column(Integer, ForeignKey("trips.id"), nullable=False, index=True)
    payer = Column(String(128), nullable=False)
    amount = Column(Float, nullable=False)
    category = Column(String(128), default="Chi tiêu chung")
    split_with_json = Column(Text, default="[]")
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))


class ActivityVoteDB(Base):
    __tablename__ = "activity_votes"
    id = Column(Integer, primary_key=True, index=True)
    trip_id = Column(Integer, ForeignKey("trips.id"), nullable=False, index=True)
    item_id = Column(String(128), nullable=False, index=True)
    voter_name = Column(String(128), nullable=False)
    vote = Column(String(8), nullable=False)  # UP or DOWN


def init_db():
    Base.metadata.create_all(bind=engine)


def get_db() -> Generator[Session, None, None]:
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
