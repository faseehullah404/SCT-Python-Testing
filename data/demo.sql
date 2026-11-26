INSERT INTO vehicles (id, status, manufacture, year) VALUES
(2, 'active', 'Train Alston', 2006),
(3, 'active', 'Hino', 2019);

INSERT INTO buses (id, bus_type, bus_no, capacity, vehicle_id) VALUES
(3, 'ac', 'PK-3993', 45, 3),
(4, 'non_ac', 'PK-3994', 20, 3);

INSERT INTO trains (id, train_type, train_number, capacity, vehicle_id) VALUES
(1, 'luxury', 'TR-7867', 100, 2),
(2, 'economy', 'TR-7887', 200, 2);

INSERT INTO drivers (id, dname, phone, experience_years) VALUES
(1, 'Faseeh', '4535353443', 2),
(2, 'Zohaib', '4535353443', 2);

INSERT INTO bus_drivers (id, bus_licence, driver_id) VALUES
(1, 'BUS-39943493', 1);

INSERT INTO train_drivers (id, train_licence, driver_id) VALUES
(1, 'TRAsu978ree34', 2);

INSERT INTO bus_assignments (id, bus_id, driver_id, assigned_at) VALUES
(2, 3, 1, '2026-05-01 05:44:54');

INSERT INTO train_assignments (id, train_id, driver_id, assigned_at) VALUES
(1, 1, 2, '2026-05-01 05:32:52');

INSERT INTO prices (id, amount, per_km, vehicle_type) VALUES
(1, 100.00, 1.00, 'bus'),
(2, 50.00, 1.00, 'train');

INSERT INTO stations (id, city, station_code, name) VALUES
(1, 'Lahore', '432', 'Lahore Station'),
(2, 'Pakpattan', '343', 'PKP Station');

INSERT INTO stops (id, stop_name, stop_location) VALUES
(1, 'stop 1', 'stop location'),
(2, 'stop 2', 'stop location 02');

INSERT INTO routes (id, start_station_id, end_station_id, is_active) VALUES
(1, 1, 2, 1);

INSERT INTO route_stops (id, route_id, stop_id, order_no) VALUES
(1, 1, 1, 1),
(2, 1, 2, 2);
