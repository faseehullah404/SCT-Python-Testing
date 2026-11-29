# Smart City Transport

Smart City Transport (SCT) is a Flask web app for browsing bus and train departures, booking seats, managing tickets, and administering transport records. It uses a local SQLite database, so a separate database server and XAMPP are unnecessary.

## First-time setup on Windows

Install Python 3.10 or later. Name the checkout folder `sct` so the test imports resolve. Open PowerShell in that folder, which contains `requirements.txt`, `presentation/`, `services/`, and `data/`.

```powershell
python --version
python -m venv .venv

$python = '.\.venv\Scripts\python.exe'
if (-not (Test-Path $python)) { $python = '.\.venv\bin\python.exe' }

& $python -m pip install -r requirements.txt
& $python -m flask --app . init-db --demo
& $python -m flask --app . create-admin admin@sct.local
& $python -m flask --app . run
```

- `init-db --demo` creates `../instance/sct.sqlite3` and populates it with sample transport data and upcoming departures. Run it once per database. To start with an empty database, use `init-db` without `--demo` during setup.
- `create-admin` prompts twice for a password of at least eight characters. The password input is hidden as you type. Sign in with the email and password you chose. For regular customer accounts, use **Sign Up** in the app.
- Open [http://127.0.0.1:5000](http://127.0.0.1:5000). Press **Ctrl+C** in PowerShell to stop the server.

## Run again

Open PowerShell in the same folder. The existing SQLite file keeps your accounts, schedules, and bookings between runs.

```powershell
$python = '.\.venv\Scripts\python.exe'
if (-not (Test-Path $python)) { $python = '.\.venv\bin\python.exe' }

& $python -m flask --app . run
```

If port 5000 is busy, run `& $python -m flask --app . run --port 5001` and open [http://127.0.0.1:5001](http://127.0.0.1:5001). If demo departures have passed, create new ones in **Admin → Schedules**.

For login and guest sessions to survive a server restart, set `SCT_SECRET_KEY` to the same strong random value before each launch. To generate a value, run `& $python -c "import secrets; print(secrets.token_hex(32))"`. Set it in PowerShell with `$env:SCT_SECRET_KEY = '<your-generated-value>'` and keep it out of Git. Signing in before booking lets you access your tickets from another browser.

## Project structure

| Folder | Responsibility |
| --- | --- |
| `presentation/` | Flask routes and CLI commands, Jinja templates, and static assets |
| `services/` | Account, booking, fare, and admin rules |
| `data/` | SQLite connections, transactions, repositories, schema, and demo data |
| `tests/pytest/` | Service and repository tests |
| `tests/selenium/` | Browser tests and fixtures for the Flask server and Chrome |
| `tests/selenium/pages/` | Page objects for locators, explicit waits, and browser actions |
| `tests/suites/` | Runners that execute the pytest and Selenium tests for one module |

`sct.create_app(config)` accepts a custom database path and session key. The shared [`db` fixture](tests/conftest.py) uses a fresh in-memory SQLite database for each service test. The [Selenium fixtures](tests/selenium/conftest.py) start Flask with a temporary SQLite database and close the browser and server after each test.

Keep `.venv/`, `instance/`, and `__pycache__/` out of Git. The included schema and demo data let each collaborator create their own local database.

## Run the tests

Start in the `sct` repository root and select the virtual environment's Python executable.

```powershell
$python = '.\.venv\Scripts\python.exe'
if (-not (Test-Path $python)) { $python = '.\.venv\bin\python.exe' }
```

If your virtual environment lives elsewhere, set `$python` to the absolute path of its Python executable. Install Google Chrome for the browser tests. Selenium can download a compatible ChromeDriver on the first run.

```powershell
$python = (Resolve-Path -LiteralPath $python).Path
& $python -m pip install -r requirements.txt pytest pytest-cov selenium
& $python -m pytest
```

[pytest.ini](pytest.ini) discovers the `pytest_*.py` and `selenuim_*.py` files from the repository root. To run one layer, pass `tests/pytest` for service and repository tests or `tests/selenium` for browser tests. Selenium uses headless Chrome and starts its own Flask server on a free local port.

## Run a module suite

Use the same Python executable from the `sct` root. Each command runs one module's pytest and Selenium tests together.

```powershell
& $python tests/suites/suites_signup_faseeh.py
& $python tests/suites/suites_schedules_faseeh.py
& $python tests/suites/suites_booking_faseeh.py
```

Each runner accepts pytest options. Add `--collect-only` to list its cases without launching Chrome.

## Measure unit test coverage

Use the same Python executable in the repository root.

```powershell
$coverageOptions = @(
    '--cov=sct.services.accounts'
    '--cov=sct.services.bookings'
    '--cov=sct.data.booking_repository'
    '--cov-branch'
    '--cov-report=term-missing'
)
& $python -m pytest tests/pytest @coverageOptions
```

Faseeh and Zohaib both contribute to pytest, Selenium, and suites. The team uses Equivalence Class Partitioning (ECP) and Boundary Value Analysis (BVA) to choose test cases. Selenium tests use Page Object Model (POM) for page locators, waits, and actions, with assertions in the test files. See [Faseeh's README](README_Faseeh.md) for the implemented tests and verification results.
