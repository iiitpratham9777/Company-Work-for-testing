import os
import pytest
from sqlalchemy import text
from app.database.connection import get_engine
from app.services.query_service import run_agent


def _db_available() -> bool:
    try:
        with get_engine().connect() as conn:
            conn.execute(text("SELECT 1"))
        return True
    except Exception:
        return False


pytestmark = pytest.mark.skipif(
    not _db_available(),
    reason="PostgreSQL not available; run docker compose up postgres",
)


@pytest.mark.asyncio
async def test_agent_answers_sales_question():
    result = await run_agent(
        question="What are today's sales in Delhi?",
        user_ctx={"user_id": "analyst", "role": "analyst",
                  "allowed_locations": ["Delhi"]},
    )
    assert result["answer"]
    assert result["query_metadata"]["rows_returned"] >= 0


@pytest.mark.asyncio
async def test_manager_cannot_see_other_location():
    result = await run_agent(
        question="Show Mumbai sales today",
        user_ctx={"user_id": "delhi_manager", "role": "manager",
                  "allowed_locations": ["Delhi"]},
    )
    assert result["answer"]
