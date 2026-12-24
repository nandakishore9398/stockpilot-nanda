import pytest

from fastapi.testclient import TestClient
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker
from sqlalchemy.engine import make_url

from backend.app.main import app
from backend.app.db.dependencies import get_db
from backend.app.models.base import Base

# Import every model so all tables are registered in Base.metadata.
from backend.app.models.user import User
from backend.app.models.login_otp import LoginOTP
from backend.app.models.product import Product
from backend.app.models.supplier import Supplier
from backend.app.models.stock_movement import StockMovement
from backend.app.models.order import Order
from backend.app.models.order_item import OrderItem

from backend.app.core.config import settings
from backend.app.core.security import hash_password, create_access_token


TEST_DATABASE_NAME = "stockpilot_p4_t23_test"

test_url = make_url(settings.DATABASE_URL).set(
    database=TEST_DATABASE_NAME
)

if test_url.database != TEST_DATABASE_NAME:
    raise RuntimeError("Refusing to run tests against a non-test database.")

test_engine = create_engine(
    test_url,
    pool_pre_ping=True,
)

TestSessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=test_engine,
)


@pytest.fixture(scope="session", autouse=True)
def verify_test_database():
    with test_engine.connect() as connection:
        database_name = connection.execute(
            text("SELECT current_database()")
        ).scalar_one()

    if database_name != TEST_DATABASE_NAME:
        raise RuntimeError(
            f"Unsafe test database: connected to {database_name}"
        )

    yield
    test_engine.dispose()


@pytest.fixture(autouse=True)
def clean_test_database(verify_test_database):
    tables = ", ".join(
        f'"{table.name}"'
        for table in reversed(Base.metadata.sorted_tables)
    )

    if tables:
        with test_engine.begin() as connection:
            connection.execute(
                text(f"TRUNCATE TABLE {tables} RESTART IDENTITY CASCADE")
            )


@pytest.fixture
def db():
    session = TestSessionLocal()
    try:
        yield session
    finally:
        session.close()


@pytest.fixture
def client():
    def override_get_db():
        session = TestSessionLocal()
        try:
            yield session
        finally:
            session.close()

    app.dependency_overrides[get_db] = override_get_db

    with TestClient(app) as test_client:
        yield test_client

    app.dependency_overrides.pop(get_db, None)


@pytest.fixture
def staff_user(db):
    user = User(
        name="Test Staff",
        email="staff@test.stockpilot",
        password_hash=hash_password("StaffPass123!"),
        role="staff",
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


@pytest.fixture
def admin_user(db):
    user = User(
        name="Test Admin",
        email="admin@test.stockpilot",
        password_hash=hash_password("AdminPass123!"),
        role="admin",
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


@pytest.fixture
def auth_headers():
    def make_headers(user):
        token = create_access_token(user.id)
        return {"Authorization": f"Bearer {token}"}

    return make_headers
