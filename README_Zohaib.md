# Smart City Transport — Zohaib's Testing Contribution

## Contributor

- Name: Zohaib
- GitHub: Zohaib82005
- Assigned modules: Authentication, My Tickets, Administration

## Implementation Progress

| Module | Pytest | Selenium and POM | Test Suite |
|---|---|---|---|
| Authentication | Completed | Pending | Pending |
| My Tickets | Pending | Pending | Pending |
| Administration | Pending | Pending | Pending |
| My Tickets | Completed | Pending | Pending |
| Administration | Completed | Pending | Pending |
| Authentication | Completed | Completed | Pending |
| My Tickets | Completed | Completed | Pending |

## 1. Authentication — Pytest Testing

**Test file:** `tests/pytest/pytest_auth_zohaib.py`

**Branch:** `zohaib-PYtests`

**GitHub Issue:** #4

### Tested Functionality

- Valid and invalid authentication credentials.
- Email whitespace and case normalization.
- Empty email and password inputs.
- Password case sensitivity.
- Missing, empty and unsupported password hashes.
- Guest account authentication restrictions.
- Repository dependency interactions.
- Password verification error handling.
- Regular user and administrator login redirects.
- Session creation and logout cleanup.
- CSRF protection.

### Testing Techniques

- Positive and negative testing.
- Equivalence Class Partitioning (ECP).
- Empty-input boundary and error testing.
- Parameterized testing.
- Reusable pytest fixtures.
- Mocking and monkeypatching.
- Database-backed service testing.
- Flask test client integration testing.

### Test Execution Results

| Category | Result |
|---|---:|
| Service tests | 16 passed |
| Route integration tests | 8 passed |
| Total tests | 24 |
| Passed | 24 |
| Failed | 0 |
| Skipped | 0 |
| Pass rate | 100% |

### Code Coverage

| Module | Statements | Missed | Branches | Partial branches | Coverage |
|---|---:|---:|---:|---:|---:|
| services/accounts.py | 33 | 5 | 12 | 4 | 80% |
| data/user_repository.py | 9 | 3 | 0 | 0 | 67% |
| Total | 42 | 8 | 12 | 4 | 78% |

The measured coverage includes shared account functionality beyond the authentication module.

### Execution Commands

```powershell
python -m pytest tests/pytest/pytest_auth_zohaib.py -v
```

```powershell
python -m pytest tests/pytest/pytest_auth_zohaib.py --cov=sct.services.accounts --cov=sct.data.user_repository --cov-branch --cov-report=term-missing
```

### Execution Environment

- Operating system: Windows
- Python: 3.14.2
- Flask: 3.1.3
- pytest: 9.2.0
- pytest-cov: 7.1.0
- Selenium: 4.54.0
- Coverage run execution time: 7.28 seconds
## 2. My Tickets — Pytest Testing

**Test file:** `tests/pytest/pytest_tickets_zohaib.py`

**Branch:** `zohaib-PYtests`

**GitHub Issue:** #5

### Tested Functionality

- Retrieval of user-owned tickets.
- Ticket ordering and result limits.
- Empty results and unknown users.
- Ticket modification and fare recalculation.
- Minimum and maximum seat capacity validation.
- Invalid seat values and data types.
- Successful ticket cancellation and seat release.
- Unauthorized ticket modification and cancellation.
- Invalid and nonexistent ticket IDs.
- Restrictions on departed tickets.
- Unknown ticket actions.
- Database integrity and transaction rollback.
- Repository dependency interactions.

### Testing Techniques

- Positive and negative testing.
- Equivalence Class Partitioning (ECP).
- Boundary Value Analysis (BVA).
- Parameterized testing.
- Reusable pytest fixtures.
- Mocking and monkeypatching.
- Exception testing using pytest.raises().
- Database-backed integration testing.
- Authorization testing.
- Transaction rollback testing.

### Boundary Value Analysis

The test fixture contains a vehicle with a capacity of five seats. The current user's ticket holds two seats, while another user's ticket holds one seat. The maximum permitted seat count during an update is therefore four.

| Requested Seats | Expected Result |
|---:|---|
| 0 | Rejected |
| 1 | Accepted — minimum |
| 2 | Accepted — above minimum |
| 3 | Accepted — below maximum |
| 4 | Accepted — maximum |
| 5 | Rejected — above maximum |

### Test Execution Results

| Category | Passed |
|---|---:|
| Ticket listing and result limits | 8 |
| Ticket update and capacity validation | 11 |
| Successful cancellation | 1 |
| Unauthorized operations | 2 |
| Nonexistent ticket IDs | 2 |
| Invalid ticket IDs | 7 |
| Departed ticket restrictions | 2 |
| Unknown action | 1 |
| Transaction rollback | 1 |
| Total | 35 |

- Passed: 35
- Failed: 0
- Skipped: 0
- Pass rate: 100%
- Coverage run execution time: 0.28 seconds

### Code Coverage

| Module | Statements | Missed | Branches | Partial Branches | Coverage |
|---|---:|---:|---:|---:|---:|
| data/booking_repository.py | 19 | 3 | 0 | 0 | 84% |
| services/bookings.py | 72 | 30 | 38 | 5 | 55% |
| Total | 91 | 33 | 38 | 5 | 60% |

The measured coverage includes shared booking functionality beyond the My Tickets module, including functionality assigned to Faseeh.

### Execution Commands

```powershell
python -m pytest tests/pytest/pytest_tickets_zohaib.py -v
```

```powershell
python -m pytest tests/pytest/pytest_tickets_zohaib.py --cov=sct.services.bookings --cov=sct.data.booking_repository --cov-branch --cov-report=term-missing
```
## 3. Administration — Pytest Testing

**Test file:** `tests/pytest/pytest_admin_zohaib.py`

**Branch:** `zohaib-PYtests`

**GitHub Issue:** #6

### Tested Functionality

- Administrator account creation and password hashing.
- Administrator role validation and authorization.
- Password and email length boundaries.
- Invalid and duplicate email validation.
- Administrative field validation and type conversion.
- Integer and decimal boundary validation.
- Required fields and invalid input formats.
- Date and time validation.
- Bus and train selection.
- Station, vehicle, driver and price CRUD operations.
- Unsupported administrative actions.
- Missing records and database constraints.
- Route endpoint validation.
- Schedule and route consistency.
- Departure and arrival time validation.
- Vehicle capacity restrictions based on booked seats.
- Dashboard data retrieval.
- Database integrity and transaction rollback.

### Testing Techniques

- Positive and negative testing.
- Equivalence Class Partitioning (ECP).
- Boundary Value Analysis (BVA).
- Pure unit testing.
- Database-backed integration testing.
- Parameterized testing.
- Reusable pytest fixtures and helper functions.
- Exception testing using pytest.raises().
- Floating-point comparison using pytest.approx().
- Authorization and password security testing.
- Database constraint testing.
- Monkeypatching and fault injection.
- Transaction rollback testing.

### Boundary Value Analysis

| Parameter | Below Boundary | At Boundary | Above Boundary |
|---|---|---|---|
| Minimum password length | 7 — Rejected | 8 — Accepted | 9 — Accepted |
| Maximum email length | 179 — Accepted | 180 — Accepted | 181 — Rejected |
| Minimum vehicle capacity | 0 — Rejected | 1 — Accepted | 2 — Accepted |
| Minimum driver experience | -1 — Rejected | 0 — Accepted | 1 — Accepted |
| Maximum manufacture year | 9998 — Accepted | 9999 — Accepted | 10000 — Rejected |
| Minimum base fare | -0.01 — Rejected | 0 — Accepted | 0.01 — Accepted |
| Maximum fare | 99999999.98 — Accepted | 99999999.99 — Accepted | 100000000 — Rejected |
| Booked seat capacity | 2 — Rejected | 3 — Accepted | 4 — Accepted |
| Arrival time relative to departure | -1 minute — Rejected | Equal — Rejected | +1 minute — Accepted |

### Test Execution Results

| Category | Passed |
|---|---:|
| Admin accounts and roles | 18 |
| Administrative field validation | 55 |
| CRUD operations | 19 |
| Route validation | 5 |
| Schedule validation | 8 |
| Vehicle capacity BVA | 6 |
| Schedule vehicle restriction | 1 |
| Dashboard testing | 2 |
| Transaction rollback | 1 |
| Total | 115 |

- Passed: 115
- Failed: 0
- Skipped: 0
- Pass rate: 100%
- Coverage run execution time: 3.10 seconds

### Code Coverage

| Module | Statements | Missed | Branches | Partial Branches | Coverage |
|---|---:|---:|---:|---:|---:|
| data/admin_repository.py | 17 | 0 | 0 | 0 | 100% |
| data/user_repository.py | 9 | 1 | 0 | 0 | 89% |
| services/accounts.py | 33 | 9 | 12 | 1 | 69% |
| services/admin.py | 75 | 0 | 48 | 0 | 100% |
| Total | 134 | 10 | 60 | 1 | 92% |

The administration service and administration repository achieved 100% measured code coverage. The combined coverage includes shared account functionality beyond the administration module.

### Execution Commands

```powershell
python -m pytest tests/pytest/pytest_admin_zohaib.py -v
```

```powershell
python -m pytest tests/pytest/pytest_admin_zohaib.py --cov=sct.services.admin --cov=sct.services.accounts --cov=sct.data.admin_repository --cov=sct.data.user_repository --cov-branch --cov-report=term-missing
```

## 4. Pytest Implementation Summary

| Module | Tests | Passed | Failed | Coverage |
|---|---:|---:|---:|---:|
| Authentication | 24 | 24 | 0 | 78% |
| My Tickets | 35 | 35 | 0 | 60% |
| Administration | 115 | 115 | 0 | 92% |
| Total | 174 | 174 | 0 | — |

All 174 tests have passed in individual module executions. Combined regression testing is pending.

The tests reuse the project's shared database fixture and maintain separate module-specific test files. No changes to the original application logic were required.

Coverage percentages are measured independently for each module's selected source files and are not averaged to calculate overall project coverage.
## 5. Combined Pytest Regression Testing

The combined pytest suite includes the contributions of both team members.

### Test Distribution

| Contributor | Module | Tests |
|---|---|---:|
| Faseeh | Signup | 34 |
| Faseeh | Schedules | 33 |
| Faseeh | Booking | 62 |
| Zohaib | Authentication | 24 |
| Zohaib | My Tickets | 35 |
| Zohaib | Administration | 115 |
| Total | All modules | 303 |

### Combined Code Coverage

| Source File | Statements | Missed | Branches | Partial Branches | Coverage |
|---|---:|---:|---:|---:|---:|
| data/__init__.py | 0 | 0 | 0 | 0 | 100% |
| data/admin_repository.py | 17 | 0 | 0 | 0 | 100% |
| data/booking_repository.py | 19 | 0 | 0 | 0 | 100% |
| data/db.py | 33 | 3 | 6 | 2 | 87% |
| data/user_repository.py | 9 | 0 | 0 | 0 | 100% |
| services/__init__.py | 0 | 0 | 0 | 0 | 100% |
| services/accounts.py | 33 | 0 | 12 | 0 | 100% |
| services/admin.py | 75 | 0 | 48 | 0 | 100% |
| services/bookings.py | 72 | 0 | 38 | 0 | 100% |
| Total | 258 | 3 | 104 | 2 | 99% |

### Coverage Analysis

- Combined service and data layer coverage: 99%.
- All business logic service modules achieved 100% measured coverage.
- All repository modules achieved 100% measured coverage.
- The database utility module achieved 87% coverage.
- Only three statements and two partial branches remain uncovered.

The combined coverage demonstrates the complementary testing contributions of both team members.

### Execution Commands

```powershell
python -m pytest tests/pytest -v
```

```powershell
python -m pytest tests/pytest --cov=sct.services --cov=sct.data --cov-branch --cov-report=term-missing
```
## 6. Authentication — Selenium and Page Object Model

**Branch:** `zohaib-Selenuim`

**GitHub Issue:** #4

### Implementation Files

- Selenium tests: `tests/selenium/selenuim_auth_zohaib.py`
- Page Object: `tests/selenium/pages/selenuim_auth_page_zohaib.py`

### Tested Functionality

- Successful regular user login.
- Successful administrator login.
- Role-based redirects and navigation visibility.
- Successful logout and restoration of guest navigation.
- Incorrect passwords and unknown email addresses.
- Password case sensitivity and additional whitespace.
- Required email and password fields.
- Invalid email format validation.
- Email case and whitespace normalization.
- Recovery after unsuccessful login.
- Successful login after logout.

### Page Object Model

The `LoginPage` class separates browser interactions from test assertions and provides reusable locators and methods for authentication workflows.

Reusable methods include:

- `open()`
- `fill_form()`
- `submit()`
- `login()`
- `logout()`
- `wait_for_path()`
- `error_message()`
- `greeting()`
- `field_validation_message()`
- Navigation visibility methods.

Explicit waits are implemented using Selenium WebDriverWait and expected conditions. No hardcoded sleep delays are used.

### Fixtures

The implementation reuses the project's existing Selenium fixtures:

- `app`: Flask application with an isolated temporary SQLite database.
- `base_url`: Local Flask test server.
- `browser`: Headless Chrome WebDriver.

Module-specific fixtures:

- `auth_users`: Creates regular user and administrator test accounts.
- `login_page`: Provides a reusable LoginPage instance.

### Testing Techniques

- Positive and negative testing.
- Equivalence Class Partitioning (ECP).
- Parameterized testing.
- Client-side validation testing.
- Server-side validation testing.
- Role-based authorization testing.
- State transition testing.
- Error recovery testing.
- Page Object Model.
- Explicit waits and reusable locators.
- Visible UI outcome assertions.

### Test Execution Results

| Category | Passed |
|---|---:|
| Successful login and logout | 3 |
| Invalid credentials | 4 |
| Browser-side validation | 3 |
| Email normalization | 2 |
| Login recovery | 1 |
| Session lifecycle | 1 |
| Total | 14 |

- Passed: 14
- Failed: 0
- Skipped: 0
- Pass rate: 100%
- Execution time: 174.47 seconds

### Execution Command

```powershell
python -m pytest tests/selenium/selenuim_auth_zohaib.py -v
```

### Combined Authentication Results

| Testing Type | Passed | Failed |
|---|---:|---:|
| Pytest | 24 | 0 |
| Selenium | 14 | 0 |
| Total | 38 | 0 |

Authentication pytest and Selenium implementations are complete. The module suite runner remains pending.

No modifications to the original application logic or shared Selenium fixtures were required.
## 7. My Tickets — Selenium and Page Object Model

**Branch:** `zohaib-Selenuim`

**GitHub Issue:** #5

### Implementation Files

- Selenium tests: `tests/selenium/selenuim_tickets_zohaib.py`
- Page Object: `tests/selenium/pages/selenuim_tickets_page_zohaib.py`

### Tested Functionality

- Display of owned tickets with correct ticket code, fare, seats and route details.
- Prevention of other users' ticket visibility.
- Empty state for accounts without bookings.
- Redirection of unauthenticated users to the login page.
- Successful ticket modification.
- Seat capacity boundary validation.
- Automatic fare recalculation.
- Rejection of excessive seat requests.
- Browser-side validation of zero and empty seat inputs.
- Closing the edit modal without saving changes.
- Accepting and dismissing cancellation confirmation dialogs.
- Successful ticket cancellation.
- Persistence of changes after page reload.
- Preservation of other users' tickets after cancellation.

### Boundary Value Analysis

The test fixture uses a bus with a capacity of five seats. The authenticated user initially holds two seats, while another user holds one seat. Therefore, the maximum permitted seat count for the authenticated user's ticket is four.

| Seat Input | Boundary | Expected Result |
|---|---|---|
| 0 | Minimum - 1 | Rejected |
| 1 | Minimum | Accepted |
| 2 | Minimum + 1 | Accepted |
| 3 | Maximum - 1 | Accepted |
| 4 | Maximum | Accepted |
| 5 | Maximum + 1 | Rejected |
| Empty | Invalid input | Rejected |

All accepted seat modifications verify the corresponding recalculated fare.

### Page Object Model

The `TicketsPage` class encapsulates ticket-related browser interactions, reusable locators, modal handling, confirmation dialogs and explicit waits.

The existing `LoginPage` is reused for authentication workflows, avoiding duplicate login automation.

Reusable operations include:

- Opening the My Tickets page.
- Retrieving ticket details and ticket counts.
- Checking ticket visibility.
- Opening and closing edit modals.
- Updating seat quantities.
- Retrieving validation and notification messages.
- Handling JavaScript confirmation dialogs.
- Waiting for cancelled tickets to disappear.

Browser interactions are separated from test assertions.

### Fixtures

Existing shared fixtures:

- `app`
- `base_url`
- `browser`

Module-specific fixtures:

- `ticket_users`: Creates test accounts, transport records, schedules and tickets in the temporary database.
- `login_page`: Provides the reusable LoginPage instance.
- `tickets_page`: Provides the TicketsPage instance.
- `signed_in_tickets_page`: Authenticates the test user and opens the My Tickets page.

### Testing Techniques

- Positive and negative testing.
- Boundary Value Analysis (BVA).
- Equivalence Class Partitioning (ECP).
- Parameterized testing.
- Client-side and server-side validation.
- Authentication and access control testing.
- Data integrity and isolation testing.
- State transition testing.
- Confirmation dialog testing.
- Page Object Model and explicit waits.
- Visible UI outcome assertions.

### Test Execution Results

| Category | Passed |
|---|---:|
| Ticket display and access | 4 |
| Valid seat modifications | 4 |
| Excess capacity rejection | 1 |
| Browser-side validation | 2 |
| Close editing without saving | 1 |
| Cancellation confirmation | 2 |
| Cancellation isolation | 1 |
| Total | 15 |

- Passed: 15
- Failed: 0
- Skipped: 0
- Pass rate: 100%
- Execution time: 128.68 seconds

### Execution Command

```powershell
python -m pytest tests/selenium/selenuim_tickets_zohaib.py -v
```

### Combined My Tickets Results

| Testing Type | Passed | Failed |
|---|---:|---:|
| Pytest | 35 | 0 |
| Selenium | 15 | 0 |
| Total | 50 | 0 |

My Tickets pytest and Selenium implementations are complete. The module suite runner remains pending.

No modifications to the original application logic or shared Selenium fixtures were required.