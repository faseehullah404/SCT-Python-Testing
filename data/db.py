import sqlite3
from contextlib import contextmanager
from datetime import datetime, timedelta
from pathlib import Path

from flask import current_app, g


def get_db():
    if "db" not in g:
        path = Path(current_app.config["DATABASE"])
        path.parent.mkdir(parents=True, exist_ok=True)
        g.db = sqlite3.connect(path)
        g.db.row_factory = sqlite3.Row
        g.db.execute("PRAGMA foreign_keys = ON")
    return g.db


def close_db(error=None):
    connection = g.pop("db", None)
    if connection is not None:
        connection.close()


def init_database(connection, *, demo=False):
    directory = Path(__file__).parent
    schema = (directory / "schema.sql").read_text(encoding="utf-8")
    seed = (directory / "demo.sql").read_text(encoding="utf-8") if demo else ""
    with connection:
        connection.executescript("BEGIN IMMEDIATE;\n" + schema + "\n" + seed)
        if demo:
            start = datetime.now().replace(hour=10, minute=0, second=0, microsecond=0)
            connection.executemany(
                """INSERT INTO schedules
                   (bus_id, train_id, from_station_id, destination_station_id,
                    departure_time, arrival_time, distance_km, route_id)
                   VALUES (?, ?, 1, 2, ?, ?, 200, 1)""",
                [
                    (bus, train, departure.isoformat(" "),
                     (departure + timedelta(hours=4)).isoformat(" "))
                    for bus, train, departure in (
                        (3, None, start + timedelta(days=1)),
                        (None, 1, start + timedelta(days=2)),
                    )
                ],
            )


@contextmanager
def write_transaction(connection):
    with connection:
        connection.execute("BEGIN IMMEDIATE")
        yield


def database_exists(connection):
    return connection.execute(
        "SELECT 1 FROM sqlite_master WHERE name = 'users'"
    ).fetchone() is not None
