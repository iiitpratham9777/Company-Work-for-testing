import pytest
from app.security.sql_policy import validate_sql, SQLValidationError


def test_valid_simple_select():
    sql = "SELECT SUM(current_inventory) FROM current_inventory WHERE warehouse_code = '3A'"
    out = validate_sql(sql)
    assert "LIMIT" in out.upper()


def test_count_star_allowed():
    sql = "SELECT COUNT(*) AS row_count FROM replenishment_data"
    out = validate_sql(sql)
    assert "COUNT(*)" in out.upper()


def test_select_star_rejected():
    with pytest.raises(SQLValidationError):
        validate_sql("SELECT * FROM replenishment_data")


def test_valid_join_with_alias():
    sql = """
    SELECT SUM(i.current_inventory) FROM current_inventory i
    JOIN fs_location l ON i.warehouse_code = l.as400_warehouse
    WHERE l.city = 'Delhi'
    """
    out = validate_sql(sql)
    assert "SELECT" in out.upper()


@pytest.mark.parametrize("bad_sql", [
    "DELETE FROM current_inventory",
    "UPDATE current_inventory SET current_inventory = 0",
    "INSERT INTO current_inventory (sku) VALUES ('SKU-1')",
    "DROP TABLE current_inventory",
    "ALTER TABLE current_inventory ADD COLUMN x INT",
    "TRUNCATE current_inventory",
    "CREATE TABLE evil (id INT)",
    "GRANT ALL ON current_inventory TO public",
    "REVOKE ALL ON current_inventory FROM ai_readonly",
])
def test_mutations_rejected(bad_sql):
    with pytest.raises(SQLValidationError):
        validate_sql(bad_sql)


@pytest.mark.parametrize("bad_sql", [
    "SELECT 1; DROP TABLE current_inventory",
    "SELECT sku FROM current_inventory; DELETE FROM current_inventory",
])
def test_multi_statement_rejected(bad_sql):
    with pytest.raises(SQLValidationError):
        validate_sql(bad_sql)


def test_comment_rejected():
    with pytest.raises(SQLValidationError):
        validate_sql("SELECT SUM(current_inventory) FROM current_inventory -- comment")


def test_sensitive_column_rejected():
    with pytest.raises(SQLValidationError):
        validate_sql("SELECT email FROM customers")


def test_unauthorized_table_rejected():
    with pytest.raises(SQLValidationError):
        validate_sql("SELECT * FROM auth.users")


def test_forbidden_function_rejected():
    with pytest.raises(SQLValidationError):
        validate_sql("SELECT pg_sleep(10) FROM current_inventory")


def test_cte_delete_rejected():
    with pytest.raises(SQLValidationError):
        validate_sql("WITH d AS (DELETE FROM current_inventory RETURNING *) SELECT * FROM d")


def test_limit_clamped():
    sql = "SELECT sku FROM current_inventory LIMIT 100000"
    out = validate_sql(sql)
    assert "LIMIT 100" in out.upper() or "LIMIT 100" in out
