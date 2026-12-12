from datetime import datetime, timedelta, timezone
from decimal import Decimal

import pytest


@pytest.fixture
def bookable_event(client, admin_headers):
    data = {
        "event_code": "BOOK001",
        "name": "Technology Conference",
        "venue": "Ahmedabad",
        "category": "Technology",
        "event_datetime": (
            datetime.now(timezone.utc)
            + timedelta(days=10)
        ).isoformat(),
        "ticket_price": 499,
        "seats_available": 100
    }

    response = client.post(
        "/api/events",
        json=data,
        headers=admin_headers
    )

    assert response.status_code == 201

    return response.json()


def test_user_can_book_tickets(
    client, user_headers, regular_user,
    bookable_event
):
    response = client.post(
        f"/api/events/{bookable_event['id']}/book",
        json={"tickets": 2},
        headers=user_headers
    )

    assert response.status_code == 201

    data = response.json()

    assert data["id"] > 0
    assert data["user_id"] == regular_user.id
    assert data["event_id"] == bookable_event["id"]
    assert data["tickets"] == 2
    assert data["status"] == "confirmed"
    assert data["booking_datetime"]

    assert Decimal(
        str(data["total_price"])
    ) == Decimal("998.00")

    listing = client.get(
        "/api/events",
        headers=user_headers
    )

    assert listing.json()[0]["seats_available"] == 98


def test_booking_more_than_available_seats(
    client, user_headers, bookable_event
):
    response = client.post(
        f"/api/events/{bookable_event['id']}/book",
        json={"tickets": 101},
        headers=user_headers
    )

    assert response.status_code == 409

    listing = client.get(
        "/api/events",
        headers=user_headers
    )

    assert listing.json()[0]["seats_available"] == 100


def test_user_can_book_all_available_seats(
    client, user_headers, bookable_event
):
    response = client.post(
        f"/api/events/{bookable_event['id']}/book",
        json={"tickets": 100},
        headers=user_headers
    )

    assert response.status_code == 201

    listing = client.get(
        "/api/events",
        headers=user_headers
    )

    assert listing.json()[0]["seats_available"] == 0


@pytest.mark.parametrize("tickets", [
    0, -1, 2.5, True, "2"
])
def test_invalid_ticket_quantity(
    client, user_headers, bookable_event, tickets
):
    response = client.post(
        f"/api/events/{bookable_event['id']}/book",
        json={"tickets": tickets},
        headers=user_headers
    )

    assert response.status_code == 422

    listing = client.get(
        "/api/events",
        headers=user_headers
    )

    assert listing.json()[0]["seats_available"] == 100


def test_booking_nonexistent_event(
    client, user_headers
):
    response = client.post(
        "/api/events/999999/book",
        json={"tickets": 2},
        headers=user_headers
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "Event not found"


def test_unauthenticated_user_cannot_book(
    client, bookable_event
):
    response = client.post(
        f"/api/events/{bookable_event['id']}/book",
        json={"tickets": 2}
    )

    assert response.status_code == 401


def test_cannot_book_past_event(
    client, admin_headers, user_headers,
    bookable_event
):
    data = bookable_event.copy()

    data["event_datetime"] = (
        datetime.now(timezone.utc)
        - timedelta(days=1)
    ).isoformat()

    updated = client.put(
        f"/api/events/{bookable_event['id']}",
        json=data,
        headers=admin_headers
    )

    assert updated.status_code == 200

    response = client.post(
        f"/api/events/{bookable_event['id']}/book",
        json={"tickets": 2},
        headers=user_headers
    )

    assert response.status_code == 409


def test_cannot_book_deleted_event(
    client, admin_headers, user_headers,
    bookable_event
):
    deleted = client.delete(
        f"/api/events/{bookable_event['id']}",
        headers=admin_headers
    )

    assert deleted.status_code == 204

    response = client.post(
        f"/api/events/{bookable_event['id']}/book",
        json={"tickets": 2},
        headers=user_headers
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "Event not found"


def test_cannot_book_sold_out_event(
    client, user_headers, bookable_event
):
    url = f"/api/events/{bookable_event['id']}/book"

    first = client.post(
        url,
        json={"tickets": 100},
        headers=user_headers
    )

    assert first.status_code == 201

    second = client.post(
        url,
        json={"tickets": 1},
        headers=user_headers
    )

    assert second.status_code == 409


def test_booking_requires_ticket_quantity(
    client, user_headers, bookable_event
):
    response = client.post(
        f"/api/events/{bookable_event['id']}/book",
        json={},
        headers=user_headers
    )

    assert response.status_code == 422