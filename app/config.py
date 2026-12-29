from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    DATABASE_URL: str = "postgresql+psycopg://ai_readonly:readonly_pw@localhost:5432/salesdb"
    DATABASE_ADMIN_URL: str = "postgresql+psycopg://postgres:postgres@localhost:5432/salesdb"
    READONLY_PASSWORD: str = "readonly_pw"

    GOOGLE_API_KEY: str = ""
    GEMINI_MODEL: str = "gemini-3.5-flash-lite"

    ARTIFACT_CSV: str = "../../artifact.csv"

    JWT_SECRET: str = "change-me-please-change-me-32chars"
    JWT_ALGORITHM: str = "HS256"
    JWT_EXPIRE_MINUTES: int = 60

    ENVIRONMENT: str = "development"
    LOG_LEVEL: str = "INFO"

    MAX_RESULT_ROWS: int = 100
    MAX_SQL_LENGTH: int = 4000
    QUERY_TIMEOUT_SECONDS: int = 10

    DEMO_USERS: dict = {
        "admin": {"password": "admin123", "role": "admin", "locations": ["GA", "CA", "3A", "3B", "IL", "TX", "3G", "3D"]},
        "analyst": {"password": "analyst123", "role": "analyst", "locations": ["GA", "CA", "3A", "3B", "IL", "TX", "3G", "3D"]},
        "delhi_manager": {"password": "delhi123", "role": "manager", "locations": ["3A"]},
        "mumbai_manager": {"password": "mumbai123", "role": "manager", "locations": ["3B"]},
        "viewer": {"password": "viewer123", "role": "viewer", "locations": []},
    }


settings = Settings()
