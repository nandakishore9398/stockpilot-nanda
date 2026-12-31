import pytest

from backend.app.core.product_cache import (
    product_detail_cache,
    low_stock_report_cache,
)


@pytest.fixture(autouse=True)
def clear_caches():
    product_detail_cache.clear()
    low_stock_report_cache.clear()
    yield
    product_detail_cache.clear()
    low_stock_report_cache.clear()


def supplier_payload():
    return {
        "name": "Test Supplier",
        "phone": "9876543210",
        "email": "supplier@test.com",
        "address": "Hyderabad",
    }


def product_payload(sku="API-1001", supplier_id=None):
    return {
        "sku": sku,
        "name": "API Test Product",
        "unit_price": "250.00",
        "quantity": 20,
        "reorder_level": 5,
        "supplier_id": supplier_id,
    }


def create_supplier(client, headers):
    return client.post(
        "/suppliers/",
        json=supplier_payload(),
        headers=headers,
    )


def create_product(client, headers, payload=None):
    return client.post(
        "/products/",
        json=payload or product_payload(),
        headers=headers,
    )


# SUPPLIER API TESTS

def test_create_supplier(client, admin_user, auth_headers):
    response = create_supplier(
        client,
        auth_headers(admin_user),
    )

    assert response.status_code == 201
    assert response.json()["name"] == "Test Supplier"


def test_list_suppliers(client, admin_user, auth_headers):
    headers = auth_headers(admin_user)
    create_supplier(client, headers)

    response = client.get("/suppliers/", headers=headers)

    assert response.status_code == 200
    assert len(response.json()) == 1


def test_get_supplier(client, admin_user, auth_headers):
    headers = auth_headers(admin_user)
    created = create_supplier(client, headers)
    supplier_id = created.json()["id"]

    response = client.get(
        f"/suppliers/{supplier_id}",
        headers=headers,
    )

    assert response.status_code == 200
    assert response.json()["id"] == supplier_id


def test_update_supplier(client, admin_user, auth_headers):
    headers = auth_headers(admin_user)
    created = create_supplier(client, headers)
    supplier_id = created.json()["id"]

    response = client.put(
        f"/suppliers/{supplier_id}",
        json={"name": "Updated Supplier"},
        headers=headers,
    )

    assert response.status_code == 200
    assert response.json()["name"] == "Updated Supplier"


def test_delete_supplier(client, admin_user, auth_headers):
    headers = auth_headers(admin_user)
    created = create_supplier(client, headers)
    supplier_id = created.json()["id"]

    response = client.delete(
        f"/suppliers/{supplier_id}",
        headers=headers,
    )

    assert response.status_code == 204


def test_delete_supplier_linked_to_product_returns_409(
    client,
    admin_user,
    auth_headers,
):
    headers = auth_headers(admin_user)
    supplier = create_supplier(client, headers).json()

    product = create_product(
        client,
        headers,
        product_payload(supplier_id=supplier["id"]),
    )

    assert product.status_code == 201

    response = client.delete(
        f"/suppliers/{supplier['id']}",
        headers=headers,
    )

    assert response.status_code == 409


def test_get_missing_supplier_returns_404(
    client,
    admin_user,
    auth_headers,
):
    response = client.get(
        "/suppliers/99999",
        headers=auth_headers(admin_user),
    )

    assert response.status_code == 404


# PRODUCT API TESTS

def test_create_product(client, admin_user, auth_headers):
    response = create_product(
        client,
        auth_headers(admin_user),
    )

    assert response.status_code == 201
    assert response.json()["sku"] == "API-1001"
    assert response.json()["quantity"] == 20


def test_duplicate_product_sku_returns_409(
    client,
    admin_user,
    auth_headers,
):
    headers = auth_headers(admin_user)

    first = create_product(client, headers)
    second = create_product(client, headers)

    assert first.status_code == 201
    assert second.status_code == 409


def test_invalid_product_payload_returns_422(
    client,
    admin_user,
    auth_headers,
):
    payload = product_payload()
    payload["unit_price"] = "0"

    response = create_product(
        client,
        auth_headers(admin_user),
        payload,
    )

    assert response.status_code == 422


def test_create_product_with_missing_supplier_returns_404(
    client,
    admin_user,
    auth_headers,
):
    response = create_product(
        client,
        auth_headers(admin_user),
        product_payload(supplier_id=99999),
    )

    assert response.status_code == 404


def test_list_products(client, admin_user, auth_headers):
    headers = auth_headers(admin_user)
    create_product(client, headers)

    response = client.get("/products/", headers=headers)

    assert response.status_code == 200
    assert response.json()["total"] == 1
    assert len(response.json()["items"]) == 1


def test_get_product(client, admin_user, auth_headers):
    headers = auth_headers(admin_user)
    created = create_product(client, headers).json()

    response = client.get(
        f"/products/{created['id']}",
        headers=headers,
    )

    assert response.status_code == 200
    assert response.json()["sku"] == "API-1001"
    assert "ETag" in response.headers


def test_update_product(client, admin_user, auth_headers):
    headers = auth_headers(admin_user)
    created = create_product(client, headers).json()

    payload = product_payload()
    payload["name"] = "Updated API Product"
    payload["quantity"] = 35

    response = client.put(
        f"/products/{created['id']}",
        json=payload,
        headers=headers,
    )

    assert response.status_code == 200
    assert response.json()["name"] == "Updated API Product"
    assert response.json()["quantity"] == 35


def test_delete_product(client, admin_user, auth_headers):
    headers = auth_headers(admin_user)
    created = create_product(client, headers).json()

    response = client.delete(
        f"/products/{created['id']}",
        headers=headers,
    )

    assert response.status_code == 204


def test_get_missing_product_returns_404(
    client,
    admin_user,
    auth_headers,
):
    response = client.get(
        "/products/99999",
        headers=auth_headers(admin_user),
    )

    assert response.status_code == 404



def test_staff_can_read_but_cannot_manage_products(
    client,
    admin_user,
    staff_user,
    auth_headers,
):
    admin_headers = auth_headers(admin_user)
    staff_headers = auth_headers(staff_user)

    # Admin creates a product.
    created = create_product(client, admin_headers)
    assert created.status_code == 201
    product_id = created.json()["id"]

    # Staff can read products.
    response = client.get("/products/", headers=staff_headers)
    assert response.status_code == 200

    response = client.get(
        f"/products/{product_id}",
        headers=staff_headers,
    )
    assert response.status_code == 200

    # Staff cannot create products.
    response = client.post(
        "/products/",
        json=product_payload(sku="STAFF-1001"),
        headers=staff_headers,
    )
    assert response.status_code == 403

    # Staff cannot update products.
    response = client.put(
        f"/products/{product_id}",
        json={"name": "Staff Updated Product"},
        headers=staff_headers,
    )
    assert response.status_code == 403

    # Staff cannot delete products.
    response = client.delete(
        f"/products/{product_id}",
        headers=staff_headers,
    )
    assert response.status_code == 403


def test_staff_can_read_but_cannot_manage_suppliers(
    client,
    admin_user,
    staff_user,
    auth_headers,
):
    admin_headers = auth_headers(admin_user)
    staff_headers = auth_headers(staff_user)

    # Admin creates a supplier.
    created = create_supplier(client, admin_headers)
    assert created.status_code == 201
    supplier_id = created.json()["id"]

    # Staff can read suppliers.
    response = client.get("/suppliers/", headers=staff_headers)
    assert response.status_code == 200

    response = client.get(
        f"/suppliers/{supplier_id}",
        headers=staff_headers,
    )
    assert response.status_code == 200

    # Staff cannot create suppliers.
    response = client.post(
        "/suppliers/",
        json=supplier_payload(),
        headers=staff_headers,
    )
    assert response.status_code == 403

    # Staff cannot update suppliers.
    response = client.put(
        f"/suppliers/{supplier_id}",
        json={"name": "Staff Updated Supplier"},
        headers=staff_headers,
    )
    assert response.status_code == 403

    # Staff cannot delete suppliers.
    response = client.delete(
        f"/suppliers/{supplier_id}",
        headers=staff_headers,
    )
    assert response.status_code == 403



# PRODUCT CACHE INVALIDATION

def test_product_update_invalidates_detail_cache(
    client,
    admin_user,
    auth_headers,
):
    headers = auth_headers(admin_user)
    created = create_product(client, headers).json()
    product_id = created["id"]

    first = client.get(
        f"/products/{product_id}",
        headers=headers,
    )

    assert first.status_code == 200
    old_etag = first.headers["ETag"]

    payload = product_payload()
    payload["name"] = "Changed After Cache"
    payload["quantity"] = 40

    updated = client.put(
        f"/products/{product_id}",
        json=payload,
        headers=headers,
    )

    assert updated.status_code == 200

    second = client.get(
        f"/products/{product_id}",
        headers=headers,
    )

    assert second.status_code == 200
    assert second.json()["name"] == "Changed After Cache"
    assert second.headers["ETag"] != old_etag


def test_product_creation_invalidates_low_stock_cache(
    client,
    admin_user,
    auth_headers,
):
    headers = auth_headers(admin_user)

    initial = client.get(
        "/products/low-stock",
        headers=headers,
    )

    assert initial.status_code == 200

    created = create_product(
        client,
        headers,
        {
            **product_payload(),
            "sku": "LOW-1001",
            "quantity": 1,
            "reorder_level": 5,
        },
    )

    assert created.status_code == 201

    updated_report = client.get(
        "/products/low-stock",
        headers=headers,
    )

    assert updated_report.status_code == 200

    product_ids = [
        item["id"] for item in updated_report.json()["items"]
    ]

    assert created.json()["id"] in product_ids

# SUPPLIER SEARCH AND ACCESS TESTS

def create_supplier_with_data(client, headers, **overrides):
    payload = {
        "name": "Northstar Electronics",
        "phone": "9876543210",
        "email": "northstar@example.com",
        "address": "Hyderabad",
    }
    payload.update(overrides)

    return client.post(
        "/suppliers/",
        json=payload,
        headers=headers,
    )


@pytest.mark.parametrize(
    "search_term, expected_field",
    [
        ("Northstar", "name"),
        ("northstar@example.com", "email"),
        ("9876543210", "phone"),
    ],
)
def test_supplier_search_by_name_email_and_phone(
    client,
    admin_user,
    auth_headers,
    search_term,
    expected_field,
):
    headers = auth_headers(admin_user)

    created = create_supplier_with_data(client, headers)
    assert created.status_code == 201

    response = client.get(
        "/suppliers/",
        params={"search": search_term},
        headers=headers,
    )

    assert response.status_code == 200
    assert len(response.json()) == 1
    assert response.json()[0][expected_field] is not None


def test_supplier_search_is_case_insensitive(
    client,
    admin_user,
    auth_headers,
):
    headers = auth_headers(admin_user)

    create_supplier_with_data(client, headers)

    response = client.get(
        "/suppliers/",
        params={"search": "NORTHSTAR"},
        headers=headers,
    )

    assert response.status_code == 200
    assert len(response.json()) == 1


def test_supplier_search_returns_empty_list_when_no_match(
    client,
    admin_user,
    auth_headers,
):
    headers = auth_headers(admin_user)

    create_supplier_with_data(client, headers)

    response = client.get(
        "/suppliers/",
        params={"search": "NoSuchSupplier"},
        headers=headers,
    )

    assert response.status_code == 200
    assert response.json() == []


def test_staff_can_search_suppliers(
    client,
    admin_user,
    staff_user,
    auth_headers,
):
    admin_headers = auth_headers(admin_user)
    staff_headers = auth_headers(staff_user)

    create_supplier_with_data(client, admin_headers)

    response = client.get(
        "/suppliers/",
        params={"search": "Northstar"},
        headers=staff_headers,
    )

    assert response.status_code == 200
    assert len(response.json()) == 1