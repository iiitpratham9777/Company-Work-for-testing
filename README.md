# Warehouse Analytics Agent

This app uses Google ADK agents with Gemini to answer questions about the datasets embedded in `artifact.csv`. It uses FastAPI, Streamlit, PostgreSQL, and SQLGlot validation.

## Artifact tables

| Table | Source | Data |
| --- | --- | --- |
| `current_inventory` | current_inventory.csv | SKU stock by warehouse |
| `fs_location` | fs_location.csv | Warehouse and hub details |
| `fs_sku` | fs_sku.csv | SKU dimensions and truck capacity |
| `replenishment_data` | replenishment_data.csv | Order, shipment, and receipt quantities |
| `location_weekly_projection` | location_weekly_projection.csv | Weekly demand by warehouse |
| `sku_weekly_projection` | sku_weekly_projection.csv | Weekly demand by SKU |

Headers are normalized to lowercase snake_case. Weekly date columns are converted to rows with `week_start` and `projected_demand`.

## Start locally

Set `GOOGLE_API_KEY` in `.env`. Place the six CSV files in `data/csv`, start PostgreSQL with `docker compose up -d postgres`, then run:

```powershell
python scripts/init_schema.py
python scripts/load_csv_directory.py data/csv
python scripts/create_readonly_user.py
uvicorn app.main:app --reload --port 8000
```

In another terminal, run `streamlit run frontend/streamlit_app.py`. For Docker, run `docker compose up --build`; the default compose mount loads `data/csv`. To use another directory, set `CSV_DIR` in `.env`.

Demo logins: admin/admin123; analyst/analyst123; delhi_manager/delhi123 (warehouse 3A); mumbai_manager/mumbai123 (warehouse 3B).
