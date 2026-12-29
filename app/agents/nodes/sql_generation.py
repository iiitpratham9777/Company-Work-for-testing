from app.agents.state import AgentState
from app.llm.provider import generate_text
from app.llm.prompts import SQL_SYSTEM_PROMPT


def _clean_sql(text: str) -> str:
    text = text.strip()
    if text.startswith("```"):
        lines = text.splitlines()
        text = "\n".join(l for l in lines if not l.strip().startswith("```"))
    return text.strip().rstrip(";").strip()


def generate_sql(state: AgentState) -> AgentState:
    retry = state.get("retry_count", 0)
    error_hint = ""
    if state.get("error"):
        error_hint = f"\n\nPrevious attempt failed with: {state['error']}\nGenerate a corrected query."

    prompt = SQL_SYSTEM_PROMPT.format(
        schema=state["relevant_schema"],
        question=state["question"],
    ) + error_hint

    try:
        sql = _clean_sql(generate_text(prompt, "sql_generation_agent", temperature=0.0))
    except Exception as e:
        return {**state, "generated_sql": "", "error": f"LLM error: {e}",
                "retry_count": retry + 1}

    return {**state, "generated_sql": sql, "error": None}
