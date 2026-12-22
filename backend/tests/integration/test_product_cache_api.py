
from decimal import Decimal

from fastapi.testclient import TestClient

from backend.app.main import app
from backend.app.core.dependencies import get_current_user
from backend.app.schemas.product import ProductResponse
from backend.app.services import product as product_service


client = TestClient(app)


def fake_admin():
    return type(
        "FakeAdmin",
        (),
        {"id": 1, "role": "admin"},
    )()


def sample_product():
    return ProductResponse(
        id=101,
        sku="LAP-1001",
        name="Laptop",
        unit_price=Decimal("75000.00"),
        quantity=20,
        reorder_level=5,
        supplier_id=None,
    )


def test_product_detail_returns_200_and_etag(monkeypatch):

    monkeypatch.setattr(
        product_service,
        "get_product_by_id",
        lambda db, product_id: sample_product(),
    )

    app.dependency_overrides[get_current_user] = fake_admin

    try:
        response = client.get("/products/101")

        assert response.status_code == 200
        assert response.json()["id"] == 101
        assert "ETag" in response.headers

    finally:
        app.dependency_overrides.clear()


def test_matching_etag_returns_304(monkeypatch):

    monkeypatch.setattr(
        product_service,
        "get_product_by_id",
        lambda db, product_id: sample_product(),
    )

    app.dependency_overrides[get_current_user] = fake_admin

    try:
        first_response = client.get("/products/101")

        assert first_response.status_code == 200

        etag = first_response.headers["ETag"]

        second_response = client.get(
            "/products/101",
            headers={"If-None-Match": etag},
        )

        assert second_response.status_code == 304
        assert second_response.content == b""
        assert second_response.headers["ETag"] == etag

    finally:
        app.dependency_overrides.clear()


def test_missing_product_returns_404(monkeypatch):

    def missing_product(db, product_id):
        raise LookupError("Product not found")

    monkeypatch.setattr(
        product_service,
        "get_product_by_id",
        missing_product,
    )

    app.dependency_overrides[get_current_user] = fake_admin

    try:
        response = client.get("/products/999999")

        assert response.status_code == 404
        assert response.json()["detail"] == "Product not found"

    finally:
        app.dependency_overrides.clear()
