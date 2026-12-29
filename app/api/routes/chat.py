from fastapi import APIRouter, Depends
from app.schemas.requests import ChatRequest
from app.schemas.responses import ChatResponse
from app.security.authentication import get_current_user
from app.security.authorization import can_see_sql
from app.services.query_service import run_agent

router = APIRouter(prefix="/api/v1", tags=["chat"])


@router.post("/chat", response_model=ChatResponse)
async def chat(req: ChatRequest, ctx=Depends(get_current_user)):
    result = await run_agent(
        question=req.message,
        user_ctx={
            "user_id": ctx.user_id,
            "role": ctx.role.value,
            "allowed_locations": ctx.allowed_locations,
        },
    )

    if not can_see_sql(ctx):
        result["query_metadata"].pop("generated_sql", None)
        result["query_metadata"].pop("error", None)

    return ChatResponse(**result)
