from app.agents.state import AgentState


def analyze_result(state: AgentState) -> AgentState:
    rows = state.get("query_result", [])
    if not rows:
        return {**state, "error": state.get("error") or "empty_result"}
    return state
