import time
from sqlalchemy import text
from app.agents.state import AgentState
from app.database.connection import get_engine


def execute_query(state: AgentState) -> AgentState:
    sql = state.get("authorized_sql", "")
    if not sql:
        return {**state, "query_result": [], "row_count": 0,
                "error": state.get("error") or "No SQL to execute"}

    t0 = time.perf_counter()
    try:
        engine = get_engine()
        with engine.connect() as conn:
            result = conn.execute(text(sql))
            rows = [dict(r._mapping) for r in result.fetchall()]
        elapsed_ms = int((time.perf_counter() - t0) * 1000)
        return {**state, "query_result": rows, "row_count": len(rows),
                "execution_time_ms": elapsed_ms, "error": None}
    except Exception as e:
        elapsed_ms = int((time.perf_counter() - t0) * 1000)
        return {**state, "query_result": [], "row_count": 0,
                "execution_time_ms": elapsed_ms,
                "error": f"DB error: {e}"}
