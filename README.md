# Smart City Transport

Smart City Transport (SCT) is a Flask web app for browsing bus and train departures, booking seats, managing tickets, and administering transport records. It stores accounts, transport records, and bookings in a local SQLite database.

## Start the existing local setup

For the configured checkout on this computer, open PowerShell and run:

```powershell
cd 'C:\Users\fasi\Documents\ChatGPT\SCT-Python\sct'
.\.venv\bin\python.exe -m flask --app . run --port 5001
```

Open [http://127.0.0.1:5001](http://127.0.0.1:5001). Keep the terminal open while using the app. Press **Ctrl+C** in that terminal to stop it. Sign in with `admin@sct.local` and the password you chose when creating the account.

## First-time setup on Windows

Install Python 3.10 or later. Open PowerShell in the repository root that contains `requirements.txt`, `__init__.py`, `presentation/`, `services/`, and `data/`.

```powershell
python --version
python -m venv .venv

$python = '.\.venv\Scripts\python.exe'
if (-not (Test-Path $python)) { $python = '.\.venv\bin\python.exe' }

& $python -m pip install -r requirements.txt
& $python -m flask --app . init-db --demo
& $python -m flask --app . create-admin admin@sct.local
& $python -m flask --app . run --port 5001
```

- `init-db --demo` creates `../instance/sct.sqlite3` in the parent folder of this checkout and populates it with sample transport data and upcoming departures. Run it once per database. To start with an empty database, use `init-db` without `--demo` during setup.
- `create-admin` prompts twice for a password of at least eight characters. The password input is hidden as you type. Sign in with the email and password you chose. For regular customer accounts, use **Sign Up** in the app.
- Open [http://127.0.0.1:5001](http://127.0.0.1:5001). Press **Ctrl+C** in PowerShell to stop the server.

## Run again

Open PowerShell in the same repository folder. Select the virtual environment executable again when opening a new terminal. The existing SQLite file keeps your accounts, schedules, and bookings between runs.

```powershell
$python = '.\.venv\Scripts\python.exe'
if (-not (Test-Path $python)) { $python = '.\.venv\bin\python.exe' }

& $python -m flask --app . run --port 5001
```

If port 5001 is already in use, stop the earlier SCT server with **Ctrl+C** in its terminal before starting another copy. To deliberately use another port, run `& $python -m flask --app . run --port 5002` and open [http://127.0.0.1:5002](http://127.0.0.1:5002).

If a form reports that the database needs write permission, stop the server and launch it from your own PowerShell window using the commands above. The database file and its parent folder both need write access.

If a form expires after restarting Flask, reload the page and sign in again. If demo departures have passed, create new ones in **Admin → Schedules**.

For login and guest sessions to survive a server restart, set `SCT_SECRET_KEY` to the same strong random value before each launch. To generate a value, run `& $python -c "import secrets; print(secrets.token_hex(32))"`. Set it in PowerShell with `$env:SCT_SECRET_KEY = '<your-generated-value>'` and keep it out of Git. Signing in before booking lets you access your tickets from another browser.

## Useful commands

After selecting `$python` as shown above, run these from the repository root.

```powershell
# Install or update dependencies after pulling code changes.
& $python -m pip install -r requirements.txt

# Create another admin account with an unused email.
& $python -m flask --app . create-admin another-admin@sct.local

# List the available web routes.
& $python -m flask --app . routes

# Show command options.
& $python -m flask --app . --help
& $python -m flask --app . create-admin --help
```

If the database already exists, continue to the run command. Initialization refuses to overwrite existing data.

## Project structure

| Folder | Responsibility |
| --- | --- |
| `presentation/` | Flask routes and CLI commands, Jinja templates, and static assets |
| `services/` | Account, booking, fare, and admin rules |
| `data/` | SQLite connections, transactions, repositories, schema, and demo data |

`create_app(config)` accepts a custom database path and session key. `init_database(connection)` in `data/db.py` can initialize a separate SQLite database for future pytest fixtures.

Keep `.venv/`, `instance/`, and `__pycache__/` out of Git. The included schema and demo data let each collaborator create their own local database.
