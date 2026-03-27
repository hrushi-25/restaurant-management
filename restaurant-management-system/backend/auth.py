"""
Authentication module with JWT tokens and role-based access control.
"""
from datetime import datetime, timedelta
from jose import JWTError, jwt
from passlib.context import CryptContext
from fastapi import HTTPException, Depends, Header
from models import UserRole
import database as db
import uuid

SECRET_KEY = "restaurant-management-secret-key-2025-super-secure"
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_HOURS = 24

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


def hash_password(password: str) -> str:
    return pwd_context.hash(password)


def verify_password(plain: str, hashed: str) -> bool:
    try:
        return pwd_context.verify(plain, hashed)
    except Exception:
        return plain == hashed  # Fallback for seed data (plain text)


def create_access_token(data: dict) -> str:
    to_encode = data.copy()
    expire = datetime.utcnow() + timedelta(hours=ACCESS_TOKEN_EXPIRE_HOURS)
    to_encode.update({"exp": expire})
    return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)


def decode_token(token: str) -> dict:
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        return payload
    except JWTError:
        raise HTTPException(status_code=401, detail="Invalid or expired token")


def get_current_user(authorization: str = Header(None)):
    if not authorization:
        raise HTTPException(status_code=401, detail="Authorization header missing")

    token = authorization.replace("Bearer ", "")
    payload = decode_token(token)
    user_id = payload.get("user_id")

    if user_id not in db.USERS:
        raise HTTPException(status_code=401, detail="User not found")

    return db.USERS[user_id]


def require_role(*roles: UserRole):
    def role_checker(current_user: dict = Depends(get_current_user)):
        if current_user["role"] not in [r.value for r in roles]:
            raise HTTPException(
                status_code=403,
                detail=f"Access denied. Required role: {', '.join(r.value for r in roles)}"
            )
        return current_user
    return role_checker


def login_user(email: str, password: str) -> dict:
    for user in db.USERS.values():
        if user["email"] == email:
            if verify_password(password, user["password"]):
                token = create_access_token({
                    "user_id": user["id"],
                    "role": user["role"],
                    "email": user["email"]
                })
                return {
                    "access_token": token,
                    "token_type": "bearer",
                    "user": {
                        "id": user["id"],
                        "name": user["name"],
                        "email": user["email"],
                        "role": user["role"],
                        "created_at": user["created_at"],
                        "is_active": user["is_active"]
                    }
                }
            else:
                raise HTTPException(status_code=401, detail="Invalid password")

    raise HTTPException(status_code=404, detail="User not found")


def register_user(name: str, email: str, password: str, role: str) -> dict:
    # Check if email exists
    for user in db.USERS.values():
        if user["email"] == email:
            raise HTTPException(status_code=400, detail="Email already registered")

    user_id = f"{role}-{str(uuid.uuid4())[:6]}"
    hashed = hash_password(password)

    new_user = {
        "id": user_id,
        "name": name,
        "email": email,
        "password": hashed,
        "role": role,
        "created_at": datetime.now().isoformat(),
        "is_active": True
    }

    db.USERS[user_id] = new_user

    token = create_access_token({
        "user_id": user_id,
        "role": role,
        "email": email
    })

    return {
        "access_token": token,
        "token_type": "bearer",
        "user": {
            "id": user_id,
            "name": name,
            "email": email,
            "role": role,
            "created_at": new_user["created_at"],
            "is_active": True
        }
    }
