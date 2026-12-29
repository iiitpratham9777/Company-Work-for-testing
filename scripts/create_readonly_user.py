import sys
from pathlib import Path
from sqlalchemy import create_engine, text
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from app.config import settings

ADMIN_URL = settings.DATABASE_ADMIN_URL
READONLY_PASSWORD = settings.READONLY_PASSWORD.replace("'", "''")

DDL = [
    f"""
    DO $$
    BEGIN
        IF NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname = 'ai_readonly') THEN
            CREATE ROLE ai_readonly WITH LOGIN PASSWORD '{READONLY_PASSWORD}';
        ELSE
            ALTER ROLE ai_readonly WITH LOGIN PASSWORD '{READONLY_PASSWORD}';
        END IF;
    END $$;
    """,
    "ALTER ROLE ai_readonly SET default_transaction_read_only = on;",
    "ALTER ROLE ai_readonly SET statement_timeout = '10s';",
    "ALTER ROLE ai_readonly SET idle_in_transaction_session_timeout = '15s';",
    "GRANT CONNECT ON DATABASE salesdb TO ai_readonly;",
    "GRANT USAGE ON SCHEMA public TO ai_readonly;",
    "REVOKE ALL ON SCHEMA public FROM ai_readonly;",
    "GRANT USAGE ON SCHEMA public TO ai_readonly;",
    "GRANT SELECT ON current_inventory, fs_location, fs_sku, location_weekly_projection, replenishment_data, sku_weekly_projection TO ai_readonly;",
]


def create():
    engine = create_engine(ADMIN_URL, future=True, isolation_level="AUTOCOMMIT")
    with engine.connect() as conn:
        for stmt in DDL:
            conn.execute(text(stmt))
    print("[readonly] Role ai_readonly configured.")


if __name__ == "__main__":
    create()
