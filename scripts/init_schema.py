"""Apply the PostgreSQL warehouse schema before loading CSV data."""

from pathlib import Path

from sqlalchemy import create_engine

from app.config import settings


SCHEMA_FILE = Path(__file__).with_name("init_db.sql")


def init_schema() -> None:
    engine = create_engine(settings.DATABASE_ADMIN_URL, future=True)
    try:
        with engine.begin() as connection:
            connection.exec_driver_sql(SCHEMA_FILE.read_text(encoding="utf-8"))
        print("[schema] Warehouse tables and indexes are ready.")
    finally:
        engine.dispose()


if __name__ == "__main__":
    init_schema()
