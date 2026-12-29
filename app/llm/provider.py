import asyncio
import os
from google.adk.agents import LlmAgent
from google.adk.runners import Runner
from google.adk.sessions import InMemorySessionService
from google.genai import types
from app.config import settings

APP_NAME = "nl2sql_analytics"


async def _generate(agent_name: str, prompt: str, temperature: float) -> str:
    if not settings.GOOGLE_API_KEY:
        raise RuntimeError("GOOGLE_API_KEY is not set")
    # Pydantic reads the project's .env, while google-genai reads the process
    # environment. Bridge the configured value without logging it.
    os.environ.setdefault("GOOGLE_API_KEY", settings.GOOGLE_API_KEY)

    agent = LlmAgent(
        name=agent_name,
        model=settings.GEMINI_MODEL,
        instruction="Follow the user request exactly and return only the requested output.",
        generate_content_config=types.GenerateContentConfig(
            temperature=temperature,
            max_output_tokens=1024,
        ),
    )
    sessions = InMemorySessionService()
    runner = Runner(agent=agent, app_name=APP_NAME, session_service=sessions)
    session = await sessions.create_session(app_name=APP_NAME, user_id="nl2sql")
    message = types.Content(role="user", parts=[types.Part(text=prompt)])

    response = ""
    async for event in runner.run_async(
        user_id="nl2sql", session_id=session.id, new_message=message
    ):
        if event.is_final_response() and event.content and event.content.parts:
            response = "".join(part.text or "" for part in event.content.parts)
    return response


def generate_text(prompt: str, agent_name: str, temperature: float = 0.0) -> str:
    return asyncio.run(_generate(agent_name, prompt, temperature))
