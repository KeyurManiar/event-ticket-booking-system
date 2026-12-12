from app.core.security import (
    hash_password,
    create_access_token
)
from app.models.user import User

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker

from app.core.config import settings
from app.core.database import Base, get_db
from app.main import app


test_engine = create_engine(
    settings.test_database_url,
    pool_pre_ping=True
)

TestingSessionLocal = sessionmaker(
    bind=test_engine,
    autoflush=False,
    expire_on_commit=False
)


@pytest.fixture
def db_session():
    with test_engine.connect() as connection:
        database_name = connection.execute(
            text("SELECT current_database()")
        ).scalar_one()

    if database_name != "eventora_test_db":
        raise RuntimeError("Unsafe test database configuration")

    Base.metadata.create_all(bind=test_engine)

    db = TestingSessionLocal()

    try:
        yield db
    finally:
        db.close()
        Base.metadata.drop_all(bind=test_engine)


@pytest.fixture
def client(db_session):
    def override_get_db():
        yield db_session

    app.dependency_overrides[get_db] = override_get_db

    try:
        with TestClient(app) as test_client:
            yield test_client
    finally:
        app.dependency_overrides.pop(get_db, None)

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


@pytest.fixture
def user_headers(regular_user):
    token = create_access_token(regular_user.id)

    return {"Authorization": f"Bearer {token}"}


@pytest.fixture
def admin_headers(admin_user):
    token = create_access_token(admin_user.id)

    return {"Authorization": f"Bearer {token}"}