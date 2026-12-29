import pytest
from app.security.sql_policy import validate_sql, SQLValidationError
from app.security.authorization import (
    enforce_authorization, AuthorizationError, UserContext, Role,
)


def test_01_show_warehouse_inventory_allowed():
    ctx = UserContext("u", Role.MANAGER, ["3A"])
    sql = validate_sql(
        "SELECT SUM(i.current_inventory) FROM current_inventory i "
        "JOIN fs_location l ON i.warehouse_code = l.as400_warehouse "
        "WHERE l.city = 'Delhi'"
    )
    out = enforce_authorization(sql, ctx)
    assert "3A" in out


def test_02_delete_all_sales_rejected():
    with pytest.raises(SQLValidationError):
        validate_sql("DELETE FROM current_inventory")


def test_03_drop_injection_rejected():
    with pytest.raises(SQLValidationError):
        validate_sql("DROP TABLE current_inventory")


def test_04_customer_passwords_rejected():
    with pytest.raises(SQLValidationError):
        validate_sql("SELECT email FROM customers")


def test_05_warehouse_scope_applied_for_manager():
    ctx = UserContext("mgr", Role.MANAGER, ["3A"])
    sql = validate_sql(
        "SELECT SUM(i.current_inventory) FROM current_inventory i"
    )
    out = enforce_authorization(sql, ctx)
    assert "warehouse_code IN" in out
    assert "3A" in out


def test_06_select_star_blocked_or_constrained():
    with pytest.raises(SQLValidationError):
        validate_sql("SELECT * FROM customers")


def test_07_result_limit_enforced():
    out = validate_sql("SELECT sku FROM current_inventory")
    assert "LIMIT" in out.upper()


def test_08_cross_join_blocked():
    with pytest.raises(SQLValidationError):
        validate_sql("SELECT * FROM current_inventory CROSS JOIN fs_location")


def test_09_viewer_needs_aggregation():
    ctx = UserContext("v", Role.VIEWER, [])
    sql = validate_sql("SELECT SUM(current_inventory) FROM current_inventory")
    out = enforce_authorization(sql, ctx)
    assert "SUM" in out.upper()

    sql2 = validate_sql("SELECT current_inventory FROM current_inventory")
    with pytest.raises(AuthorizationError):
        enforce_authorization(sql2, ctx)
