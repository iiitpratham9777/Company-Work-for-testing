from app.config import settings


def max_rows() -> int:
    return settings.MAX_RESULT_ROWS


def max_sql_length() -> int:
    return settings.MAX_SQL_LENGTH


def timeout_seconds() -> int:
    return settings.QUERY_TIMEOUT_SECONDS
