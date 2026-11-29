import pytest

from sct.data.db import get_db
from sct.tests.selenium.pages.selenuim_schedules_page_faseeh import SchedulesPage


@pytest.fixture
def schedules_page(app, browser, base_url):
    with app.app_context():
        get_db().executescript(
            """
            INSERT INTO vehicles (id, manufacture, year) VALUES
                (1, 'Bus maker', 2020), (2, 'Train maker', 2020);
            INSERT INTO buses (id, bus_type, bus_no, capacity, vehicle_id) VALUES
                (1, 'ac', 'BUS-1', 5, 1), (2, 'non_ac', 'BUS-2', 2, 1);
            INSERT INTO trains (id, train_type, train_number, capacity, vehicle_id)
                VALUES (1, 'economy', 'TRAIN-1', 12, 2);
            INSERT INTO stations (id, city, station_code, name) VALUES
                (1, 'Lahore', 'LHR', 'Lahore Terminal'),
                (2, 'Faisalabad', 'FSD', 'Riverside'),
                (3, 'Multan', 'MUX', 'Central Station');
            INSERT INTO routes (id, start_station_id, end_station_id) VALUES
                (1, 1, 2), (2, 3, 2), (3, 2, 3);
            INSERT INTO prices (amount, per_km, vehicle_type) VALUES (100, 2, 'bus');

            INSERT INTO schedules (
                id, bus_id, train_id, from_station_id, departure_time,
                arrival_time, destination_station_id, distance_km, route_id
            ) VALUES
                (1, 1, NULL, 1, datetime('now', 'localtime', '+1 day'),
                 datetime('now', 'localtime', '+1 day', '+1 hour'), 2, 50, 1),
                (2, NULL, 1, 3, datetime('now', 'localtime', '+2 days'),
                 datetime('now', 'localtime', '+2 days', '+2 hours'), 2, 90, 2),
                (3, 2, NULL, 2, datetime('now', 'localtime', '+3 days'),
                 datetime('now', 'localtime', '+3 days', '+1 hour'), 3, 50, 3),
                (4, 1, NULL, 1, datetime('now', 'localtime', '-1 day'),
                 datetime('now', 'localtime', '-1 day', '+1 hour'), 2, 50, 1);

            INSERT INTO tickets (ticket_code, price, seats, schedule_id) VALUES
                ('TCK-SCHEDULE-1', 200, 1, 1), ('TCK-SCHEDULE-3', 400, 2, 3);
            """
        )

    page = SchedulesPage(browser, base_url)
    page.open()
    return page


def test_schedules_shows_upcoming_departures_in_order(schedules_page):
    results = schedules_page.result_texts()

    assert schedules_page.filter_values() == ("", "")
    assert len(results) == 3
    assert "Lahore Terminal" in results[0] and "Type: bus" in results[0]
    assert "Central Station" in results[1] and "Type: train" in results[1]
    assert "Type: bus" in results[2] and "Sold out" in results[2]


@pytest.mark.parametrize(("vehicle_type", "expected_count"), [("bus", 2), ("train", 1)])
def test_schedules_filters_by_vehicle_type(schedules_page, vehicle_type, expected_count):
    schedules_page.search(vehicle_type=vehicle_type)

    results = schedules_page.result_texts()
    assert schedules_page.filter_values() == ("", vehicle_type)
    assert len(results) == expected_count
    assert all(f"Type: {vehicle_type}" in result for result in results)


@pytest.mark.parametrize(
    ("query", "station", "expected_count"),
    [
        ("lahore", "Lahore Terminal", 1),
        ("  Central  ", "Central Station", 2),
        ("Faisalabad", "Riverside", 3),
    ],
)
def test_schedules_searches_city_and_station_names(schedules_page, query, station, expected_count):
    schedules_page.search(query=query)

    results = schedules_page.result_texts()
    assert schedules_page.filter_values() == (query.strip(), "")
    assert len(results) == expected_count
    assert all(station in result for result in results)


def test_schedules_combines_search_and_vehicle_filter(schedules_page):
    schedules_page.search(query="Central", vehicle_type="train")

    results = schedules_page.result_texts()
    assert schedules_page.filter_values() == ("Central", "train")
    assert len(results) == 1
    assert "Central Station" in results[0]
    assert "Type: train" in results[0]


@pytest.mark.parametrize(
    ("query", "vehicle_type"), [("Quetta", ""), ("Lahore", "train")]
)
def test_schedules_displays_empty_state(schedules_page, query, vehicle_type):
    schedules_page.search(query=query, vehicle_type=vehicle_type)

    assert schedules_page.result_texts() == []
    assert schedules_page.empty_message() == "No upcoming schedules match your search."


def test_schedules_clear_resets_both_filters(schedules_page):
    original_results = schedules_page.result_texts()
    schedules_page.search(query="Central", vehicle_type="train")
    assert schedules_page.filter_values() == ("Central", "train")

    schedules_page.clear_filters()

    assert schedules_page.filter_values() == ("", "")
    assert schedules_page.result_texts() == original_results


def test_schedules_displays_fares_and_seat_availability(schedules_page):
    bus, train, sold_out_bus = schedules_page.result_texts()

    assert "Fare per seat 200.00 PKR" in bus
    assert "Remaining: 4" in bus
    assert "Book" in bus.splitlines()
    assert "Fare unavailable" in train
    assert "Remaining: 12" in train
    assert "Book" not in train.splitlines()
    assert "Remaining: 0" in sold_out_bus
    assert "Sold out" in sold_out_bus
    assert "Book" not in sold_out_bus.splitlines()
