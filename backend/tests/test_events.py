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
    
@pytest.fixture
def created_event(client, admin_headers):
    response = client.post(
        "/api/events",
        json=event_data(),
        headers=admin_headers
    )

    assert response.status_code == 201

    return response.json()


# EVENT UPDATE TESTS

def test_admin_can_update_event(
    client, admin_headers, created_event
):
    event_id = created_event["id"]

    data = event_data()
    data["name"] = "Updated Technology Conference"
    data["ticket_price"] = 799

    response = client.put(
        f"/api/events/{event_id}",
        json=data,
        headers=admin_headers
    )

    assert response.status_code == 200
    assert response.json()["id"] == event_id
    assert response.json()["name"] == data["name"]
    assert Decimal(
        str(response.json()["ticket_price"])
    ) == Decimal("799.00")

    listing = client.get(
        "/api/events",
        headers=admin_headers
    )

    assert listing.json()[0]["name"] == data["name"]


def test_update_nonexistent_event(
    client, admin_headers
):
    response = client.put(
        "/api/events/999999",
        json=event_data(),
        headers=admin_headers
    )

    assert response.status_code == 404


def test_update_duplicate_event_code(
    client, admin_headers, created_event
):
    data = event_data()
    data["event_code"] = "EVT002"

    second = client.post(
        "/api/events",
        json=data,
        headers=admin_headers
    )

    assert second.status_code == 201

    data["event_code"] = created_event["event_code"]

    response = client.put(
        f"/api/events/{second.json()['id']}",
        json=data,
        headers=admin_headers
    )

    assert response.status_code == 409
    assert response.json()["detail"] == (
        "Event code already exists"
    )

    listing = client.get(
        "/api/events",
        headers=admin_headers
    )

    codes = {
        event["event_code"]
        for event in listing.json()
    }

    assert codes == {"EVT001", "EVT002"}


def test_update_with_invalid_price(
    client, admin_headers, created_event
):
    data = event_data()
    data["ticket_price"] = -100

    response = client.put(
        f"/api/events/{created_event['id']}",
        json=data,
        headers=admin_headers
    )

    assert response.status_code == 422


# EVENT DELETE TESTS

def test_admin_can_delete_event(
    client, admin_headers, created_event
):
    response = client.delete(
        f"/api/events/{created_event['id']}",
        headers=admin_headers
    )

    assert response.status_code == 204

    listing = client.get(
        "/api/events",
        headers=admin_headers
    )

    assert listing.status_code == 200
    assert listing.json() == []

    search = client.get(
        "/api/events/search",
        params={"name": created_event["name"]},
        headers=admin_headers
    )

    assert search.status_code == 200
    assert search.json() == []


def test_delete_nonexistent_event(
    client, admin_headers
):
    response = client.delete(
        "/api/events/999999",
        headers=admin_headers
    )

    assert response.status_code == 404


def test_cannot_delete_event_twice(
    client, admin_headers, created_event
):
    url = f"/api/events/{created_event['id']}"

    first = client.delete(
        url,
        headers=admin_headers
    )

    second = client.delete(
        url,
        headers=admin_headers
    )

    assert first.status_code == 204
    assert second.status_code == 404


# ADD SEATS TESTS

def test_admin_can_add_seats(
    client, admin_headers, created_event
):
    response = client.post(
        f"/api/events/{created_event['id']}/add-seats",
        json={"seats": 50},
        headers=admin_headers
    )

    assert response.status_code == 200
    assert response.json()["seats_available"] == 150

    listing = client.get(
        "/api/events",
        headers=admin_headers
    )

    assert listing.json()[0]["seats_available"] == 150


def test_add_seats_to_nonexistent_event(
    client, admin_headers
):
    response = client.post(
        "/api/events/999999/add-seats",
        json={"seats": 50},
        headers=admin_headers
    )

    assert response.status_code == 404


@pytest.mark.parametrize("seats", [
    0, -10, 2.5, True, "50"
])
def test_invalid_additional_seats(
    client, admin_headers, created_event, seats
):
    response = client.post(
        f"/api/events/{created_event['id']}/add-seats",
        json={"seats": seats},
        headers=admin_headers
    )

    assert response.status_code == 422

    listing = client.get(
        "/api/events",
        headers=admin_headers
    )

    assert listing.json()[0]["seats_available"] == 100


def test_add_seats_to_sold_out_event(
    client, admin_headers
):
    data = event_data()
    data["seats_available"] = 0

    event = client.post(
        "/api/events",
        json=data,
        headers=admin_headers
    )

    assert event.status_code == 201

    response = client.post(
        f"/api/events/{event.json()['id']}/add-seats",
        json={"seats": 25},
        headers=admin_headers
    )

    assert response.status_code == 200
    assert response.json()["seats_available"] == 25


# AUTHORIZATION TESTS

@pytest.mark.parametrize("method,suffix", [
    ("PUT", ""),
    ("DELETE", ""),
    ("POST", "/add-seats")
])
def test_regular_user_cannot_manage_events(
    client, user_headers, created_event,
    method, suffix
):
    response = client.request(
        method,
        f"/api/events/{created_event['id']}{suffix}",
        json={"seats": 50} if suffix else event_data(),
        headers=user_headers
    )

    assert response.status_code == 403


@pytest.mark.parametrize("method,suffix", [
    ("PUT", ""),
    ("DELETE", ""),
    ("POST", "/add-seats")
])
def test_unauthenticated_user_cannot_manage_events(
    client, created_event, method, suffix
):
    response = client.request(
        method,
        f"/api/events/{created_event['id']}{suffix}",
        json={"seats": 50} if suffix else event_data()
    )

    assert response.status_code == 401