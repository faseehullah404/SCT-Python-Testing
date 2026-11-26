SCHEDULES = """
    SELECT s.id, s.departure_time, s.arrival_time, s.distance_km,
           fs.name AS from_station, ds.name AS destination_station,
           COALESCE(b.capacity, t.capacity) - COALESCE(
               (SELECT SUM(seats) FROM tickets WHERE schedule_id = s.id), 0
           ) AS remaining_seats,
           CASE WHEN s.bus_id IS NOT NULL THEN 'bus' ELSE 'train' END AS vehicle_type,
           r.is_active, v.status, p.amount AS base_fare, p.per_km
    FROM schedules s
    JOIN stations fs ON fs.id = s.from_station_id
    JOIN stations ds ON ds.id = s.destination_station_id
    JOIN routes r ON r.id = s.route_id
    LEFT JOIN buses b ON b.id = s.bus_id
    LEFT JOIN trains t ON t.id = s.train_id
    JOIN vehicles v ON v.id = COALESCE(b.vehicle_id, t.vehicle_id)
    LEFT JOIN prices p ON p.id = (
        SELECT id FROM prices
        WHERE vehicle_type = CASE WHEN s.bus_id IS NOT NULL THEN 'bus' ELSE 'train' END
        ORDER BY id DESC LIMIT 1
    )
"""
AVAILABLE = "r.is_active = 1 AND v.status = 'active' AND s.departure_time > datetime('now', 'localtime')"


def list_schedules(db, vehicle_type="", search="", limit=-1):
    text = f"%{search}%"
    return db.execute(
        SCHEDULES + f""" WHERE {AVAILABLE}
        AND (? = '' OR CASE WHEN s.bus_id IS NOT NULL THEN 'bus' ELSE 'train' END = ?)
        AND (fs.name LIKE ? OR ds.name LIKE ? OR fs.city LIKE ? OR ds.city LIKE ?)
        ORDER BY s.departure_time, s.id LIMIT ?""",
        (vehicle_type, vehicle_type, text, text, text, text, limit),
    ).fetchall()


def list_tickets(db, user_id, limit=-1):
    return db.execute(
        """SELECT t.*, s.departure_time, fs.name AS from_station,
                  ds.name AS destination_station, u.full_name
           FROM tickets t JOIN schedules s ON s.id = t.schedule_id
           JOIN stations fs ON fs.id = s.from_station_id
           JOIN stations ds ON ds.id = s.destination_station_id
           JOIN users u ON u.id = t.user_id
           WHERE t.user_id = ? ORDER BY t.id DESC LIMIT ?""",
        (user_id, limit),
    ).fetchall()


def find_available_schedule(db, schedule_id):
    return db.execute(SCHEDULES + f" WHERE s.id = ? AND {AVAILABLE}", (schedule_id,)).fetchone()


def find_fare(db, vehicle_type):
    return db.execute(
        "SELECT amount, per_km FROM prices WHERE vehicle_type = ? ORDER BY id DESC LIMIT 1",
        (vehicle_type,),
    ).fetchone()


def add_ticket(db, user_id, schedule_id, price, seats, code):
    db.execute(
        """INSERT INTO tickets (user_id, ticket_code, price, seats, schedule_id)
           VALUES (?, ?, ?, ?, ?)""",
        (user_id, code, price, seats, schedule_id),
    )


def find_owned_ticket(db, ticket_id, user_id):
    return db.execute(
        """SELECT t.*, s.departure_time > datetime('now', 'localtime') AS upcoming
           FROM tickets t JOIN schedules s ON s.id = t.schedule_id
           WHERE t.id = ? AND t.user_id = ?""",
        (ticket_id, user_id),
    ).fetchone()


def delete_ticket(db, ticket_id):
    db.execute("DELETE FROM tickets WHERE id = ?", (ticket_id,))


def update_ticket(db, ticket_id, price, seats):
    db.execute("UPDATE tickets SET seats = ?, price = ? WHERE id = ?", (seats, price, ticket_id))
