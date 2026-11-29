# SQE Project — Faseeh

Work branch `faseeh-PYtests`

The [shared README](README.md) contains the Smart City Transport setup and the commands for running tests and coverage. The paths below are relative to the `sct` repository root.

## My modules

| Module | Functions and behavior tested | Verified tests |
| --- | --- | ---: |
| [`signup`](tests/pytest/pytest_signup_faseeh.py) | `valid_email()` and `signup()` cover registration, validation, duplicate emails, whitespace trimming, and stored password hashes | 34 |
| [`schedules`](tests/pytest/pytest_schedules_faseeh.py) | Service and repository `list_schedules()` cover bus and train filters, station and city search, departure order, result limits, fares, and remaining seats | 33 |
| [`booking`](tests/pytest/pytest_booking_faseeh.py) | `calculate_fare()`, `ticket_price()`, and `book_ticket()` cover rounding, seat availability, guest and signed-in bookings, and transaction rollback | 62 |

Each module has separate files for pytest, Selenium, and suites. These are the filenames for `signup`.

```text
tests/pytest/pytest_signup_faseeh.py
tests/selenium/selenium_signup_faseeh.py
tests/suites/suites_signup_faseeh.py
```

## Test case design

- **Equivalence Class Partitioning (ECP).** Pick a representative from each group of inputs with the same expected behavior. The schedules tests use matching and unmatched searches. Booking tests use valid, invalid, and missing guest contact details.
- **Boundary Value Analysis (BVA).** Check just below, at, and just above a limit. The signup tests use 7-, 8-, and 9-character passwords. The booking tests request 4, 5, and 6 seats on a bus with five available seats.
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

## Team workflow

Faseeh and Zohaib both contribute to pytest tests, Selenium tests, and suites. Faseeh owns `signup`, `schedules`, and `booking`. Zohaib owns `auth`, `tickets`, and `admin`. Each member commits and pushes completed files for their modules on their own branch.

Keep the code simple. Use short Roman Urdu comments only when needed. Track work through assigned GitHub issues and review branch changes through pull requests.

## Progress

- **Pytest complete locally.** Signup, schedules, and booking passed together with 129 tests on Python 3.12. The latest coverage run reached 100% of the measured lines and branches for the functions listed above.
- **Selenium planned.** Use Page Object Model (POM). Page objects will keep reusable locators, explicit waits, and page actions. Browser tests will assert visible outcomes.
- **Suites and CI planned.** Group the tests for each module and configure automated execution through GitHub Actions.
