from datetime import datetime, timedelta, timezone

from backend.app.models.login_otp import LoginOTP


BASE_URL = "/auth"
EMAIL = "auth-test@stockpilot.com"
PASSWORD = "StrongPass123!"


def register(client, email=EMAIL):
    return client.post(
        f"{BASE_URL}/register",
        json={
            "name": "Authentication Test",
            "email": email,
            "password": PASSWORD,
        },
    )


def login(client, email=EMAIL, password=PASSWORD):
    return client.post(
        f"{BASE_URL}/login",
        data={
            "username": email,
            "password": password,
        },
    )


def verify_otp_request(client, otp, email=EMAIL):
    return client.post(
        f"{BASE_URL}/verify-otp",
        data={
            "username": email,
            "password": otp,
        },
    )


def test_register_user_success(client):
    response = register(client)

    assert response.status_code == 201
    assert response.json()["email"] == EMAIL
    assert response.json()["role"] == "staff"
    assert "password_hash" not in response.json()


def test_register_duplicate_email_returns_409(client):
    first = register(client)
    second = register(client)

    assert first.status_code == 201
    assert second.status_code == 409


def test_login_invalid_password_returns_401(client):
    register(client)

    response = login(
        client,
        password="WrongPassword123!",
    )

    assert response.status_code == 401


def test_login_returns_otp_challenge(client, monkeypatch):
    register(client)

    captured = {}

    def fake_send_mock_sms(recipient, otp):
        captured["recipient"] = recipient
        captured["otp"] = otp

    monkeypatch.setattr(
        "backend.app.services.auth.send_mock_sms",
        fake_send_mock_sms,
    )

    response = login(client)

    assert response.status_code == 200
    assert response.json()["otp_required"] is True
    assert captured["recipient"] == EMAIL
    assert len(captured["otp"]) == 6
    assert captured["otp"].isdigit()


def test_valid_otp_returns_access_token(client, monkeypatch):
    register(client)

    captured = {}

    monkeypatch.setattr(
        "backend.app.services.auth.send_mock_sms",
        lambda recipient, otp: captured.update(otp=otp),
    )

    login_response = login(client)
    assert login_response.status_code == 200

    response = verify_otp_request(client, captured["otp"])

    assert response.status_code == 200
    assert response.json()["token_type"] == "bearer"
    assert response.json()["access_token"]


def test_otp_can_only_be_used_once(client, monkeypatch):
    register(client)

    captured = {}

    monkeypatch.setattr(
        "backend.app.services.auth.send_mock_sms",
        lambda recipient, otp: captured.update(otp=otp),
    )

    login(client)

    first = verify_otp_request(client, captured["otp"])
    second = verify_otp_request(client, captured["otp"])

    assert first.status_code == 200
    assert second.status_code == 401


def test_wrong_otp_is_rejected(client, monkeypatch):
    register(client)

    monkeypatch.setattr(
        "backend.app.services.auth.send_mock_sms",
        lambda recipient, otp: None,
    )

    login(client)

    response = verify_otp_request(client, "000000")

    assert response.status_code == 401


def test_otp_expires(client, db, monkeypatch):
    register(client)

    monkeypatch.setattr(
        "backend.app.services.auth.send_mock_sms",
        lambda recipient, otp: None,
    )

    login(client)

    otp_record = (
        db.query(LoginOTP)
        .order_by(LoginOTP.id.desc())
        .first()
    )

    assert otp_record is not None

    otp_record.expires_at = (
        datetime.now(timezone.utc) - timedelta(minutes=1)
    )
    db.commit()

    response = verify_otp_request(client, "123456")

    assert response.status_code == 401


def test_otp_maximum_attempts(client, db, monkeypatch):
    register(client)

    monkeypatch.setattr(
        "backend.app.services.auth.send_mock_sms",
        lambda recipient, otp: None,
    )

    login(client)

    for _ in range(3):
        response = verify_otp_request(client, "000000")
        assert response.status_code == 401

    otp_record = (
        db.query(LoginOTP)
        .order_by(LoginOTP.id.desc())
        .first()
    )

    db.refresh(otp_record)

    assert otp_record.attempts == 3
    assert otp_record.used is True


def test_me_without_token_returns_401(client):
    response = client.get(f"{BASE_URL}/me")

    assert response.status_code == 401


def test_me_with_valid_token_returns_user(client, monkeypatch):
    register(client)

    captured = {}

    monkeypatch.setattr(
        "backend.app.services.auth.send_mock_sms",
        lambda recipient, otp: captured.update(otp=otp),
    )

    login(client)
    token_response = verify_otp_request(client, captured["otp"])

    token = token_response.json()["access_token"]

    response = client.get(
        f"{BASE_URL}/me",
        headers={"Authorization": f"Bearer {token}"},
    )

    assert response.status_code == 200
    assert response.json()["email"] == EMAIL
    assert response.json()["role"] == "staff"
    assert "password_hash" not in response.json()
