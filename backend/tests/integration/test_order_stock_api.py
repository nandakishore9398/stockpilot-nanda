from decimal import Decimal

from backend.app.models.product import Product
from backend.app.models.order import Order
from datetime import datetime

from backend.app.models.supplier import Supplier
from backend.app.models.stock_movement import StockMovement

def create_product(db, sku="TST-1001", quantity=20):
    product = Product(
        sku=sku,
        name="Test Product",
        unit_price=Decimal("100.00"),
        quantity=quantity,
        reorder_level=5,
    )
    db.add(product)
    db.commit()
    db.refresh(product)
    return product


def create_order_request(client, headers, product_id, quantity=2):
    return client.post(
        "/orders/",
        headers=headers,
        json={
            "customer_name": "Test Customer",
            "items": [
                {
                    "product_id": product_id,
                    "quantity": quantity,
                }
            ],
        },
    )


# ORDER API TESTS

def test_create_order_success(client, db, staff_user, auth_headers):
    product = create_product(db)

    response = create_order_request(
        client,
        auth_headers(staff_user),
        product.id,
    )

    assert response.status_code == 201
    assert response.json()["customer_name"] == "Test Customer"
    assert response.json()["created_by"] == staff_user.id
    assert response.json()["total"] == "200.00"
    assert len(response.json()["items"]) == 1


def test_create_order_insufficient_stock(client, db, staff_user, auth_headers):
    product = create_product(db, quantity=1)

    response = create_order_request(
        client,
        auth_headers(staff_user),
        product.id,
        quantity=5,
    )

    assert response.status_code == 409

    db.refresh(product)
    assert product.quantity == 1

    assert db.query(Order).count() == 0


def test_create_order_missing_product(client, staff_user, auth_headers):
    response = create_order_request(
        client,
        auth_headers(staff_user),
        99999,
    )

    assert response.status_code == 404


def test_list_orders_requires_authentication(client):
    response = client.get("/orders/")

    assert response.status_code == 401


def test_staff_can_list_own_orders_only(
    client,
    db,
    staff_user,
    auth_headers,
):
    other_user = type(staff_user)(
        name="Other Staff",
        email="other@test.stockpilot",
        password_hash="unused",
        role="staff",
    )
    db.add(other_user)
    db.commit()
    db.refresh(other_user)

    product = create_product(db)

    create_order_request(
        client,
        auth_headers(staff_user),
        product.id,
    )

    create_order_request(
        client,
        auth_headers(other_user),
        product.id,
    )

    response = client.get(
        "/orders/",
        headers=auth_headers(staff_user),
    )

    assert response.status_code == 200
    assert len(response.json()) == 1
    assert response.json()[0]["created_by"] == staff_user.id


def test_staff_cannot_access_another_users_order(
    client,
    db,
    staff_user,
    auth_headers,
):
    other_user = type(staff_user)(
        name="Other Staff",
        email="other@test.stockpilot",
        password_hash="unused",
        role="staff",
    )
    db.add(other_user)
    db.commit()
    db.refresh(other_user)

    product = create_product(db)

    order_response = create_order_request(
        client,
        auth_headers(other_user),
        product.id,
    )

    order_id = order_response.json()["id"]

    response = client.get(
        f"/orders/{order_id}",
        headers=auth_headers(staff_user),
    )

    assert response.status_code == 403


def test_admin_can_access_another_users_order(
    client,
    db,
    staff_user,
    admin_user,
    auth_headers,
):
    product = create_product(db)

    order_response = create_order_request(
        client,
        auth_headers(staff_user),
        product.id,
    )

    order_id = order_response.json()["id"]

    response = client.get(
        f"/orders/{order_id}",
        headers=auth_headers(admin_user),
    )

    assert response.status_code == 200


def test_staff_can_update_own_order(
    client,
    db,
    staff_user,
    auth_headers,
):
    product = create_product(db)

    order_response = create_order_request(
        client,
        auth_headers(staff_user),
        product.id,
    )

    order_id = order_response.json()["id"]

    response = client.patch(
        f"/orders/{order_id}",
        headers=auth_headers(staff_user),
        json={"customer_name": "Updated Customer"},
    )

    assert response.status_code == 200
    assert response.json()["customer_name"] == "Updated Customer"


def test_staff_cannot_delete_another_users_order(
    client,
    db,
    staff_user,
    auth_headers,
):
    other_user = type(staff_user)(
        name="Other Staff",
        email="other@test.stockpilot",
        password_hash="unused",
        role="staff",
    )
    db.add(other_user)
    db.commit()
    db.refresh(other_user)

    product = create_product(db)

    order_response = create_order_request(
        client,
        auth_headers(other_user),
        product.id,
    )

    order_id = order_response.json()["id"]

    response = client.delete(
        f"/orders/{order_id}",
        headers=auth_headers(staff_user),
    )

    assert response.status_code == 403


# STOCK API TESTS

def test_staff_can_delete_own_order(
    client,
    db,
    staff_user,
    auth_headers,
):
    product = create_product(db, quantity=20)

    order_response = create_order_request(
        client,
        auth_headers(staff_user),
        product.id,
        quantity=2,
    )
    assert order_response.status_code == 201

    order_id = order_response.json()["id"]

    response = client.delete(
        f"/orders/{order_id}",
        headers=auth_headers(staff_user),
    )

    assert response.status_code == 204
    assert db.query(Order).filter(Order.id == order_id).first() is None

    db.refresh(product)
    assert product.quantity == 20


def test_admin_can_delete_another_users_order(
    client,
    db,
    staff_user,
    admin_user,
    auth_headers,
):
    product = create_product(db, quantity=20)

    order_response = create_order_request(
        client,
        auth_headers(staff_user),
        product.id,
        quantity=2,
    )
    assert order_response.status_code == 201

    order_id = order_response.json()["id"]

    response = client.delete(
        f"/orders/{order_id}",
        headers=auth_headers(admin_user),
    )

    assert response.status_code == 204
    assert db.query(Order).filter(Order.id == order_id).first() is None

    db.refresh(product)
    assert product.quantity == 20


def test_delete_missing_order_returns_404(
    client,
    staff_user,
    auth_headers,
):
    response = client.delete(
        "/orders/99999",
        headers=auth_headers(staff_user),
    )

    assert response.status_code == 404


def test_delete_order_records_stock_movement(
    client,
    db,
    staff_user,
    auth_headers,
):
    from backend.app.models.stock_movement import StockMovement

    product = create_product(db, quantity=20)

    order_response = create_order_request(
        client,
        auth_headers(staff_user),
        product.id,
        quantity=3,
    )
    assert order_response.status_code == 201

    order_id = order_response.json()["id"]

    response = client.delete(
        f"/orders/{order_id}",
        headers=auth_headers(staff_user),
    )

    assert response.status_code == 204

    movements = (
        db.query(StockMovement)
        .filter(
            StockMovement.product_id == product.id,
            StockMovement.reason == (
                f"Order #{order_id} inventory reconciliation"
            ),
        )
        .all()
    )

    assert len(movements) == 2
    assert any(
        movement.movement_type == "OUT"
        and movement.quantity_change == -3
        for movement in movements
    )
    assert any(
        movement.movement_type == "IN"
        and movement.quantity_change == 3
        for movement in movements
    )


def test_delete_order_restores_stock_for_multiple_products(
    client,
    db,
    staff_user,
    auth_headers,
):
    product_one = create_product(
        db,
        sku="DELETE-1001",
        quantity=20,
    )
    product_two = create_product(
        db,
        sku="DELETE-1002",
        quantity=15,
    )

    response = client.post(
        "/orders/",
        headers=auth_headers(staff_user),
        json={
            "customer_name": "Multiple Product Customer",
            "items": [
                {"product_id": product_one.id, "quantity": 3},
                {"product_id": product_two.id, "quantity": 4},
            ],
        },
    )

    assert response.status_code == 201

    order_id = response.json()["id"]

    deleted = client.delete(
        f"/orders/{order_id}",
        headers=auth_headers(staff_user),
    )

    assert deleted.status_code == 204

    db.refresh(product_one)
    db.refresh(product_two)

    assert product_one.quantity == 20
    assert product_two.quantity == 15


def test_stock_in_success(client, db, staff_user, auth_headers):
    product = create_product(db, quantity=10)

    response = client.post(
        "/stock/in",
        headers=auth_headers(staff_user),
        json={
            "product_id": product.id,
            "quantity": 5,
            "reason": "New stock received",
        },
    )

    assert response.status_code == 201
    assert response.json()["movement_type"] == "IN"
    assert response.json()["quantity_change"] == 5

    db.refresh(product)
    assert product.quantity == 15


def test_stock_out_success(client, db, staff_user, auth_headers):
    product = create_product(db, quantity=10)

    response = client.post(
        "/stock/out",
        headers=auth_headers(staff_user),
        json={
            "product_id": product.id,
            "quantity": 3,
            "reason": "Stock issued",
        },
    )

    assert response.status_code == 201
    assert response.json()["movement_type"] == "OUT"
    assert response.json()["quantity_change"] == -3

    db.refresh(product)
    assert product.quantity == 7


def test_stock_out_insufficient_quantity(
    client,
    db,
    staff_user,
    auth_headers,
):
    product = create_product(db, quantity=2)

    response = client.post(
        "/stock/out",
        headers=auth_headers(staff_user),
        json={
            "product_id": product.id,
            "quantity": 5,
            "reason": "Stock issued",
        },
    )

    assert response.status_code == 400

    db.refresh(product)
    assert product.quantity == 2


def test_stock_in_missing_product(client, staff_user, auth_headers):
    response = client.post(
        "/stock/in",
        headers=auth_headers(staff_user),
        json={
            "product_id": 99999,
            "quantity": 5,
            "reason": "New stock",
        },
    )

    assert response.status_code == 404


def test_stock_movement_list(client, db, staff_user, auth_headers):
    product = create_product(db)

    client.post(
        "/stock/in",
        headers=auth_headers(staff_user),
        json={
            "product_id": product.id,
            "quantity": 5,
            "reason": "New stock",
        },
    )

    response = client.get(
        "/stock-movements",
        headers=auth_headers(staff_user),
    )

    assert response.status_code == 200
    assert len(response.json()) == 1


def test_stock_movement_requires_authentication(client):
    response = client.get("/stock-movements")

    assert response.status_code == 401


# STOCK MOVEMENT FILTER AND SEARCH TESTS

def create_stock_supplier(db, name="Northstar Supplies"):
    supplier = Supplier(
        name=name,
        phone="9876543210",
        email=f"{name.lower().replace(' ', '')}@example.com",
        address="Hyderabad",
    )
    db.add(supplier)
    db.commit()
    db.refresh(supplier)
    return supplier


def create_stock_in(
    client,
    headers,
    product_id,
    supplier_id=None,
    reason="Test stock receipt",
    notes=None,
):
    return client.post(
        "/stock/in",
        headers=headers,
        json={
            "product_id": product_id,
            "quantity": 2,
            "reason": reason,
            "supplier_id": supplier_id,
            "notes": notes,
        },
    )


def create_stock_out(
    client,
    headers,
    product_id,
    supplier_id=None,
    reason="Test stock dispatch",
    notes=None,
):
    return client.post(
        "/stock/out",
        headers=headers,
        json={
            "product_id": product_id,
            "quantity": 1,
            "reason": reason,
            "supplier_id": supplier_id,
            "notes": notes,
        },
    )


def test_stock_movement_search_by_reason(
    client,
    db,
    admin_user,
    auth_headers,
):
    headers = auth_headers(admin_user)
    product = create_product(db)

    created = create_stock_in(
        client,
        headers,
        product.id,
        reason="Special electronics delivery",
    )
    assert created.status_code == 201

    response = client.get(
        "/stock-movements",
        params={"search": "electronics delivery"},
        headers=headers,
    )

    assert response.status_code == 200
    assert len(response.json()) == 1
    assert response.json()[0]["reason"] == "Special electronics delivery"


def test_stock_movement_search_by_notes(
    client,
    db,
    admin_user,
    auth_headers,
):
    headers = auth_headers(admin_user)
    product = create_product(db)

    created = create_stock_in(
        client,
        headers,
        product.id,
        notes="Priority warehouse shipment",
    )
    assert created.status_code == 201

    response = client.get(
        "/stock-movements",
        params={"search": "warehouse shipment"},
        headers=headers,
    )

    assert response.status_code == 200
    assert len(response.json()) == 1


def test_stock_movement_search_by_supplier_name(
    client,
    db,
    admin_user,
    auth_headers,
):
    headers = auth_headers(admin_user)
    product = create_product(db)
    supplier = create_stock_supplier(db)

    created = create_stock_in(
        client,
        headers,
        product.id,
        supplier_id=supplier.id,
    )
    assert created.status_code == 201

    response = client.get(
        "/stock-movements",
        params={"search": "Northstar Supplies"},
        headers=headers,
    )

    assert response.status_code == 200
    assert len(response.json()) == 1


def test_stock_movement_type_filter(
    client,
    db,
    admin_user,
    auth_headers,
):
    headers = auth_headers(admin_user)
    product = create_product(db)

    stock_in_response = create_stock_in(
        client,
        headers,
        product.id,
        reason="Incoming shipment",
    )
    stock_out_response = create_stock_out(
        client,
        headers,
        product.id,
        reason="Outgoing shipment",
    )

    assert stock_in_response.status_code == 201
    assert stock_out_response.status_code == 201

    response = client.get(
        "/stock-movements",
        params={"movement_type": "IN"},
        headers=headers,
    )

    assert response.status_code == 200
    assert len(response.json()) == 1
    assert response.json()[0]["movement_type"] == "IN"


def test_stock_movement_product_filter(
    client,
    db,
    admin_user,
    auth_headers,
):
    headers = auth_headers(admin_user)
    first_product = create_product(db, sku="FILTER-1001")
    second_product = create_product(db, sku="FILTER-1002")

    create_stock_in(client, headers, first_product.id)
    create_stock_in(client, headers, second_product.id)

    response = client.get(
        "/stock-movements",
        params={"product_id": first_product.id},
        headers=headers,
    )

    assert response.status_code == 200
    assert len(response.json()) == 1
    assert response.json()[0]["product_id"] == first_product.id


def test_stock_movement_supplier_filter(
    client,
    db,
    admin_user,
    auth_headers,
):
    headers = auth_headers(admin_user)
    product = create_product(db)

    first_supplier = create_stock_supplier(db, "Supplier One")
    second_supplier = create_stock_supplier(db, "Supplier Two")

    create_stock_in(
        client,
        headers,
        product.id,
        supplier_id=first_supplier.id,
    )
    create_stock_in(
        client,
        headers,
        product.id,
        supplier_id=second_supplier.id,
    )

    response = client.get(
        "/stock-movements",
        params={"supplier_id": first_supplier.id},
        headers=headers,
    )

    assert response.status_code == 200
    assert len(response.json()) == 1
    assert response.json()[0]["supplier_id"] == first_supplier.id


def test_stock_movement_date_range_filter(
    client,
    db,
    admin_user,
    auth_headers,
):
    headers = auth_headers(admin_user)
    product = create_product(db)

    first = create_stock_in(
        client,
        headers,
        product.id,
        reason="Movement before date range",
    )
    second = create_stock_in(
        client,
        headers,
        product.id,
        reason="Movement inside date range",
    )
    third = create_stock_in(
        client,
        headers,
        product.id,
        reason="Movement after date range",
    )

    assert first.status_code == 201
    assert second.status_code == 201
    assert third.status_code == 201

    first_id = first.json()["id"]
    second_id = second.json()["id"]
    third_id = third.json()["id"]

    db.query(StockMovement).filter(
        StockMovement.id == first_id
    ).update(
        {"created_at": datetime(2026, 12, 29, 10, 0, 0)}
    )

    db.query(StockMovement).filter(
        StockMovement.id == second_id
    ).update(
        {"created_at": datetime(2026, 12, 30, 23, 59, 59)}
    )

    db.query(StockMovement).filter(
        StockMovement.id == third_id
    ).update(
        {"created_at": datetime(2026, 12, 31, 10, 0, 0)}
    )

    db.commit()

    response = client.get(
        "/stock-movements",
        params={
            "date_from": "2026-12-30",
            "date_to": "2026-12-30",
        },
        headers=headers,
    )

    assert response.status_code == 200

    results = response.json()
    assert len(results) == 1
    assert results[0]["id"] == second_id


def test_stock_movement_combined_filters(
    client,
    db,
    admin_user,
    auth_headers,
):
    headers = auth_headers(admin_user)
    product = create_product(db)
    supplier = create_stock_supplier(db)

    matching = create_stock_in(
        client,
        headers,
        product.id,
        supplier_id=supplier.id,
        reason="Matching electronics receipt",
    )

    create_stock_out(
        client,
        headers,
        product.id,
        supplier_id=supplier.id,
        reason="Different movement type",
    )

    create_stock_in(
        client,
        headers,
        product.id,
        reason="Missing supplier",
    )

    assert matching.status_code == 201

    response = client.get(
        "/stock-movements",
        params={
            "search": "electronics receipt",
            "movement_type": "IN",
            "product_id": product.id,
            "supplier_id": supplier.id,
        },
        headers=headers,
    )

    assert response.status_code == 200
    assert len(response.json()) == 1
    assert response.json()[0]["id"] == matching.json()["id"]


def test_stock_movement_pagination(
    client,
    db,
    admin_user,
    auth_headers,
):
    headers = auth_headers(admin_user)
    product = create_product(db)

    for index in range(3):
        response = create_stock_in(
            client,
            headers,
            product.id,
            reason=f"Pagination movement {index}",
        )
        assert response.status_code == 201

    first_page = client.get(
        "/stock-movements",
        params={"limit": 2, "skip": 0},
        headers=headers,
    )

    second_page = client.get(
        "/stock-movements",
        params={"limit": 2, "skip": 2},
        headers=headers,
    )

    assert first_page.status_code == 200
    assert second_page.status_code == 200

    assert len(first_page.json()) == 2
    assert len(second_page.json()) == 1

    first_page_ids = {
        movement["id"] for movement in first_page.json()
    }
    second_page_ids = {
        movement["id"] for movement in second_page.json()
    }

    assert first_page_ids.isdisjoint(second_page_ids)


def test_stock_movement_staff_and_admin_can_list(
    client,
    db,
    admin_user,
    staff_user,
    auth_headers,
):
    product = create_product(db)
    admin_headers = auth_headers(admin_user)
    staff_headers = auth_headers(staff_user)

    created = create_stock_in(
        client,
        admin_headers,
        product.id,
    )
    assert created.status_code == 201

    admin_response = client.get(
        "/stock-movements",
        headers=admin_headers,
    )
    staff_response = client.get(
        "/stock-movements",
        headers=staff_headers,
    )

    assert admin_response.status_code == 200
    assert staff_response.status_code == 200
    assert len(admin_response.json()) == 1
    assert len(staff_response.json()) == 1


def test_stock_movement_list_requires_authentication(client):
    response = client.get("/stock-movements")

    assert response.status_code == 401


def test_stock_movement_rejects_invalid_date_range(
    client,
    admin_user,
    auth_headers,
):
    response = client.get(
        "/stock-movements",
        params={
            "date_from": "2026-12-31",
            "date_to": "2026-12-30",
        },
        headers=auth_headers(admin_user),
    )

    assert response.status_code == 422