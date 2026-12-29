from app.agents.state import AgentState
from app.llm.provider import generate_text
from app.llm.prompts import INTENT_SYSTEM_PROMPT


def understand_intent(state: AgentState) -> AgentState:
    question = state["question"]
    try:
        prompt = INTENT_SYSTEM_PROMPT.format(question=question)
        intent = generate_text(prompt, "intent_agent", temperature=0.0).strip().lower().split()[0]
    except Exception:
        intent = "other"
    return {**state, "intent": intent, "error": None, "retry_count": 0}
