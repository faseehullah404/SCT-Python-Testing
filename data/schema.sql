CREATE TABLE buses (
  id INTEGER PRIMARY KEY,
  bus_type TEXT CHECK (bus_type IN ('ac','non_ac')) NOT NULL,
  bus_no TEXT NOT NULL,
  capacity INTEGER NOT NULL,
  vehicle_id INTEGER NOT NULL,
  UNIQUE (bus_no),
  FOREIGN KEY (vehicle_id) REFERENCES vehicles (id) ON DELETE CASCADE ON UPDATE CASCADE,
  CHECK (capacity > 0)
);

CREATE TABLE bus_assignments (
  id INTEGER PRIMARY KEY,
  bus_id INTEGER NOT NULL,
  driver_id INTEGER NOT NULL,
  assigned_at TEXT NULL DEFAULT CURRENT_TIMESTAMP,
  UNIQUE (bus_id,driver_id),
  FOREIGN KEY (bus_id) REFERENCES buses (id) ON DELETE CASCADE ON UPDATE CASCADE,
  FOREIGN KEY (driver_id) REFERENCES drivers (id) ON DELETE CASCADE ON UPDATE CASCADE
);

CREATE TABLE bus_drivers (
  id INTEGER PRIMARY KEY,
  bus_licence TEXT NOT NULL,
  driver_id INTEGER NOT NULL,
  UNIQUE (driver_id),
  FOREIGN KEY (driver_id) REFERENCES drivers (id) ON DELETE CASCADE ON UPDATE CASCADE
);

CREATE TABLE drivers (
  id INTEGER PRIMARY KEY,
  dname TEXT NOT NULL,
  phone TEXT NOT NULL,
  experience_years INTEGER NOT NULL,
  CHECK (experience_years >= 0)
);

CREATE TABLE prices (
  id INTEGER PRIMARY KEY,
  amount NUMERIC NOT NULL,
  per_km NUMERIC NOT NULL,
  vehicle_type TEXT CHECK (vehicle_type IN ('bus','train')) NOT NULL,
  CHECK (amount >= 0 AND per_km >= 0)
);

CREATE TABLE routes (
  id INTEGER PRIMARY KEY,
  start_station_id INTEGER NOT NULL,
  end_station_id INTEGER NOT NULL,
  is_active INTEGER NOT NULL DEFAULT '1',
  FOREIGN KEY (end_station_id) REFERENCES stations (id) ON DELETE CASCADE ON UPDATE CASCADE,
  FOREIGN KEY (start_station_id) REFERENCES stations (id) ON DELETE CASCADE ON UPDATE CASCADE,
  CHECK (is_active IN (0, 1)),
  CHECK (start_station_id <> end_station_id)
);

CREATE TABLE route_stops (
  id INTEGER PRIMARY KEY,
  route_id INTEGER NOT NULL,
  stop_id INTEGER NOT NULL,
  order_no INTEGER NOT NULL,
  FOREIGN KEY (route_id) REFERENCES routes (id) ON DELETE CASCADE ON UPDATE CASCADE,
  FOREIGN KEY (stop_id) REFERENCES stops (id) ON DELETE CASCADE ON UPDATE CASCADE,
  CHECK (order_no > 0)
);

CREATE TABLE schedules (
  id INTEGER PRIMARY KEY,
  bus_id INTEGER DEFAULT NULL,
  train_id INTEGER DEFAULT NULL,
  from_station_id INTEGER NOT NULL,
  departure_time TEXT NOT NULL,
  arrival_time TEXT NOT NULL,
  destination_station_id INTEGER NOT NULL,
  distance_km NUMERIC NOT NULL,
  route_id INTEGER NOT NULL,
  FOREIGN KEY (bus_id) REFERENCES buses (id) ON DELETE CASCADE ON UPDATE CASCADE,
  FOREIGN KEY (destination_station_id) REFERENCES stations (id) ON DELETE CASCADE ON UPDATE CASCADE,
  FOREIGN KEY (from_station_id) REFERENCES stations (id) ON DELETE CASCADE ON UPDATE CASCADE,
  FOREIGN KEY (route_id) REFERENCES routes (id) ON DELETE CASCADE ON UPDATE CASCADE,
  FOREIGN KEY (train_id) REFERENCES trains (id) ON DELETE CASCADE ON UPDATE CASCADE,
  CHECK ((bus_id IS NULL) <> (train_id IS NULL)),
  CHECK (from_station_id <> destination_station_id),
  CHECK (arrival_time > departure_time),
  CHECK (distance_km > 0)
);

CREATE TABLE stations (
  id INTEGER PRIMARY KEY,
  city TEXT NOT NULL,
  station_code TEXT NOT NULL,
  name TEXT NOT NULL,
  UNIQUE (station_code)
);

CREATE TABLE stops (
  id INTEGER PRIMARY KEY,
  stop_name TEXT NOT NULL,
  stop_location TEXT NOT NULL
);

CREATE TABLE tickets (
  id INTEGER PRIMARY KEY,
  user_id INTEGER DEFAULT NULL,
  ticket_code TEXT NOT NULL,
  price NUMERIC NOT NULL,
  seats INTEGER NOT NULL,
  schedule_id INTEGER NOT NULL,
  created_at TEXT NULL DEFAULT CURRENT_TIMESTAMP,
  UNIQUE (ticket_code),
  FOREIGN KEY (schedule_id) REFERENCES schedules (id) ON DELETE RESTRICT ON UPDATE CASCADE,
  FOREIGN KEY (user_id) REFERENCES users (id) ON DELETE RESTRICT ON UPDATE CASCADE,
  CHECK (seats > 0 AND price >= 0)
);

CREATE TABLE trains (
  id INTEGER PRIMARY KEY,
  train_type TEXT CHECK (train_type IN ('luxury','economy')) NOT NULL,
  train_number TEXT NOT NULL,
  capacity INTEGER NOT NULL,
  vehicle_id INTEGER NOT NULL,
  UNIQUE (train_number),
  FOREIGN KEY (vehicle_id) REFERENCES vehicles (id) ON DELETE CASCADE ON UPDATE CASCADE,
  CHECK (capacity > 0)
);

CREATE TABLE train_assignments (
  id INTEGER PRIMARY KEY,
  train_id INTEGER NOT NULL,
  driver_id INTEGER NOT NULL,
  assigned_at TEXT NULL DEFAULT CURRENT_TIMESTAMP,
  UNIQUE (train_id,driver_id),
  FOREIGN KEY (driver_id) REFERENCES drivers (id) ON DELETE CASCADE ON UPDATE CASCADE,
  FOREIGN KEY (train_id) REFERENCES trains (id) ON DELETE CASCADE ON UPDATE CASCADE
);

CREATE TABLE train_drivers (
  id INTEGER PRIMARY KEY,
  train_licence TEXT NOT NULL,
  driver_id INTEGER NOT NULL,
  UNIQUE (driver_id),
  FOREIGN KEY (driver_id) REFERENCES drivers (id) ON DELETE CASCADE ON UPDATE CASCADE
);

CREATE TABLE users (
  id INTEGER PRIMARY KEY,
  full_name TEXT NOT NULL,
  email TEXT COLLATE NOCASE DEFAULT NULL,
  guest_email TEXT,
  phone TEXT DEFAULT NULL,
  password_hash TEXT DEFAULT NULL,
  role TEXT CHECK (role IN ('admin','user')) NOT NULL DEFAULT 'user',
  is_guest INTEGER NOT NULL DEFAULT '0',
  created_at TEXT NULL DEFAULT CURRENT_TIMESTAMP,
  UNIQUE (email)
);

CREATE TABLE vehicles (
  id INTEGER PRIMARY KEY,
  status TEXT CHECK (status IN ('active','inactive')) NOT NULL DEFAULT 'active',
  manufacture TEXT NOT NULL,
  year INTEGER NOT NULL
);

CREATE INDEX tickets_schedule ON tickets(schedule_id);
CREATE INDEX tickets_user ON tickets(user_id);
