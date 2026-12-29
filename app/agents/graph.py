"""Deterministic orchestration for the ADK-backed NL2SQL agents."""

from app.agents.nodes.intent import understand_intent
from app.agents.nodes.schema import retrieve_schema
from app.agents.nodes.sql_generation import generate_sql
from app.agents.nodes.sql_validation import validate_sql_node
from app.agents.nodes.authorization import authorize_node
from app.agents.nodes.execution import execute_query
from app.agents.nodes.analyze import analyze_result
from app.agents.nodes.response import generate_response

MAX_RETRIES = 2


def run_agent_pipeline(state: dict) -> dict:
    state = understand_intent(state)
    state = retrieve_schema(state)

    while True:
        state = generate_sql(state)
        state = validate_sql_node(state)
        if state.get("validated_sql") and not state.get("error"):
            break
        if state.get("retry_count", 0) >= MAX_RETRIES:
            return generate_response(state)

    state = authorize_node(state)
    if not state.get("authorized_sql") or state.get("error"):
        return generate_response(state)

    state = execute_query(state)
    if not state.get("error"):
        state = analyze_result(state)
    return generate_response(state)
