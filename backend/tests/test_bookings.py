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
    
@pytest.fixture
def confirmed_booking(
    client, user_headers, bookable_event
):
    response = client.post(
        f"/api/events/{bookable_event['id']}/book",
        json={"tickets": 2},
        headers=user_headers
    )

    assert response.status_code == 201

    return response.json()


def test_user_can_view_own_bookings(
    client, user_headers, confirmed_booking
):
    response = client.get(
        "/api/bookings/me",
        headers=user_headers
    )

    assert response.status_code == 200

    bookings = response.json()

    assert len(bookings) == 1
    assert bookings[0]["id"] == confirmed_booking["id"]
    assert bookings[0]["tickets"] == 2
    assert bookings[0]["status"] == "confirmed"
    assert bookings[0]["event_name"] == "Technology Conference"
    assert bookings[0]["event_datetime"]


def test_user_without_bookings_gets_empty_list(
    client, user_headers
):
    response = client.get(
        "/api/bookings/me",
        headers=user_headers
    )

    assert response.status_code == 200
    assert response.json() == []


def test_user_cannot_view_another_users_bookings(
    client, admin_headers, confirmed_booking
):
    response = client.get(
        "/api/bookings/me",
        headers=admin_headers
    )

    assert response.status_code == 200
    assert response.json() == []


def test_unauthenticated_user_cannot_view_bookings(
    client
):
    response = client.get("/api/bookings/me")

    assert response.status_code == 401


def test_user_can_cancel_own_booking(
    client, user_headers, confirmed_booking
):
    response = client.post(
        f"/api/bookings/{confirmed_booking['id']}/cancel",
        headers=user_headers
    )

    assert response.status_code == 200
    assert response.json()["status"] == "cancelled"

    events = client.get(
        "/api/events",
        headers=user_headers
    )

    assert events.json()[0]["seats_available"] == 100


def test_cannot_cancel_booking_twice(
    client, user_headers, confirmed_booking
):
    url = (
        f"/api/bookings/{confirmed_booking['id']}/cancel"
    )

    first = client.post(
        url,
        headers=user_headers
    )

    assert first.status_code == 200

    second = client.post(
        url,
        headers=user_headers
    )

    assert second.status_code == 409

    events = client.get(
        "/api/events",
        headers=user_headers
    )

    assert events.json()[0]["seats_available"] == 100


def test_cannot_cancel_another_users_booking(
    client, admin_headers, user_headers,
    confirmed_booking
):
    response = client.post(
        f"/api/bookings/{confirmed_booking['id']}/cancel",
        headers=admin_headers
    )

    assert response.status_code == 403

    events = client.get(
        "/api/events",
        headers=user_headers
    )

    assert events.json()[0]["seats_available"] == 98


def test_cannot_cancel_nonexistent_booking(
    client, user_headers
):
    response = client.post(
        "/api/bookings/999999/cancel",
        headers=user_headers
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "Booking not found"


def test_unauthenticated_user_cannot_cancel_booking(
    client, confirmed_booking
):
    response = client.post(
        f"/api/bookings/{confirmed_booking['id']}/cancel"
    )

    assert response.status_code == 401


def test_cannot_cancel_booking_after_event_starts(
    client, user_headers, confirmed_booking,
    db_session
):
    from app.models.event import Event

    event = db_session.get(
        Event, confirmed_booking["event_id"]
    )

    event.event_datetime = (
        datetime.now(timezone.utc)
        - timedelta(days=1)
    )

    db_session.commit()

    response = client.post(
        f"/api/bookings/{confirmed_booking['id']}/cancel",
        headers=user_headers
    )

    assert response.status_code == 409

    db_session.refresh(event)

    assert event.seats_available == 98


def test_cancelled_booking_remains_in_history(
    client, user_headers, confirmed_booking
):
    cancelled = client.post(
        f"/api/bookings/{confirmed_booking['id']}/cancel",
        headers=user_headers
    )

    assert cancelled.status_code == 200

    response = client.get(
        "/api/bookings/me",
        headers=user_headers
    )

    assert response.status_code == 200

    bookings = response.json()

    assert len(bookings) == 1
    assert bookings[0]["status"] == "cancelled"

    assert Decimal(
        str(bookings[0]["total_price"])
    ) == Decimal("998.00")


def test_booking_retains_original_price(
    client, admin_headers, user_headers,
    bookable_event, confirmed_booking
):
    data = bookable_event.copy()

    data["ticket_price"] = 999
    data["seats_available"] = 98

    updated = client.put(
        f"/api/events/{bookable_event['id']}",
        json=data,
        headers=admin_headers
    )

    assert updated.status_code == 200

    response = client.get(
        "/api/bookings/me",
        headers=user_headers
    )

    assert response.status_code == 200

    assert Decimal(
        str(response.json()[0]["total_price"])
    ) == Decimal("998.00")


def test_cannot_delete_event_with_confirmed_bookings(
    client, admin_headers, confirmed_booking
):
    response = client.delete(
        f"/api/events/{confirmed_booking['event_id']}",
        headers=admin_headers
    )

    assert response.status_code == 409


def test_can_delete_event_after_all_bookings_cancelled(
    client, admin_headers, user_headers,
    confirmed_booking
):
    cancelled = client.post(
        f"/api/bookings/{confirmed_booking['id']}/cancel",
        headers=user_headers
    )

    assert cancelled.status_code == 200

    deleted = client.delete(
        f"/api/events/{confirmed_booking['event_id']}",
        headers=admin_headers
    )

    assert deleted.status_code == 204

    history = client.get(
        "/api/bookings/me",
        headers=user_headers
    )

    assert history.status_code == 200
    assert len(history.json()) == 1
    assert history.json()[0]["status"] == "cancelled"
    
def test_event_update_preserves_current_seat_availability(
    client, admin_headers, user_headers,
    bookable_event, confirmed_booking
):
    stale_data = bookable_event.copy()

    stale_data["name"] = "Updated Conference"

    response = client.put(
        f"/api/events/{bookable_event['id']}",
        json=stale_data,
        headers=admin_headers
    )

    assert response.status_code == 200

    data = response.json()

    assert data["name"] == "Updated Conference"
    assert data["seats_available"] == 98


def test_event_update_does_not_require_seat_count(
    client, admin_headers, bookable_event
):
    data = bookable_event.copy()

    data.pop("seats_available")

    data["name"] = "New Conference Name"

    response = client.put(
        f"/api/events/{bookable_event['id']}",
        json=data,
        headers=admin_headers
    )

    assert response.status_code == 200
    assert response.json()["seats_available"] == 100


def test_event_update_cannot_overwrite_inventory(
    client, admin_headers, bookable_event
):
    data = bookable_event.copy()

    data["seats_available"] = 500

    response = client.put(
        f"/api/events/{bookable_event['id']}",
        json=data,
        headers=admin_headers
    )

    assert response.status_code == 200
    assert response.json()["seats_available"] == 100


def test_add_seats_preserves_capacity_for_cancellation(
    client, admin_headers, user_headers,
    bookable_event, confirmed_booking
):
    response = client.post(
        f"/api/events/{bookable_event['id']}/add-seats",
        json={"seats": 2147483549},
        headers=admin_headers
    )

    assert response.status_code == 422

    events = client.get(
        "/api/events",
        headers=user_headers
    )

    assert events.json()[0]["seats_available"] == 98