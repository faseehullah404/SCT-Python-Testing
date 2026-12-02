
from unittest.mock import Mock

import pytest
from werkzeug.security import generate_password_hash
from sct import create_app
from sct.data.db import get_db, init_database
from sct.services import accounts


EMAIL = "zohaib@example.com"
PASSWORD = "test-pass-123"


@pytest.fixture
def auth_db(db):
    accounts.signup(
        db,
        "Zohaib",
        EMAIL,
        "03001234567",
        PASSWORD,
    )
    return db


# Positive test

def test_authenticate_valid_credentials(auth_db):
    user = accounts.authenticate(auth_db, EMAIL, PASSWORD)

    assert user is not None
    assert user["email"] == EMAIL
    assert user["full_name"] == "Zohaib"
    assert user["role"] == "user"
    assert user["is_guest"] == 0


# ECP - Invalid credentials

@pytest.mark.parametrize(
    ("email", "password"),
    [
        pytest.param(EMAIL, "wrong-password", id="wrong-password"),
        pytest.param("unknown@example.com", PASSWORD, id="unknown-email"),
        pytest.param("", PASSWORD, id="empty-email"),
        pytest.param(EMAIL, "", id="empty-password"),
        pytest.param("   ", PASSWORD, id="whitespace-email"),
        pytest.param(EMAIL, PASSWORD.upper(), id="password-case"),
        pytest.param(EMAIL, PASSWORD + " ", id="password-space"),
    ],
)
def test_authenticate_invalid_credentials(auth_db, email, password):
    assert accounts.authenticate(auth_db, email, password) is None


# Email normalization

@pytest.mark.parametrize(
    "email",
    [
        pytest.param("  " + EMAIL + "  ", id="email-whitespace"),
        pytest.param(EMAIL.upper(), id="uppercase-email"),
    ],
)
def test_authenticate_accepts_email_variations(auth_db, email):
    user = accounts.authenticate(auth_db, email, PASSWORD)

    assert user is not None
    assert user["email"] == EMAIL


# Missing or unsupported password hashes

@pytest.mark.parametrize(
    "password_hash",
    [
        pytest.param(None, id="missing-hash"),
        pytest.param("", id="empty-hash"),
        pytest.param(
            "unsupported$salt$hash",
            id="unsupported-hash",
        ),
    ],
)
def test_authenticate_rejects_invalid_hashes(auth_db, password_hash):
    with auth_db:
        auth_db.execute(
            "UPDATE users SET password_hash = ? WHERE email = ?",
            (password_hash, EMAIL),
        )

    assert accounts.authenticate(auth_db, EMAIL, PASSWORD) is None


def test_authenticate_rejects_guest_account(db):
    with db:
        db.execute(
            """
            INSERT INTO users
                (full_name, email, password_hash, is_guest)
            VALUES (?, ?, ?, 1)
            """,
            ("Guest User", EMAIL, generate_password_hash(PASSWORD)),
        )

    assert accounts.authenticate(db, EMAIL, PASSWORD) is None


# Mocking the repository dependency

def test_authenticate_trims_email_before_lookup(db, monkeypatch):
    find_account = Mock(return_value=None)

    monkeypatch.setattr(
        accounts.user_repository,
        "find_account",
        find_account,
    )

    result = accounts.authenticate(db, "  " + EMAIL + "  ", PASSWORD)

    assert result is None
    find_account.assert_called_once_with(db, EMAIL)


# Error handling

def test_authenticate_handles_password_hash_error(auth_db, monkeypatch):
    check_hash = Mock(
        side_effect=ValueError("Unsupported password hash")
    )

    monkeypatch.setattr(
        accounts,
        "check_password_hash",
        check_hash,
    )

    result = accounts.authenticate(auth_db, EMAIL, PASSWORD)

    assert result is None
    check_hash.assert_called_once()

# ==========================================
# Flask Authentication Route Tests
# ==========================================

ADMIN_EMAIL = "admin@example.com"
ADMIN_PASSWORD = "admin-pass-123"


@pytest.fixture
def auth_app(tmp_path):
    app = create_app({
        "TESTING": True,
        "DATABASE": tmp_path / "auth_test.sqlite3",
        "SECRET_KEY": "auth-testing-secret",
    })

    with app.app_context():
        connection = get_db()

        init_database(connection)

        accounts.signup(
            connection,
            "Zohaib",
            EMAIL,
            "03001234567",
            PASSWORD,
        )

        accounts.create_admin(
            connection,
            ADMIN_EMAIL,
            ADMIN_PASSWORD,
        )

    return app


@pytest.fixture
def auth_client(auth_app):
    return auth_app.test_client()


def get_csrf_token(client):
    client.get("/login")

    with client.session_transaction() as session:
        return session["csrf_token"]


def submit_login(client, email, password):
    return client.post(
        "/login",
        data={
            "email": email,
            "password": password,
            "csrf_token": get_csrf_token(client),
        },
        follow_redirects=False,
    )


# Login page availability

def test_login_page_loads(auth_client):
    response = auth_client.get("/login")

    assert response.status_code == 200
    assert b"Welcome back" in response.data
    assert b'name="csrf_token"' in response.data


# Successful login and role-based redirection

@pytest.mark.parametrize(
    ("email", "password", "role", "destination", "name"),
    [
        pytest.param(
            EMAIL,
            PASSWORD,
            "user",
            "/",
            "Zohaib",
            id="regular-user",
        ),
        pytest.param(
            ADMIN_EMAIL,
            ADMIN_PASSWORD,
            "admin",
            "/admin",
            "System Admin",
            id="administrator",
        ),
    ],
)
def test_login_redirects_by_role(
    auth_client, email, password, role, destination, name
):
    response = submit_login(
        auth_client,
        email,
        password,
    )

    assert response.status_code == 302
    assert response.headers["Location"] == destination

    with auth_client.session_transaction() as session:
        assert session["user_id"] > 0
        assert session["user_role"] == role
        assert session["user_name"] == name


# Invalid login attempts

@pytest.mark.parametrize(
    ("email", "password"),
    [
        pytest.param(
            EMAIL,
            "wrong-password",
            id="incorrect-password",
        ),
        pytest.param(
            "unknown@example.com",
            PASSWORD,
            id="unknown-email",
        ),
        pytest.param(
            EMAIL,
            "",
            id="empty-password",
        ),
    ],
)
def test_login_rejects_invalid_credentials(
    auth_client, email, password
):
    response = submit_login(
        auth_client,
        email,
        password,
    )

    assert response.status_code == 200
    assert b"Invalid email or password." in response.data

    with auth_client.session_transaction() as session:
        assert "user_id" not in session
        assert "user_role" not in session


# Logout and session cleanup

def test_logout_clears_session(auth_client):
    login_response = submit_login(
        auth_client,
        EMAIL,
        PASSWORD,
    )

    assert login_response.status_code == 302

    with auth_client.session_transaction() as session:
        assert "user_id" in session

    token = get_csrf_token(auth_client)

    response = auth_client.post(
        "/logout",
        data={"csrf_token": token},
        follow_redirects=False,
    )

    assert response.status_code == 302
    assert response.headers["Location"] == "/"

    with auth_client.session_transaction() as session:
        assert not session


# CSRF protection

def test_login_rejects_missing_csrf_token(auth_client):
    auth_client.get("/login")

    response = auth_client.post(
        "/login",
        data={
            "email": EMAIL,
            "password": PASSWORD,
        },
    )

    assert response.status_code == 400

    with auth_client.session_transaction() as session:
        assert "user_id" not in session
