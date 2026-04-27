from fastapi import APIRouter, HTTPException, status, Depends
from datetime import datetime, timezone
import uuid

from app.schemas.auth import RegisterRequest, LoginRequest, TokenData, UserResponse
from app.core.security import get_password_hash, verify_password, create_access_token
from app.core.database import get_db
from app.core.config import get_settings
from app.dependencies.auth import get_current_user

router = APIRouter(prefix="/api/auth", tags=["Authentication"])
settings = get_settings()


@router.post("/register", status_code=status.HTTP_201_CREATED)
async def register(payload: RegisterRequest):
    db = get_db()
    existing = await db["users"].find_one({"email": payload.email})
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email already registered",
        )

    user_id = str(uuid.uuid4())
    now = datetime.now(timezone.utc)
    user_doc = {
        "_id": user_id,
        "name": payload.name,
        "email": payload.email,
        "password": get_password_hash(payload.password),
        "role": payload.role,
        "createdAt": now,
        "updatedAt": now,
    }
    await db["users"].insert_one(user_doc)
    return {"success": True, "message": "User registered successfully"}


@router.post("/login")
async def login(payload: LoginRequest):
    db = get_db()
    user = await db["users"].find_one({"email": payload.email})
    if not user or not verify_password(payload.password, user["password"]):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password",
        )

    token = create_access_token({"sub": user["_id"], "role": user["role"]})
    expires_in = settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60

    return {
        "success": True,
        "data": TokenData(accessToken=token, expiresIn=expires_in),
    }


@router.get("/me")
async def get_me(current_user: dict = Depends(get_current_user)):
    return {
        "success": True,
        "data": UserResponse(
            id=current_user["_id"],
            name=current_user["name"],
            email=current_user["email"],
            role=current_user["role"],
        ),
    }


@router.post("/logout")
async def logout(current_user: dict = Depends(get_current_user)):
    # Stateless JWT: client should delete the token
    return {"success": True, "message": "Logout successful"}
