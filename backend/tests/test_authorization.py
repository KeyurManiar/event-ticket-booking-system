from datetime import datetime, timedelta, timezone

import jwt
import pytest
from fastapi import Depends, FastAPI
from fastapi.testclient import TestClient

from app.core.config import settings
from app.core.database import get_db
from app.core.security import (
    create_access_token,
    hash_password
)
from app.models.user import User


@pytest.fixture
def auth_client(db_session):
    from app.core.dependencies import (
        get_current_user,
        require_admin
    )

    test_app = FastAPI()

    @test_app.get("/protected")
    def protected(user=Depends(get_current_user)):
        return {"id": user.id, "role": user.role}

    @test_app.get("/admin")
    def admin(user=Depends(require_admin)):
        return {"id": user.id, "role": user.role}

    def override_get_db():
        yield db_session

    test_app.dependency_overrides[get_db] = override_get_db

    with TestClient(test_app) as client:
        yield client


@pytest.fixture
def regular_user(db_session):
    user = User(
        name="Test User",
        email="user@example.com",
        password_hash=hash_password("Test@12345"),
        role="user"
    )

    db_session.add(user)
    db_session.commit()

    return user


@pytest.fixture
def admin_user(db_session):
    user = User(
        name="Test Admin",
        email="admin@example.com",
        password_hash=hash_password("Test@12345"),
        role="admin"
    )

    db_session.add(user)
    db_session.commit()

    return user


def auth_headers(user_id):
    token = create_access_token(user_id)

    return {"Authorization": f"Bearer {token}"}


def test_missing_token_is_rejected(auth_client):
    response = auth_client.get("/protected")

    assert response.status_code == 401


def test_invalid_token_is_rejected(auth_client):
    response = auth_client.get(
        "/protected",
        headers={"Authorization": "Bearer invalid-token"}
    )

    assert response.status_code == 401


def test_expired_token_is_rejected(auth_client, regular_user):
    token = jwt.encode(
        {
            "sub": str(regular_user.id),
            "exp": datetime.now(timezone.utc)
            - timedelta(minutes=1)
        },
        settings.secret_key,
        algorithm=settings.algorithm
    )

    response = auth_client.get(
        "/protected",
        headers={"Authorization": f"Bearer {token}"}
    )

    assert response.status_code == 401


def test_valid_token_allows_access(auth_client, regular_user):
    response = auth_client.get(
        "/protected",
        headers=auth_headers(regular_user.id)
    )

    assert response.status_code == 200
    assert response.json()["id"] == regular_user.id


def test_nonexistent_user_is_rejected(auth_client):
    response = auth_client.get(
        "/protected",
        headers=auth_headers(999999)
    )

    assert response.status_code == 401


def test_regular_user_cannot_access_admin_api(
    auth_client, regular_user
):
    response = auth_client.get(
        "/admin",
        headers=auth_headers(regular_user.id)
    )

    assert response.status_code == 403


def test_admin_can_access_admin_api(
    auth_client, admin_user
):
    response = auth_client.get(
        "/admin",
        headers=auth_headers(admin_user.id)
    )

    assert response.status_code == 200
    assert response.json()["role"] == "admin"


def test_admin_can_access_regular_api(
    auth_client, admin_user
):
    response = auth_client.get(
        "/protected",
        headers=auth_headers(admin_user.id)
    )

    assert response.status_code == 200