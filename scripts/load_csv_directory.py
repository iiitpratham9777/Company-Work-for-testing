"""Load the six warehouse CSV files into PostgreSQL."""

import csv
import sys
from datetime import datetime
from decimal import Decimal, InvalidOperation
from pathlib import Path
from typing import Any

from sqlalchemy import create_engine, text

from app.config import settings


TABLES = {
    "current_inventory.csv": "current_inventory",
    "fs_location.csv": "fs_location",
    "fs_sku.csv": "fs_sku",
    "replenishment_data.csv": "replenishment_data",
    "location_weekly_projection.csv": "location_weekly_projection",
    "sku_weekly_projection.csv": "sku_weekly_projection",
}


def parse_number(value: Any) -> Decimal | None:
    if value is None or str(value).strip() == "":
        return None
    try:
        return Decimal(str(value).strip())
    except InvalidOperation:
        return None


def parse_date(value: Any):
    value = str(value or "").strip()
    if not value:
        return None
    for fmt in ("%Y-%m-%d", "%m/%d/%Y", "%Y-%m-%d %H:%M:%S"):
        try:
            return datetime.strptime(value, fmt).date()
        except ValueError:
            continue
    raise ValueError(f"Unsupported date: {value}")


def read_csv(path: Path) -> list[dict[str, str]]:
    with path.open(newline="", encoding="utf-8-sig") as handle:
        return list(csv.DictReader(handle))


def load_inventory(rows: list[dict[str, str]]) -> list[dict[str, Any]]:
    return [{
        "sku": row["SKU"].strip(),
        "warehouse_code": row["AS400 Warehouse Code"].strip(),
        "current_inventory": parse_number(row["Current Inventory"]),
    } for row in rows]


def load_locations(rows: list[dict[str, str]]) -> list[dict[str, Any]]:
    columns = [
        "active", "new_sap_plant", "as400_warehouse", "hub_code", "carrier",
        "ryder_hub_code", "hub_name", "address_1", "address_2", "city",
        "state", "zip_code", "phone_number", "time_zone", "location_key",
    ]
    source = [
        "Active", "New SAP Plant", "AS400 Warehouse", "Hub Code", "Carrier",
        "Ryder Hub Code", "Hub Name", "Address 1", "Address 2", "City",
        "State", "Zip Code", "Phone Number", "Time Zone", "Location Key",
    ]
    return [{column: row[name].strip() for column, name in zip(columns, source)} for row in rows]


def load_skus(rows: list[dict[str, str]]) -> list[dict[str, Any]]:
    return [{
        "active_skus": row["Active Skus"].strip(),
        "weight": parse_number(row["Weight"]),
        "length": parse_number(row["Length"]),
        "width": parse_number(row["Width"]),
        "height": parse_number(row["Height"]),
        "max_qty_on_truck": parse_number(row["Max Qty on Truck"]),
    } for row in rows]


def load_replenishment(rows: list[dict[str, str]]) -> list[dict[str, Any]]:
    return [{
        "order_number": int(row["Order Number"]),
        "order_line_number": int(row["Order Line Number"]),
        "product": row["Product"].strip(),
        "rplnsd_whse": row["Rplnsd Whse"].strip(),
        "supply_whse": row["Supply Whse"].strip(),
        "order_date": parse_date(row["Order Date"]),
        "shipped_date": parse_date(row["Shipped Date"]),
        "receipt_date": parse_date(row["Receipt Date"]),
        "qty_ordered": parse_number(row["Qty Ordered"]),
        "qty_shipped": parse_number(row["Qty Shipped"]),
        "qty_intransit": parse_number(row["Qty Intransit"]),
        "qty_rcvd": parse_number(row["Qty Rcvd"]),
    } for row in rows]


def load_location_projection(rows: list[dict[str, str]]) -> list[dict[str, Any]]:
    result = []
    for row in rows:
        for week, demand in row.items():
            if not week.endswith("00:00:00"):
                continue
            result.append({
                "final_mile_carrier": row["Final Mile Carrier"].strip(),
                "site_location": row["SiteLocation"].strip(),
                "warehouse_code": row["Warehouse code"].strip(),
                "total": parse_number(row["Total"]),
                "week_start": parse_date(week),
                "projected_demand": parse_number(demand),
            })
    return result


def load_sku_projection(rows: list[dict[str, str]]) -> list[dict[str, Any]]:
    result = []
    for row in rows:
        sku = row["SKU"].strip()
        if sku.upper() == "TOTAL":
            continue
        for week, demand in row.items():
            if week.upper() in {"SKU", "TOTAL"} or "/" not in week:
                continue
            result.append({
                "sku": sku,
                "week_start": parse_date(week),
                "projected_demand": parse_number(demand),
            })
    return result


LOADERS = {
    "current_inventory.csv": load_inventory,
    "fs_location.csv": load_locations,
    "fs_sku.csv": load_skus,
    "replenishment_data.csv": load_replenishment,
    "location_weekly_projection.csv": load_location_projection,
    "sku_weekly_projection.csv": load_sku_projection,
}


def load(directory: Path) -> None:
    missing = [name for name in TABLES if not (directory / name).is_file()]
    if missing:
        raise FileNotFoundError("Missing CSV files: " + ", ".join(missing))

    engine = create_engine(settings.DATABASE_ADMIN_URL, future=True)
    try:
        with engine.begin() as connection:
            for filename, table in TABLES.items():
                rows = read_csv(directory / filename)
                prepared = LOADERS[filename](rows)
                connection.execute(text(f"TRUNCATE TABLE {table}"))
                if prepared:
                    columns = list(prepared[0])
                    placeholders = ", ".join(f":{column}" for column in columns)
                    names = ", ".join(columns)
                    connection.execute(
                        text(f"INSERT INTO {table} ({names}) VALUES ({placeholders})"),
                        prepared,
                    )
                print(f"Loaded {len(prepared)} rows into {table}")
    finally:
        engine.dispose()


if __name__ == "__main__":
    load(Path(sys.argv[1] if len(sys.argv) > 1 else "data/csv"))
