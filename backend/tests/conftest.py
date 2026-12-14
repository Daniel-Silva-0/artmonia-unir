from __future__ import annotations

import os
from collections.abc import Generator
from typing import Any

import pytest
from fastapi.testclient import TestClient

os.environ["DB_HOST"] = "tests.invalid"
os.environ["DB_PORT"] = "5432"
os.environ["DB_NAME"] = "artmonia_tests"
os.environ["DB_USER"] = "artmonia_tests"
os.environ["DB_PASSWORD"] = "artmonia_tests"
os.environ["CORS_ORIGINS"] = "http://localhost"

from app import db
from app.main import app


class FakeDatabase:
    def __init__(self) -> None:
        self.products: list[dict[str, Any]] = [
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
        self.next_id = 3

    def query(
        self,
        sql: str,
        params: tuple[Any, ...] = (),
    ) -> list[tuple[Any, ...]]:
        normalized = " ".join(sql.lower().split())

        if normalized == "select id, nombre, categoria, precio, stock from productos order by id;":
            return [
                (
                    product["id"],
                    product["nombre"],
                    product["categoria"],
                    product["precio"],
                    product["stock"],
                )
                for product in sorted(self.products, key=lambda item: item["id"])
            ]

        if normalized == (
            "select id, nombre, categoria, precio, stock from productos "
            "where id = %s;"
        ):
            product = self._find(int(params[0]))
            if product is None:
                return []
            return [
                (
                    product["id"],
                    product["nombre"],
                    product["categoria"],
                    product["precio"],
                    product["stock"],
                )
            ]

        if normalized.startswith(
            "insert into productos (nombre, categoria, precio, stock)"
        ):
            nombre, categoria, precio, stock = params
            product = {
                "id": self.next_id,
                "nombre": nombre,
                "categoria": categoria,
                "precio": float(precio),
                "stock": stock,
            }
            self.next_id += 1
            self.products.append(product)
            return [(product["id"],)]

        if normalized.startswith(
            "update productos set nombre = %s, categoria = %s, precio = %s,"
        ):
            nombre, categoria, precio, stock, producto_id = params
            product = self._find(int(producto_id))
            if product is None:
                return []
            product.update(
                {
                    "nombre": nombre,
                    "categoria": categoria,
                    "precio": float(precio),
                    "stock": stock,
                }
            )
            return [(product["id"],)]

        if normalized == "delete from productos where id = %s returning id;":
            producto_id = int(params[0])
            product = self._find(producto_id)
            if product is None:
                return []
            self.products.remove(product)
            return [(producto_id,)]

        raise AssertionError(f"SQL no esperado en las pruebas: {sql}")

    def ping(self) -> None:
        return None

    def _find(self, producto_id: int) -> dict[str, Any] | None:
        return next(
            (product for product in self.products if product["id"] == producto_id),
            None,
        )


@pytest.fixture(autouse=True)
def fake_db(monkeypatch: pytest.MonkeyPatch) -> FakeDatabase:
    database = FakeDatabase()
    monkeypatch.setattr(db, "query", database.query)
    monkeypatch.setattr(db, "ping", database.ping)
    return database


@pytest.fixture
def client() -> Generator[TestClient, None, None]:
    with TestClient(app) as test_client:
        yield test_client
