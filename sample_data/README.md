# 20-Row Sample Database

This folder contains a small PostgreSQL dataset for testing the NL2SQL Analytics Agent before using the 55,000-row production-style seed.

## Data size

- 5 locations
- 10 products
- 10 customers
- 20 sales transactions

## Load it into PostgreSQL

First create the tables:

```bash
psql -U postgres -d salesdb -f scripts/init_db.sql
```

Then load the sample data:

```bash
psql -U postgres -d salesdb -f sample_data/sample_20.sql
```

Or, inside the PostgreSQL Docker container:

```bash
docker compose exec -T postgres psql -U postgres -d salesdb < sample_data/sample_20.sql
```

## Example questions for the AI Agent

- What are today's sales in Delhi?
- What is the total revenue in Mumbai?
- Which location has the highest revenue?
- What product sold the most quantity?
- Compare revenue between Delhi and Mumbai.
- What was the total revenue yesterday?
- Show sales by location.
- Which category generated the highest revenue?
