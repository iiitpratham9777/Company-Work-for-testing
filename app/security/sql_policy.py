import sqlglot
from sqlglot import exp

from app.database.schema_inspector import ALLOWED_SCHEMA
from app.config import settings

FORBIDDEN_NODES = tuple(
    expression
    for expression in (
        getattr(exp, name)
        for name in (
            "Insert", "Update", "Delete", "Drop", "Create",
            "Alter", "Command", "Into", "Truncate", "Grant", "Revoke",
        )
        if hasattr(exp, name)
    )
)

FORBIDDEN_FUNCTIONS = {"pg_sleep", "pg_terminate_backend", "pg_cancel_backend",
                       "dblink", "lo_import", "lo_export", "pg_read_file"}


class SQLValidationError(Exception):
    pass


def validate_sql(sql: str) -> str:
    if not sql or not sql.strip():
        raise SQLValidationError("Empty SQL")
    if len(sql) > settings.MAX_SQL_LENGTH:
        raise SQLValidationError("SQL too long")

    if "--" in sql or "/*" in sql:
        raise SQLValidationError("SQL comments are not allowed")

    try:
        statements = sqlglot.parse(sql, read="postgres")
    except Exception as e:
        raise SQLValidationError(f"Parse error: {e}")

    statements = [s for s in statements if s is not None]
    if len(statements) != 1:
        raise SQLValidationError("Exactly one statement is allowed")

    tree = statements[0]

    if not _is_select(tree):
        raise SQLValidationError(
            f"Only SELECT statements are allowed (got {type(tree).__name__})"
        )

    for node in tree.walk():
        if isinstance(node, FORBIDDEN_NODES):
            raise SQLValidationError(f"Forbidden operation: {type(node).__name__}")
        if isinstance(node, exp.Anonymous):
            if node.name.lower() in FORBIDDEN_FUNCTIONS:
                raise SQLValidationError(f"Forbidden function: {node.name}")
        if isinstance(node, exp.Func) and hasattr(node, "sql_name"):
            if node.sql_name().lower() in FORBIDDEN_FUNCTIONS:
                raise SQLValidationError(f"Forbidden function: {node.sql_name()}")

    referenced_tables = set()
    for table in tree.find_all(exp.Table):
        name = (table.name or "").lower()
        if name:
            referenced_tables.add(name)
    if not referenced_tables:
        raise SQLValidationError("No tables referenced")
    unauthorized = referenced_tables - set(ALLOWED_SCHEMA.keys())
    if unauthorized:
        raise SQLValidationError(f"Unauthorized tables: {sorted(unauthorized)}")

    for star in tree.find_all(exp.Star):
        parent = star.parent
        if not (
            isinstance(parent, exp.Count)
            or (
                isinstance(parent, exp.Func)
                and parent.sql_name().lower() == "count"
            )
        ):
            raise SQLValidationError("Wildcard SELECT (*) is not allowed; request explicit columns")

    allowed_cols_all = set()
    for cols in ALLOWED_SCHEMA.values():
        allowed_cols_all.update(c.lower() for c in cols)
    allowed_cols_all.update({"current_date", "current_timestamp", "now"})

    table_columns = {k.lower(): {c.lower() for c in v} for k, v in ALLOWED_SCHEMA.items()}
    alias_to_table = {}
    for table in tree.find_all(exp.Table):
        table_name = (table.name or "").lower()
        alias = (table.alias or table_name).lower()
        alias_to_table[alias] = table_name

    for col in tree.find_all(exp.Column):
        col_name = (col.name or "").lower()
        if not col_name:
            continue
        qualifier = (col.table or "").lower()
        if qualifier:
            table_name = alias_to_table.get(qualifier, qualifier)
            if table_name not in table_columns or col_name not in table_columns[table_name]:
                raise SQLValidationError(f"Column not allowed: {qualifier}.{col_name}")
        elif col_name not in allowed_cols_all:
            raise SQLValidationError(f"Column not allowed: {col_name}")

    for join in tree.find_all(exp.Join):
        if (join.side or "").upper() == "CROSS" and not join.args.get("on"):
            raise SQLValidationError("CROSS JOIN without condition is not allowed")

    if isinstance(tree, exp.Select):
        existing_limit = tree.args.get("limit")
        if existing_limit is None:
            tree = tree.limit(settings.MAX_RESULT_ROWS)
        else:
            try:
                val = int(existing_limit.expression.this)
                if val > settings.MAX_RESULT_ROWS:
                    tree = tree.limit(settings.MAX_RESULT_ROWS)
            except Exception:
                tree = tree.limit(settings.MAX_RESULT_ROWS)

    return tree.sql(dialect="postgres")


def _is_select(tree: exp.Expression) -> bool:
    if isinstance(tree, exp.Select):
        return True
    if isinstance(tree, exp.With):
        return isinstance(tree.this, exp.Select)
    if isinstance(tree, exp.Subquery):
        return _is_select(tree.this)
    return False
