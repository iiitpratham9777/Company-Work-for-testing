from sqlalchemy import create_engine
from sqlalchemy.engine import Engine
from app.config import settings

_engine: Engine | None = None


def get_engine() -> Engine:
    global _engine
    if _engine is None:
        _engine = create_engine(
            settings.DATABASE_URL,
            future=True,
            pool_pre_ping=True,
            pool_size=5,
            max_overflow=5,
            connect_args={
                "options": "-c statement_timeout=10000 -c default_transaction_read_only=on",
            },
        )
    return _engine


def reset_engine() -> None:
    global _engine
    if _engine is not None:
        _engine.dispose()
    _engine = None
