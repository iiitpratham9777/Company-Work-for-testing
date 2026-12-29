import os
import random
from datetime import date, timedelta
from sqlalchemy import create_engine, text

ADMIN_URL = os.getenv("DATABASE_ADMIN_URL") or os.getenv(
    "DATABASE_URL", "postgresql+psycopg://postgres:postgres@localhost:5432/salesdb"
)

LOCATIONS = [
    ("Delhi", "North"), ("Mumbai", "West"), ("Bangalore", "South"),
    ("Chennai", "South"), ("Kolkata", "East"), ("Hyderabad", "South"),
    ("Pune", "West"), ("Ahmedabad", "West"),
]
CATEGORIES = ["Electronics", "Apparel", "Groceries", "Home", "Sports", "Books"]
PRODUCT_NAMES = {
    "Electronics": ["Phone", "Laptop", "Tablet", "Headphones", "Charger"],
    "Apparel": ["Shirt", "Jeans", "Jacket", "Shoes", "Cap"],
    "Groceries": ["Rice", "Wheat", "Oil", "Sugar", "Tea"],
    "Home": ["Lamp", "Chair", "Table", "Curtain", "Rug"],
    "Sports": ["Bat", "Ball", "Shoes", "Bag", "Bottle"],
    "Books": ["Novel", "Textbook", "Comic", "Magazine", "Guide"],
}
N_SALES = 55_000
N_CUSTOMERS = 2_000


def seed():
    engine = create_engine(ADMIN_URL, future=True)
    rng = random.Random(42)

    with engine.begin() as conn:
        conn.execute(text(
            "TRUNCATE sales, products, locations, customers RESTART IDENTITY CASCADE"
        ))

        for name, region in LOCATIONS:
            conn.execute(text(
                "INSERT INTO locations (name, region) VALUES (:n, :r)"
            ), {"n": name, "r": region})

        products = []
        for cat in CATEGORIES:
            for pname in PRODUCT_NAMES[cat]:
                price = round(rng.uniform(50, 2000), 2)
                products.append((f"{pname} {cat}", cat, price))
        for name, cat, price in products:
            conn.execute(text(
                "INSERT INTO products (name, category, unit_price) VALUES (:n, :c, :p)"
            ), {"n": name, "c": cat, "p": price})

        for i in range(N_CUSTOMERS):
            conn.execute(text(
                "INSERT INTO customers (name, email, phone) VALUES (:n, :e, :p)"
            ), {
                "n": f"Customer {i}",
                "e": f"customer{i}@example.com",
                "p": f"+91-9{rng.randint(100000000, 999999999)}",
            })

        product_rows = conn.execute(text(
            "SELECT id, unit_price FROM products ORDER BY id"
        )).all()
        location_ids = [r[0] for r in conn.execute(
            text("SELECT id FROM locations ORDER BY id")
        ).all()]
        customer_ids = [r[0] for r in conn.execute(
            text("SELECT id FROM customers ORDER BY id")
        ).all()]

        today = date.today()
        start = today - timedelta(days=89)
        sales_rows = []
        for _ in range(N_SALES):
            day_offset = int((rng.random() ** 2) * 90)
            sale_date = today - timedelta(days=day_offset)
            pid, unit_price = rng.choice(product_rows)
            qty = rng.randint(1, 10)
            discount = rng.choice([0, 0, 0, 5, 10, 15, 20])
            revenue = round(unit_price * qty * (1 - discount / 100), 2)
            sales_rows.append({
                "d": sale_date,
                "loc": rng.choice(location_ids),
                "prod": pid,
                "cust": rng.choice(customer_ids),
                "q": qty,
                "r": revenue,
                "disc": discount,
            })

        for i in range(0, len(sales_rows), 2000):
            conn.execute(text(
                "INSERT INTO sales (sale_date, location_id, product_id, customer_id, "
                "quantity, revenue, discount) VALUES (:d, :loc, :prod, :cust, :q, :r, :disc)"
            ), sales_rows[i:i + 2000])

    with engine.connect() as conn:
        n = conn.execute(text("SELECT COUNT(*) FROM sales")).scalar()
    print(f"[seed] Done. sales={n}")


if __name__ == "__main__":
    seed()
