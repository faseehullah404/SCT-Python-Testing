import sqlite3
from decimal import Decimal
from unittest.mock import Mock

import pytest

from sct.services import bookings


@pytest.fixture
def schedules_db(db):
    db.executescript(
        """
        INSERT INTO vehicles (id, status, manufacture, year) VALUES
            (1, 'active', 'Bus maker', 2020),
            (2, 'active', 'Train maker', 2020),
            (3, 'inactive', 'Bus maker', 2020);

        INSERT INTO buses (id, bus_type, bus_no, capacity, vehicle_id) VALUES
            (1, 'ac', 'BUS-1', 5, 1),
            (2, 'ac', 'BUS-2', 5, 3);

        INSERT INTO trains (id, train_type, train_number, capacity, vehicle_id) VALUES
            (1, 'economy', 'TRAIN-1', 10, 2);

        INSERT INTO stations (id, city, station_code, name) VALUES
            (1, 'Lahore', 'LHR', 'Central Terminal'),
            (2, 'Faisalabad', 'FSD', 'Riverside'),
            (3, 'Multan', 'MUX', 'O''Hara Station');

        INSERT INTO routes (id, start_station_id, end_station_id, is_active) VALUES
            (1, 1, 2, 1), (2, 3, 2, 1), (3, 2, 1, 0);

        INSERT INTO schedules (
            id, bus_id, train_id, from_station_id, departure_time,
            arrival_time, destination_station_id, distance_km, route_id
        ) VALUES
            (20, 1, NULL, 1, '2099-01-01 09:00:00', '2099-01-01 10:00:00', 2, 50, 1),
            (15, NULL, 1, 3, '2099-01-02 09:00:00', '2099-01-02 11:00:00', 2, 80, 2),
            (10, NULL, 1, 3, '2099-01-02 09:00:00', '2099-01-02 10:00:00', 2, 80, 2),
            (30, 1, NULL, 1, '2000-01-01 09:00:00', '2000-01-01 10:00:00', 2, 50, 1),
            (40, 2, NULL, 1, '2099-01-03 09:00:00', '2099-01-03 10:00:00', 2, 50, 1),
            (50, 1, NULL, 2, '2099-01-04 09:00:00', '2099-01-04 10:00:00', 1, 50, 3);

        INSERT INTO prices (id, amount, per_km, vehicle_type) VALUES
            (1, 100, 2, 'bus'), (2, 120, 2, 'bus');
        """
    )
    return db


def test_list_schedules_returns_available_departures_in_order(schedules_db, capsys):
    schedules = bookings.list_schedules(schedules_db)

    assert [schedule["id"] for schedule in schedules] == [20, 10, 15]
    captured = capsys.readouterr()
    assert captured.out == ""
    assert captured.err == ""


def test_list_schedules_returns_no_results_for_empty_database(db):
    assert bookings.list_schedules(db) == []


@pytest.mark.parametrize(
    ("vehicle_type", "expected_ids"),
    [("", [20, 10, 15]), ("bus", [20]), ("train", [10, 15]), ("van", [])],
)
def test_list_schedules_filters_by_vehicle_type(schedules_db, vehicle_type, expected_ids):
    schedules = bookings.list_schedules(schedules_db, vehicle_type=vehicle_type)

    assert [schedule["id"] for schedule in schedules] == expected_ids


@pytest.mark.parametrize(
    ("search", "expected_ids"),
    [
        ("", [20, 10, 15]),
        ("Central", [20]),
        ("Riverside", [20, 10, 15]),
        ("Lahore", [20]),
        ("Faisalabad", [20, 10, 15]),
        ("Multan", [10, 15]),
        ("O'Hara", [10, 15]),
        ("Quetta", []),
    ],
)
def test_list_schedules_searches_station_names_and_cities(schedules_db, search, expected_ids):
    schedules = bookings.list_schedules(schedules_db, search=search)

    assert [schedule["id"] for schedule in schedules] == expected_ids


def test_list_schedules_matches_ascii_search_case_insensitively(schedules_db):
    if not schedules_db.execute("SELECT 'A' LIKE 'a'").fetchone()[0]:
        pytest.skip("SQLite in this environment uses case-sensitive LIKE.")

    schedules = bookings.list_schedules(schedules_db, search="mUlTaN")

    assert [schedule["id"] for schedule in schedules] == [10, 15]


@pytest.mark.parametrize(
    ("vehicle_type", "search", "expected_ids"),
    [("train", "Multan", [10, 15]), ("bus", "Multan", []), ("bus", "Riverside", [20])],
)
def test_list_schedules_combines_vehicle_and_search(schedules_db, vehicle_type, search, expected_ids):
    schedules = bookings.list_schedules(schedules_db, vehicle_type=vehicle_type, search=search)

    assert [schedule["id"] for schedule in schedules] == expected_ids


@pytest.mark.parametrize(
    ("limit", "expected_ids"),
    [(-1, [20, 10, 15]), (0, []), (1, [20]), (2, [20, 10]), (3, [20, 10, 15]), (4, [20, 10, 15])],
)
def test_list_schedules_applies_result_limit(schedules_db, limit, expected_ids):
    schedules = bookings.list_schedules(schedules_db, limit=limit)

    assert [schedule["id"] for schedule in schedules] == expected_ids


@pytest.mark.parametrize("limit", ["invalid", None, 1.25])
def test_list_schedules_rejects_invalid_limit(schedules_db, limit):
    with pytest.raises(sqlite3.IntegrityError, match="datatype mismatch"):
        bookings.list_schedules(schedules_db, limit=limit)


@pytest.mark.skipif(
    not hasattr(sqlite3.Connection, "setlimit"),
    reason="This test needs SQLite connection limit controls.",
)
def test_list_schedules_respects_sqlite_search_pattern_limit(schedules_db):
    schedules_db.setlimit(sqlite3.SQLITE_LIMIT_LIKE_PATTERN_LENGTH, 11)

    assert len(bookings.list_schedules(schedules_db, search="Riverside")) == 3
    with pytest.raises(sqlite3.OperationalError, match="pattern too complex"):
        bookings.list_schedules(schedules_db, search="Central Te")


def test_list_schedules_uses_latest_fare_and_leaves_missing_fares_empty(schedules_db):
    schedules = {schedule["id"]: schedule for schedule in bookings.list_schedules(schedules_db)}
    bus = schedules.get(20)
    if bus is None:
        pytest.fail("Expected the seeded bus schedule when checking its fare.")

    assert bus["fare_per_seat"] == Decimal("220.00")
    assert schedules[10]["fare_per_seat"] is None
    assert schedules[15]["fare_per_seat"] is None


@pytest.mark.parametrize(("reserved", "remaining"), [(1, 4), (4, 1), (5, 0)])
def test_list_schedules_shows_remaining_seats(schedules_db, reserved, remaining):
    schedules_db.execute(
        "INSERT INTO tickets (ticket_code, price, seats, schedule_id) VALUES (?, ?, ?, ?)",
        ("TCK-SCHEDULE-20", 220 * reserved, reserved, 20),
    )

    schedules = bookings.list_schedules(schedules_db, vehicle_type="bus")

    assert [schedule["remaining_seats"] for schedule in schedules] == [remaining]


def test_list_schedules_passes_filters_to_repository_and_adds_fare(db, monkeypatch):
    rows = [{"id": 20, "base_fare": 100, "per_km": 2, "distance_km": 50}, {"id": 10, "base_fare": None}]
    find_schedules = Mock(return_value=rows)
    calculate_fare = Mock(return_value=Decimal("200.00"))
    monkeypatch.setattr(bookings.repository, "list_schedules", find_schedules)
    monkeypatch.setattr(bookings, "calculate_fare", calculate_fare)

    schedules = bookings.list_schedules(db, vehicle_type="bus", search="Lahore", limit=2)

    find_schedules.assert_called_once_with(db, "bus", "Lahore", 2)
    calculate_fare.assert_called_once_with(100, 2, 50, 1)
    assert [schedule["fare_per_seat"] for schedule in schedules] == [Decimal("200.00"), None]
