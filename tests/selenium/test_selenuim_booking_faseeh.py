import re
from urllib.parse import urlsplit

import pytest

from sct.data.db import get_db
from sct.services import accounts
from sct.tests.selenium.pages.selenuim_booking_page_faseeh import BookingPage


GUEST_NAME = "Faseeh Guest"
GUEST_PHONE = "03001234567"
GUEST_EMAIL = "booking-guest@example.com"
CONFIRMATION = r"Ticket booked successfully\. Ticket code: TCK-[0-9A-F]{12}"


@pytest.fixture
def booking_page(app, browser, base_url):
    with app.app_context():
        get_db().executescript(
            """
            INSERT INTO vehicles (id, manufacture, year) VALUES
                (1, 'Bus maker', 2020), (2, 'Train maker', 2020);
            INSERT INTO buses (id, bus_type, bus_no, capacity, vehicle_id) VALUES
                (1, 'ac', 'BUS-1', 3, 1), (2, 'non_ac', 'BUS-2', 1, 1);
            INSERT INTO trains (id, train_type, train_number, capacity, vehicle_id)
                VALUES (1, 'economy', 'TRAIN-1', 10, 2);
            INSERT INTO stations (id, city, station_code, name) VALUES
                (1, 'Lahore', 'LHR', 'Lahore Terminal'),
                (2, 'Faisalabad', 'FSD', 'Riverside');
            INSERT INTO routes (id, start_station_id, end_station_id) VALUES (1, 1, 2);
            INSERT INTO prices (amount, per_km, vehicle_type) VALUES (100, 2, 'bus');

            INSERT INTO schedules (
                id, bus_id, train_id, from_station_id, departure_time, arrival_time,
                destination_station_id, distance_km, route_id
            ) VALUES
                (1, 1, NULL, 1, datetime('now', 'localtime', '+1 day'),
                 datetime('now', 'localtime', '+1 day', '+1 hour'), 2, 50, 1),
                (2, NULL, 1, 1, datetime('now', 'localtime', '+2 days'),
                 datetime('now', 'localtime', '+2 days', '+1 hour'), 2, 50, 1),
                (3, 2, NULL, 1, datetime('now', 'localtime', '+3 days'),
                 datetime('now', 'localtime', '+3 days', '+1 hour'), 2, 50, 1),
                (4, 1, NULL, 1, datetime('now', 'localtime', '-1 day'),
                 datetime('now', 'localtime', '-1 day', '+1 hour'), 2, 50, 1);

            INSERT INTO tickets (ticket_code, price, seats, schedule_id)
                VALUES ('TCK-SOLD-OUT', 200, 1, 3);
            """
        )

    page = BookingPage(browser, base_url)
    page.open()
    return page


@pytest.fixture
def signed_in_booking_page(app, booking_page, browser):
    email = "booking-member@example.com"
    password = "testpass1"
    with app.app_context():
        accounts.signup(get_db(), "Faseeh Member", email, "", password)

    client = app.test_client()
    client.get("/login")
    with client.session_transaction() as session:
        csrf_token = session["csrf_token"]
    response = client.post(
        "/login", data={"email": email, "password": password, "csrf_token": csrf_token}
    )
    assert response.status_code == 302
    cookie = client.get_cookie(app.config["SESSION_COOKIE_NAME"])
    assert cookie is not None
    browser.add_cookie({"name": cookie.key, "value": cookie.value})

    booking_page.open()
    return booking_page


def test_booking_displays_only_upcoming_options(booking_page):
    options = booking_page.schedule_options()

    assert set(options) == {"", "1", "2", "3"}
    assert booking_page.selected_schedule() == ""
    assert options["1"]["enabled"] is True
    assert "Remaining: 3" in options["1"]["label"]
    assert "200.00 PKR per seat" in options["1"]["label"]
    assert options["2"]["enabled"] is False
    assert "Fare unavailable" in options["2"]["label"]
    assert options["3"]["enabled"] is False
    assert "Remaining: 0" in options["3"]["label"]


@pytest.mark.parametrize(("schedule_id", "expected"), [(1, "1"), (999, "")])
def test_booking_preselects_only_an_existing_schedule(booking_page, schedule_id, expected):
    booking_page.open(schedule_id)

    assert booking_page.selected_schedule() == expected


@pytest.mark.parametrize(("seats", "email"), [(1, ""), (2, GUEST_EMAIL), (3, "")])
def test_guest_can_book_available_seats(booking_page, browser, seats, email):
    assert booking_page.guest_details_visible()
    booking_page.select_schedule(1)
    booking_page.set_seats(seats)
    booking_page.fill_guest_details(GUEST_NAME, GUEST_PHONE, email)
    booking_page.submit()

    assert re.fullmatch(CONFIRMATION, booking_page.success_message())
    assert urlsplit(browser.current_url).path == "/my-tickets"


def test_guest_can_book_again_with_the_same_profile(booking_page):
    booking_page.select_schedule(1)
    booking_page.fill_guest_details(GUEST_NAME, GUEST_PHONE)
    booking_page.submit()
    assert re.fullmatch(CONFIRMATION, booking_page.success_message())

    booking_page.open(1)
    assert booking_page.booking_profile() == "Booking under your current guest profile."
    assert not booking_page.guest_details_visible()
    booking_page.submit()

    assert re.fullmatch(CONFIRMATION, booking_page.success_message())


def test_booking_requires_schedule_selection(booking_page, browser):
    booking_page.fill_guest_details(GUEST_NAME, GUEST_PHONE)
    booking_page.submit()

    assert booking_page.field_validation_message("schedule")
    assert urlsplit(browser.current_url).path == "/book"


@pytest.mark.parametrize("seats", [0, ""])
def test_booking_browser_blocks_invalid_seat_counts(booking_page, browser, seats):
    booking_page.select_schedule(1)
    booking_page.set_seats(seats)
    booking_page.fill_guest_details(GUEST_NAME, GUEST_PHONE)
    booking_page.submit()

    assert booking_page.field_validation_message("seats")
    assert urlsplit(browser.current_url).path == "/book"


@pytest.mark.parametrize(
    ("name", "phone", "email", "field"),
    [
        pytest.param("", GUEST_PHONE, GUEST_EMAIL, "guest_name", id="required-name"),
        pytest.param(GUEST_NAME, "", GUEST_EMAIL, "guest_phone", id="required-phone"),
        pytest.param(GUEST_NAME, GUEST_PHONE, "invalid-email", "guest_email", id="invalid-email"),
    ],
)
def test_booking_browser_blocks_invalid_guest_details(booking_page, name, phone, email, field):
    booking_page.select_schedule(1)
    booking_page.fill_guest_details(name, phone, email)
    booking_page.submit()

    assert booking_page.field_validation_message(field)


def test_booking_shows_error_for_one_seat_over_capacity(booking_page, browser):
    booking_page.select_schedule(1)
    booking_page.set_seats(4)
    booking_page.fill_guest_details(GUEST_NAME, GUEST_PHONE)
    booking_page.submit()

    assert booking_page.error_message() == "There are not enough seats available."
    assert urlsplit(browser.current_url).path == "/book"


def test_booking_shows_error_for_whitespace_only_guest_name(booking_page):
    booking_page.select_schedule(1)
    booking_page.fill_guest_details("   ", GUEST_PHONE)
    booking_page.submit()

    assert booking_page.error_message() == "Guest name and phone are required."


def test_booking_displays_empty_state_without_upcoming_schedules(booking_page, app):
    with app.app_context():
        db = get_db()
        with db:
            db.execute("UPDATE routes SET is_active = 0")
    booking_page.open()

    assert set(booking_page.schedule_options()) == {""}
    assert booking_page.empty_message() == "No upcoming schedules are available. Please check again later."


def test_signed_in_user_can_book_without_guest_details(signed_in_booking_page, browser):
    page = signed_in_booking_page
    assert page.booking_profile() == "Booking as Faseeh Member."
    assert not page.guest_details_visible()

    page.select_schedule(1)
    page.submit()

    assert re.fullmatch(CONFIRMATION, page.success_message())
    assert urlsplit(browser.current_url).path == "/my-tickets"
