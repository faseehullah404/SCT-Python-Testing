from datetime import datetime
from math import isfinite

from ..data import admin_repository as repository
from ..data.db import write_transaction


# Table and column names come exclusively from this server-defined mapping.
ENTITIES = {
    "vehicle": ("vehicles", "status manufacture year"),
    "bus": ("buses", "bus_type bus_no capacity vehicle_id"),
    "train": ("trains", "train_type train_number capacity vehicle_id"),
    "driver": ("drivers", "experience_years dname phone"),
    "bus_driver": ("bus_drivers", "bus_licence driver_id"),
    "train_driver": ("train_drivers", "train_licence driver_id"),
    "bus_assignment": ("bus_assignments", "bus_id driver_id"),
    "train_assignment": ("train_assignments", "train_id driver_id"),
    "price": ("prices", "amount per_km vehicle_type"),
    "station": ("stations", "city station_code name"),
    "stop": ("stops", "stop_name stop_location"),
    "route": ("routes", "start_station_id end_station_id is_active"),
    "route_stop": ("route_stops", "route_id stop_id order_no"),
    "schedule": ("schedules", "bus_id train_id from_station_id departure_time arrival_time "
                              "destination_station_id distance_km route_id"),
}
ACTION_ALIASES = {"assign_bus": "add_bus_assignment", "assign_train": "add_train_assignment",
                  "set_price": "add_price"}
INTEGERS = {"year", "capacity", "experience_years", "is_active", "order_no"}
DECIMALS = {"amount", "per_km", "distance_km"}


def dashboard_data(db):
    return repository.dashboard_data(db)


def field_value(form, field, entity):
    if entity == "schedule" and field in {"bus_id", "train_id"}:
        if field != form.get("schedule_type") + "_id":
            return None
    value = form.get(field, "").strip()
    if not value:
        raise ValueError(f"Enter a value for {field.replace('_', ' ')}.")
    if field in INTEGERS or field.endswith("_id"):
        number = int(value)
        if number < 0 or number > 2_147_483_647:
            raise ValueError("Enter a valid whole number.")
        return number
    if field in DECIMALS:
        number = float(value)
        if not isfinite(number) or not 0 <= number <= 99_999_999.99:
            raise ValueError("Enter a valid nonnegative number.")
        return number
    if field in {"departure_time", "arrival_time"}:
        parsed = datetime.fromisoformat(value)
        if parsed.tzinfo is not None:
            raise ValueError("Use a local departure or arrival time.")
        return parsed.isoformat(" ", timespec="seconds")
    return value


def save_record(db, form):
    action = form.get("action", "")
    verb, _, entity = ACTION_ALIASES.get(action, action).partition("_")
    if entity not in ENTITIES or verb not in {"add", "update", "delete"}:
        raise ValueError("Unknown admin action.")
    table, columns = ENTITIES[entity]
    fields = columns.split()
    with write_transaction(db):
        if verb == "delete":
            affected = repository.delete_record(db, table, form.get("id"))
        else:
            if entity == "schedule" and form.get("schedule_type") not in {"bus", "train"}:
                raise ValueError("Select a bus or train.")
            values = [field_value(form, field, entity) for field in fields]
            if entity == "schedule":
                route = repository.find_route(db, values[-1])
                if not route or (route["start_station_id"], route["end_station_id"]) != (values[2], values[5]):
                    raise ValueError("The schedule stations must match the route.")
            if verb == "add":
                affected = repository.insert_record(db, table, fields, values)
            else:
                affected = repository.update_record(db, table, fields, values, form.get("id"))
        if not affected:
            raise ValueError("Record not found.")
        if entity in {"bus", "train", "schedule"} and verb == "update":
            if repository.has_overbooked_schedule(db):
                raise ValueError("Capacity cannot be smaller than the number of booked seats.")
