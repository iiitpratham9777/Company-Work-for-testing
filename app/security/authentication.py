from datetime import datetime, timedelta, timezone
from jose import jwt, JWTError
from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer

from app.config import settings
from app.security.authorization import UserContext, Role

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/v1/auth/login")


def authenticate(username: str, password: str) -> UserContext | None:
    user = settings.DEMO_USERS.get(username)
    if not user or user["password"] != password:
        return None
    return UserContext(
        user_id=username,
        role=Role(user["role"]),
        allowed_locations=list(user.get("locations", [])),
    )


def create_access_token(ctx: UserContext) -> str:
    payload = {
        "sub": ctx.user_id,
        "role": ctx.role.value,
        "locations": ctx.allowed_locations,
        "exp": datetime.now(timezone.utc) + timedelta(minutes=settings.JWT_EXPIRE_MINUTES),
    }
    return jwt.encode(payload, settings.JWT_SECRET, algorithm=settings.JWT_ALGORITHM)


def get_current_user(token: str = Depends(oauth2_scheme)) -> UserContext:
    try:
        payload = jwt.decode(
            token, settings.JWT_SECRET, algorithms=[settings.JWT_ALGORITHM]
        )
    except JWTError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired token",
        )
    return UserContext(
        user_id=payload["sub"],
        role=Role(payload["role"]),
        allowed_locations=payload.get("locations", []),
    )


def require_admin(ctx: UserContext = Depends(get_current_user)) -> UserContext:
    if ctx.role != Role.ADMIN:
        raise HTTPException(status_code=403, detail="Admin required")
    return ctx

