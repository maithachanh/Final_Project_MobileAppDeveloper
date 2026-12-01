"""
Persistent Relational Database Layer using SQLAlchemy 2.x.
Uses PostgreSQL when DATABASE_URL is configured (Docker/Production),
and automatically falls back to persistent local SQLite (backend/travel_agent.db)
with WAL concurrency mode so all users, sessions, trips, bookings, payments,
votes, shares, and group expenses persist reliably across restarts and multi-workers.
"""
import os
from datetime import datetime, timezone
from typing import Generator
from sqlalchemy import (
    create_engine, Column, Integer, String, Float, Text, DateTime, ForeignKey, event
)
from sqlalchemy.orm import declarative_base, sessionmaker, Session

DEFAULT_DB_PATH = os.path.abspath(
    os.path.join(os.path.dirname(__file__), "..", "travel_agent.db")
)
DATABASE_URL = os.getenv("DATABASE_URL", f"sqlite:///{DEFAULT_DB_PATH}")

connect_args = {"check_same_thread": False, "timeout": 15} if DATABASE_URL.startswith("sqlite") else {}
engine = create_engine(DATABASE_URL, connect_args=connect_args, pool_pre_ping=True)

if DATABASE_URL.startswith("sqlite"):
    @event.listens_for(engine, "connect")
    def _set_sqlite_pragma(dbapi_connection, _connection_record):
        cursor = dbapi_connection.cursor()
        try:
            cursor.execute("PRAGMA journal_mode=WAL;")
            cursor.execute("PRAGMA busy_timeout=5000;")
            cursor.execute("PRAGMA synchronous=NORMAL;")
            cursor.execute("PRAGMA foreign_keys=ON;")
        finally:
            cursor.close()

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


class SessionDB(Base):
    __tablename__ = "agent_sessions"
    session_id = Column(String(128), primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=True, index=True)
    messages_json = Column(Text, default="[]", nullable=False)
    current_itinerary_json = Column(Text, nullable=True)
    last_requirements_json = Column(Text, nullable=True)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))
    updated_at = Column(
        DateTime,
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
    )


class TripDB(Base):
    __tablename__ = "trips"
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=True, index=True)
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
    updated_at = Column(
        DateTime,
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
    )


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
    user_id = Column(Integer, ForeignKey("users.id"), nullable=True, index=True)
    session_id = Column(String(128), nullable=True, index=True)
    trip_id = Column(Integer, ForeignKey("trips.id"), nullable=True, index=True)
    service_type = Column(String(32), nullable=False)
    item_id = Column(String(128), nullable=False)
    provider = Column(String(128), default="OTA Partner")
    pnr_or_ref = Column(String(64), default="")
    amount_vnd = Column(Float, default=0.0)
    status = Column(String(32), default="PENDING")
    ticket_json = Column(Text, default="{}")
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))


class PaymentTransactionDB(Base):
    __tablename__ = "payment_transactions"
    transaction_id = Column(String(64), primary_key=True, index=True)
    booking_id = Column(String(64), index=True, nullable=False)
    session_id = Column(String(128), nullable=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=True, index=True)
    amount = Column(Float, nullable=False)
    currency = Column(String(16), default="VND")
    payment_method = Column(String(32), default="VNPAY_QR")
    customer_name = Column(String(255), default="Khách Hàng")
    customer_email = Column(String(255), default="customer@example.com")
    status = Column(String(32), default="PENDING", index=True)
    qr_image_url = Column(Text, default="")
    stripe_checkout_url = Column(Text, default="")
    payment_instructions = Column(Text, default="")
    eticket_json = Column(Text, nullable=True)
    gateway_signature = Column(String(256), nullable=True)
    created_at_ts = Column(Float, nullable=False)
    expires_at_ts = Column(Float, nullable=False)
    paid_at = Column(String(64), nullable=True)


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


class CollaborativeVoteDB(Base):
    __tablename__ = "collaborative_votes"
    id = Column(Integer, primary_key=True, index=True)
    trip_key = Column(String(128), nullable=False, index=True)
    item_id = Column(String(128), nullable=False, index=True)
    voter_name = Column(String(128), nullable=False)
    vote = Column(String(8), nullable=False)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))


class TripShareDB(Base):
    __tablename__ = "trip_shares"
    invite_code = Column(String(32), primary_key=True, index=True)
    trip_id = Column(String(128), index=True, nullable=False)
    share_url = Column(String(512), nullable=False)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))


_db_initialized = False


def init_db():
    global _db_initialized
    Base.metadata.create_all(bind=engine)
    _db_initialized = True


def ensure_db_initialized():
    if not _db_initialized:
        init_db()


def get_db() -> Generator[Session, None, None]:
    ensure_db_initialized()
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
