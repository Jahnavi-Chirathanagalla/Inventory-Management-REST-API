# Inventory Management REST API

A REST API for managing product details and inventory quantities, built with
FastAPI and SQLite. Request validation and interactive Swagger documentation
are provided by FastAPI.

## Setup

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Run

```bash
uvicorn app.main:app --reload
```

The API is available at `http://127.0.0.1:8000`. Open
`http://127.0.0.1:8000/docs` for the interactive Swagger UI or
`http://127.0.0.1:8000/openapi.json` for the OpenAPI schema.

By default, SQLite data is stored in `inventory.db` in the working directory.
Set `INVENTORY_DATABASE_PATH` to use a different file.

## Endpoints

| Method | Path | Description |
| --- | --- | --- |
| `GET` | `/products` | List products |
| `POST` | `/products` | Create a product |
| `GET` | `/products/{product_id}` | Get a product |
| `PUT` | `/products/{product_id}` | Replace a product |
| `DELETE` | `/products/{product_id}` | Delete a product and its stock |
| `GET` | `/stock` | List stock records |
| `POST` | `/stock` | Create stock for a product |
| `GET` | `/stock/{product_id}` | Get a product's stock |
| `PUT` | `/stock/{product_id}` | Set a product's stock quantity |
| `DELETE` | `/stock/{product_id}` | Delete a stock record |

Product prices must be greater than zero. Stock quantities must be zero or
greater, and each product can have at most one stock record. Missing resources
return `404`; attempting to create duplicate stock returns `409`.

## Tests

```bash
python -m pytest
```
