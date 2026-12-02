
from unittest.mock import Mock

import pytest

from sct.services import bookings


@pytest.fixture
def tickets_db(db):
    db.execute("PRAGMA foreign_keys = ON")

    db.executescript(
        """
        INSERT INTO users (id, full_name, email)
        VALUES
            (1, 'Zohaib', 'zohaib@example.com'),
            (2, 'Other User', 'other@example.com'),
            (3, 'Empty User', 'empty@example.com');

        INSERT INTO vehicles (id, manufacture, year)
        VALUES (1, 'Test Bus Manufacturer', 2020);

        INSERT INTO buses
            (id, bus_type, bus_no, capacity, vehicle_id)
        VALUES (1, 'ac', 'BUS-TEST-1', 5, 1);

        INSERT INTO stations
            (id, city, station_code, name)
        VALUES
            (1, 'Lahore', 'LHR', 'Central Terminal'),
            (2, 'Faisalabad', 'FSD', 'Riverside');

        INSERT INTO routes
            (id, start_station_id, end_station_id)
        VALUES (1, 1, 2);

        INSERT INTO prices
            (amount, per_km, vehicle_type)
        VALUES (100, 2, 'bus');

        INSERT INTO schedules (
            id, bus_id, from_station_id,
            departure_time, arrival_time,
            destination_station_id, distance_km, route_id
        )
        VALUES
            (
                1, 1, 1,
                datetime('now', 'localtime', '+1 day'),
                datetime('now', 'localtime', '+1 day', '+1 hour'),
                2, 50, 1
            ),
            (
                2, 1, 1,
                datetime('now', 'localtime', '-1 day'),
                datetime('now', 'localtime', '-1 day', '+1 hour'),
                2, 50, 1
            );

        INSERT INTO tickets
            (id, user_id, ticket_code, price, seats, schedule_id)
        VALUES
            (1, 1, 'TCK-ZOHAIB-001', 400, 2, 1),
            (2, 2, 'TCK-OTHER-001', 200, 1, 1),
            (3, 1, 'TCK-ZOHAIB-002', 200, 1, 2);
        """
    )

    db.commit()

    return db


# ==========================================
# Ticket Listing Tests
# ==========================================


def test_list_tickets_returns_owned_tickets(tickets_db):
    tickets = bookings.list_tickets(tickets_db, 1)

    assert len(tickets) == 2

    # Sirf current user ki tickets honi chahiye.
    assert all(ticket["user_id"] == 1 for ticket in tickets)

    # Latest inserted ticket pehle aani chahiye.
    assert [ticket["id"] for ticket in tickets] == [3, 1]

    assert tickets[0]["ticket_code"] == "TCK-ZOHAIB-002"
    assert tickets[1]["ticket_code"] == "TCK-ZOHAIB-001"

    assert tickets[1]["seats"] == 2
    assert tickets[1]["price"] == 400
    assert tickets[1]["full_name"] == "Zohaib"
    assert tickets[1]["from_station"] == "Central Terminal"
    assert tickets[1]["destination_station"] == "Riverside"


# ECP - Empty and unknown user

@pytest.mark.parametrize(
    "user_id",
    [
        pytest.param(3, id="user-with-no-tickets"),
        pytest.param(999, id="unknown-user"),
    ],
)
def test_list_tickets_returns_empty_result(tickets_db, user_id):
    tickets = bookings.list_tickets(tickets_db, user_id)

    assert tickets == []


# BVA - Ticket result limits

@pytest.mark.parametrize(
    ("limit", "expected_ids"),
    [
        pytest.param(0, [], id="zero-limit"),
        pytest.param(1, [3], id="one-ticket"),
        pytest.param(2, [3, 1], id="two-tickets"),
        pytest.param(-1, [3, 1], id="unlimited"),
    ],
)
def test_list_tickets_respects_limit(
    tickets_db, limit, expected_ids
):
    tickets = bookings.list_tickets(
        tickets_db,
        1,
        limit,
    )

    assert [ticket["id"] for ticket in tickets] == expected_ids


# Unit test - Repository dependency

def test_list_tickets_calls_repository(db, monkeypatch):
    expected = [
        {"id": 1, "ticket_code": "TCK-TEST"}
    ]

    list_tickets_mock = Mock(return_value=expected)

    monkeypatch.setattr(
        bookings.repository,
        "list_tickets",
        list_tickets_mock,
    )

    result = bookings.list_tickets(db, 1, 5)

    assert result == expected

    list_tickets_mock.assert_called_once_with(db, 1, 5)


# ==========================================
# Ticket Update Tests
# ==========================================


# BVA - Minimum and maximum allowed seats

@pytest.mark.parametrize(
    ("seats", "expected_price"),
    [
        pytest.param(1, 200, id="minimum-seats"),
        pytest.param(2, 400, id="above-minimum"),
        pytest.param(3, 600, id="below-maximum"),
        pytest.param(4, 800, id="maximum-seats"),
    ],
)
def test_update_ticket_valid_seats(
    tickets_db, seats, expected_price
):
    bookings.change_ticket(
        tickets_db,
        user_id=1,
        ticket_id=1,
        action="update_ticket",
        seats=seats,
    )

    updated_ticket = tickets_db.execute(
        "SELECT * FROM tickets WHERE id = 1"
    ).fetchone()

    assert updated_ticket["seats"] == seats
    assert updated_ticket["price"] == expected_price
    assert updated_ticket["user_id"] == 1
    assert updated_ticket["ticket_code"] == "TCK-ZOHAIB-001"
    assert updated_ticket["schedule_id"] == 1

    # Doosray user ki ticket change nahi honi chahiye.
    other_ticket = tickets_db.execute(
        "SELECT * FROM tickets WHERE id = 2"
    ).fetchone()

    assert other_ticket["seats"] == 1
    assert other_ticket["price"] == 200

    schedule = bookings.repository.find_available_schedule(
        tickets_db, 1
    )

    assert schedule["remaining_seats"] == 5 - seats - 1


# BVA - Above maximum available capacity

def test_update_ticket_rejects_excess_capacity(tickets_db):
    with pytest.raises(
        ValueError,
        match="There are not enough seats available.",
    ):
        bookings.change_ticket(
            tickets_db,
            user_id=1,
            ticket_id=1,
            action="update_ticket",
            seats=5,
        )

    # Failed update ke baad original ticket unchanged honi chahiye.
    ticket = tickets_db.execute(
        "SELECT * FROM tickets WHERE id = 1"
    ).fetchone()

    assert ticket["seats"] == 2
    assert ticket["price"] == 400
    assert not tickets_db.in_transaction


# ECP - Invalid seat values

@pytest.mark.parametrize(
    "seats",
    [
        pytest.param(0, id="zero-seats"),
        pytest.param(-1, id="negative-seats"),
        pytest.param(1.5, id="decimal-seats"),
        pytest.param("2", id="string-seats"),
        pytest.param(True, id="boolean-seats"),
        pytest.param(None, id="missing-seats"),
    ],
)
def test_update_ticket_rejects_invalid_seats(tickets_db, seats):
    with pytest.raises(
        ValueError,
        match="Enter a valid number of seats.",
    ):
        bookings.change_ticket(
            tickets_db,
            user_id=1,
            ticket_id=1,
            action="update_ticket",
            seats=seats,
        )

    ticket = tickets_db.execute(
        "SELECT * FROM tickets WHERE id = 1"
    ).fetchone()

    assert ticket["seats"] == 2
    assert ticket["price"] == 400
    assert not tickets_db.in_transaction


# ==========================================
# Ticket Cancellation and Error Tests
# ==========================================


def ticket_snapshot(db):
    return [
        tuple(ticket)
        for ticket in db.execute(
            "SELECT * FROM tickets ORDER BY id"
        ).fetchall()
    ]


# Positive test - Successful cancellation

def test_cancel_owned_ticket(tickets_db):
    bookings.change_ticket(
        tickets_db,
        user_id=1,
        ticket_id=1,
        action="delete_ticket",
        seats=None,
    )

    deleted_ticket = tickets_db.execute(
        "SELECT * FROM tickets WHERE id = 1"
    ).fetchone()

    assert deleted_ticket is None

    tickets = bookings.list_tickets(tickets_db, 1)

    assert len(tickets) == 1
    assert tickets[0]["id"] == 3

    # Cancelled ticket ki seats release honi chahiye.
    schedule = bookings.repository.find_available_schedule(
        tickets_db, 1
    )

    assert schedule["remaining_seats"] == 4

    other_ticket = tickets_db.execute(
        "SELECT * FROM tickets WHERE id = 2"
    ).fetchone()

    assert other_ticket["seats"] == 1
    assert other_ticket["price"] == 200


# Authorization - Another user's ticket

@pytest.mark.parametrize(
    "action",
    ["update_ticket", "delete_ticket"],
)
def test_change_ticket_rejects_wrong_owner(tickets_db, action):
    before = ticket_snapshot(tickets_db)

    with pytest.raises(ValueError, match="Ticket not found."):
        bookings.change_ticket(
            tickets_db,
            user_id=1,
            ticket_id=2,
            action=action,
            seats=3,
        )

    assert ticket_snapshot(tickets_db) == before
    assert not tickets_db.in_transaction


# ECP - Nonexistent ticket IDs

@pytest.mark.parametrize(
    "ticket_id",
    [
        pytest.param(999, id="unknown-ticket"),
        pytest.param(
            9_223_372_036_854_775_807,
            id="maximum-valid-id",
        ),
    ],
)
def test_change_ticket_rejects_unknown_id(tickets_db, ticket_id):
    before = ticket_snapshot(tickets_db)

    with pytest.raises(ValueError, match="Ticket not found."):
        bookings.change_ticket(
            tickets_db,
            user_id=1,
            ticket_id=ticket_id,
            action="update_ticket",
            seats=3,
        )

    assert ticket_snapshot(tickets_db) == before


# BVA and ECP - Invalid ticket IDs

@pytest.mark.parametrize(
    "ticket_id",
    [
        pytest.param(0, id="zero-id"),
        pytest.param(-1, id="negative-id"),
        pytest.param(
            9_223_372_036_854_775_808,
            id="above-maximum-id",
        ),
        pytest.param("1", id="string-id"),
        pytest.param(1.5, id="decimal-id"),
        pytest.param(True, id="boolean-id"),
        pytest.param(None, id="missing-id"),
    ],
)
def test_change_ticket_rejects_invalid_id(tickets_db, ticket_id):
    before = ticket_snapshot(tickets_db)

    with pytest.raises(
        ValueError,
        match="Select a valid ticket.",
    ):
        bookings.change_ticket(
            tickets_db,
            user_id=1,
            ticket_id=ticket_id,
            action="update_ticket",
            seats=3,
        )

    assert ticket_snapshot(tickets_db) == before
    assert not tickets_db.in_transaction


# Departed tickets cannot be modified or cancelled.

@pytest.mark.parametrize(
    "action",
    ["update_ticket", "delete_ticket"],
)
def test_change_ticket_rejects_departed_ticket(tickets_db, action):
    before = ticket_snapshot(tickets_db)

    with pytest.raises(
        ValueError,
        match="The departure has already passed.",
    ):
        bookings.change_ticket(
            tickets_db,
            user_id=1,
            ticket_id=3,
            action=action,
            seats=2,
        )

    assert ticket_snapshot(tickets_db) == before
    assert not tickets_db.in_transaction


# Unknown ticket action

def test_change_ticket_rejects_unknown_action(tickets_db):
    before = ticket_snapshot(tickets_db)

    with pytest.raises(
        ValueError,
        match="Unknown ticket action.",
    ):
        bookings.change_ticket(
            tickets_db,
            user_id=1,
            ticket_id=1,
            action="invalid_action",
            seats=2,
        )

    assert ticket_snapshot(tickets_db) == before
    assert not tickets_db.in_transaction


# Transaction rollback after a database write

def test_update_ticket_rolls_back_on_error(tickets_db, monkeypatch):
    before = ticket_snapshot(tickets_db)

    original_update = bookings.repository.update_ticket

    def failing_update(db, ticket_id, price, seats):
        original_update(db, ticket_id, price, seats)
        raise RuntimeError("Simulated update failure")

    monkeypatch.setattr(
        bookings.repository,
        "update_ticket",
        failing_update,
    )

    with pytest.raises(
        RuntimeError,
        match="Simulated update failure",
    ):
        bookings.change_ticket(
            tickets_db,
            user_id=1,
            ticket_id=1,
            action="update_ticket",
            seats=3,
        )

    # Error ke baad database original state mein hona chahiye.
    assert ticket_snapshot(tickets_db) == before
    assert not tickets_db.in_transaction
