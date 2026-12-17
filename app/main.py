from contextlib import asynccontextmanager
import sqlite3
from typing import Annotated

from fastapi import Depends, FastAPI, HTTPException, Response, status

from app.database import get_db, init_db
from app.schemas import (
    ProductCreate,
    ProductOut,
    ProductUpdate,
    StockCreate,
    StockOut,
    StockUpdate,
)


@asynccontextmanager
async def lifespan(_: FastAPI):
    init_db()
    yield


app = FastAPI(
    title="Inventory Management REST API",
    description="Manage product records and their stock levels.",
    version="1.0.0",
    lifespan=lifespan,
)
Database = Annotated[sqlite3.Connection, Depends(get_db)]


@app.get("/products", response_model=list[ProductOut], tags=["Products"])
def list_products(db: Database):
    rows = db.execute("SELECT * FROM products ORDER BY id").fetchall()
    return [dict(row) for row in rows]


@app.post(
    "/products",
    response_model=ProductOut,
    status_code=status.HTTP_201_CREATED,
    tags=["Products"],
)
def create_product(product: ProductCreate, db: Database):
    cursor = db.execute(
        "INSERT INTO products (name, description, unit_price) VALUES (?, ?, ?)",
        (product.name, product.description, product.unit_price),
    )
    db.commit()
    row = db.execute(
        "SELECT * FROM products WHERE id = ?", (cursor.lastrowid,)
    ).fetchone()
    return dict(row)


@app.get("/products/{product_id}", response_model=ProductOut, tags=["Products"])
def get_product(product_id: int, db: Database):
    row = db.execute(
        "SELECT * FROM products WHERE id = ?", (product_id,)
    ).fetchone()
    if row is None:
        raise HTTPException(status_code=404, detail="Product not found")
    return dict(row)


@app.put("/products/{product_id}", response_model=ProductOut, tags=["Products"])
def update_product(product_id: int, product: ProductUpdate, db: Database):
    cursor = db.execute(
        """
        UPDATE products
        SET name = ?, description = ?, unit_price = ?
        WHERE id = ?
        """,
        (product.name, product.description, product.unit_price, product_id),
    )
    if cursor.rowcount == 0:
        raise HTTPException(status_code=404, detail="Product not found")
    db.commit()
    row = db.execute(
        "SELECT * FROM products WHERE id = ?", (product_id,)
    ).fetchone()
    return dict(row)


@app.delete(
    "/products/{product_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    tags=["Products"],
)
def delete_product(product_id: int, db: Database):
    cursor = db.execute("DELETE FROM products WHERE id = ?", (product_id,))
    if cursor.rowcount == 0:
        raise HTTPException(status_code=404, detail="Product not found")
    db.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@app.get("/stock", response_model=list[StockOut], tags=["Stock"])
def list_stock(db: Database):
    rows = db.execute("SELECT * FROM stock ORDER BY product_id").fetchall()
    return [dict(row) for row in rows]


@app.post(
    "/stock",
    response_model=StockOut,
    status_code=status.HTTP_201_CREATED,
    tags=["Stock"],
)
def create_stock(stock: StockCreate, db: Database):
    product = db.execute(
        "SELECT id FROM products WHERE id = ?", (stock.product_id,)
    ).fetchone()
    if product is None:
        raise HTTPException(status_code=404, detail="Product not found")

    existing = db.execute(
        "SELECT product_id FROM stock WHERE product_id = ?", (stock.product_id,)
    ).fetchone()
    if existing is not None:
        raise HTTPException(status_code=409, detail="Stock record already exists")

    db.execute(
        "INSERT INTO stock (product_id, quantity) VALUES (?, ?)",
        (stock.product_id, stock.quantity),
    )
    db.commit()
    row = db.execute(
        "SELECT * FROM stock WHERE product_id = ?", (stock.product_id,)
    ).fetchone()
    return dict(row)


@app.get("/stock/{product_id}", response_model=StockOut, tags=["Stock"])
def get_stock(product_id: int, db: Database):
    row = db.execute(
        "SELECT * FROM stock WHERE product_id = ?", (product_id,)
    ).fetchone()
    if row is None:
        raise HTTPException(status_code=404, detail="Stock record not found")
    return dict(row)


@app.put("/stock/{product_id}", response_model=StockOut, tags=["Stock"])
def update_stock(product_id: int, stock: StockUpdate, db: Database):
    cursor = db.execute(
        """
        UPDATE stock
        SET quantity = ?, updated_at = CURRENT_TIMESTAMP
        WHERE product_id = ?
        """,
        (stock.quantity, product_id),
    )
    if cursor.rowcount == 0:
        raise HTTPException(status_code=404, detail="Stock record not found")
    db.commit()
    row = db.execute(
        "SELECT * FROM stock WHERE product_id = ?", (product_id,)
    ).fetchone()
    return dict(row)


@app.delete(
    "/stock/{product_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    tags=["Stock"],
)
def delete_stock(product_id: int, db: Database):
    cursor = db.execute(
        "DELETE FROM stock WHERE product_id = ?", (product_id,)
    )
    if cursor.rowcount == 0:
        raise HTTPException(status_code=404, detail="Stock record not found")
    db.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)
