
import sqlite3

import pytest
from werkzeug.security import check_password_hash
from datetime import datetime, timedelta
from sct.services import accounts, admin


ADMIN_EMAIL = "admin@example.com"
ADMIN_PASSWORD = "admin-pass-123"


# ==========================================
# Part A - Admin Account and Role Tests
# ==========================================


# Positive test - Admin account creation

def test_create_admin_valid_account(db):
    accounts.create_admin(
        db,
        ADMIN_EMAIL,
        ADMIN_PASSWORD,
    )

    user = db.execute(
        "SELECT * FROM users WHERE email = ?",
        (ADMIN_EMAIL,),
    ).fetchone()

    assert user is not None
    assert user["full_name"] == "System Admin"
    assert user["email"] == ADMIN_EMAIL
    assert user["role"] == "admin"
    assert user["phone"] is None
    assert user["is_guest"] == 0

    # Password plain text mein store nahi hona chahiye.
    assert user["password_hash"] != ADMIN_PASSWORD

    assert check_password_hash(
        user["password_hash"],
        ADMIN_PASSWORD,
    )


# BVA - Minimum password length

@pytest.mark.parametrize(
    "password",
    [
        pytest.param("a" * 8, id="8-character-password"),
        pytest.param("a" * 9, id="9-character-password"),
    ],
)
def test_create_admin_accepts_password_boundary(db, password):
    accounts.create_admin(
        db,
        ADMIN_EMAIL,
        password,
    )

    user = accounts.authenticate(
        db,
        ADMIN_EMAIL,
        password,
    )

    assert user is not None
    assert user["role"] == "admin"


def test_create_admin_rejects_short_password(db):
    with pytest.raises(
        ValueError,
        match="Use a password of at least 8 characters.",
    ):
        accounts.create_admin(
            db,
            ADMIN_EMAIL,
            "a" * 7,
        )

    assert db.execute(
        "SELECT COUNT(*) FROM users"
    ).fetchone()[0] == 0


# ECP - Invalid email formats

@pytest.mark.parametrize(
    "email",
    [
        pytest.param("", id="empty-email"),
        pytest.param("   ", id="whitespace-email"),
        pytest.param("invalid-email", id="missing-at-sign"),
        pytest.param("admin@example", id="missing-domain-suffix"),
    ],
)
def test_create_admin_rejects_invalid_email(db, email):
    with pytest.raises(
        ValueError,
        match="Enter a valid admin email of at most 180 characters.",
    ):
        accounts.create_admin(
            db,
            email,
            ADMIN_PASSWORD,
        )

    assert db.execute(
        "SELECT COUNT(*) FROM users"
    ).fetchone()[0] == 0


# BVA - Maximum email length

@pytest.mark.parametrize(
    "length",
    [
        pytest.param(179, id="179-character-email"),
        pytest.param(180, id="180-character-email"),
    ],
)
def test_create_admin_accepts_email_boundary(db, length):
    suffix = "@example.com"
    email = "a" * (length - len(suffix)) + suffix

    assert len(email) == length

    accounts.create_admin(
        db,
        email,
        ADMIN_PASSWORD,
    )

    user = db.execute(
        "SELECT * FROM users WHERE email = ?",
        (email,),
    ).fetchone()

    assert user is not None
    assert user["role"] == "admin"
    assert user["email"] == email


def test_create_admin_rejects_email_above_limit(db):
    suffix = "@example.com"
    email = "a" * (181 - len(suffix)) + suffix

    assert len(email) == 181

    with pytest.raises(
        ValueError,
        match="Enter a valid admin email of at most 180 characters.",
    ):
        accounts.create_admin(
            db,
            email,
            ADMIN_PASSWORD,
        )

    assert db.execute(
        "SELECT COUNT(*) FROM users"
    ).fetchone()[0] == 0


# Email normalization

def test_create_admin_trims_email_whitespace(db):
    accounts.create_admin(
        db,
        "  " + ADMIN_EMAIL + "  ",
        ADMIN_PASSWORD,
    )

    user = db.execute(
        "SELECT * FROM users"
    ).fetchone()

    assert user["email"] == ADMIN_EMAIL
    assert user["role"] == "admin"


# Duplicate account validation

@pytest.mark.parametrize(
    "email",
    [
        pytest.param(ADMIN_EMAIL, id="duplicate-email"),
        pytest.param(
            ADMIN_EMAIL.upper(),
            id="case-insensitive-duplicate",
        ),
    ],
)
def test_create_admin_rejects_duplicate_email(db, email):
    accounts.create_admin(
        db,
        ADMIN_EMAIL,
        ADMIN_PASSWORD,
    )

    with pytest.raises(sqlite3.IntegrityError):
        accounts.create_admin(
            db,
            email,
            "different-password",
        )

    # Original account unchanged rehna chahiye.
    assert db.execute(
        "SELECT COUNT(*) FROM users"
    ).fetchone()[0] == 1

    assert accounts.authenticate(
        db,
        ADMIN_EMAIL,
        ADMIN_PASSWORD,
    ) is not None

    assert accounts.authenticate(
        db,
        ADMIN_EMAIL,
        "different-password",
    ) is None

    assert not db.in_transaction


# Reusable fixture - Different account roles

@pytest.fixture
def admin_roles_db(db):
    with db:
        db.executemany(
            """
            INSERT INTO users
                (id, full_name, email, role, is_guest)
            VALUES (?, ?, ?, ?, ?)
            """,
            [
                (1, "Admin User", "admin@example.com", "admin", 0),
                (2, "Regular User", "user@example.com", "user", 0),
                (3, "Guest User", None, "user", 1),
            ],
        )

    return db


# ECP - Administrator authorization

@pytest.mark.parametrize(
    ("user_id", "expected"),
    [
        pytest.param(1, True, id="administrator"),
        pytest.param(2, False, id="regular-user"),
        pytest.param(3, False, id="guest-user"),
        pytest.param(999, False, id="unknown-user"),
    ],
)
def test_is_admin_by_user_role(
    admin_roles_db, user_id, expected
):
    result = accounts.is_admin(
        admin_roles_db,
        user_id,
    )

    assert result is expected



# ==========================================
# Part B - Administrative Field Validation
# ==========================================


# BVA - Valid integer boundaries

@pytest.mark.parametrize(
    ("field", "value", "expected"),
    [
        ("capacity", "1", 1),
        ("capacity", "2", 2),
        ("experience_years", "0", 0),
        ("experience_years", "1", 1),
        ("year", "9998", 9998),
        ("year", "9999", 9999),
        ("is_active", "0", 0),
        ("is_active", "1", 1),
        ("vehicle_id", "1", 1),
        ("vehicle_id", "2147483647", 2147483647),
        ("capacity", "2147483647", 2147483647),
        ("order_no", "1", 1),
    ],
)
def test_field_value_accepts_integer_boundaries(
    field, value, expected
):
    result = admin.field_value(
        {field: value},
        field,
        "",
    )

    assert result == expected
    assert type(result) is int


# BVA - Invalid integer boundaries

@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("capacity", "0"),
        ("experience_years", "-1"),
        ("year", "10000"),
        ("is_active", "2"),
        ("vehicle_id", "0"),
        ("vehicle_id", "2147483648"),
        ("capacity", "2147483648"),
        ("year", "0"),
        ("order_no", "0"),
        ("is_active", "-1"),
    ],
)
def test_field_value_rejects_integer_boundaries(field, value):
    with pytest.raises(ValueError, match="must be between"):
        admin.field_value(
            {field: value},
            field,
            "",
        )


# BVA - Valid decimal boundaries

@pytest.mark.parametrize(
    ("field", "value", "expected"),
    [
        ("amount", "0", 0.0),
        ("amount", "0.01", 0.01),
        ("amount", "99999999.98", 99999999.98),
        ("amount", "99999999.99", 99999999.99),
        ("per_km", "0", 0.0),
        ("per_km", "0.01", 0.01),
        ("distance_km", "0.01", 0.01),
    ],
)
def test_field_value_accepts_decimal_boundaries(
    field, value, expected
):
    result = admin.field_value(
        {field: value},
        field,
        "",
    )

    assert result == pytest.approx(expected)
    assert type(result) is float


# BVA and ECP - Invalid decimal values

@pytest.mark.parametrize(
    ("field", "value", "message"),
    [
        ("amount", "-0.01", "Enter a valid nonnegative number."),
        ("amount", "100000000", "Enter a valid nonnegative number."),
        ("amount", "NaN", "Enter a valid nonnegative number."),
        ("amount", "Infinity", "Enter a valid nonnegative number."),
        ("distance_km", "-0.01", "Enter a valid nonnegative number."),
        ("distance_km", "0", "Distance must be greater than zero."),
        ("per_km", "-0.01", "Enter a valid nonnegative number."),
    ],
)
def test_field_value_rejects_invalid_decimals(
    field, value, message
):
    with pytest.raises(ValueError, match=message):
        admin.field_value(
            {field: value},
            field,
            "",
        )


def test_field_value_rejects_nonnumeric_decimal():
    with pytest.raises(ValueError):
        admin.field_value(
            {"amount": "abc"},
            "amount",
            "price",
        )


# ECP - Valid choices

@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("status", "active"),
        ("bus_type", "ac"),
        ("train_type", "luxury"),
        ("vehicle_type", "bus"),
    ],
)
def test_field_value_accepts_valid_choices(field, value):
    result = admin.field_value(
        {field: value},
        field,
        "",
    )

    assert result == value


# ECP - Invalid choices

@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("status", "unknown"),
        ("bus_type", "invalid"),
        ("train_type", "premium"),
        ("vehicle_type", "airplane"),
    ],
)
def test_field_value_rejects_invalid_choices(field, value):
    with pytest.raises(ValueError, match="Select a valid"):
        admin.field_value(
            {field: value},
            field,
            "",
        )


# Required field validation

@pytest.mark.parametrize(
    "form",
    [
        pytest.param({}, id="missing-field"),
        pytest.param({"capacity": "   "}, id="whitespace-field"),
    ],
)
def test_field_value_rejects_missing_required_value(form):
    with pytest.raises(
        ValueError,
        match="Enter a value for capacity.",
    ):
        admin.field_value(
            form,
            "capacity",
            "bus",
        )


# ECP - Invalid integer formats

@pytest.mark.parametrize(
    "value",
    [
        pytest.param("1.5", id="decimal-input"),
        pytest.param("abc", id="alphabetic-input"),
    ],
)
def test_field_value_rejects_noninteger_input(value):
    with pytest.raises(
        ValueError,
        match="Enter a whole number for capacity.",
    ):
        admin.field_value(
            {"capacity": value},
            "capacity",
            "bus",
        )


# Text normalization

def test_field_value_trims_text_whitespace():
    result = admin.field_value(
        {"manufacture": "  Toyota  "},
        "manufacture",
        "vehicle",
    )

    assert result == "Toyota"


# Date and time validation

def test_field_value_accepts_local_datetime():
    result = admin.field_value(
        {"departure_time": "2030-06-15T10:30"},
        "departure_time",
        "schedule",
    )

    assert result == "2030-06-15 10:30:00"


def test_field_value_rejects_invalid_datetime():
    with pytest.raises(ValueError):
        admin.field_value(
            {"departure_time": "invalid-date"},
            "departure_time",
            "schedule",
        )


def test_field_value_rejects_timezone_aware_datetime():
    with pytest.raises(
        ValueError,
        match="Use a local departure or arrival time.",
    ):
        admin.field_value(
            {
                "arrival_time": "2030-06-15T12:30:00+05:00"
            },
            "arrival_time",
            "schedule",
        )


# Schedule transport selection

@pytest.mark.parametrize(
    ("schedule_type", "selected", "ignored"),
    [
        ("bus", "bus_id", "train_id"),
        ("train", "train_id", "bus_id"),
    ],
)
def test_field_value_selects_correct_transport(
    schedule_type, selected, ignored
):
    form = {
        "schedule_type": schedule_type,
        "bus_id": "1",
        "train_id": "2",
    }

    selected_value = admin.field_value(
        form,
        selected,
        "schedule",
    )

    ignored_value = admin.field_value(
        form,
        ignored,
        "schedule",
    )

    assert selected_value == int(form[selected])

    # Doosri transport type ki ID ignore honi chahiye.
    assert ignored_value is None



# ==========================================
# Part C - Administrative CRUD Operations
# ==========================================


@pytest.fixture
def admin_db(db):
    db.execute("PRAGMA foreign_keys = ON")
    return db


# Reusable test data for different entities

CRUD_CASES = [
    pytest.param(
        "station",
        "stations",
        {
            "city": "Lahore",
            "station_code": "LHR",
            "name": "Central Terminal",
        },
        {
            "name": "Updated Terminal",
        },
        id="station",
    ),
    pytest.param(
        "vehicle",
        "vehicles",
        {
            "status": "active",
            "manufacture": "Toyota",
            "year": "2020",
        },
        {
            "status": "inactive",
            "year": "2024",
        },
        id="vehicle",
    ),
    pytest.param(
        "driver",
        "drivers",
        {
            "experience_years": "5",
            "dname": "Test Driver",
            "phone": "03001234567",
        },
        {
            "experience_years": "8",
            "dname": "Updated Driver",
        },
        id="driver",
    ),
    pytest.param(
        "price",
        "prices",
        {
            "amount": "100",
            "per_km": "2.5",
            "vehicle_type": "bus",
        },
        {
            "amount": "150",
            "per_km": "3.5",
        },
        id="price",
    ),
]


def read_admin_records(db, table):
    # Table names test data se aate hain.
    return db.execute(
        f"SELECT * FROM {table} ORDER BY id"
    ).fetchall()


def assert_record_values(record, expected):
    for field, value in expected.items():
        assert str(record[field]) == str(value)


# Positive testing - Create records

@pytest.mark.parametrize(
    ("entity", "table", "values", "updates"),
    CRUD_CASES,
)
def test_admin_creates_record(
    admin_db, entity, table, values, updates
):
    assert read_admin_records(admin_db, table) == []

    admin.save_record(
        admin_db,
        {
            "action": f"add_{entity}",
            **values,
        },
    )

    records = read_admin_records(admin_db, table)

    assert len(records) == 1
    assert records[0]["id"] > 0
    assert_record_values(records[0], values)

    assert not admin_db.in_transaction


# Positive testing - Update records

@pytest.mark.parametrize(
    ("entity", "table", "values", "updates"),
    CRUD_CASES,
)
def test_admin_updates_record(
    admin_db, entity, table, values, updates
):
    admin.save_record(
        admin_db,
        {
            "action": f"add_{entity}",
            **values,
        },
    )

    record_id = read_admin_records(admin_db, table)[0]["id"]

    updated_values = {**values, **updates}

    admin.save_record(
        admin_db,
        {
            "action": f"update_{entity}",
            "id": str(record_id),
            **updated_values,
        },
    )

    records = read_admin_records(admin_db, table)

    # Update se duplicate record create nahi hona chahiye.
    assert len(records) == 1
    assert records[0]["id"] == record_id

    assert_record_values(records[0], updated_values)

    assert not admin_db.in_transaction


# Positive testing - Delete records

@pytest.mark.parametrize(
    ("entity", "table", "values", "updates"),
    CRUD_CASES,
)
def test_admin_deletes_record(
    admin_db, entity, table, values, updates
):
    admin.save_record(
        admin_db,
        {
            "action": f"add_{entity}",
            **values,
        },
    )

    record_id = read_admin_records(admin_db, table)[0]["id"]

    admin.save_record(
        admin_db,
        {
            "action": f"delete_{entity}",
            "id": str(record_id),
        },
    )

    assert read_admin_records(admin_db, table) == []
    assert not admin_db.in_transaction


# Action alias - set_price

def test_admin_accepts_set_price_alias(admin_db):
    admin.save_record(
        admin_db,
        {
            "action": "set_price",
            "amount": "100",
            "per_km": "2",
            "vehicle_type": "train",
        },
    )

    prices = read_admin_records(admin_db, "prices")

    assert len(prices) == 1
    assert prices[0]["amount"] == 100
    assert prices[0]["per_km"] == 2
    assert prices[0]["vehicle_type"] == "train"


# Negative testing - Missing records

@pytest.mark.parametrize(
    "action",
    [
        "update_station",
        "delete_station",
    ],
)
def test_admin_rejects_nonexistent_record(admin_db, action):
    admin.save_record(
        admin_db,
        {
            "action": "add_station",
            "city": "Lahore",
            "station_code": "LHR",
            "name": "Central Terminal",
        },
    )

    before = [
        tuple(record)
        for record in read_admin_records(admin_db, "stations")
    ]

    with pytest.raises(ValueError, match="Record not found."):
        admin.save_record(
            admin_db,
            {
                "action": action,
                "id": "999",
                "city": "Karachi",
                "station_code": "KHI",
                "name": "Test Terminal",
            },
        )

    after = [
        tuple(record)
        for record in read_admin_records(admin_db, "stations")
    ]

    assert after == before
    assert not admin_db.in_transaction


# ECP - Unsupported administrative actions

@pytest.mark.parametrize(
    "action",
    [
        pytest.param("add_unknown", id="unknown-entity"),
        pytest.param("invalid_station", id="unknown-operation"),
    ],
)
def test_admin_rejects_unknown_action(admin_db, action):
    with pytest.raises(
        ValueError,
        match="Unknown admin action.",
    ):
        admin.save_record(
            admin_db,
            {"action": action},
        )

    assert not admin_db.in_transaction


# Database integrity - Duplicate station code

def test_admin_rejects_duplicate_station_code(admin_db):
    admin.save_record(
        admin_db,
        {
            "action": "add_station",
            "city": "Lahore",
            "station_code": "LHR",
            "name": "Central Terminal",
        },
    )

    with pytest.raises(sqlite3.IntegrityError):
        admin.save_record(
            admin_db,
            {
                "action": "add_station",
                "city": "Karachi",
                "station_code": "LHR",
                "name": "Duplicate Terminal",
            },
        )

    stations = read_admin_records(admin_db, "stations")

    assert len(stations) == 1
    assert stations[0]["name"] == "Central Terminal"
    assert stations[0]["city"] == "Lahore"
    assert not admin_db.in_transaction


# Database integrity - Invalid foreign key

def test_admin_rejects_bus_with_unknown_vehicle(admin_db):
    with pytest.raises(sqlite3.IntegrityError):
        admin.save_record(
            admin_db,
            {
                "action": "add_bus",
                "bus_type": "ac",
                "bus_no": "BUS-TEST-01",
                "capacity": "40",
                "vehicle_id": "999",
            },
        )

    assert read_admin_records(admin_db, "buses") == []
    assert not admin_db.in_transaction



# ==========================================
# Part D - Routes, Schedules and Dashboard
# ==========================================


@pytest.fixture
def transport_db(admin_db):
    admin_db.executescript(
        """
        INSERT INTO stations (id, city, station_code, name)
        VALUES
            (1, 'Lahore', 'LHR', 'Central Terminal'),
            (2, 'Faisalabad', 'FSD', 'Riverside'),
            (3, 'Islamabad', 'ISB', 'Capital Terminal');

        INSERT INTO vehicles (id, manufacture, year)
        VALUES
            (1, 'Toyota', 2020),
            (2, 'Hyundai', 2022),
            (3, 'Siemens', 2023);

        INSERT INTO buses
            (id, bus_type, bus_no, capacity, vehicle_id)
        VALUES
            (1, 'ac', 'BUS-001', 5, 1),
            (2, 'ac', 'BUS-002', 2, 2);

        INSERT INTO trains
            (id, train_type, train_number, capacity, vehicle_id)
        VALUES
            (1, 'economy', 'TRAIN-001', 5, 3);

        INSERT INTO routes
            (id, start_station_id, end_station_id, is_active)
        VALUES (1, 1, 2, 1);

        INSERT INTO users (id, full_name, email)
        VALUES (1, 'Test Passenger', 'passenger@example.com');

        INSERT INTO prices (amount, per_km, vehicle_type)
        VALUES (100, 2, 'bus');
        """
    )

    admin_db.commit()

    return admin_db


# Reusable schedule form

def make_schedule_form(
    schedule_type="bus",
    arrival_offset=60,
):
    departure = (
        datetime.now() + timedelta(days=1)
    ).replace(second=0, microsecond=0)

    arrival = departure + timedelta(
        minutes=arrival_offset
    )

    return {
        "action": "add_schedule",
        "schedule_type": schedule_type,
        "bus_id": "1",
        "train_id": "1",
        "from_station_id": "1",
        "destination_station_id": "2",
        "departure_time": departure.isoformat(
            timespec="minutes"
        ),
        "arrival_time": arrival.isoformat(
            timespec="minutes"
        ),
        "distance_km": "50",
        "route_id": "1",
    }


def create_test_schedule(db, schedule_type="bus"):
    form = make_schedule_form(schedule_type)

    admin.save_record(db, form)

    schedule_id = db.execute(
        "SELECT MAX(id) FROM schedules"
    ).fetchone()[0]

    return schedule_id, form


def seed_booked_schedule(db, schedule_type="bus"):
    schedule_id, form = create_test_schedule(
        db, schedule_type
    )

    with db:
        db.execute(
            """
            INSERT INTO tickets
                (user_id, ticket_code, price, seats, schedule_id)
            VALUES (1, 'ADMIN-TEST-001', 600, 3, ?)
            """,
            (schedule_id,),
        )

    return schedule_id, form


# ==========================================
# Route Validation
# ==========================================


@pytest.mark.parametrize("is_active", ["0", "1"])
def test_admin_creates_valid_route(transport_db, is_active):
    admin.save_record(
        transport_db,
        {
            "action": "add_route",
            "start_station_id": "2",
            "end_station_id": "3",
            "is_active": is_active,
        },
    )

    route = transport_db.execute(
        "SELECT * FROM routes ORDER BY id DESC LIMIT 1"
    ).fetchone()

    assert route["start_station_id"] == 2
    assert route["end_station_id"] == 3
    assert route["is_active"] == int(is_active)


def test_admin_rejects_identical_route_stations(transport_db):
    with pytest.raises(
        ValueError,
        match="Choose different start and end stations.",
    ):
        admin.save_record(
            transport_db,
            {
                "action": "add_route",
                "start_station_id": "1",
                "end_station_id": "1",
                "is_active": "1",
            },
        )

    assert len(
        read_admin_records(transport_db, "routes")
    ) == 1

    assert not transport_db.in_transaction


def test_admin_updates_route_without_changing_stations(
    transport_db,
):
    create_test_schedule(transport_db)

    admin.save_record(
        transport_db,
        {
            "action": "update_route",
            "id": "1",
            "start_station_id": "1",
            "end_station_id": "2",
            "is_active": "0",
        },
    )

    route = transport_db.execute(
        "SELECT * FROM routes WHERE id = 1"
    ).fetchone()

    assert route["is_active"] == 0
    assert route["start_station_id"] == 1
    assert route["end_station_id"] == 2


def test_admin_rejects_route_change_with_existing_schedule(
    transport_db,
):
    create_test_schedule(transport_db)

    with pytest.raises(
        ValueError,
        match="This route has schedules with different stations.",
    ):
        admin.save_record(
            transport_db,
            {
                "action": "update_route",
                "id": "1",
                "start_station_id": "1",
                "end_station_id": "3",
                "is_active": "1",
            },
        )

    route = transport_db.execute(
        "SELECT * FROM routes WHERE id = 1"
    ).fetchone()

    assert route["end_station_id"] == 2
    assert not transport_db.in_transaction


# ==========================================
# Schedule Validation and BVA
# ==========================================


@pytest.mark.parametrize(
    "offset",
    [
        pytest.param(-1, id="arrival-before-departure"),
        pytest.param(0, id="arrival-equals-departure"),
    ],
)
def test_admin_rejects_invalid_arrival_time(
    transport_db, offset
):
    form = make_schedule_form(
        arrival_offset=offset
    )

    with pytest.raises(
        ValueError,
        match="Arrival must be after departure.",
    ):
        admin.save_record(transport_db, form)

    assert read_admin_records(
        transport_db, "schedules"
    ) == []

    assert not transport_db.in_transaction


def test_admin_accepts_arrival_after_departure(transport_db):
    form = make_schedule_form(
        arrival_offset=1
    )

    admin.save_record(transport_db, form)

    schedule = read_admin_records(
        transport_db, "schedules"
    )[0]

    departure = datetime.fromisoformat(
        schedule["departure_time"]
    )

    arrival = datetime.fromisoformat(
        schedule["arrival_time"]
    )

    assert arrival - departure == timedelta(minutes=1)
    assert schedule["bus_id"] == 1
    assert schedule["train_id"] is None


def test_admin_creates_train_schedule(transport_db):
    schedule_id, _ = create_test_schedule(
        transport_db, "train"
    )

    schedule = transport_db.execute(
        "SELECT * FROM schedules WHERE id = ?",
        (schedule_id,),
    ).fetchone()

    assert schedule["train_id"] == 1
    assert schedule["bus_id"] is None
    assert schedule["route_id"] == 1
    assert schedule["distance_km"] == 50


@pytest.mark.parametrize(
    ("field", "value"),
    [
        pytest.param(
            "route_id", "999",
            id="unknown-route",
        ),
        pytest.param(
            "destination_station_id", "3",
            id="wrong-destination",
        ),
        pytest.param(
            "from_station_id", "3",
            id="wrong-start-station",
        ),
    ],
)
def test_admin_rejects_schedule_route_mismatch(
    transport_db, field, value
):
    form = make_schedule_form()
    form[field] = value

    with pytest.raises(
        ValueError,
        match="The schedule stations must match the route.",
    ):
        admin.save_record(transport_db, form)

    assert read_admin_records(
        transport_db, "schedules"
    ) == []

    assert not transport_db.in_transaction


def test_admin_rejects_invalid_schedule_type(transport_db):
    form = make_schedule_form()
    form["schedule_type"] = "airplane"

    with pytest.raises(
        ValueError,
        match="Select a bus or train.",
    ):
        admin.save_record(transport_db, form)

    assert read_admin_records(
        transport_db, "schedules"
    ) == []


# ==========================================
# Booked Seat Capacity - BVA
# ==========================================


@pytest.mark.parametrize(
    "vehicle_type",
    ["bus", "train"],
)
@pytest.mark.parametrize(
    ("capacity", "accepted"),
    [
        pytest.param(2, False, id="below-booked-seats"),
        pytest.param(3, True, id="equal-to-booked-seats"),
        pytest.param(4, True, id="above-booked-seats"),
    ],
)
def test_admin_vehicle_capacity_boundary(
    transport_db, vehicle_type, capacity, accepted
):
    seed_booked_schedule(
        transport_db, vehicle_type
    )

    if vehicle_type == "bus":
        table = "buses"

        form = {
            "action": "update_bus",
            "id": "1",
            "bus_type": "ac",
            "bus_no": "BUS-001",
            "capacity": str(capacity),
            "vehicle_id": "1",
        }

    else:
        table = "trains"

        form = {
            "action": "update_train",
            "id": "1",
            "train_type": "economy",
            "train_number": "TRAIN-001",
            "capacity": str(capacity),
            "vehicle_id": "3",
        }

    if accepted:
        admin.save_record(transport_db, form)
        expected_capacity = capacity

    else:
        with pytest.raises(
            ValueError,
            match=(
                "Capacity cannot be smaller than "
                "the number of booked seats."
            ),
        ):
            admin.save_record(transport_db, form)

        expected_capacity = 5

    vehicle = transport_db.execute(
        f"SELECT * FROM {table} WHERE id = 1"
    ).fetchone()

    assert vehicle["capacity"] == expected_capacity

    ticket = transport_db.execute(
        "SELECT * FROM tickets"
    ).fetchone()

    assert ticket["seats"] == 3
    assert ticket["price"] == 600
    assert not transport_db.in_transaction


def test_admin_rejects_schedule_with_smaller_vehicle(
    transport_db,
):
    schedule_id, form = seed_booked_schedule(
        transport_db
    )

    form.update(
        {
            "action": "update_schedule",
            "id": str(schedule_id),
            "bus_id": "2",
        }
    )

    # Second bus ki capacity sirf 2 hai.
    with pytest.raises(
        ValueError,
        match=(
            "Capacity cannot be smaller than "
            "the number of booked seats."
        ),
    ):
        admin.save_record(transport_db, form)

    schedule = transport_db.execute(
        "SELECT * FROM schedules WHERE id = ?",
        (schedule_id,),
    ).fetchone()

    # Failed update ke baad original bus restore honi chahiye.
    assert schedule["bus_id"] == 1
    assert not transport_db.in_transaction


# ==========================================
# Dashboard Read Operations
# ==========================================


def test_admin_dashboard_empty_database(admin_db):
    dashboard = admin.dashboard_data(admin_db)

    expected_categories = {
        "buses",
        "trains",
        "vehicles",
        "busAssignments",
        "trainAssignments",
        "drivers",
        "stations",
        "stops",
        "routes",
        "schedules",
        "prices",
        "routeStops",
        "busDrivers",
        "trainDrivers",
    }

    assert set(dashboard) == expected_categories

    assert all(
        records == []
        for records in dashboard.values()
    )


def test_admin_dashboard_returns_seeded_records(transport_db):
    create_test_schedule(transport_db)

    dashboard = admin.dashboard_data(transport_db)

    assert len(dashboard["vehicles"]) == 3
    assert len(dashboard["buses"]) == 2
    assert len(dashboard["trains"]) == 1
    assert len(dashboard["stations"]) == 3
    assert len(dashboard["routes"]) == 1
    assert len(dashboard["schedules"]) == 1
    assert len(dashboard["prices"]) == 1

    route = dashboard["routes"][0]

    assert route["start_station"] == "Central Terminal"
    assert route["end_station"] == "Riverside"

    schedule = dashboard["schedules"][0]

    assert schedule["from_station"] == "Central Terminal"
    assert schedule["destination_station"] == "Riverside"

    assert dashboard["prices"][0]["amount"] == 100

    station_names = [
        station["name"]
        for station in dashboard["stations"]
    ]

    assert station_names == sorted(station_names)


# ==========================================
# Transaction Rollback After Database Write
# ==========================================


def test_admin_rolls_back_failed_insert(
    admin_db, monkeypatch
):
    original_insert = admin.repository.insert_record

    def failing_insert(db, table, fields, values):
        original_insert(db, table, fields, values)

        raise RuntimeError(
            "Simulated administrative insert failure"
        )

    monkeypatch.setattr(
        admin.repository,
        "insert_record",
        failing_insert,
    )

    with pytest.raises(
        RuntimeError,
        match="Simulated administrative insert failure",
    ):
        admin.save_record(
            admin_db,
            {
                "action": "add_station",
                "city": "Lahore",
                "station_code": "LHR",
                "name": "Central Terminal",
            },
        )

    assert read_admin_records(
        admin_db, "stations"
    ) == []

    assert not admin_db.in_transaction
