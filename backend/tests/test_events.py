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
    
@pytest.fixture
def sample_events(client, admin_headers):
    now = datetime.now(timezone.utc)

    events = [
        {
            "event_code": "TECH001",
            "name": "Technology Conference",
            "venue": "Ahmedabad",
            "category": "Technology",
            "event_datetime": (
                now + timedelta(days=5)
            ).isoformat(),
            "ticket_price": 499,
            "seats_available": 100
        },
        {
            "event_code": "MUSIC001",
            "name": "Music Festival",
            "venue": "Rajkot",
            "category": "Music",
            "event_datetime": (
                now + timedelta(days=10)
            ).isoformat(),
            "ticket_price": 999,
            "seats_available": 200
        },
        {
            "event_code": "SPORT001",
            "name": "Cricket Tournament",
            "venue": "Mumbai",
            "category": "Sports",
            "event_datetime": (
                now + timedelta(days=15)
            ).isoformat(),
            "ticket_price": 1499,
            "seats_available": 0
        },
        {
            "event_code": "PAST001",
            "name": "Past Conference",
            "venue": "Ahmedabad",
            "category": "Technology",
            "event_datetime": (
                now - timedelta(days=5)
            ).isoformat(),
            "ticket_price": 299,
            "seats_available": 50
        }
    ]

    for event in events:
        response = client.post(
            "/api/events",
            json=event,
            headers=admin_headers
        )

        assert response.status_code == 201

    return events


def test_get_upcoming_events(
    client, user_headers, sample_events
):
    response = client.get(
        "/api/events",
        headers=user_headers
    )

    assert response.status_code == 200

    codes = [
        event["event_code"]
        for event in response.json()
    ]

    assert codes == [
        "TECH001",
        "MUSIC001",
        "SPORT001"
    ]


def test_get_events_without_authentication(client):
    response = client.get("/api/events")

    assert response.status_code == 401


def test_get_events_when_empty(client, user_headers):
    response = client.get(
        "/api/events",
        headers=user_headers
    )

    assert response.status_code == 200
    assert response.json() == []


@pytest.mark.parametrize("params,expected_codes", [
    (
        {"name": "technology"},
        ["TECH001"]
    ),
    (
        {"venue": "rajkot"},
        ["MUSIC001"]
    ),
    (
        {"category": "sports"},
        ["SPORT001"]
    ),
    (
        {"min_price": 500, "max_price": 1000},
        ["MUSIC001"]
    ),
    (
        {"category": "music", "max_price": 1000},
        ["MUSIC001"]
    ),
    (
        {"name": "nonexistent"},
        []
    ),
    (
        {"category": "technology"},
        ["TECH001"]
    )
])
def test_search_events(
    client,
    user_headers,
    sample_events,
    params,
    expected_codes
):
    response = client.get(
        "/api/events/search",
        params=params,
        headers=user_headers
    )

    assert response.status_code == 200

    codes = [
        event["event_code"]
        for event in response.json()
    ]

    assert codes == expected_codes


def test_search_events_by_date_range(
    client, user_headers, sample_events
):
    now = datetime.now(timezone.utc)

    response = client.get(
        "/api/events/search",
        params={
            "start_date": (
                now + timedelta(days=7)
            ).isoformat(),
            "end_date": (
                now + timedelta(days=12)
            ).isoformat()
        },
        headers=user_headers
    )

    assert response.status_code == 200

    codes = [
        event["event_code"]
        for event in response.json()
    ]

    assert codes == ["MUSIC001"]


def test_search_without_authentication(client):
    response = client.get("/api/events/search")

    assert response.status_code == 401


@pytest.mark.parametrize("params", [
    {"min_price": -100},
    {"min_price": 1000, "max_price": 500},
    {"start_date": "invalid-date"},
    {"max_price": "invalid-price"},
    {
        "start_date": "2030-02-01T00:00:00Z",
        "end_date": "2030-01-01T00:00:00Z"
    }
])
def test_invalid_search_filters(
    client, user_headers, params
):
    response = client.get(
        "/api/events/search",
        params=params,
        headers=user_headers
    )

    assert response.status_code == 422