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