
import pytest

from sct.data.db import get_db
from sct.services import accounts

from sct.tests.selenium.pages.selenuim_auth_page_zohaib import (
    LoginPage,
)

from sct.tests.selenium.pages.selenuim_admin_page_zohaib import (
    AdminPage,
)


USER_EMAIL = "zohaib@example.com"
USER_PASSWORD = "test-pass-123"

ADMIN_EMAIL = "admin@example.com"
ADMIN_PASSWORD = "admin-pass-123"


# ==========================================
# Reusable Test Fixtures
# ==========================================


@pytest.fixture
def admin_users(app):
    # Temporary database mein test accounts create karna.
    with app.app_context():
        db = get_db()

        accounts.signup(
            db,
            "Zohaib",
            USER_EMAIL,
            "03001234567",
            USER_PASSWORD,
        )

        accounts.create_admin(
            db,
            ADMIN_EMAIL,
            ADMIN_PASSWORD,
        )


@pytest.fixture
def login_page(browser, base_url, admin_users):
    return LoginPage(browser, base_url)


@pytest.fixture
def admin_page(browser, base_url, admin_users):
    return AdminPage(browser, base_url)


@pytest.fixture
def signed_in_admin_page(login_page, admin_page):
    # Existing LoginPage ko reuse karna.
    login_page.login(
        ADMIN_EMAIL,
        ADMIN_PASSWORD,
    )

    login_page.wait_for_path("/admin")

    admin_page.open()

    return admin_page


# ==========================================
# Part A - Administration Access Control
# ==========================================


def test_admin_redirects_guest_to_login(
    admin_page, login_page
):
    admin_page.open()

    assert admin_page.wait_for_path("/login") == "/login"

    assert admin_page.error_message() == (
        "Please log in as an administrator."
    )

    assert not admin_page.dashboard_visible()
    assert not login_page.is_logged_in()


def test_admin_denies_regular_user(
    admin_page, login_page
):
    login_page.login(
        USER_EMAIL,
        USER_PASSWORD,
    )

    login_page.wait_for_path("/")

    assert login_page.is_logged_in()
    assert not login_page.admin_link_visible()

    # Direct URL se restricted page access karna.
    admin_page.open()

    assert admin_page.wait_for_path("/admin") == "/admin"

    assert admin_page.forbidden_heading() == "Forbidden"

    assert "permission" in (
        admin_page.forbidden_message().lower()
    )

    assert not admin_page.dashboard_visible()
    assert login_page.is_logged_in()


def test_admin_dashboard_access_successful(
    signed_in_admin_page, login_page
):
    page = signed_in_admin_page

    assert page.wait_for_path("/admin") == "/admin"

    assert page.dashboard_visible()

    assert page.sidebar_heading() == "Admin Dashboard"

    assert page.heading() == "Admin control center"

    assert page.access_badge() == "Admin access"

    assert login_page.greeting() == "Hi, System Admin"

    assert login_page.admin_link_visible()


def test_admin_dashboard_tab_navigation(
    signed_in_admin_page,
):
    page = signed_in_admin_page

    assert page.dashboard_visible()

    assert page.visible_panels() == ["vehicles"]

    # Har tab select karne par sirf relevant panel show ho.
    for tab in AdminPage.TABS:
        page.select_tab(tab)

        assert page.panel_visible(tab)
        assert page.visible_panels() == [tab]


def test_admin_access_revoked_after_logout(
    signed_in_admin_page, login_page
):
    page = signed_in_admin_page

    assert page.dashboard_visible()
    assert login_page.is_logged_in()

    login_page.logout()

    assert login_page.wait_for_path("/") == "/"

    assert not login_page.is_logged_in()
    assert not login_page.admin_link_visible()

    page.open()

    assert page.wait_for_path("/login") == "/login"

    assert page.error_message() == (
        "Please log in as an administrator."
    )

    assert not page.dashboard_visible()

# ==========================================
# Part B - Route Management
# ==========================================


@pytest.fixture
def route_records(app):
    # Temporary database mein stations aur route banana.
    with app.app_context():
        db = get_db()

        with db:
            db.executemany(
                """
                INSERT INTO stations (
                    id, city, station_code, name
                )
                VALUES (?, ?, ?, ?)
                """,
                [
                    (
                        1, "Lahore", "LHR",
                        "Central Terminal",
                    ),
                    (
                        2, "Faisalabad", "FSD",
                        "Riverside",
                    ),
                    (
                        3, "Islamabad", "ISB",
                        "Capital Terminal",
                    ),
                ],
            )

            db.execute(
                """
                INSERT INTO routes (
                    id, start_station_id,
                    end_station_id, is_active
                )
                VALUES (1, 1, 2, 1)
                """
            )


@pytest.fixture
def routes_page(
    route_records, signed_in_admin_page
):
    page = signed_in_admin_page

    page.select_tab("routes")

    return page


# Positive testing - Create route

def test_admin_creates_valid_route(routes_page):
    page = routes_page

    assert len(page.route_rows()) == 1

    page.add_route(
        start=2,
        end=3,
        active=1,
    )

    assert page.success_message() == (
        "Action completed."
    )

    rows = page.route_rows()

    assert len(rows) == 2

    assert any(
        row[1:] == (
            "Riverside",
            "Capital Terminal",
            "Yes",
        )
        for row in rows
    )

    # Existing route bhi unchanged rehna chahiye.
    assert (
        "1",
        "Central Terminal",
        "Riverside",
        "Yes",
    ) in rows


# Negative testing - Same start and end station

def test_admin_rejects_same_station_route(
    routes_page,
):
    page = routes_page

    original_rows = page.route_rows()

    page.add_route(
        start=1,
        end=1,
        active=1,
    )

    assert page.error_message() == (
        "Choose different start and end stations."
    )

    assert page.route_rows() == original_rows


# Positive testing - Update route

def test_admin_updates_existing_route(
    routes_page,
):
    page = routes_page

    assert (
        "1",
        "Central Terminal",
        "Riverside",
        "Yes",
    ) in page.route_rows()

    page.update_route(
        route_id=1,
        start=1,
        end=3,
        active=0,
    )

    assert page.success_message() == (
        "Action completed."
    )

    assert page.route_rows() == [
        (
            "1",
            "Central Terminal",
            "Capital Terminal",
            "No",
        )
    ]

    # Reload ke baad updated data verify karna.
    page.open()
    page.select_tab("routes")

    assert page.route_rows() == [
        (
            "1",
            "Central Terminal",
            "Capital Terminal",
            "No",
        )
    ]


# Positive testing - Delete route

def test_admin_deletes_existing_route(
    routes_page,
):
    page = routes_page

    assert len(page.route_rows()) == 1

    page.request_route_deletion(1)

    assert page.confirmation_message() == (
        "Delete this route?"
    )

    page.accept_confirmation()

    assert page.success_message() == (
        "Action completed."
    )

    assert page.route_rows() == []

    # Reload ke baad deleted route wapas na aaye.
    page.open()
    page.select_tab("routes")

    assert page.route_rows() == []


# ==========================================
# Part C - Fare Management and BVA
# ==========================================


@pytest.fixture
def price_records(app):
    with app.app_context():
        db = get_db()

        with db:
            db.execute(
                """
                INSERT INTO prices (
                    id, amount, per_km, vehicle_type
                )
                VALUES (1, 100, 2, 'bus')
                """
            )


@pytest.fixture
def prices_page(
    price_records, signed_in_admin_page
):
    page = signed_in_admin_page

    page.select_tab("assignments")

    return page


# BVA - Valid fare boundaries

@pytest.mark.parametrize(
    "fare",
    [
        pytest.param("0", id="minimum-fare"),
        pytest.param("0.01", id="above-minimum"),
        pytest.param(
            "99999999.99",
            id="maximum-fare",
        ),
    ],
)
def test_admin_creates_valid_price(
    prices_page, fare
):
    page = prices_page

    assert len(page.price_rows()) == 1

    page.add_price(
        amount=fare,
        per_km=fare,
        vehicle_type="train",
    )

    assert page.success_message() == (
        "Action completed."
    )

    rows = page.price_rows()

    assert len(rows) == 2

    assert any(
        row[1:] == (
            "train",
            float(fare),
            float(fare),
        )
        for row in rows
    )

    assert (
        "1", "bus", 100.0, 2.0
    ) in rows


# BVA - Invalid fare boundaries

@pytest.mark.parametrize(
    ("field", "invalid_value"),
    [
        pytest.param(
            "amount",
            "-0.01",
            id="below-minimum",
        ),
        pytest.param(
            "per_km",
            "100000000.00",
            id="above-maximum",
        ),
    ],
)
def test_admin_browser_rejects_invalid_price(
    prices_page, field, invalid_value
):
    page = prices_page

    original_rows = page.price_rows()

    amount = (
        invalid_value
        if field == "amount"
        else "100"
    )

    per_km = (
        invalid_value
        if field == "per_km"
        else "2"
    )

    page.add_price(
        amount=amount,
        per_km=per_km,
        vehicle_type="train",
    )

    assert page.validation_message(
        page.PRICE_ADD_FORM,
        field,
    )

    assert page.price_rows() == original_rows

    page.open()
    page.select_tab("assignments")

    assert page.price_rows() == original_rows


# Positive testing - Update price

def test_admin_updates_existing_price(
    prices_page,
):
    page = prices_page

    assert page.price_rows() == [
        ("1", "bus", 100.0, 2.0)
    ]

    page.update_price(
        price_id=1,
        amount="150.50",
        per_km="3.25",
        vehicle_type="bus",
    )

    assert page.success_message() == (
        "Action completed."
    )

    expected_rows = [
        ("1", "bus", 150.50, 3.25)
    ]

    assert page.price_rows() == expected_rows

    page.open()
    page.select_tab("assignments")

    assert page.price_rows() == expected_rows


# Positive testing - Delete price

def test_admin_deletes_existing_price(
    prices_page,
):
    page = prices_page

    assert len(page.price_rows()) == 1

    page.request_price_deletion(1)

    assert page.confirmation_message() == (
        "Delete this price rule?"
    )

    page.accept_confirmation()

    assert page.success_message() == (
        "Action completed."
    )

    assert page.price_rows() == []

    page.open()
    page.select_tab("assignments")

    assert page.price_rows() == []

# ==========================================
# Part D - Schedule Management
# ==========================================


@pytest.fixture
def schedule_records(app, route_records):
    # Existing route fixture ko reuse karna.
    with app.app_context():
        db = get_db()

        db.executescript(
            """
            INSERT INTO vehicles (
                id, manufacture, year
            )
            VALUES
                (1, 'Toyota', 2020),
                (2, 'Siemens', 2023);

            INSERT INTO buses (
                id, bus_type, bus_no,
                capacity, vehicle_id
            )
            VALUES (
                1, 'ac', 'BUS-001', 5, 1
            );

            INSERT INTO trains (
                id, train_type, train_number,
                capacity, vehicle_id
            )
            VALUES (
                1, 'economy', 'TRAIN-001', 10, 2
            );

            INSERT INTO schedules (
                id, bus_id, train_id,
                from_station_id,
                departure_time,
                arrival_time,
                destination_station_id,
                distance_km,
                route_id
            )
            VALUES (
                1, 1, NULL, 1,
                '2035-06-14 10:00:00',
                '2035-06-14 12:00:00',
                2, 50, 1
            );
            """
        )

        db.commit()


@pytest.fixture
def schedules_page(
    schedule_records, signed_in_admin_page
):
    page = signed_in_admin_page

    page.select_tab("schedules")

    return page


@pytest.fixture
def schedule_data():
    return {
        "schedule_type": "bus",
        "vehicle_id": 1,
        "start": 1,
        "destination": 2,
        "departure": "2035-06-15T10:00",
        "arrival": "2035-06-15T12:00",
        "distance": "50",
        "route_id": 1,
    }


# Positive testing - Bus and train schedules

@pytest.mark.parametrize(
    "schedule_type",
    [
        pytest.param("bus", id="bus-schedule"),
        pytest.param("train", id="train-schedule"),
    ],
)
def test_admin_creates_valid_schedule(
    schedules_page,
    schedule_data,
    schedule_type,
):
    page = schedules_page

    assert len(page.schedule_rows()) == 1

    schedule_data["schedule_type"] = schedule_type

    page.add_schedule(**schedule_data)

    assert page.success_message() == (
        "Action completed."
    )

    rows = page.schedule_rows()

    assert len(rows) == 2

    new_row = next(
        row
        for row in rows
        if row[0] != "1"
    )

    assert new_row[1:] == (
        "Central Terminal",
        "Riverside",
        "2035-06-15 10:00:00",
    )

    # Edit modal se saved schedule details verify karna.
    values = page.schedule_values(new_row[0])

    assert values["schedule_type"] == schedule_type

    if schedule_type == "bus":
        assert values["bus_id"] == "1"
        assert values["train_id"] == ""
    else:
        assert values["train_id"] == "1"
        assert values["bus_id"] == ""

    assert values["departure_time"] == (
        "2035-06-15T10:00"
    )

    assert values["arrival_time"] == (
        "2035-06-15T12:00"
    )

    assert float(values["distance_km"]) == 50.0
    assert values["route_id"] == "1"


# Negative testing - Invalid schedule times

@pytest.mark.parametrize(
    "arrival",
    [
        pytest.param(
            "2035-06-15T10:00",
            id="arrival-equals-departure",
        ),
        pytest.param(
            "2035-06-15T09:59",
            id="arrival-before-departure",
        ),
    ],
)
def test_admin_rejects_invalid_schedule_times(
    schedules_page,
    schedule_data,
    arrival,
):
    page = schedules_page

    original_rows = page.schedule_rows()

    schedule_data["arrival"] = arrival

    page.add_schedule(**schedule_data)

    assert page.error_message() == (
        "Arrival must be after departure."
    )

    assert page.schedule_rows() == original_rows


# Negative testing - Route and station mismatch

def test_admin_rejects_schedule_route_mismatch(
    schedules_page,
    schedule_data,
):
    page = schedules_page

    original_rows = page.schedule_rows()

    # Route 1 ka destination station 2 hai.
    schedule_data["destination"] = 3

    page.add_schedule(**schedule_data)

    assert page.error_message() == (
        "The schedule stations must match the route."
    )

    assert page.schedule_rows() == original_rows


# Browser-side validation - Invalid distance

def test_admin_browser_rejects_zero_distance(
    schedules_page,
    schedule_data,
):
    page = schedules_page

    original_rows = page.schedule_rows()

    schedule_data["distance"] = "0"

    page.add_schedule(**schedule_data)

    assert page.validation_message(
        page.SCHEDULE_ADD_FORM,
        "distance_km",
    )

    assert page.schedule_rows() == original_rows

    page.open()
    page.select_tab("schedules")

    assert page.schedule_rows() == original_rows


# Positive testing - Update schedule

def test_admin_updates_existing_schedule(
    schedules_page,
    schedule_data,
):
    page = schedules_page

    assert page.schedule_rows() == [
        (
            "1",
            "Central Terminal",
            "Riverside",
            "2035-06-14 10:00:00",
        )
    ]

    schedule_data.update(
        {
            "departure": "2035-06-15T11:00",
            "arrival": "2035-06-15T14:00",
            "distance": "75",
        }
    )

    page.update_schedule(
        schedule_id=1,
        **schedule_data,
    )

    assert page.success_message() == (
        "Action completed."
    )

    expected_rows = [
        (
            "1",
            "Central Terminal",
            "Riverside",
            "2035-06-15 11:00:00",
        )
    ]

    assert page.schedule_rows() == expected_rows

    # Reload ke baad saved values verify karna.
    page.open()
    page.select_tab("schedules")

    assert page.schedule_rows() == expected_rows

    values = page.schedule_values(1)

    assert values["departure_time"] == (
        "2035-06-15T11:00"
    )

    assert values["arrival_time"] == (
        "2035-06-15T14:00"
    )

    assert float(values["distance_km"]) == 75.0
    assert values["bus_id"] == "1"
    assert values["route_id"] == "1"


# Positive testing - Delete schedule

def test_admin_deletes_existing_schedule(
    schedules_page,
):
    page = schedules_page

    assert len(page.schedule_rows()) == 1

    page.request_schedule_deletion(1)

    assert page.confirmation_message() == (
        "Delete this schedule?"
    )

    page.accept_confirmation()

    assert page.success_message() == (
        "Action completed."
    )

    assert page.schedule_rows() == []

    page.open()
    page.select_tab("schedules")

    assert page.schedule_rows() == []
