import json
from app.agents.state import AgentState
from app.llm.provider import generate_text
from app.llm.prompts import RESPONSE_SYSTEM_PROMPT


def _fallback_answer(state: AgentState) -> str:
    if state.get("error"):
        return f"I couldn't complete that request: {state['error']}"
    rows = state.get("query_result", [])
    if not rows:
        return "No artifact data was found for that query."
    if len(rows) == 1 and len(rows[0]) == 1:
        (key, value), = rows[0].items()
        return f"Result: {key} = {value}"
    return f"Returned {len(rows)} rows. First row: {json.dumps(rows[0], default=str)}"


def generate_response(state: AgentState) -> AgentState:
    rows = state.get("query_result", [])
    if state.get("error") and not rows:
        return {**state, "final_answer": _fallback_answer(state)}
    if not rows:
        return {**state, "final_answer": "No artifact data was found for that query."}
    try:
        prompt = RESPONSE_SYSTEM_PROMPT.format(
            question=state["question"], result=json.dumps(rows[:20], default=str)
        )
        answer = generate_text(prompt, "analytics_response_agent", temperature=0.1).strip()
    except Exception:
        answer = _fallback_answer(state)
    return {**state, "final_answer": answer}
