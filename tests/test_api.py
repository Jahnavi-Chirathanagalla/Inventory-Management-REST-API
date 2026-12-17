import pytest
from fastapi.testclient import TestClient

from app.main import app


@pytest.fixture
def client(tmp_path, monkeypatch):
    monkeypatch.setenv("INVENTORY_DATABASE_PATH", str(tmp_path / "test.db"))
    with TestClient(app) as test_client:
        yield test_client


def test_product_crud(client):
    created = client.post(
        "/products",
        json={"name": "Keyboard", "description": "Mechanical", "unit_price": 79.99},
    )
    assert created.status_code == 201
    product = created.json()

    assert client.get(f"/products/{product['id']}").json()["name"] == "Keyboard"
    assert client.get("/products").json() == [product]

    updated = client.put(
        f"/products/{product['id']}",
        json={"name": "Keyboard Pro", "description": "", "unit_price": 99.99},
    )
    assert updated.status_code == 200
    assert updated.json()["name"] == "Keyboard Pro"
    assert client.delete(f"/products/{product['id']}").status_code == 204
    assert client.get(f"/products/{product['id']}").status_code == 404


def test_stock_crud_and_product_cascade(client):
    product = client.post(
        "/products", json={"name": "Mouse", "unit_price": 24.5}
    ).json()
    product_id = product["id"]

    created = client.post(
        "/stock", json={"product_id": product_id, "quantity": 12}
    )
    assert created.status_code == 201
    assert created.json()["quantity"] == 12
    assert client.post(
        "/stock", json={"product_id": product_id, "quantity": 1}
    ).status_code == 409
    assert client.get("/stock").json()[0]["product_id"] == product_id

    updated = client.put(f"/stock/{product_id}", json={"quantity": 8})
    assert updated.status_code == 200
    assert updated.json()["quantity"] == 8
    assert client.delete(f"/stock/{product_id}").status_code == 204
    assert client.get(f"/stock/{product_id}").status_code == 404

    client.post("/stock", json={"product_id": product_id, "quantity": 5})
    assert client.delete(f"/products/{product_id}").status_code == 204
    assert client.get(f"/stock/{product_id}").status_code == 404


@pytest.mark.parametrize(
    "payload",
    [
        {"name": "", "unit_price": 5},
        {"name": "Invalid price", "unit_price": 0},
    ],
)
def test_invalid_product_data_is_rejected(client, payload):
    assert client.post("/products", json=payload).status_code == 422


def test_stock_requires_existing_product_and_nonnegative_quantity(client):
    assert client.post(
        "/stock", json={"product_id": 404, "quantity": 2}
    ).status_code == 404

    product = client.post(
        "/products", json={"name": "Monitor", "unit_price": 199}
    ).json()
    assert client.post(
        "/stock", json={"product_id": product["id"], "quantity": -1}
    ).status_code == 422


def test_swagger_documentation_is_available(client):
    response = client.get("/docs")
    assert response.status_code == 200
