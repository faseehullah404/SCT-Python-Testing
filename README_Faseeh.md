# Smart City Transport — Faseeh's Testing Contribution

## Contributor

- **Name** — Faseeh
- **GitHub account** — `faseehullah404`
- **Assigned modules** — Signup, Schedules, and Booking
- **Shared work** — CI reporting and project documentation

Run the commands below from the `sct` repository root with the virtual environment active. The shared README has the application setup, development dependencies, and team-wide test commands. [Shared README](README.md)

## Implementation progress

| Phase | Branch | Status |
| --- | --- | --- |
| Pytest | `faseeh-PYtests` | Merged in PR #1 |
| Selenium and Page Object Model | `faseeh-Selenuim` | Merged in PR #2 |
| Module suite runners | `faseeh-Suites` | Merged in PR #3 |
| CI reporting and shared documentation | `faseeh-CI` | Reporting implemented and verified locally. GitHub run and artifact verification pending. |

## 1. Signup — Pytest testing

The 34 cases exercise `valid_email()` and `signup()`. [Signup pytest file](tests/pytest/pytest_signup_faseeh.py)

### Tested functionality

- Accept valid email formats and reject empty or malformed addresses.
- Trim whitespace from the name, email, and phone, then save a regular account.
- Reject blank fields and duplicate emails, including a duplicate with different casing.
- Validate the minimum password length and maximum contact field lengths. Check that one case stores a real password hash.

### Test design and helpers

Equivalence Class Partitioning (ECP) separates valid, malformed, empty, and duplicate email inputs. Boundary Value Analysis (BVA) covers passwords of 7, 8, and 9 characters, plus values around the name, email, and phone limits of 120, 180, and 30 characters.

The `hash_password` fixture uses `monkeypatch` and `Mock` to check when hashing runs and which password it receives. The test for a real hash uses the account service's normal hasher. `capsys` checks that signup leaves stdout and stderr empty.

### Test results and command

All 34 cases passed. `valid_email()` and `signup()` reached 100% line coverage, and all measured `signup()` branches were exercised.

```powershell
python -m pytest tests/pytest/pytest_signup_faseeh.py -v
```

## 2. Schedules — Pytest testing

The 33 cases exercise `list_schedules()` in the booking service and repository. [Schedules pytest file](tests/pytest/pytest_schedules_faseeh.py)

### Tested functionality

- List upcoming schedules in departure order. Exclude past departures and schedules with inactive routes or vehicles.
- Filter buses and trains and match station or city text. Check empty results and combined filters.
- Apply result limits and check invalid limit errors. Verify the latest fare, missing fares, and remaining seats.

### Test design and helpers

The `schedules_db` fixture seeds departures, vehicles, routes, fares, and ticket reservations. ECP covers matching and unmatched searches, vehicle types, and configured and missing fares. BVA covers result limits of 0, 1, and 2, and remaining seats down to zero. A repository mock checks that filters and limits reach the data layer. An optional SQLite pattern-length test checks the engine limit and is conditionally skipped on unsupported environments.

### Test results and command

All 33 cases passed. Both `list_schedules()` implementations reached 100% of measured lines and branches.

```powershell
python -m pytest tests/pytest/pytest_schedules_faseeh.py -v
```

## 3. Booking — Pytest testing

The 62 cases exercise `calculate_fare()`, `ticket_price()`, and `book_ticket()`. [Booking pytest file](tests/pytest/pytest_booking_faseeh.py)

### Tested functionality

- Calculate fares and check rounding, invalid amounts, and invalid seat counts.
- Verify schedule availability, configured fares, seats already held, and requests over capacity.
- Book as a guest or signed-in user. Validate guest details and verify the stored ticket code, owner, price, and seats.
- Confirm that a duplicate ticket code rolls back the new guest and preserves the original ticket.

### Test design and helpers

The `booking_db` fixture seeds a five-seat bus, an upcoming and a past departure, and a fare rule. It enables SQLite foreign keys. ECP covers guest and signed-in bookings, missing schedules or fares, and valid and invalid contact details. BVA covers requests for 4, 5, and 6 seats and values immediately around the fare rounding point. A fixed UUID supplied through `monkeypatch` and `Mock` makes the generated ticket code predictable for its assertion.

### Test results and command

All 62 cases passed. The three booking functions reached 100% of measured lines and branches.

```powershell
python -m pytest tests/pytest/pytest_booking_faseeh.py -v
```

## 4. Pytest implementation summary

| Module | Passed | Failed | Skipped |
| --- | ---: | ---: | ---: |
| Signup | 34 | 0 | 0 |
| Schedules | 33 | 0 | 0 |
| Booking | 62 | 0 | 0 |
| **Faseeh total** | **129** | **0** | **0** |

| Technique | How the tests use it |
| --- | --- |
| `assert` and `pytest.raises` | Verify returned values, saved rows, validation errors, and SQLite exceptions. |
| `capsys` and `pytest.fail()` | Check that services leave stdout and stderr empty. Provide clear failure messages when an expected account, schedule, or guest row is missing. |
| `pytest.mark.parametrize` | Run the same assertions with representative input groups and boundary values. |
| `monkeypatch` and `Mock` | Control the account hasher, schedule repository, or UUID generator where a predictable dependency makes the assertion clearer. |
| `pytest.skip()` and `pytest.mark.skipif` | Handle optional capabilities such as `scrypt`, SQLite connection limits, and extended SQLite error codes. |
| `pytest-cov` | Measure line and branch coverage for the selected functions and the combined service/data layers. |

The shared `db` fixture loads the schema into a fresh in-memory SQLite database per test. It calls `init_database()` during setup and closes the connection during teardown. [Pytest fixtures](tests/conftest.py)

## 5. Combined pytest regression

On 29 November 2026, the Windows report run passed all **303 pytest tests**, with zero failures, errors, or skips. The installed environment used Python 3.12.7, Flask 3.1.3, pytest 9.2.0, and pytest-cov 7.1.0. The coverage values below apply to `sct.services` and `sct.data` in the combined team run.

| Coverage measure | Result |
| --- | ---: |
| Lines | 98.84% |
| Branches | 98.08% |
| Combined lines and branches | 98.62% |

```powershell
python -m pytest tests/pytest -v --cov=sct.services --cov=sct.data --cov-branch --cov-report=term-missing
```

## 6. Signup — Selenium and Page Object Model

- [Signup Selenium tests](tests/selenium/selenuim_signup_faseeh.py)
- [SignupPage implementation](tests/selenium/pages/selenuim_signup_page_faseeh.py)

`SignupPage` locates the form, waits for fields to become usable, fills the fields, and reads browser validation and server alerts. The test file checks the login redirect after a successful signup, duplicate emails, required fields, and missing or malformed credentials. Browser boundaries cover passwords of 7, 8, and 9 characters and names of 119, 120, and 121 characters. The cases also cover signup with and without a phone number.

**Result** — 12 passed in headless Chrome.

```powershell
python -m pytest tests/selenium/selenuim_signup_faseeh.py -v
```

## 7. Schedules — Selenium and Page Object Model

- [Schedules Selenium tests](tests/selenium/selenuim_schedules_faseeh.py)
- [SchedulesPage implementation](tests/selenium/pages/selenuim_schedules_page_faseeh.py)

`SchedulesPage` enters city or station text, selects a vehicle type, and clears both filters. It waits for the old form to go stale after navigation and reads the new result cards. The tests check upcoming departures, case and whitespace handling, bus and train filters, empty results, fare labels, and remaining seats. They also check the sold-out state at zero remaining seats and whether the Book action is shown for eligible cards.

**Result** — 11 passed in headless Chrome.

```powershell
python -m pytest tests/selenium/selenuim_schedules_faseeh.py -v
```

## 8. Booking — Selenium and Page Object Model

- [Booking Selenium tests](tests/selenium/selenuim_booking_faseeh.py)
- [BookingPage implementation](tests/selenium/pages/selenuim_booking_page_faseeh.py)

`BookingPage` selects a schedule, sets the number of seats, fills guest details, and reads validation and confirmation messages. The tests check preselection, sold-out and unpriced schedules, guest and signed-in bookings, repeat guest booking, and the ticket code and redirect. For a three-seat bus, requests for 2 and 3 seats succeed and 4 seats produces a visible error. Required-field cases cover missing schedules, zero or blank seat counts, and invalid guest details.

The `signed_in_booking_page` fixture signs in through Flask's login route with the test client, then uses that session for the browser booking flow.

**Result** — 17 passed in headless Chrome.

```powershell
python -m pytest tests/selenium/selenuim_booking_faseeh.py -v
```

## 9. Selenium implementation and regression results

The shared `app`, `base_url`, and `browser` fixtures initialize a temporary SQLite database, start an isolated Flask server on a free local port, and run headless Chrome. Teardown closes Chrome and the server. The schedules and booking modules seed their own test data. Page objects use explicit waits and reusable locators while the test files assert visible outcomes. [Selenium fixtures](tests/selenium/conftest.py)

Faseeh's three modules passed **40 Selenium tests**. An earlier Faseeh-only regression passed **169 tests** across both layers. The later team-wide Windows report run on 29 November 2026 collected 93 Selenium cases and recorded 92 passes and one Chrome renderer timeout in `test_admin_redirects_guest_to_login`. That case passed on an isolated rerun. The original full-run report records the timeout.

## 10. Module suite runners

| Suite | Pytest | Selenium | Total passed |
| --- | ---: | ---: | ---: |
| [Signup](tests/suites/suites_signup_faseeh.py) | 34 | 12 | 46 |
| [Schedules](tests/suites/suites_schedules_faseeh.py) | 33 | 11 | 44 |
| [Booking](tests/suites/suites_booking_faseeh.py) | 62 | 17 | 79 |

Each runner passes the module's two existing test files and the root `pytest.ini` to `pytest.main()`. It accepts pytest options and returns the pytest exit status. All three runners passed using the commands below.

```powershell
python tests/suites/suites_signup_faseeh.py
python tests/suites/suites_schedules_faseeh.py
python tests/suites/suites_booking_faseeh.py
```

## 11. GitHub Actions — CI reporting

Faseeh extended the team’s existing workflow on `faseeh-CI`. The workflow uses Ubuntu 24.04, Python 3.14, and headless Chrome. It runs on pushes, pull requests, and manual dispatch. A merge into `main` triggers a push run. [.github/workflows/ci.yml](.github/workflows/ci.yml)

- Generate separate JUnit XML reports for pytest and Selenium and XML and HTML coverage for the service and data layers.
- Read test totals, step outcomes, and coverage from generated reports for the job summary.
- Upload `sct-test-reports-attempt-<attempt>` and retain it for 30 days. The artifact contains the XML reports and `htmlcov/`.
- Run the Selenium suite and collect available reports after a pytest failure when setup succeeded. Failing tests still fail the job.

`actionlint` passed locally. The reporting script read the Windows pytest and Selenium XML files and produced the expected counts and coverage summary. GitHub run and artifact verification for the reporting branch were pending when these results were recorded. [GitHub Actions](https://github.com/faseehullah404/SCT-Python-Testing/actions)

## 12. Individual contribution summary

Faseeh completed **129 pytest cases, 40 Selenium cases, three page objects, and three module suite runners** across Signup, Schedules, and Booking. Both members contribute to pytest, Selenium, and suites. Zohaib's assigned modules are Authentication, My Tickets, and Administration. [Zohaib's contribution](README_Zohaib.md)
