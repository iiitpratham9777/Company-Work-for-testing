from app.agents.state import AgentState
from app.database.schema_inspector import get_relevant_schema


def retrieve_schema(state: AgentState) -> AgentState:
    schema = get_relevant_schema(state["question"])
    return {**state, "relevant_schema": schema}
