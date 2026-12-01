"""
JWT Authentication & Multi-Tenancy Router backed by persistent SQLAlchemy UserDB.
Enforces strict user isolation across sessions, trips, bookings, and payments.
"""
import os
import json
import secrets
import hashlib
import binascii
import logging
from datetime import datetime, timedelta, timezone
from typing import Dict, Any, Optional

from jose import jwt, JWTError
from fastapi import APIRouter, HTTPException, Depends, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from pydantic import BaseModel, EmailStr, Field
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from app.database import UserDB, SessionLocal, get_db, ensure_db_initialized

router = APIRouter(prefix="/api/v1/auth", tags=["Authentication & User Management"])
logger = logging.getLogger(__name__)

ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 60 * 24  # 24 hours
security = HTTPBearer(auto_error=False)


def _load_or_create_jwt_secret() -> str:
    env_secret = os.getenv("JWT_SECRET_KEY", "").strip()
    if env_secret:
        return env_secret
    secret_path = os.path.abspath(
        os.path.join(os.path.dirname(__file__), "..", "..", ".jwt_secret")
    )
    if os.path.exists(secret_path):
        try:
            with open(secret_path, "r", encoding="utf-8") as f:
                val = f.read().strip()
                if len(val) >= 32:
                    return val
        except OSError:
            pass
    generated = secrets.token_urlsafe(48)
    try:
        with open(secret_path, "w", encoding="utf-8") as f:
            f.write(generated)
    except OSError:
        pass
    return generated


SECRET_KEY = _load_or_create_jwt_secret()


def hash_password(password: str) -> str:
    """Hash password securely using PBKDF2 with SHA-256 and random 256-bit salt."""
    salt = hashlib.sha256(os.urandom(32)).hexdigest().encode("ascii")
    pwdhash = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, 120_000)
    pwdhash = binascii.hexlify(pwdhash)
    return (salt + pwdhash).decode("ascii")


def verify_password(stored_password: str, provided_password: str) -> bool:
    """Verify a stored password using constant-time digest comparison."""
    if not stored_password or len(stored_password) <= 64:
        return False
    salt = stored_password[:64]
    stored_hash = stored_password[64:]
    pwdhash = hashlib.pbkdf2_hmac(
        "sha256", provided_password.encode("utf-8"), salt.encode("ascii"), 120_000
    )
    pwdhash_hex = binascii.hexlify(pwdhash).decode("ascii")
    return secrets.compare_digest(pwdhash_hex, stored_hash)


def _serialize_user(user_row: UserDB, is_guest: bool = False) -> Dict[str, Any]:
    try:
        prefs = json.loads(user_row.preferences_json or '["cultural","food"]')
    except Exception:
        prefs = ["cultural", "food"]
    return {
        "id": user_row.id,
        "email": user_row.email,
        "full_name": user_row.full_name,
        "language": user_row.language,
        "currency": user_row.currency,
        "timezone_str": user_row.timezone_str,
        "preferences": prefs,
        "created_at": user_row.created_at.isoformat() if user_row.created_at else None,
        "is_guest": is_guest,
    }


def ensure_seed_users(db: Optional[Session] = None) -> None:
    """Seed an administrator only when an explicit, strong password is configured."""
    ensure_db_initialized()
    own_session = db is None
    session = db or SessionLocal()
    try:
        admin_password = os.getenv("ADMIN_DEFAULT_PASSWORD", "").strip()
        existing = session.query(UserDB).filter(UserDB.email == "admin@travel.ai").first()
        if len(admin_password) < 12:
            if existing and verify_password(existing.hashed_password, "Admin123@"):
                existing.hashed_password = hash_password(secrets.token_urlsafe(48))
                session.commit()
                logger.warning("Disabled the legacy admin account that used the default password.")
            logger.warning(
                "Admin account seeding is disabled; set ADMIN_DEFAULT_PASSWORD to a strong value."
            )
            return

        if not existing:
            admin = UserDB(
                email="admin@travel.ai",
                hashed_password=hash_password(admin_password),
                full_name="Nguyễn Quản Trị",
                language="vi",
                currency="VND",
            )
            session.add(admin)
            try:
                session.commit()
            except IntegrityError:
                session.rollback()
        elif verify_password(existing.hashed_password, "Admin123@"):
            existing.hashed_password = hash_password(admin_password)
            session.commit()
    finally:
        if own_session:
            session.close()


class RegisterRequest(BaseModel):
    email: EmailStr
    password: str = Field(..., min_length=6)
    full_name: str = Field(..., min_length=1)
    language: Optional[str] = "vi"
    currency: Optional[str] = "VND"


class LoginRequest(BaseModel):
    email: EmailStr
    password: str


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: Dict[str, Any]


def create_access_token(data: dict, expires_delta: Optional[timedelta] = None) -> str:
    to_encode = data.copy()
    expire = datetime.now(timezone.utc) + (
        expires_delta or timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    )
    to_encode.update({"exp": expire})
    return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)


def get_current_user(
    credentials: Optional[HTTPAuthorizationCredentials] = Depends(security),
    db: Session = Depends(get_db),
) -> Dict[str, Any]:
    """Dependency enforcing authenticated user context backed by SQLAlchemy."""
    if not credentials:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authentication required. Please login.",
        )

    token = credentials.credentials
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        email = payload.get("sub")
        if not email:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token identity."
            )
        user_row = db.query(UserDB).filter(UserDB.email == email.lower()).first()
        if not user_row:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED, detail="User account not found."
            )
        return _serialize_user(user_row, is_guest=False)
    except JWTError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Expired or invalid JWT token.",
        )


def get_current_user_optional(
    credentials: Optional[HTTPAuthorizationCredentials] = Depends(security),
    db: Session = Depends(get_db),
) -> Dict[str, Any]:
    """Optional authentication - returns guest descriptor when no valid token provided."""
    guest_descriptor = {
        "id": None,
        "email": "guest@travel.ai",
        "full_name": "Guest User",
        "is_guest": True,
    }
    if not credentials:
        return guest_descriptor

    token = credentials.credentials
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        email = payload.get("sub")
        if not email:
            return guest_descriptor
        user_row = db.query(UserDB).filter(UserDB.email == email.lower()).first()
        if not user_row:
            return guest_descriptor
        return _serialize_user(user_row, is_guest=False)
    except JWTError:
        return guest_descriptor


def resolve_scoped_session_id(raw_session_id: str, current_user: Dict[str, Any]) -> str:
    """
    Build a strictly isolated session key:
    - Authenticated users: <session_id>__user_<user_id>
    - Guest devices: <session_id>__guest (where frontend generates unique per-device UUID)
    """
    clean_sid = (raw_session_id or "default_user_session").strip()
    if current_user and not current_user.get("is_guest") and current_user.get("id"):
        return f"{clean_sid}__user_{current_user['id']}"
    return f"{clean_sid}__guest"


@router.post("/register", response_model=TokenResponse)
def register(req: RegisterRequest, db: Session = Depends(get_db)):
    ensure_seed_users(db)
    normalized_email = req.email.strip().lower()
    existing = db.query(UserDB).filter(UserDB.email == normalized_email).first()
    if existing:
        raise HTTPException(status_code=400, detail="Email này đã được đăng ký.")

    user_row = UserDB(
        email=normalized_email,
        hashed_password=hash_password(req.password),
        full_name=req.full_name.strip(),
        language=req.language or "vi",
        currency=req.currency or "VND",
    )
    db.add(user_row)
    try:
        db.commit()
        db.refresh(user_row)
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=400, detail="Email này đã được đăng ký.")

    token = create_access_token({"sub": user_row.email, "user_id": user_row.id})
    return {
        "access_token": token,
        "token_type": "bearer",
        "user": _serialize_user(user_row, is_guest=False),
    }


@router.post("/login", response_model=TokenResponse)
def login(req: LoginRequest, db: Session = Depends(get_db)):
    ensure_seed_users(db)
    normalized_email = req.email.strip().lower()
    user_row = db.query(UserDB).filter(UserDB.email == normalized_email).first()
    if not user_row or not verify_password(user_row.hashed_password, req.password):
        raise HTTPException(
            status_code=401, detail="Email hoặc mật khẩu không chính xác."
        )

    token = create_access_token({"sub": user_row.email, "user_id": user_row.id})
    return {
        "access_token": token,
        "token_type": "bearer",
        "user": _serialize_user(user_row, is_guest=False),
    }


@router.get("/me")
def get_profile(current_user: Dict[str, Any] = Depends(get_current_user)):
    return {"user": current_user}
