from fastapi import APIRouter, HTTPException, Depends
from app.schemas.requests import LoginRequest
from app.schemas.responses import TokenResponse
from app.security.authentication import authenticate, create_access_token, get_current_user

router = APIRouter(prefix="/api/v1/auth", tags=["auth"])


@router.post("/login", response_model=TokenResponse)
def login(req: LoginRequest):
    ctx = authenticate(req.username, req.password)
    if not ctx:
        raise HTTPException(status_code=401, detail="Invalid credentials")
    return TokenResponse(access_token=create_access_token(ctx))


@router.get("/me")
def me(ctx=Depends(get_current_user)):
    return {
        "user_id": ctx.user_id,
        "role": ctx.role.value,
        "allowed_locations": ctx.allowed_locations,
    }
