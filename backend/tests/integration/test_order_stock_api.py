from decimal import Decimal

from backend.app.models.product import Product
from backend.app.models.order import Order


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
