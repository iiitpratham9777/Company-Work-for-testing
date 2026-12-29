-- PostgreSQL schema for the six warehouse CSV files.
CREATE TABLE IF NOT EXISTS current_inventory (
    sku TEXT NOT NULL,
    warehouse_code TEXT NOT NULL,
    current_inventory NUMERIC NOT NULL,
    PRIMARY KEY (sku, warehouse_code)
);

CREATE TABLE IF NOT EXISTS fs_location (
    active TEXT,
    new_sap_plant TEXT,
    as400_warehouse TEXT PRIMARY KEY,
    hub_code TEXT,
    carrier TEXT,
    ryder_hub_code TEXT,
    hub_name TEXT,
    address_1 TEXT,
    address_2 TEXT,
    city TEXT,
    state TEXT,
    zip_code TEXT,
    phone_number TEXT,
    time_zone TEXT,
    location_key TEXT
);

CREATE TABLE IF NOT EXISTS fs_sku (
    active_skus TEXT PRIMARY KEY,
    weight NUMERIC,
    length NUMERIC,
    width NUMERIC,
    height NUMERIC,
    max_qty_on_truck NUMERIC
);

CREATE TABLE IF NOT EXISTS location_weekly_projection (
    final_mile_carrier TEXT,
    site_location TEXT,
    warehouse_code TEXT NOT NULL,
    total NUMERIC,
    week_start DATE NOT NULL,
    projected_demand NUMERIC,
    PRIMARY KEY (warehouse_code, week_start)
);

CREATE TABLE IF NOT EXISTS replenishment_data (
    order_number BIGINT NOT NULL,
    order_line_number INTEGER NOT NULL,
    product TEXT NOT NULL,
    rplnsd_whse TEXT,
    supply_whse TEXT,
    order_date DATE,
    shipped_date DATE,
    receipt_date DATE,
    qty_ordered NUMERIC,
    qty_shipped NUMERIC,
    qty_intransit NUMERIC,
    qty_rcvd NUMERIC,
    PRIMARY KEY (order_number, order_line_number)
);

CREATE TABLE IF NOT EXISTS sku_weekly_projection (
    sku TEXT NOT NULL,
    week_start DATE NOT NULL,
    projected_demand NUMERIC,
    PRIMARY KEY (sku, week_start)
);

CREATE INDEX IF NOT EXISTS idx_replenishment_product ON replenishment_data(product);
CREATE INDEX IF NOT EXISTS idx_replenishment_whse ON replenishment_data(rplnsd_whse);
CREATE INDEX IF NOT EXISTS idx_inventory_whse ON current_inventory(warehouse_code);
