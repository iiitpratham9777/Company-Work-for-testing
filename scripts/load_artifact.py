"""Load the raw_csv datasets embedded in artifact.csv into PostgreSQL."""
import csv
import io
import os
import re
import sys
from datetime import datetime
from pathlib import Path

from sqlalchemy import create_engine, text
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from app.config import settings
TABLES = {
    "current_inventory": ("current_inventory", ["sku", "warehouse_code", "current_inventory"]),
    "fs_location": ("fs_location", ["active", "new_sap_plant", "as400_warehouse", "hub_code", "carrier", "ryder_hub_code", "hub_name", "address_1", "address_2", "city", "state", "zip_code", "phone_number", "time_zone", "location_key"]),
    "fs_sku": ("fs_sku", ["active_skus", "weight", "length", "width", "height", "max_qty_on_truck"]),
    "replenishment_data": ("replenishment_data", ["order_number", "order_line_number", "product", "rplnsd_whse", "supply_whse", "order_date", "shipped_date", "receipt_date", "qty_ordered", "qty_shipped", "qty_intransit", "qty_rcvd"]),
}


def norm(header):
    return re.sub(r"[^a-z0-9]+", "_", header.strip().lower()).strip("_")


def unpack_content(value):
    value = value.strip()
    if len(value) >= 2 and value[0] == value[-1] == '"':
        value = value[1:-1].replace('""', '"')
    return value.replace('\\n', '\n').replace('\\"', '"')


def read_artifact(path):
    with open(path, newline="", encoding="utf-8-sig") as handle:
        for artifact_row in csv.DictReader(handle):
            entity = artifact_row.get("entity")
            if artifact_row.get("type") != "raw_csv":
                continue
            content = unpack_content(artifact_row["content"])
            rows = list(csv.DictReader(io.StringIO(content)))
            yield entity, rows


def date_value(value):
    if not value:
        return None
    for fmt in ("%Y-%m-%d", "%m/%d/%Y", "%Y-%m-%d %H:%M:%S"):
        try:
            return datetime.strptime(value.strip(), fmt).date()
        except ValueError:
            pass
    return None


def load(path):
    engine = create_engine(settings.DATABASE_ADMIN_URL, future=True)
    with engine.begin() as conn:
        for entity, rows in read_artifact(path):
            if entity in TABLES:
                table, columns = TABLES[entity]
                prepared = []
                for row in rows:
                    fixed = {norm(key): value for key, value in row.items()}
                    if entity == "current_inventory":
                        fixed["warehouse_code"] = fixed.get("as400_warehouse_code")
                    prepared.append({col: fixed.get(col) for col in columns})
            elif entity in ("sku_weekly_projection", "location_weekly_projection"):
                table = entity
                prepared = []
                for row in rows:
                    fixed = {norm(key): value for key, value in row.items()}
                    identity = "sku" if entity == "sku_weekly_projection" else "warehouse_code"
                    for source, value in row.items():
                        week = date_value(source)
                        if week is not None:
                            record = {identity: fixed.get(identity), "week_start": week,
                                      "projected_demand": value}
                            if entity == "location_weekly_projection":
                                record.update({"final_mile_carrier": fixed.get("final_mile_carrier"),
                                               "site_location": fixed.get("sitelocation"),
                                               "total": fixed.get("total")})
                            prepared.append(record)
                columns = (["sku", "week_start", "projected_demand"] if entity == "sku_weekly_projection" else
                           ["final_mile_carrier", "site_location", "warehouse_code", "total", "week_start", "projected_demand"])
            else:
                continue
            if not prepared:
                continue
            conn.execute(text(f"DELETE FROM {table}"))
            placeholders = ", ".join(f":{col}" for col in columns)
            names = ", ".join(columns)
            conn.execute(text(f"INSERT INTO {table} ({names}) VALUES ({placeholders})"), prepared)
            print(f"Loaded {len(prepared)} rows into {table}")
    engine.dispose()


if __name__ == "__main__":
    load(sys.argv[1] if len(sys.argv) > 1 else os.getenv("ARTIFACT_CSV", "../artifact.csv"))
