import jwt
from app.core.config import settings

import pytest
from sqlalchemy import select

from app.core.security import verify_password
from app.models.user import User


def registration_data():
    return {
        "name": "Keyur Maniar",
        "email": "keyur@example.com",
        "password": "Test@12345"
    }


def test_register_user_successfully(client):
    response = client.post(
        "/api/auth/register",
        json=registration_data()
    )

    assert response.status_code == 201

    data = response.json()

    assert data["id"] > 0
    assert data["name"] == "Keyur Maniar"
    assert data["email"] == "keyur@example.com"
    assert data["role"] == "user"
    assert "password" not in data
    assert "password_hash" not in data


def test_duplicate_email_is_rejected(client):
    data = registration_data()

    first = client.post("/api/auth/register", json=data)
    second = client.post("/api/auth/register", json=data)

    assert first.status_code == 201
    assert second.status_code == 409
    assert second.json()["detail"] == "Email already registered"


def test_duplicate_email_is_case_insensitive(client):
    data = registration_data()

    first = client.post("/api/auth/register", json=data)

    data["email"] = "KEYUR@example.com"

    second = client.post("/api/auth/register", json=data)

    assert first.status_code == 201
    assert second.status_code == 409


@pytest.mark.parametrize(
    "field,value",
    [
        ("email", "invalid-email"),
        ("password", "123"),
        ("name", ""),
        ("name", "   ")
    ]
)
def test_invalid_registration_data(client, field, value):
    data = registration_data()
    data[field] = value

    response = client.post(
        "/api/auth/register",
        json=data
    )

    assert response.status_code == 422


def test_missing_required_field(client):
    data = registration_data()
    del data["password"]

    response = client.post(
        "/api/auth/register",
        json=data
    )

    assert response.status_code == 422


def test_user_cannot_register_as_admin(client):
    data = registration_data()
    data["role"] = "admin"

    response = client.post(
        "/api/auth/register",
        json=data
    )

    assert response.status_code == 201
    assert response.json()["role"] == "user"


def test_user_is_saved_with_hashed_password(client, db_session):
    data = registration_data()

    response = client.post(
        "/api/auth/register",
        json=data
    )

    assert response.status_code == 201

    user = db_session.scalar(
        select(User).where(User.email == data["email"])
    )

    assert user is not None
    assert user.id == response.json()["id"]
    assert user.password_hash != data["password"]
    assert verify_password(data["password"], user.password_hash)
    assert user.role == "user"
    
def test_login_successfully(client):
    data = registration_data()

    registration = client.post(
        "/api/auth/register",
        json=data
    )

    assert registration.status_code == 201

    response = client.post(
        "/api/auth/login",
        json={
            "email": data["email"],
            "password": data["password"]
        }
    )

    assert response.status_code == 200

    result = response.json()

    assert result["access_token"]
    assert result["token_type"] == "bearer"

    payload = jwt.decode(
        result["access_token"],
        settings.secret_key,
        algorithms=[settings.algorithm],
        options={"require": ["sub", "exp"]}
    )

    assert payload["sub"] == str(registration.json()["id"])


def test_login_with_wrong_password(client):
    data = registration_data()

    registration = client.post(
        "/api/auth/register",
        json=data
    )

    assert registration.status_code == 201

    response = client.post(
        "/api/auth/login",
        json={
            "email": data["email"],
            "password": "WrongPassword"
        }
    )

    assert response.status_code == 401
    assert response.json()["detail"] == "Invalid email or password"


def test_login_with_unregistered_email(client):
    response = client.post(
        "/api/auth/login",
        json={
            "email": "unknown@example.com",
            "password": "Test@12345"
        }
    )

    assert response.status_code == 401
    assert response.json()["detail"] == "Invalid email or password"


def test_login_with_invalid_email(client):
    response = client.post(
        "/api/auth/login",
        json={
            "email": "invalid-email",
            "password": "Test@12345"
        }
    )

    assert response.status_code == 422


def test_login_with_missing_password(client):
    response = client.post(
        "/api/auth/login",
        json={"email": "keyur@example.com"}
    )

    assert response.status_code == 422


def test_login_email_is_case_insensitive(client):
    data = registration_data()

    registration = client.post(
        "/api/auth/register",
        json=data
    )

    assert registration.status_code == 201

    response = client.post(
        "/api/auth/login",
        json={
            "email": data["email"].upper(),
            "password": data["password"]
        }
    )

    assert response.status_code == 200