import os
from datetime import datetime, timedelta, timezone
from jose import jwt, JWTError
from fastapi import Header, HTTPException

SECRET_KEY = os.getenv("JWT_SECRET", "dev-only-change-this-secret")
ALGORITHM = "HS256"

def create_token(user_id: int, email: str, role: str) -> str:
    payload = {"sub": str(user_id), "email": email, "role": role,
               "exp": datetime.now(timezone.utc) + timedelta(hours=12)}
    return jwt.encode(payload, SECRET_KEY, algorithm=ALGORITHM)

def current_user(authorization: str = Header(default="")):
    if not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Bearer token required")
    try:
        data = jwt.decode(authorization[7:], SECRET_KEY, algorithms=[ALGORITHM])
        return {"id": int(data["sub"]), "email": data["email"], "role": data["role"], "_token": authorization[7:]}
    except (JWTError, KeyError, ValueError):
        raise HTTPException(status_code=401, detail="Invalid or expired token")

def require_admin(user= None):
    if not user or user.get("role") != "ADMIN":
        raise HTTPException(status_code=403, detail="Admin access required")
    return user
