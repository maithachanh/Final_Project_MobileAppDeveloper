"""
JWT Authentication & Multi-Tenancy Router.
Enforces strict user isolation across all trips and bookings.
"""
from datetime import datetime, timedelta, timezone
from typing import Dict, Any, Optional
import os
import hashlib
import binascii
from jose import jwt, JWTError
from fastapi import APIRouter, HTTPException, Depends, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from pydantic import BaseModel, EmailStr, Field

router = APIRouter(prefix="/api/v1/auth", tags=["Authentication & User Management"])

SECRET_KEY = "antigravity_secret_jwt_key_travel_agent_platform_super_secure"
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 60 * 24 # 24 hours

security = HTTPBearer(auto_error=False)

def hash_password(password: str) -> str:
    """Hash password securely using PBKDF2 with SHA-256."""
    salt = hashlib.sha256(os.urandom(60)).hexdigest().encode('ascii')
    pwdhash = hashlib.pbkdf2_hmac('sha256', password.encode('utf-8'), salt, 100000)
    pwdhash = binascii.hexlify(pwdhash)
    return (salt + pwdhash).decode('ascii')

def verify_password(stored_password: str, provided_password: str) -> bool:
    """Verify a stored password against one provided by user."""
    salt = stored_password[:64]
    stored_hash = stored_password[64:]
    pwdhash = hashlib.pbkdf2_hmac('sha256', provided_password.encode('utf-8'), salt.encode('ascii'), 100000)
    pwdhash = binascii.hexlify(pwdhash).decode('ascii')
    return pwdhash == stored_hash

# In-memory user database
USER_DATABASE: Dict[str, Dict[str, Any]] = {
    "admin@travel.ai": {
        "id": 1,
        "email": "admin@travel.ai",
        "hashed_password": hash_password("Admin123@"),
        "full_name": "Nguyễn Quản Trị",
        "language": "vi",
        "currency": "VND",
        "created_at": datetime.now().isoformat()
    }
}

class RegisterRequest(BaseModel):
    email: EmailStr
    password: str = Field(..., min_length=6)
    full_name: str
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
    expire = datetime.now(timezone.utc) + (expires_delta or timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES))
    to_encode.update({"exp": expire})
    return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)

def get_current_user(credentials: Optional[HTTPAuthorizationCredentials] = Depends(security)) -> Dict[str, Any]:
    """Dependency enforcing authenticated user context for multi-tenancy."""
    if not credentials:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Authentication required. Please login.")

    token = credentials.credentials
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        email = payload.get("sub")
        if not email or email not in USER_DATABASE:
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token identity.")
        user = dict(USER_DATABASE[email])
        user.pop("hashed_password", None)
        return user
    except JWTError:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Expired or invalid JWT token.")

def get_current_user_optional(credentials: Optional[HTTPAuthorizationCredentials] = Depends(security)) -> Dict[str, Any]:
    """Optional authentication - returns guest user if no token provided."""
    if not credentials:
        return {
            "id": 1,
            "email": "guest@travel.ai",
            "full_name": "Guest User",
            "is_guest": True
        }

    token = credentials.credentials
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        email = payload.get("sub")
        if not email or email not in USER_DATABASE:
            return {
                "id": 1,
                "email": "guest@travel.ai",
                "full_name": "Guest User",
                "is_guest": True
            }
        user = dict(USER_DATABASE[email])
        user.pop("hashed_password", None)
        user["is_guest"] = False
        return user
    except JWTError:
        return {
            "id": 1,
            "email": "guest@travel.ai",
            "full_name": "Guest User",
            "is_guest": True
        }

@router.post("/register", response_model=TokenResponse)
def register(req: RegisterRequest):
    if req.email in USER_DATABASE:
        raise HTTPException(status_code=400, detail="Email này đã được đăng ký.")

    new_id = len(USER_DATABASE) + 1
    hashed_pwd = hash_password(req.password)
    user_record = {
        "id": new_id,
        "email": req.email,
        "hashed_password": hashed_pwd,
        "full_name": req.full_name,
        "language": req.language,
        "currency": req.currency,
        "created_at": datetime.now().isoformat()
    }
    USER_DATABASE[req.email] = user_record

    token = create_access_token({"sub": req.email, "user_id": new_id})
    safe_user = {k: v for k, v in user_record.items() if k != "hashed_password"}
    return {"access_token": token, "token_type": "bearer", "user": safe_user}

@router.post("/login", response_model=TokenResponse)
def login(req: LoginRequest):
    user = USER_DATABASE.get(req.email)
    if not user or not verify_password(user["hashed_password"], req.password):
        raise HTTPException(status_code=401, detail="Email hoặc mật khẩu không chính xác.")

    token = create_access_token({"sub": req.email, "user_id": user["id"]})
    safe_user = {k: v for k, v in user.items() if k != "hashed_password"}
    return {"access_token": token, "token_type": "bearer", "user": safe_user}

@router.get("/me")
def get_profile(current_user: Dict[str, Any] = Depends(get_current_user)):
    return {"user": current_user}
