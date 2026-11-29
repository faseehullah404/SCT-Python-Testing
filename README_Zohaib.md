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
