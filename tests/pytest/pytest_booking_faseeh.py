import sqlite3
import sys
from decimal import Decimal
from unittest.mock import Mock
from uuid import UUID

import pytest

from sct.services import bookings


GUEST = ("Faseeh", "03001234567", "faseeh@example.com")


@pytest.fixture
def booking_db(db):
    db.execute("PRAGMA foreign_keys = ON")
    db.executescript(
        """
        INSERT INTO vehicles (id, manufacture, year) VALUES (1, 'Bus maker', 2020);
        INSERT INTO buses (id, bus_type, bus_no, capacity, vehicle_id)
            VALUES (1, 'ac', 'BUS-1', 5, 1);
        INSERT INTO stations (id, city, station_code, name) VALUES
            (1, 'Lahore', 'LHR', 'Central Terminal'),
            (2, 'Faisalabad', 'FSD', 'Riverside');
        INSERT INTO routes (id, start_station_id, end_station_id) VALUES (1, 1, 2);
        INSERT INTO prices (amount, per_km, vehicle_type) VALUES (100, 2, 'bus');

        INSERT INTO schedules (
            id, bus_id, from_station_id, departure_time, arrival_time,
            destination_station_id, distance_km, route_id
        ) VALUES
            (1, 1, 1, datetime('now', 'localtime', '+1 day'),
             datetime('now', 'localtime', '+1 day', '+1 hour'), 2, 50, 1),
            (2, 1, 1, datetime('now', 'localtime', '-1 day'),
             datetime('now', 'localtime', '-1 day', '+1 hour'), 2, 50, 1);
        """
    )
    return db


@pytest.mark.parametrize(
    ("base", "per_km", "distance", "seats", "expected"),
    [
        (100, 2, 50, 1, "200.00"),
        (100, 2, 50, 2, "400.00"),
        (0, 0, 0, 1, "0.00"),
        (Decimal("2.50"), "1.25", 2, 2, "10.00"),
        ("10.004", 0, 0, 1, "10.00"),
        ("10.005", 0, 0, 1, "10.01"),
        ("10.006", 0, 0, 1, "10.01"),
        ("0.004", 0, 0, 3, "0.01"),
    ],
)
def test_calculate_fare_applies_price_formula_and_rounding(base, per_km, distance, seats, expected):
    assert bookings.calculate_fare(base, per_km, distance, seats) == Decimal(expected)


@pytest.mark.parametrize("seats", [-1, 0, True, 1.5, "1", None])
def test_calculate_fare_rejects_invalid_seat_counts(seats):
    with pytest.raises(ValueError, match="valid number of seats"):
        bookings.calculate_fare(100, 2, 50, seats)


@pytest.mark.parametrize(
    ("base", "per_km", "distance"),
    [(-1, 2, 50), (100, -1, 50), (100, 2, -1), ("NaN", 2, 50), (100, "Infinity", 50)],
)
def test_calculate_fare_rejects_negative_or_nonfinite_amounts(base, per_km, distance):
    with pytest.raises(ValueError, match="finite, nonnegative"):
        bookings.calculate_fare(base, per_km, distance, 1)


@pytest.mark.parametrize("base", ["invalid", None, "1e30"])
def test_calculate_fare_rejects_unusable_amounts(base):
    with pytest.raises(ValueError, match="invalid or too large"):
        bookings.calculate_fare(base, 2, 50, 1)


@pytest.mark.parametrize(("seats", "expected"), [(1, "200.00"), (4, "800.00"), (5, "1000.00")])
def test_ticket_price_accepts_available_seat_boundaries(booking_db, seats, expected):
    assert bookings.ticket_price(booking_db, 1, seats) == expected


@pytest.mark.parametrize("seats", [-1, 0, True, 1.5, "1", None])
def test_ticket_price_rejects_invalid_seat_counts(booking_db, seats):
    with pytest.raises(ValueError, match="valid number of seats"):
        bookings.ticket_price(booking_db, 1, seats)


@pytest.mark.parametrize("schedule_id", [-1, 0, 2**63, True, 1.0, "1", None])
def test_ticket_price_rejects_invalid_schedule_ids(booking_db, schedule_id):
    with pytest.raises(ValueError, match="valid schedule"):
        bookings.ticket_price(booking_db, schedule_id, 1)


@pytest.mark.parametrize("schedule_id", [2, 99, 2**63 - 1])
def test_ticket_price_rejects_past_or_missing_schedules(booking_db, schedule_id):
    with pytest.raises(ValueError, match="schedule is unavailable"):
        bookings.ticket_price(booking_db, schedule_id, 1)


def test_ticket_price_rejects_one_seat_over_capacity(booking_db):
    with pytest.raises(ValueError, match="not enough seats"):
        bookings.ticket_price(booking_db, 1, 6)


def test_ticket_price_counts_seats_already_held(booking_db):
    booking_db.execute(
        "INSERT INTO tickets (ticket_code, price, seats, schedule_id) VALUES (?, ?, ?, ?)",
        ("TCK-HELD", 400, 2, 1),
    )

    assert bookings.ticket_price(booking_db, 1, 3) == "600.00"
    with pytest.raises(ValueError, match="not enough seats"):
        bookings.ticket_price(booking_db, 1, 4)
    assert bookings.ticket_price(booking_db, 1, 5, held_seats=2) == "1000.00"
    with pytest.raises(ValueError, match="not enough seats"):
        bookings.ticket_price(booking_db, 1, 6, held_seats=2)


def test_ticket_price_rejects_missing_fare(booking_db):
    booking_db.execute("DELETE FROM prices")

    with pytest.raises(ValueError, match="fare has not been configured"):
        bookings.ticket_price(booking_db, 1, 1)


@pytest.mark.parametrize(
    ("email", "saved_email"), [(" faseeh@example.com ", "faseeh@example.com"), ("   ", None)]
)
def test_book_ticket_saves_guest_and_ticket(booking_db, capsys, email, saved_email):
    make_code = Mock(return_value="TCK-TEST-GUEST")

    user_id, code = bookings.book_ticket(
        booking_db, 1, 2, None, (" Faseeh ", " 03001234567 ", email), make_code
    )

    guest = booking_db.execute("SELECT * FROM users WHERE id = ?", (user_id,)).fetchone()
    if guest is None:
        pytest.fail("Guest booking did not save a guest record.")
    assert guest["full_name"] == "Faseeh"
    assert guest["phone"] == "03001234567"
    assert guest["guest_email"] == saved_email
    assert guest["is_guest"] == 1

    ticket = booking_db.execute("SELECT * FROM tickets WHERE ticket_code = ?", (code,)).fetchone()
    assert ticket is not None
    assert ticket["user_id"] == user_id
    assert ticket["schedule_id"] == 1
    assert ticket["price"] == 400
    assert ticket["seats"] == 2
    assert code == "TCK-TEST-GUEST"
    make_code.assert_called_once_with()
    captured = capsys.readouterr()
    assert captured.out == ""
    assert captured.err == ""


def test_book_ticket_reuses_signed_in_user_and_generates_code(booking_db, monkeypatch):
    with booking_db:
        booking_db.execute(
            "INSERT INTO users (id, full_name, email) VALUES (?, ?, ?)",
            (7, "Signed In", "signed-in@example.com"),
        )
    make_uuid = Mock(return_value=UUID("12345678-90ab-cdef-0123-456789abcdef"))
    monkeypatch.setattr(bookings, "uuid4", make_uuid)

    user_id, code = bookings.book_ticket(booking_db, 1, 1, 7, ("", "", ""))

    assert (user_id, code) == (7, "TCK-1234567890AB")
    assert booking_db.execute("SELECT COUNT(*) FROM users WHERE is_guest = 1").fetchone()[0] == 0
    ticket = booking_db.execute("SELECT user_id, ticket_code FROM tickets").fetchone()
    assert tuple(ticket) == (7, code)
    make_uuid.assert_called_once_with()


@pytest.mark.parametrize(
    ("name", "phone", "email"),
    [
        pytest.param("F" * 119, GUEST[1], GUEST[2], id="name-119"),
        pytest.param("F" * 120, GUEST[1], GUEST[2], id="name-120"),
        pytest.param(GUEST[0], "0" * 29, GUEST[2], id="phone-29"),
        pytest.param(GUEST[0], "0" * 30, GUEST[2], id="phone-30"),
        pytest.param(GUEST[0], GUEST[1], "f" * 167 + "@example.com", id="email-179"),
        pytest.param(GUEST[0], GUEST[1], "f" * 168 + "@example.com", id="email-180"),
    ],
)
def test_book_ticket_accepts_guest_contact_boundaries(booking_db, name, phone, email):
    user_id, _ = bookings.book_ticket(booking_db, 1, 1, None, (name, phone, email))

    guest = booking_db.execute(
        "SELECT full_name, phone, guest_email FROM users WHERE id = ?", (user_id,)
    ).fetchone()
    assert tuple(guest) == (name, phone, email)


@pytest.mark.parametrize(
    ("guest", "message"),
    [
        pytest.param((" ", GUEST[1], GUEST[2]), "name and phone are required", id="blank-name"),
        pytest.param((GUEST[0], " ", GUEST[2]), "name and phone are required", id="blank-phone"),
        pytest.param((GUEST[0], GUEST[1], "faseeh.example.com"), "valid guest email", id="bad-email"),
        pytest.param(("F" * 121, GUEST[1], GUEST[2]), "at most 120 characters", id="name-121"),
        pytest.param((GUEST[0], "0" * 31, GUEST[2]), "30 for phone", id="phone-31"),
        pytest.param((GUEST[0], GUEST[1], "f" * 169 + "@example.com"), "180 for email", id="email-181"),
    ],
)
def test_book_ticket_rejects_invalid_guest_details(booking_db, guest, message):
    with pytest.raises(ValueError, match=message):
        bookings.book_ticket(booking_db, 1, 1, None, guest)

    assert booking_db.execute("SELECT COUNT(*) FROM users").fetchone()[0] == 0
    assert booking_db.execute("SELECT COUNT(*) FROM tickets").fetchone()[0] == 0


def test_book_ticket_rejects_seat_shortage_without_writing_rows(booking_db):
    with pytest.raises(ValueError, match="not enough seats"):
        bookings.book_ticket(booking_db, 1, 6, None, GUEST)

    assert booking_db.execute("SELECT COUNT(*) FROM users").fetchone()[0] == 0
    assert booking_db.execute("SELECT COUNT(*) FROM tickets").fetchone()[0] == 0


def test_book_ticket_rolls_back_new_guest_on_duplicate_ticket_code(booking_db):
    make_code = Mock(return_value="TCK-DUPLICATE")
    first_user, _ = bookings.book_ticket(booking_db, 1, 1, None, GUEST, make_code)

    with pytest.raises(sqlite3.IntegrityError, match="UNIQUE constraint failed: tickets.ticket_code"):
        bookings.book_ticket(booking_db, 1, 1, None, ("Second Guest", "03110000000", ""), make_code)

    users = booking_db.execute("SELECT id FROM users").fetchall()
    tickets = booking_db.execute("SELECT user_id, ticket_code FROM tickets").fetchall()
    assert [row["id"] for row in users] == [first_user]
    assert [tuple(row) for row in tickets] == [(first_user, "TCK-DUPLICATE")]
    assert booking_db.in_transaction is False


@pytest.mark.skipif(sys.version_info < (3, 11), reason="SQLite error codes require Python 3.11+.")
def test_book_ticket_rejects_unknown_signed_in_user(booking_db):
    foreign_keys = booking_db.execute("PRAGMA foreign_keys").fetchone()
    if not foreign_keys or not foreign_keys[0]:
        pytest.skip("This SQLite build does not enforce foreign keys.")

    with pytest.raises(sqlite3.IntegrityError) as error:
        bookings.book_ticket(booking_db, 1, 1, 999, ("", "", ""))

    assert error.value.sqlite_errorcode == sqlite3.SQLITE_CONSTRAINT_FOREIGNKEY
    assert booking_db.execute("SELECT COUNT(*) FROM tickets").fetchone()[0] == 0
