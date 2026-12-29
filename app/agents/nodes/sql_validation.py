from app.agents.state import AgentState
from app.security.sql_policy import validate_sql, SQLValidationError


def validate_sql_node(state: AgentState) -> AgentState:
    sql = state.get("generated_sql", "")
    try:
        safe_sql = validate_sql(sql)
        return {**state, "validated_sql": safe_sql, "error": None}
    except SQLValidationError as e:
        return {**state, "validated_sql": "", "error": f"Validation: {e}",
                "retry_count": state.get("retry_count", 0) + 1}
