import os
from pathlib import Path
from sqlalchemy import create_engine, text

ADMIN_URL = os.getenv("DATABASE_ADMIN_URL") or os.getenv(
    "DATABASE_URL", "postgresql+psycopg://postgres:postgres@localhost:5432/salesdb"
)

SQL_FILE = Path(__file__).resolve().parents[1] / "sample_data" / "sample_20.sql"


def main() -> None:
    engine = create_engine(ADMIN_URL, future=True)
    sql = SQL_FILE.read_text(encoding="utf-8")
    with engine.begin() as conn:
        conn.execute(text(sql))
    with engine.connect() as conn:
        count = conn.execute(text("SELECT COUNT(*) FROM sales")).scalar()
    print(f"[sample] Loaded {count} sales rows from {SQL_FILE.name}")


if __name__ == "__main__":
    main()
