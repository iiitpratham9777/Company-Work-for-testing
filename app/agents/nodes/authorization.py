from app.agents.state import AgentState
from app.security.authorization import (
    enforce_authorization, AuthorizationError, UserContext, Role,
)


def authorize_node(state: AgentState) -> AgentState:
    sql = state.get("validated_sql", "")
    if not sql:
        return {**state, "authorized_sql": "", "error": "No validated SQL"}

    ctx = UserContext(
        user_id=state["user_id"],
        role=Role(state["role"]),
        allowed_locations=state.get("allowed_locations", []),
    )
    try:
        safe_sql = enforce_authorization(sql, ctx)
        return {**state, "authorized_sql": safe_sql, "error": None}
    except AuthorizationError as e:
        return {**state, "authorized_sql": "", "error": f"Authorization: {e}"}
