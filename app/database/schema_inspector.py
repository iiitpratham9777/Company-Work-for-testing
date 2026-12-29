from sqlalchemy import inspect
from app.database.connection import get_engine

ALLOWED_SCHEMA = {
    "current_inventory": ["sku", "warehouse_code", "current_inventory"],
    "fs_location": ["active", "new_sap_plant", "as400_warehouse", "hub_code", "carrier", "ryder_hub_code", "hub_name", "address_1", "address_2", "city", "state", "zip_code", "phone_number", "time_zone", "location_key"],
    "fs_sku": ["active_skus", "weight", "length", "width", "height", "max_qty_on_truck"],
    "location_weekly_projection": ["final_mile_carrier", "site_location", "warehouse_code", "total", "week_start", "projected_demand"],
    "replenishment_data": ["order_number", "order_line_number", "product", "rplnsd_whse", "supply_whse", "order_date", "shipped_date", "receipt_date", "qty_ordered", "qty_shipped", "qty_intransit", "qty_rcvd"],
    "sku_weekly_projection": ["sku", "week_start", "projected_demand"],
}

_KEYWORD_TABLES = {
    "inventory": ["current_inventory"], "stock": ["current_inventory"],
    "warehouse": ["current_inventory", "fs_location", "replenishment_data"],
    "hub": ["fs_location", "current_inventory", "location_weekly_projection"],
    "location": ["fs_location", "location_weekly_projection"],
    "replenishment": ["replenishment_data"], "order": ["replenishment_data"],
    "shipped": ["replenishment_data"], "received": ["replenishment_data"],
    "sku": ["fs_sku", "sku_weekly_projection", "current_inventory"],
    "product": ["replenishment_data", "fs_sku"],
    "demand": ["sku_weekly_projection", "location_weekly_projection"],
    "projection": ["sku_weekly_projection", "location_weekly_projection"],
    "truck": ["fs_sku", "current_inventory", "location_weekly_projection"],
    "carrier": ["fs_location", "location_weekly_projection"],
}


def get_relevant_schema(question: str) -> str:
    q = question.lower()
    wanted = set()
    for keyword, tables in _KEYWORD_TABLES.items():
        if keyword in q:
            wanted.update(tables)
    if not wanted:
        wanted = set(ALLOWED_SCHEMA)
    lines = []
    for table in sorted(wanted):
        lines.append(f"TABLE {table}:")
        lines.append("  columns: " + ", ".join(ALLOWED_SCHEMA[table]))
    lines.append("Join inventory and replenishment using SKU/product and warehouse codes. Weekly projection dates are stored as week_start rows.")
    return "\n".join(lines)


def verify_schema_matches_db() -> list[str]:
    inspector = inspect(get_engine())
    issues = []
    for table, columns in ALLOWED_SCHEMA.items():
        if not inspector.has_table(table):
            issues.append(f"missing table: {table}")
            continue
        actual = {column["name"] for column in inspector.get_columns(table)}
        for column in columns:
            if column not in actual:
                issues.append(f"missing column: {table}.{column}")
    return issues
