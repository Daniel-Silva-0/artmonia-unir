import pytest
from pydantic import ValidationError

from app.main import ProductoIn


def valid_product() -> dict[str, object]:
    return {
        "nombre": "Producto artesanal",
        "categoria": "Decoración",
        "precio": 0,
        "stock": 0,
    }


def test_producto_input_accepts_valid_values_and_zero_boundaries() -> None:
    producto = ProductoIn.model_validate(valid_product())

    assert producto.nombre == "Producto artesanal"
    assert producto.precio == 0
    assert producto.stock == 0


@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("nombre", ""),
        ("categoria", ""),
        ("precio", -1),
        ("stock", -1),
        ("nombre", "n" * 151),
        ("categoria", "c" * 101),
    ],
)
def test_producto_input_rejects_invalid_values(
    field: str,
    value: object,
) -> None:
    payload = valid_product()
    payload[field] = value

    with pytest.raises(ValidationError):
        ProductoIn.model_validate(payload)


def test_producto_input_accepts_maximum_name_and_category_lengths() -> None:
    payload = {
        **valid_product(),
        "nombre": "n" * 150,
        "categoria": "c" * 100,
    }

    producto = ProductoIn.model_validate(payload)

    assert len(producto.nombre) == 150
    assert len(producto.categoria) == 100
