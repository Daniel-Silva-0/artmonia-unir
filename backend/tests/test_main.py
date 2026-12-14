from typing import Any

import pytest
from fastapi.testclient import TestClient

from .conftest import FakeDatabase


def test_health_when_database_is_available(client: TestClient) -> None:
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_health_when_database_is_unavailable(
    client: TestClient,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    from app import db

    def unavailable() -> None:
        raise RuntimeError("base no disponible")

    monkeypatch.setattr(db, "ping", unavailable)

    response = client.get("/health")

    assert response.status_code == 503
    assert "BD no disponible" in response.json()["detail"]


def test_list_products(
    client: TestClient,
    fake_db: FakeDatabase,
) -> None:
    response = client.get("/api/productos")

    assert response.status_code == 200
    assert response.json() == [
        {
            "id": 1,
            "nombre": "Vaso artesanal",
            "categoria": "Cerámica",
            "precio": 25000.0,
            "stock": 8,
        },
        {
            "id": 2,
            "nombre": "Tapiz",
            "categoria": "Textiles",
            "precio": 60000.0,
            "stock": 3,
        },
    ]


def test_list_products_when_catalog_is_empty(
    client: TestClient,
    fake_db: FakeDatabase,
) -> None:
    fake_db.products.clear()

    response = client.get("/api/productos")

    assert response.status_code == 200
    assert response.json() == []


def test_get_existing_product(
    client: TestClient,
    fake_db: FakeDatabase,
) -> None:
    response = client.get("/api/productos/1")

    assert response.status_code == 200
    assert response.json()["nombre"] == "Vaso artesanal"


def test_get_missing_product(
    client: TestClient,
    fake_db: FakeDatabase,
) -> None:
    response = client.get("/api/productos/999")

    assert response.status_code == 404
    assert response.json() == {"detail": "Producto no encontrado"}


def test_create_product(
    client: TestClient,
    fake_db: FakeDatabase,
) -> None:
    payload = {
        "nombre": "Cuadro",
        "categoria": "Arte",
        "precio": 45000.25,
        "stock": 5,
    }

    response = client.post("/api/productos", json=payload)

    assert response.status_code == 201
    assert response.json() == {"id": 3, **payload}
    assert len(fake_db.products) == 3


def test_create_product_defaults_stock_to_zero(
    client: TestClient,
    fake_db: FakeDatabase,
) -> None:
    response = client.post(
        "/api/productos",
        json={
            "nombre": "Escultura",
            "categoria": "Cerámica",
            "precio": 90000,
        },
    )

    assert response.status_code == 201
    assert response.json()["stock"] == 0


@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("nombre", ""),
        ("categoria", ""),
        ("precio", -1),
        ("stock", -1),
    ],
)
def test_create_rejects_invalid_fields(
    client: TestClient,
    fake_db: FakeDatabase,
    field: str,
    value: Any,
) -> None:
    payload = {
        "nombre": "Producto válido",
        "categoria": "Categoría válida",
        "precio": 1000,
        "stock": 1,
    }
    payload[field] = value

    response = client.post("/api/productos", json=payload)

    assert response.status_code == 422
    assert len(fake_db.products) == 2


@pytest.mark.parametrize(
    "payload",
    [
        {"categoria": "Arte", "precio": 1000},
        {"nombre": "Cuadro", "precio": 1000},
        {
            "nombre": "n" * 151,
            "categoria": "Arte",
            "precio": 1000,
            "stock": 1,
        },
        {
            "nombre": "Cuadro",
            "categoria": "c" * 101,
            "precio": 1000,
            "stock": 1,
        },
    ],
)
def test_create_rejects_missing_or_overlong_fields(
    client: TestClient,
    fake_db: FakeDatabase,
    payload: dict[str, Any],
) -> None:
    response = client.post("/api/productos", json=payload)

    assert response.status_code == 422
    assert len(fake_db.products) == 2


def test_update_product(
    client: TestClient,
    fake_db: FakeDatabase,
) -> None:
    original_second_product = fake_db._find(2).copy()
    payload = {
        "nombre": "Vaso actualizado",
        "categoria": "Decoración",
        "precio": 30000,
        "stock": 12,
    }

    response = client.put("/api/productos/1", json=payload)

    assert response.status_code == 200
    assert response.json() == {"id": 1, **payload}
    assert fake_db._find(1) == {"id": 1, **payload}
    assert fake_db._find(2) == original_second_product


@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("nombre", ""),
        ("categoria", ""),
        ("precio", -1),
        ("stock", -1),
    ],
)
def test_update_rejects_invalid_fields_without_mutation(
    client: TestClient,
    fake_db: FakeDatabase,
    field: str,
    value: Any,
) -> None:
    original_products = [product.copy() for product in fake_db.products]
    payload = {
        "nombre": "Producto válido",
        "categoria": "Categoría válida",
        "precio": 1000,
        "stock": 1,
    }
    payload[field] = value

    response = client.put("/api/productos/1", json=payload)

    assert response.status_code == 422
    assert fake_db.products == original_products


def test_update_missing_product(
    client: TestClient,
    fake_db: FakeDatabase,
) -> None:
    payload = {
        "nombre": "Inexistente",
        "categoria": "Ninguna",
        "precio": 100,
        "stock": 1,
    }

    response = client.put("/api/productos/999", json=payload)

    assert response.status_code == 404
    assert response.json() == {"detail": "Producto no encontrado"}
    assert len(fake_db.products) == 2


def test_delete_product(
    client: TestClient,
    fake_db: FakeDatabase,
) -> None:
    response = client.delete("/api/productos/1")

    assert response.status_code == 204
    assert response.content == b""
    assert fake_db._find(1) is None


def test_delete_missing_product(
    client: TestClient,
    fake_db: FakeDatabase,
) -> None:
    response = client.delete("/api/productos/999")

    assert response.status_code == 404
    assert response.json() == {"detail": "Producto no encontrado"}
    assert len(fake_db.products) == 2
