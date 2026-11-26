"""Read queries for the administration dashboard."""

ADMIN_QUERIES = {
    "buses": """
        SELECT b.id, b.bus_type, b.bus_no, b.capacity, b.vehicle_id, v.manufacture
            FROM buses b
            INNER JOIN vehicles v ON v.id = b.vehicle_id
            ORDER BY b.id DESC
    """,
    "trains": """
        SELECT t.id, t.train_type, t.train_number, t.capacity, t.vehicle_id, v.manufacture
            FROM trains t
            INNER JOIN vehicles v ON v.id = t.vehicle_id
            ORDER BY t.id DESC
    """,
    "vehicles": """
        SELECT id, manufacture, year, status FROM vehicles ORDER BY id DESC
    """,
    "busAssignments": """
        SELECT ba.id, ba.bus_id, ba.driver_id, b.bus_no, d.dname
            FROM bus_assignments ba
            INNER JOIN buses b ON b.id = ba.bus_id
            INNER JOIN drivers d ON d.id = ba.driver_id
            ORDER BY ba.id DESC
    """,
    "trainAssignments": """
        SELECT ta.id, ta.train_id, ta.driver_id, t.train_number, d.dname
            FROM train_assignments ta
            INNER JOIN trains t ON t.id = ta.train_id
            INNER JOIN drivers d ON d.id = ta.driver_id
            ORDER BY ta.id DESC
    """,
    "drivers": """
        SELECT id, dname, phone, experience_years FROM drivers ORDER BY id DESC
    """,
    "stations": """
        SELECT id, city, station_code, name FROM stations ORDER BY name ASC
    """,
    "stops": """
        SELECT id, stop_name, stop_location FROM stops ORDER BY stop_name ASC
    """,
    "routes": """
        SELECT r.id, r.start_station_id, r.end_station_id, fs.name AS start_station, ds.name AS end_station, r.is_active
            FROM routes r
            INNER JOIN stations fs ON fs.id = r.start_station_id
            INNER JOIN stations ds ON ds.id = r.end_station_id
            ORDER BY r.id DESC
    """,
    "schedules": """
        SELECT s.id, s.bus_id, s.train_id, s.from_station_id, s.destination_station_id,
                s.departure_time, s.arrival_time, s.distance_km, s.route_id,
                fs.name AS from_station, ds.name AS destination_station
            FROM schedules s
            INNER JOIN stations fs ON fs.id = s.from_station_id
            INNER JOIN stations ds ON ds.id = s.destination_station_id
            ORDER BY s.departure_time DESC
    """,
    "prices": """
        SELECT id, amount, per_km, vehicle_type FROM prices ORDER BY id DESC
    """,
    "routeStops": """
        SELECT rs.id, rs.route_id, rs.stop_id, rs.order_no,
                s.stop_name, fs.name AS start_station, ds.name AS end_station
            FROM route_stops rs
            INNER JOIN stops s ON s.id = rs.stop_id
            INNER JOIN routes r ON r.id = rs.route_id
            INNER JOIN stations fs ON fs.id = r.start_station_id
            INNER JOIN stations ds ON ds.id = r.end_station_id
            ORDER BY rs.id DESC
    """,
    "busDrivers": """
        SELECT bd.id, bd.bus_licence, bd.driver_id, d.dname
            FROM bus_drivers bd
            INNER JOIN drivers d ON d.id = bd.driver_id
            ORDER BY bd.id DESC
    """,
    "trainDrivers": """
        SELECT td.id, td.train_licence, td.driver_id, d.dname
            FROM train_drivers td
            INNER JOIN drivers d ON d.id = td.driver_id
            ORDER BY td.id DESC
    """,
}


def dashboard_data(db):
    return {name: db.execute(query).fetchall() for name, query in ADMIN_QUERIES.items()}


def delete_record(db, table, record_id):
    return db.execute(f"DELETE FROM {table} WHERE id = ?", (record_id,)).rowcount


def insert_record(db, table, fields, values):
    placeholders = ", ".join("?" for field in fields)
    return db.execute(
        f"INSERT INTO {table} ({', '.join(fields)}) VALUES ({placeholders})", values
    ).rowcount


def update_record(db, table, fields, values, record_id):
    assignments = ", ".join(f"{field} = ?" for field in fields)
    return db.execute(
        f"UPDATE {table} SET {assignments} WHERE id = ?", [*values, record_id]
    ).rowcount


def find_route(db, route_id):
    return db.execute("SELECT * FROM routes WHERE id = ?", (route_id,)).fetchone()


def route_has_different_schedule(db, route_id, start_station_id, end_station_id):
    return db.execute(
        """SELECT 1 FROM schedules
           WHERE route_id = ? AND (from_station_id <> ? OR destination_station_id <> ?)
           LIMIT 1""",
        (route_id, start_station_id, end_station_id),
    ).fetchone() is not None


def has_overbooked_schedule(db):
    return db.execute(
        """SELECT 1 FROM schedules s
           LEFT JOIN buses b ON b.id = s.bus_id LEFT JOIN trains t ON t.id = s.train_id
           WHERE COALESCE(b.capacity, t.capacity) < (
               SELECT SUM(seats) FROM tickets WHERE schedule_id = s.id
           ) LIMIT 1"""
    ).fetchone() is not None
