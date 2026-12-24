
import threading
from concurrent.futures import ThreadPoolExecutor
from decimal import Decimal

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, text, select, func
from sqlalchemy.engine import make_url
from sqlalchemy.orm import sessionmaker

from backend.app.core.config import settings
from backend.app.db.dependencies import get_db
from backend.app.core.dependencies import get_current_user
from backend.app.main import app
from backend.app.models import Base, User, Product, Order, OrderItem, StockMovement
from backend.app.schemas.order import OrderCreate, OrderItemCreate
from backend.app.services import order as order_service
from backend.app.crud import stock as stock_crud


# --------------------------------------------------
# TEST DATABASE CONFIGURATION
# --------------------------------------------------

TEST_DATABASE_URL = make_url(settings.DATABASE_URL).set(
    database="stockpilot_p4_t23_test"
)

test_engine = create_engine(
    TEST_DATABASE_URL,
    pool_size=5,
    max_overflow=5,
)

TestSessionLocal = sessionmaker(
    bind=test_engine,
    autoflush=False,
    autocommit=False,
)


# --------------------------------------------------
# FIXTURES
# --------------------------------------------------

@pytest.fixture(autouse=True)
def clean_database():
    """Clear only the isolated P4-T23 test database."""

    table_names = [
        table.name
        for table in reversed(Base.metadata.sorted_tables)
    ]

    quoted_names = ", ".join(
        f'"{name}"' for name in table_names
    )

    with test_engine.begin() as connection:
        connection.exec_driver_sql(
            f"TRUNCATE TABLE {quoted_names} "
            "RESTART IDENTITY CASCADE"
        )

    yield


@pytest.fixture
def db():
    session = TestSessionLocal()

    try:
        yield session
    finally:
        session.rollback()
        session.close()


@pytest.fixture
def test_user(db):
    user = User(
        name="P4 T23 Test User",
        email="p4t23-test@example.com",
        password_hash="test-password-hash",
        role="staff",
    )

    db.add(user)
    db.commit()
    db.refresh(user)

    return user


@pytest.fixture
def test_product(db):
    product = Product(
        sku="TST-1001",
        name="Test Product",
        unit_price=Decimal("100.00"),
        quantity=10,
        reorder_level=2,
    )

    db.add(product)
    db.commit()
    db.refresh(product)

    return product


@pytest.fixture
def client(test_user):
    def override_get_db():
        session = TestSessionLocal()
        try:
            yield session
        finally:
            session.close()

    def override_current_user():
        return test_user

    app.dependency_overrides[get_db] = override_get_db
    app.dependency_overrides[get_current_user] = override_current_user

    with TestClient(app) as test_client:
        yield test_client

    app.dependency_overrides.clear()


# --------------------------------------------------
# TEST 1: SUCCESSFUL ORDER
# --------------------------------------------------

def test_create_order_success(db, test_user, test_product):

    order_data = OrderCreate(
        customer_name="Test Customer",
        items=[
            OrderItemCreate(
                product_id=test_product.id,
                quantity=3,
            )
        ],
    )

    result = order_service.create_order(
        db,
        order_data,
        test_user,
    )

    assert result.id is not None
    assert result.total == Decimal("300.00")
    assert len(result.items) == 1

    db.refresh(test_product)

    assert test_product.quantity == 7

    movement = db.scalar(
        select(StockMovement).where(
            StockMovement.product_id == test_product.id
        )
    )

    assert movement is not None
    assert movement.movement_type == "OUT"
    assert movement.quantity_change == -3


# --------------------------------------------------
# TEST 2: INSUFFICIENT STOCK
# --------------------------------------------------

def test_insufficient_stock_rolls_back_order(
    db,
    test_user,
    test_product,
):

    order_data = OrderCreate(
        customer_name="Insufficient Stock Customer",
        items=[
            OrderItemCreate(
                product_id=test_product.id,
                quantity=20,
            )
        ],
    )

    with pytest.raises(order_service.InsufficientStockError):
        order_service.create_order(
            db,
            order_data,
            test_user,
        )

    db.refresh(test_product)

    assert test_product.quantity == 10

    assert db.scalar(
        select(func.count(Order.id))
    ) == 0


# --------------------------------------------------
# TEST 3: MISSING PRODUCT
# --------------------------------------------------

def test_missing_product_returns_not_found(
    db,
    test_user,
):

    order_data = OrderCreate(
        customer_name="Missing Product Customer",
        items=[
            OrderItemCreate(
                product_id=999999,
                quantity=1,
            )
        ],
    )

    with pytest.raises(LookupError):
        order_service.create_order(
            db,
            order_data,
            test_user,
        )

    assert db.scalar(
        select(func.count(Order.id))
    ) == 0


# --------------------------------------------------
# TEST 4: COMPLETE TRANSACTION ROLLBACK
# --------------------------------------------------

def test_stock_movement_failure_rolls_back_everything(
    db,
    test_user,
    test_product,
    monkeypatch,
):

    def fail_stock_movement(*args, **kwargs):
        raise RuntimeError("Simulated stock movement failure")

    monkeypatch.setattr(
        stock_crud,
        "create_stock_movement",
        fail_stock_movement,
    )

    order_data = OrderCreate(
        customer_name="Rollback Customer",
        items=[
            OrderItemCreate(
                product_id=test_product.id,
                quantity=4,
            )
        ],
    )

    with pytest.raises(
        RuntimeError,
        match="Simulated stock movement failure",
    ):
        order_service.create_order(
            db,
            order_data,
            test_user,
        )

    db.expire_all()

    product = db.get(Product, test_product.id)

    assert product.quantity == 10

    assert db.scalar(
        select(func.count(Order.id))
    ) == 0

    assert db.scalar(
        select(func.count(OrderItem.id))
    ) == 0

    assert db.scalar(
        select(func.count(StockMovement.id))
    ) == 0


# --------------------------------------------------
# TEST 5: CONCURRENT STOCK DEDUCTION
# --------------------------------------------------

def test_concurrent_orders_cannot_oversell(
    test_user,
    test_product,
):

    # Both orders attempt to purchase 4 units.
    # Only 5 units are available.

    with test_engine.begin() as connection:
        connection.execute(
            text("""
                UPDATE products
                SET quantity = 5
                WHERE id = :product_id
            """),
            {"product_id": test_product.id},
        )

    barrier = threading.Barrier(2)

    def place_order():

        session = TestSessionLocal()

        try:
            order_data = OrderCreate(
                customer_name="Concurrent Customer",
                items=[
                    OrderItemCreate(
                        product_id=test_product.id,
                        quantity=4,
                    )
                ],
            )

            barrier.wait(timeout=10)

            order_service.create_order(
                session,
                order_data,
                test_user,
            )

            return "success"

        except order_service.InsufficientStockError:
            return "insufficient_stock"

        finally:
            session.close()

    with ThreadPoolExecutor(max_workers=2) as executor:
        results = list(
            executor.map(
                lambda _: place_order(),
                range(2),
            )
        )

    assert results.count("success") == 1
    assert results.count("insufficient_stock") == 1

    with TestSessionLocal() as session:
        product = session.get(Product, test_product.id)

        assert product.quantity == 1

        assert session.scalar(
            select(func.count(Order.id))
        ) == 1


# --------------------------------------------------
# TEST 6: HTTP 409 FOR INSUFFICIENT STOCK
# --------------------------------------------------

def test_order_api_returns_409_for_insufficient_stock(
    client,
    test_product,
):

    response = client.post(
        "/orders/",
        json={
            "customer_name": "API Test Customer",
            "items": [
                {
                    "product_id": test_product.id,
                    "quantity": 100,
                }
            ],
        },
    )

    assert response.status_code == 409
