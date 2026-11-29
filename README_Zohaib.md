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
