
import pytest

from sct.data.db import get_db
from sct.services import accounts

from sct.tests.selenium.pages.selenuim_auth_page_zohaib import (
    LoginPage,
)

from sct.tests.selenium.pages.selenuim_tickets_page_zohaib import (
    TicketsPage,
)


USER_EMAIL = "zohaib@example.com"
OTHER_EMAIL = "other@example.com"
EMPTY_EMAIL = "empty@example.com"

PASSWORD = "test-pass-123"

OWNED_TICKET = "TCK-ZOHAIB-001"
OTHER_TICKET = "TCK-OTHER-001"


# ==========================================
# Reusable Test Fixtures
# ==========================================


@pytest.fixture
def ticket_users(app):
    with app.app_context():
        db = get_db()

        accounts.signup(
            db,
            "Zohaib",
            USER_EMAIL,
            "03001234567",
            PASSWORD,
        )

        accounts.signup(
            db,
            "Other User",
            OTHER_EMAIL,
            "",
            PASSWORD,
        )

        accounts.signup(
            db,
            "Empty User",
            EMPTY_EMAIL,
            "",
            PASSWORD,
        )

        db.executescript(
            """
            INSERT INTO vehicles
                (id, manufacture, year)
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
                destination_station_id,
                distance_km, route_id
            )
            VALUES (
                1, 1, 1,
                datetime('now', 'localtime', '+1 day'),
                datetime('now', 'localtime', '+1 day', '+1 hour'),
                2, 50, 1
            );
            """
        )

        owner_id = db.execute(
            "SELECT id FROM users WHERE email = ?",
            (USER_EMAIL,),
        ).fetchone()["id"]

        other_id = db.execute(
            "SELECT id FROM users WHERE email = ?",
            (OTHER_EMAIL,),
        ).fetchone()["id"]

        with db:
            db.executemany(
                """
                INSERT INTO tickets (
                    id, user_id, ticket_code,
                    price, seats, schedule_id
                )
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                [
                    (1, owner_id, OWNED_TICKET, 400, 2, 1),
                    (2, other_id, OTHER_TICKET, 200, 1, 1),
                ],
            )


@pytest.fixture
def login_page(browser, base_url, ticket_users):
    return LoginPage(browser, base_url)


@pytest.fixture
def tickets_page(browser, base_url, ticket_users):
    return TicketsPage(browser, base_url)


@pytest.fixture
def signed_in_tickets_page(login_page, tickets_page):
    # Existing LoginPage ko reuse karna.
    login_page.login(USER_EMAIL, PASSWORD)
    login_page.wait_for_path("/")

    tickets_page.open()

    return tickets_page


# ==========================================
# Part A - Ticket Display and Access
# ==========================================


def test_tickets_displays_owned_ticket(
    signed_in_tickets_page,
):
    page = signed_in_tickets_page

    assert page.wait_for_path("/my-tickets") == "/my-tickets"
    assert page.heading() == "My tickets"

    assert page.ticket_visible(OWNED_TICKET)
    assert page.ticket_count() == 1

    details = page.ticket_details(OWNED_TICKET)

    assert OWNED_TICKET in details
    assert "Fare: 400.00 PKR" in details
    assert "Seats\n2" in details
    assert "Central Terminal to Riverside" in details

    assert "Departure" in details
    assert "Booked" in details

    assert page.book_link_visible()


def test_tickets_hides_other_users_ticket(
    signed_in_tickets_page,
):
    page = signed_in_tickets_page

    assert page.ticket_visible(OWNED_TICKET)
    assert not page.ticket_visible(OTHER_TICKET)
    assert page.ticket_count() == 1


def test_tickets_displays_empty_state(
    login_page, tickets_page
):
    login_page.login(
        EMPTY_EMAIL,
        PASSWORD,
    )

    login_page.wait_for_path("/")

    tickets_page.open()

    assert tickets_page.heading() == "My tickets"
    assert tickets_page.ticket_count() == 0

    assert tickets_page.empty_message() == (
        "No tickets booked yet."
    )

    assert tickets_page.book_link_visible()


def test_tickets_redirects_unauthenticated_user(
    tickets_page,
):
    tickets_page.open()

    assert tickets_page.wait_for_path("/login") == "/login"

    assert tickets_page.error_message() == (
        "Please log in to view your tickets."
    )

    assert not tickets_page.ticket_visible(
        OWNED_TICKET
    )

# ==========================================
# Part B - Ticket Modification and BVA
# ==========================================


# BVA - Valid seat boundaries and fare calculation

@pytest.mark.parametrize(
    ("seats", "expected_fare"),
    [
        pytest.param(1, "200.00", id="minimum-seats"),
        pytest.param(2, "400.00", id="above-minimum"),
        pytest.param(3, "600.00", id="below-maximum"),
        pytest.param(4, "800.00", id="maximum-seats"),
    ],
)
def test_ticket_update_valid_seats(
    signed_in_tickets_page, seats, expected_fare
):
    page = signed_in_tickets_page

    page.open_edit_modal(1)

    # Modal mein existing seats show honi chahiye.
    assert page.current_seats(1) == "2"

    page.set_seats(1, seats)
    page.submit_edit(1)

    assert page.success_message() == "Ticket updated."

    assert page.wait_for_path(
        "/my-tickets"
    ) == "/my-tickets"

    details = page.ticket_details(OWNED_TICKET)

    assert f"Seats\n{seats}" in details
    assert f"Fare: {expected_fare} PKR" in details

    assert page.ticket_count() == 1
    assert not page.ticket_visible(OTHER_TICKET)
    assert not page.edit_modal_visible(1)


# BVA - Above maximum available capacity

def test_ticket_update_rejects_excess_capacity(
    signed_in_tickets_page,
):
    page = signed_in_tickets_page

    page.edit_ticket(1, 5)

    assert page.error_message() == (
        "There are not enough seats available."
    )

    assert page.wait_for_path(
        "/my-tickets"
    ) == "/my-tickets"

    # Failed update ke baad original ticket unchanged ho.
    details = page.ticket_details(OWNED_TICKET)

    assert "Seats\n2" in details
    assert "Fare: 400.00 PKR" in details

    assert page.ticket_count() == 1


# Client-side validation - Invalid seat inputs

@pytest.mark.parametrize(
    "seats",
    [
        pytest.param(0, id="zero-seats"),
        pytest.param("", id="empty-seats"),
    ],
)
def test_ticket_edit_browser_blocks_invalid_seats(
    signed_in_tickets_page, seats
):
    page = signed_in_tickets_page

    page.open_edit_modal(1)
    page.set_seats(1, seats)
    page.submit_edit(1)

    assert page.seats_validation_message(1)

    # Invalid form submit nahi hona chahiye.
    assert page.edit_modal_visible(1)

    page.close_edit_modal(1)

    details = page.ticket_details(OWNED_TICKET)

    assert "Seats\n2" in details
    assert "Fare: 400.00 PKR" in details


# Cancel editing without saving

def test_ticket_edit_cancel_preserves_original_data(
    signed_in_tickets_page,
):
    page = signed_in_tickets_page

    page.open_edit_modal(1)

    assert page.current_seats(1) == "2"

    page.set_seats(1, 4)
    page.close_edit_modal(1)

    assert not page.edit_modal_visible(1)

    details = page.ticket_details(OWNED_TICKET)

    assert "Seats\n2" in details
    assert "Fare: 400.00 PKR" in details

    # Page reload ke baad bhi original data rehna chahiye.
    page.open()

    details = page.ticket_details(OWNED_TICKET)

    assert "Seats\n2" in details
    assert "Fare: 400.00 PKR" in details

# ==========================================
# Part C - Ticket Cancellation
# ==========================================


# Negative confirmation - Cancellation dismissed

def test_ticket_cancellation_dismissed(
    signed_in_tickets_page,
):
    page = signed_in_tickets_page

    assert page.ticket_visible(OWNED_TICKET)

    page.request_cancellation(OWNED_TICKET)

    assert "cancel" in (
        page.cancellation_confirmation_message().lower()
    )

    page.dismiss_cancellation()

    assert page.ticket_visible(OWNED_TICKET)
    assert page.ticket_count() == 1

    details = page.ticket_details(OWNED_TICKET)

    assert "Seats\n2" in details
    assert "Fare: 400.00 PKR" in details

    # Reload ke baad bhi ticket unchanged rehna chahiye.
    page.open()

    assert page.ticket_visible(OWNED_TICKET)

    details = page.ticket_details(OWNED_TICKET)

    assert "Seats\n2" in details
    assert "Fare: 400.00 PKR" in details


# Positive confirmation - Successful cancellation

def test_ticket_cancellation_successful(
    signed_in_tickets_page,
):
    page = signed_in_tickets_page

    assert page.ticket_visible(OWNED_TICKET)

    page.request_cancellation(OWNED_TICKET)
    page.accept_cancellation()

    assert page.success_message() == "Ticket cancelled."

    assert page.wait_for_path(
        "/my-tickets"
    ) == "/my-tickets"

    assert page.wait_for_ticket_removal(OWNED_TICKET)
    assert not page.ticket_visible(OWNED_TICKET)

    assert page.ticket_count() == 0

    assert page.empty_message() == (
        "No tickets booked yet."
    )

    assert page.book_link_visible()

    # Reload ke baad cancelled ticket wapas nahi aana chahiye.
    page.open()

    assert not page.ticket_visible(OWNED_TICKET)
    assert page.ticket_count() == 0


# Data isolation - Other user's ticket remains unchanged

def test_ticket_cancellation_preserves_other_users_ticket(
    signed_in_tickets_page, login_page
):
    page = signed_in_tickets_page

    page.request_cancellation(OWNED_TICKET)
    page.accept_cancellation()

    assert page.success_message() == "Ticket cancelled."

    assert page.wait_for_ticket_removal(OWNED_TICKET)

    login_page.logout()

    # Doosray account se login karke uska ticket verify karna.
    login_page.login(
        OTHER_EMAIL,
        PASSWORD,
    )

    login_page.wait_for_path("/")

    page.open()

    assert page.ticket_visible(OTHER_TICKET)
    assert not page.ticket_visible(OWNED_TICKET)

    assert page.ticket_count() == 1

    details = page.ticket_details(OTHER_TICKET)

    assert "Seats\n1" in details
    assert "Fare: 200.00 PKR" in details
