import hashlib
import sqlite3
import sys
from unittest.mock import Mock

import pytest
from werkzeug.security import check_password_hash

from sct.services import accounts


SIGNUP_DETAILS = {
    "name": "Faseeh",
    "email": "faseeh@example.com",
    "phone": "03001234567",
    "password": "test-pass-123",
}


@pytest.fixture
def hash_password(monkeypatch):
    mock_hash = Mock(return_value="test-password-hash")
    monkeypatch.setattr(accounts, "generate_password_hash", mock_hash)
    return mock_hash


@pytest.mark.parametrize(
    ("email", "expected"),
    [
        ("a@b.co", True),
        ("person+tag@sub.example.com", True),
        ("PERSON@EXAMPLE.COM", True),
        ("", False),
        ("person.example.com", False),
        ("person@@example.com", False),
        ("@example.com", False),
        ("person@.com", False),
        ("person@example", False),
        ("person@example.", False),
        ("pe rson@example.com", False),
        ("person@example.com\n", False),
    ],
)
def test_valid_email(email, expected):
    assert accounts.valid_email(email) is expected


def test_signup_trims_fields_and_saves_account(db, hash_password, capsys):
    accounts.signup(db, " Faseeh ", " faseeh@example.com ", " 03001234567 ", "test-pass-123")

    user = db.execute("SELECT * FROM users WHERE email = ?", ("faseeh@example.com",)).fetchone()
    if user is None:
        pytest.fail("Signup did not save the account.")

    assert user["full_name"] == "Faseeh"
    assert user["email"] == "faseeh@example.com"
    assert user["phone"] == "03001234567"
    assert user["password_hash"] == "test-password-hash"
    assert user["role"] == "user"
    assert user["is_guest"] == 0
    hash_password.assert_called_once_with("test-pass-123")

    captured = capsys.readouterr()
    assert captured.out == ""
    assert captured.err == ""


@pytest.mark.parametrize(
    ("field", "value"),
    [
        pytest.param("name", "F" * 119, id="name-119"),
        pytest.param("name", "F" * 120, id="name-120"),
        pytest.param("email", "f" * 167 + "@example.com", id="email-179"),
        pytest.param("email", "f" * 168 + "@example.com", id="email-180"),
        pytest.param("phone", "", id="phone-empty"),
        pytest.param("phone", "0" * 29, id="phone-29"),
        pytest.param("phone", "0" * 30, id="phone-30"),
        pytest.param("password", "p" * 8, id="password-8"),
        pytest.param("password", "p" * 9, id="password-9"),
    ],
)
def test_signup_accepts_valid_values(db, hash_password, field, value):
    details = SIGNUP_DETAILS.copy()
    details[field] = value

    accounts.signup(db, **details)

    assert db.execute("SELECT COUNT(*) FROM users").fetchone()[0] == 1
    hash_password.assert_called_once_with(details["password"])


@pytest.mark.parametrize(
    ("field", "value", "message"),
    [
        pytest.param("name", "   ", "Enter a name", id="blank-name"),
        pytest.param("email", "", "valid email", id="empty-email"),
        pytest.param("email", "person@example", "valid email", id="malformed-email"),
        pytest.param("password", "", "at least 8 characters", id="empty-password"),
        pytest.param("password", "p" * 7, "at least 8 characters", id="password-7"),
        pytest.param("name", "F" * 121, "at most 120", id="name-121"),
        pytest.param("email", "f" * 169 + "@example.com", "180 for email", id="email-181"),
        pytest.param("phone", "0" * 31, "30 for phone", id="phone-31"),
    ],
)
def test_signup_rejects_invalid_values(db, hash_password, field, value, message):
    details = SIGNUP_DETAILS.copy()
    details[field] = value

    with pytest.raises(ValueError, match=message):
        accounts.signup(db, **details)

    assert db.execute("SELECT COUNT(*) FROM users").fetchone()[0] == 0
    hash_password.assert_not_called()


@pytest.mark.parametrize("email", ["faseeh@example.com", "FASEEH@example.com"])
def test_signup_rejects_duplicate_email(db, hash_password, email):
    accounts.signup(db, **SIGNUP_DETAILS)

    with pytest.raises(sqlite3.IntegrityError, match="UNIQUE constraint failed: users.email"):
        accounts.signup(db, "Second User", email, "", "another-pass")

    user = db.execute("SELECT full_name FROM users").fetchall()
    assert [row["full_name"] for row in user] == [SIGNUP_DETAILS["name"]]


@pytest.mark.skipif(sys.version_info < (3, 11), reason="SQLite error codes require Python 3.11+")
def test_signup_duplicate_reports_unique_constraint(db, hash_password):
    accounts.signup(db, **SIGNUP_DETAILS)

    with pytest.raises(sqlite3.IntegrityError) as error:
        accounts.signup(db, **SIGNUP_DETAILS)

    assert error.value.sqlite_errorcode == sqlite3.SQLITE_CONSTRAINT_UNIQUE


def test_signup_stores_a_real_password_hash(db):
    if not hasattr(hashlib, "scrypt"):
        pytest.skip("This Python build does not provide scrypt.")

    accounts.signup(db, **SIGNUP_DETAILS)

    password_hash = db.execute("SELECT password_hash FROM users").fetchone()[0]
    assert password_hash != SIGNUP_DETAILS["password"]
    assert check_password_hash(password_hash, SIGNUP_DETAILS["password"])
