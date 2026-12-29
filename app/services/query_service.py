import asyncio
import time
import uuid
from app.agents.graph import run_agent_pipeline
from app.services.artifact_service import append_query_result
from app.services.audit_service import audit_event

async def run_agent(question: str, user_ctx: dict) -> dict:
    request_id = str(uuid.uuid4())
    t0 = time.perf_counter()

    initial_state = {
        "question": question,
        "user_id": user_ctx["user_id"],
        "role": user_ctx["role"],
        "allowed_locations": user_ctx.get("allowed_locations", []),
        "retry_count": 0,
        "error": None,
    }

    try:
        final_state = await asyncio.to_thread(run_agent_pipeline, initial_state)
    except Exception as e:
        final_state = {**initial_state, "final_answer": f"Agent error: {e}",
                       "error": str(e)}

    total_ms = int((time.perf_counter() - t0) * 1000)

    audit_event(
        request_id=request_id,
        user_id=user_ctx["user_id"],
        role=user_ctx["role"],
        question=question,
        intent=final_state.get("intent"),
        generated_sql=final_state.get("generated_sql"),
        validated_sql=final_state.get("validated_sql"),
        authorized_sql=final_state.get("authorized_sql"),
        validation_ok=bool(final_state.get("validated_sql")),
        execution_ms=final_state.get("execution_time_ms"),
        total_ms=total_ms,
        rows_returned=final_state.get("row_count"),
        error=final_state.get("error"),
        final_status="ok" if not final_state.get("error") else "error",
    )

    append_query_result(
        request_id=request_id,
        question=question,
        intent=final_state.get("intent"),
        generated_sql=final_state.get("generated_sql"),
        answer=final_state.get("final_answer", "No answer produced."),
        query_result=final_state.get("query_result", []),
    )

    return {
        "answer": final_state.get("final_answer", "No answer produced."),
        "query_metadata": {
            "request_id": request_id,
            "intent": final_state.get("intent"),
            "execution_time_ms": final_state.get("execution_time_ms", 0),
            "total_time_ms": total_ms,
            "rows_returned": final_state.get("row_count", 0),
            "generated_sql": final_state.get("generated_sql"),
            "error": final_state.get("error"),
        },
    }

