from typing import TypedDict, Optional


class AgentState(TypedDict, total=False):
    question: str
    user_id: str
    role: str
    allowed_locations: list[str]

    intent: str
    relevant_schema: str
    generated_sql: str
    validated_sql: str
    authorized_sql: str
    query_result: list[dict]
    row_count: int
    final_answer: str
    error: Optional[str]
    retry_count: int
    execution_time_ms: int
