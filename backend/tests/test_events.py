from datetime import datetime, timedelta, timezone
from decimal import Decimal

import pytest


def event_data():
    return {
        "event_code": "EVT001",
        "name": "Technology Conference",
        "venue": "Ahmedabad Convention Centre",
        "category": "Technology",
        "event_datetime": (
            datetime.now(timezone.utc)
            + timedelta(days=10)
        ).isoformat(),
        "ticket_price": 499.00,
        "seats_available": 100
    }


def test_admin_can_create_event(client, admin_headers):
    response = client.post(
        "/api/events",
        json=event_data(),
        headers=admin_headers
    )

    assert response.status_code == 201

    data = response.json()

    assert data["id"] > 0
    assert data["event_code"] == "EVT001"
    assert data["name"] == "Technology Conference"
    assert data["venue"] == "Ahmedabad Convention Centre"
    assert data["category"] == "Technology"
    assert Decimal(str(data["ticket_price"])) == Decimal("499.00")
    assert data["seats_available"] == 100


def test_regular_user_cannot_create_event(
    client, user_headers
):
    response = client.post(
        "/api/events",
        json=event_data(),
        headers=user_headers
    )

    assert response.status_code == 403


def test_unauthenticated_user_cannot_create_event(client):
    response = client.post(
        "/api/events",
        json=event_data()
    )

    assert response.status_code == 401


def test_duplicate_event_code_is_rejected(
    client, admin_headers
):
    data = event_data()

    first = client.post(
        "/api/events",
        json=data,
        headers=admin_headers
    )

    second = client.post(
        "/api/events",
        json=data,
        headers=admin_headers
    )

    assert first.status_code == 201
    assert second.status_code == 409
    assert second.json()["detail"] == "Event code already exists"


@pytest.mark.parametrize("field,value", [
    ("event_code", ""),
    ("name", ""),
    ("venue", ""),
    ("category", ""),
    ("ticket_price", -100),
    ("seats_available", -5),
    ("seats_available", 2.5),
    ("event_datetime", "invalid-date")
])
def test_invalid_event_data_is_rejected(
    client, admin_headers, field, value
):
    data = event_data()
    data[field] = value

    response = client.post(
        "/api/events",
        json=data,
        headers=admin_headers
    )

    assert response.status_code == 422


def test_event_with_missing_field_is_rejected(
    client, admin_headers
):
    data = event_data()
    del data["name"]

    response = client.post(
        "/api/events",
        json=data,
        headers=admin_headers
    )

    assert response.status_code == 422