
import pytest

from sct.data.db import get_db
from sct.services import accounts
from sct.tests.selenium.pages.selenuim_auth_page_zohaib import (
    LoginPage,
)


USER_EMAIL = "zohaib@example.com"
USER_PASSWORD = "test-pass-123"

ADMIN_EMAIL = "admin@example.com"
ADMIN_PASSWORD = "admin-pass-123"


@pytest.fixture
def auth_users(app):
    # Temporary database mein test accounts create karna.
    with app.app_context():
        db = get_db()

        accounts.signup(
            db,
            "Zohaib",
            USER_EMAIL,
            "03001234567",
            USER_PASSWORD,
        )

        accounts.create_admin(
            db,
            ADMIN_EMAIL,
            ADMIN_PASSWORD,
        )


@pytest.fixture
def login_page(browser, base_url, auth_users):
    return LoginPage(browser, base_url)


# ==========================================
# Part A - Successful Authentication
# ==========================================


def test_login_regular_user(login_page):
    login_page.login(
        USER_EMAIL,
        USER_PASSWORD,
    )

    assert login_page.wait_for_path("/") == "/"
    assert login_page.greeting() == "Hi, Zohaib"

    assert login_page.is_logged_in()
    assert login_page.tickets_link_visible()
    assert not login_page.admin_link_visible()
    assert not login_page.login_link_visible()


def test_login_administrator(login_page):
    login_page.login(
        ADMIN_EMAIL,
        ADMIN_PASSWORD,
    )

    assert login_page.wait_for_path("/admin") == "/admin"

    assert login_page.greeting() == "Hi, System Admin"

    assert login_page.is_logged_in()
    assert login_page.admin_link_visible()
    assert login_page.tickets_link_visible()


def test_logout_restores_guest_navigation(login_page):
    login_page.login(
        USER_EMAIL,
        USER_PASSWORD,
    )

    assert login_page.wait_for_path("/") == "/"
    assert login_page.greeting() == "Hi, Zohaib"
    assert login_page.is_logged_in()

    login_page.logout()

    assert login_page.wait_for_path("/") == "/"

    assert login_page.login_link_visible()
    assert not login_page.is_logged_in()
    assert not login_page.tickets_link_visible()
    assert not login_page.admin_link_visible()


# ==========================================
# Part B - Negative Authentication Tests
# ==========================================


# ECP - Invalid authentication credentials

@pytest.mark.parametrize(
    ("email", "password"),
    [
        pytest.param(
            USER_EMAIL,
            "wrong-password",
            id="incorrect-password",
        ),
        pytest.param(
            "unknown@example.com",
            USER_PASSWORD,
            id="unknown-email",
        ),
        pytest.param(
            USER_EMAIL,
            USER_PASSWORD.upper(),
            id="incorrect-password-case",
        ),
        pytest.param(
            USER_EMAIL,
            USER_PASSWORD + " ",
            id="password-with-extra-space",
        ),
    ],
)
def test_login_rejects_invalid_credentials(
    login_page, email, password
):
    login_page.login(email, password)

    assert login_page.error_message() == (
        "Invalid email or password."
    )

    assert login_page.wait_for_path("/login") == "/login"

    # Invalid login ke baad guest navigation rehni chahiye.
    assert login_page.login_link_visible()
    assert not login_page.is_logged_in()
    assert not login_page.admin_link_visible()
    assert not login_page.tickets_link_visible()


# ==========================================
# Browser-side Form Validation
# ==========================================


@pytest.mark.parametrize(
    ("field", "email", "password"),
    [
        pytest.param(
            "email",
            "",
            USER_PASSWORD,
            id="required-email",
        ),
        pytest.param(
            "password",
            USER_EMAIL,
            "",
            id="required-password",
        ),
        pytest.param(
            "email",
            "invalid-email",
            USER_PASSWORD,
            id="invalid-email-format",
        ),
    ],
)
def test_login_browser_blocks_invalid_fields(
    login_page, field, email, password
):
    login_page.open()

    login_page.fill_form(email, password)
    login_page.submit()

    # Browser ka native validation message verify karna.
    assert login_page.field_validation_message(field)

    assert login_page.wait_for_path("/login") == "/login"

    assert login_page.login_link_visible()
    assert not login_page.is_logged_in()
    assert not login_page.admin_link_visible()
    assert not login_page.tickets_link_visible()


# ==========================================
# Part C - Email Normalization and Recovery
# ==========================================


# Email normalization

@pytest.mark.parametrize(
    "email",
    [
        pytest.param(
            USER_EMAIL.upper(),
            id="uppercase-email",
        ),
        pytest.param(
            "  " + USER_EMAIL + "  ",
            id="email-whitespace",
        ),
    ],
)
def test_login_accepts_email_variations(login_page, email):
    login_page.login(email, USER_PASSWORD)

    assert login_page.wait_for_path("/") == "/"
    assert login_page.greeting() == "Hi, Zohaib"
    assert login_page.is_logged_in()
    assert login_page.tickets_link_visible()
    assert not login_page.admin_link_visible()


# Recovery after unsuccessful login

def test_login_recovers_after_failed_attempt(login_page):
    login_page.login(
        USER_EMAIL,
        "wrong-password",
    )

    assert login_page.error_message() == (
        "Invalid email or password."
    )

    assert not login_page.is_logged_in()

    # Isi page par correct credentials enter karna.
    login_page.fill_form(
        USER_EMAIL,
        USER_PASSWORD,
    )

    login_page.submit()

    assert login_page.wait_for_path("/") == "/"
    assert login_page.greeting() == "Hi, Zohaib"
    assert login_page.is_logged_in()

    assert not login_page.visible(
        login_page.ERROR_ALERT
    )


# Session lifecycle testing

def test_user_can_login_again_after_logout(login_page):
    login_page.login(
        USER_EMAIL,
        USER_PASSWORD,
    )

    assert login_page.wait_for_path("/") == "/"
    assert login_page.is_logged_in()

    login_page.logout()

    assert login_page.wait_for_path("/") == "/"
    assert not login_page.is_logged_in()
    assert login_page.login_link_visible()

    # Logout ke baad dobara login karna.
    login_page.login(
        USER_EMAIL,
        USER_PASSWORD,
    )

    assert login_page.wait_for_path("/") == "/"
    assert login_page.greeting() == "Hi, Zohaib"
    assert login_page.is_logged_in()
    assert login_page.tickets_link_visible()
    assert not login_page.login_link_visible()
