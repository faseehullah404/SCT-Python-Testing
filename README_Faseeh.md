# SQE Project — Faseeh

Work branches `faseeh-PYtests`, `faseeh-Selenuim`, and `faseeh-Suites`

The [shared README](README.md) contains the Smart City Transport setup and the commands for running tests and coverage. The paths below are relative to the `sct` repository root.

## My modules

| Module | Functions and behavior tested | Pytest | Selenium | Suite |
| --- | --- | ---: | ---: | ---: |
| `signup` | `valid_email()` and `signup()` cover registration, validation, duplicate emails, whitespace trimming, and stored password hashes | [34](tests/pytest/pytest_signup_faseeh.py) | [12](tests/selenium/selenuim_signup_faseeh.py) | [46](tests/suites/suites_signup_faseeh.py) |
| `schedules` | Service and repository `list_schedules()` cover bus and train filters, station and city search, departure order, result limits, fares, and remaining seats | [33](tests/pytest/pytest_schedules_faseeh.py) | [11](tests/selenium/selenuim_schedules_faseeh.py) | [44](tests/suites/suites_schedules_faseeh.py) |
| `booking` | `calculate_fare()`, `ticket_price()`, and `book_ticket()` cover rounding, seat availability, guest and signed-in bookings, and transaction rollback | [62](tests/pytest/pytest_booking_faseeh.py) | [17](tests/selenium/selenuim_booking_faseeh.py) | [79](tests/suites/suites_booking_faseeh.py) |

Each module has a pytest test file, a Selenium test file, a page object, and a suite runner. The signup module uses these paths.

```text
tests/pytest/pytest_signup_faseeh.py
tests/selenium/selenuim_signup_faseeh.py
tests/selenium/pages/selenuim_signup_page_faseeh.py
tests/suites/suites_signup_faseeh.py
```

## Test case design

- **Equivalence Class Partitioning (ECP).** Pick a representative from each group of inputs with the same expected behavior. The schedules tests use matching and unmatched searches. Booking tests use valid, invalid, and missing guest contact details.
- **Boundary Value Analysis (BVA).** Check just below, at, and just above a limit. The signup tests use 7-, 8-, and 9-character passwords. The booking service tests request 4, 5, and 6 seats on a five-seat bus, and the browser tests request 2, 3, and 4 seats on a three-seat bus.
- **Parameterized cases.** `pytest.mark.parametrize` runs the same test with different inputs, such as `limit=0`, `limit=1`, and `limit=2` for schedules or values just below, at, and above a fare rounding boundary.

## How the pytest tests work

| Technique | How it is used |
| --- | --- |
| `assert` and `pytest.raises` | Verify saved rows, returned values, validation errors, and SQLite errors. The duplicate-ticket case confirms that the failed booking rolls back its new guest. |
| `capsys` and `pytest.fail` | Check that service calls leave stdout and stderr empty. Report a clear failure when an expected account, schedule, or guest row is missing. |
| `monkeypatch` and `Mock` | Replace password hashing in selected signup tests, check schedule filter arguments passed to the repository, and generate a predictable booking code from a fixed UUID. A separate signup test checks the real password hash. |
| `pytest.skip` and `pytest.mark.skipif` | Skip environment-dependent checks when features such as `scrypt`, SQLite connection controls, or extended SQLite error codes are unavailable. |
| `pytest-cov` | Measure lines and branches for the selected functions. The shared README includes the command. |

### Fixtures and helpers

- [`db`](tests/conftest.py) opens one in-memory SQLite database per test, calls the application's `init_database()` helper to load the schema, and uses `yield` with `finally` to close the connection during teardown.
- `hash_password` replaces the account service's hasher with a `Mock` for validation and persistence tests. The fixture lets tests check whether hashing ran and which password it received.
- `schedules_db` builds on `db` and seeds buses, trains, stations, routes, fares, and scheduled departures. Its cases include past departures, inactive routes and vehicles, and a train without a fare.
- `booking_db` builds on `db`, enables SQLite foreign keys, and seeds a five-seat bus with one upcoming and one past departure plus a fare rule.

## How the Selenium tests work

Page Object Model (POM) keeps locators, explicit waits, and browser actions in the page objects. The tests call those methods and assert visible messages, results, or redirects.

| Page object | Actions and visible outcomes |
| --- | --- |
| [`SignupPage`](tests/selenium/pages/selenuim_signup_page_faseeh.py) | Fill and submit signup. Check login redirect, duplicate email alerts, required fields, and name and password limits. |
| [`SchedulesPage`](tests/selenium/pages/selenuim_schedules_page_faseeh.py) | Search by city or station, filter buses and trains, and clear both filters. Wait for the new page before reading fares, available seats, sold-out cards, or the empty result message. |
| [`BookingPage`](tests/selenium/pages/selenuim_booking_page_faseeh.py) | Choose a schedule, set seats, and fill guest details when needed. Check disabled options, browser and server validation, signed-in and repeat-guest bookings, and the ticket confirmation. |

The [Selenium fixtures](tests/selenium/conftest.py) create the app and its temporary SQLite database, serve it on a free local port, and start headless Chrome. Teardown closes Chrome and the server. `schedules_page` and `booking_page` seed module-specific data before opening the page. `signed_in_booking_page` uses Flask's test client to sign in through the login route and gives the browser that session for the booking test.

## How the suites work

Each suite runner resolves its two test file paths relative to `tests/suites/` and passes them to `pytest.main()` with the shared `pytest.ini`. It forwards pytest options and uses pytest's exit status. The same tests and fixtures run when using a suite or the full project command. Suite commands are in the [shared README](README.md#run-a-module-suite).

## Team workflow

Faseeh and Zohaib both contribute to pytest tests, Selenium tests, and suites. Faseeh owns `signup`, `schedules`, and `booking`. Zohaib owns `auth`, `tickets`, and `admin`. Each member commits and pushes completed files for their modules on their own branch.

Keep the code simple. Use short Roman Urdu comments only when needed. Track work through assigned GitHub issues and review branch changes through pull requests.

## Progress

- **Pytest complete and merged.** Signup, schedules, and booking passed together with 129 tests on Python 3.12. The coverage run reached 100% of the measured lines and branches for the seven functions listed above.
- **Selenium complete and merged.** The three modules passed 40 browser tests in headless Chrome. A single run from the repository root passed all 169 tests across both layers.
- **Suites verified locally.** Signup passed 46 tests, schedules passed 44, and booking passed 79 using their own runners.
- **CI pending.** Configure automated test execution through GitHub Actions.
