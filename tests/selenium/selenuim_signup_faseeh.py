from urllib.parse import urlsplit

import pytest

from sct.tests.selenium.pages.selenuim_signup_page_faseeh import SignupPage


VALID_SIGNUP = {
    "full_name": "Faseeh Test",
    "email": "signup-faseeh@example.com",
    "phone": "03001234567",
    "password": "testpass",
}


@pytest.fixture
def signup_page(browser, base_url):
    page = SignupPage(browser, base_url)
    page.open()
    return page


@pytest.mark.parametrize(
    ("password", "phone"),
    [
        pytest.param("testpass", "", id="8-character-password-without-phone"),
        pytest.param("testpass1", "03001234567", id="9-character-password-with-phone"),
    ],
)
def test_signup_shows_success_and_opens_login(signup_page, browser, password, phone):
    signup_page.fill_form(VALID_SIGNUP["full_name"], VALID_SIGNUP["email"], phone, password)
    signup_page.submit()

    assert signup_page.success_message() == "Account created. Please log in."
    assert urlsplit(browser.current_url).path == "/login"


def test_signup_shows_duplicate_email_error(signup_page, browser):
    signup_page.fill_form(**VALID_SIGNUP)
    signup_page.submit()
    assert signup_page.success_message() == "Account created. Please log in."

    signup_page.open()
    signup_page.fill_form(**VALID_SIGNUP)
    signup_page.submit()

    assert signup_page.error_message() == "An account already exists with that email."
    assert urlsplit(browser.current_url).path == "/signup"


@pytest.mark.parametrize(
    ("field", "value"),
    [
        pytest.param("full_name", "", id="required-name"),
        pytest.param("email", "", id="required-email"),
        pytest.param("email", "invalid-email", id="invalid-email"),
        pytest.param("password", "", id="required-password"),
        pytest.param("password", "testpas", id="7-character-password"),
    ],
)
def test_signup_browser_blocks_invalid_fields(signup_page, browser, field, value):
    details = VALID_SIGNUP.copy()
    details[field] = value
    signup_page.fill_form(**details)
    signup_page.submit()

    assert signup_page.field_validation_message(field)
    assert urlsplit(browser.current_url).path == "/signup"


@pytest.mark.parametrize("length", [119, 120])
def test_signup_accepts_name_at_or_below_limit(signup_page, length):
    details = VALID_SIGNUP.copy()
    details["full_name"] = "F" * length
    signup_page.fill_form(**details)
    signup_page.submit()

    assert signup_page.success_message() == "Account created. Please log in."


@pytest.mark.parametrize(
    ("name", "expected"),
    [
        pytest.param(
            "   ",
            "Enter a name, valid email, and password of at least 8 characters.",
            id="whitespace-only-name",
        ),
        pytest.param(
            "F" * 121,
            "Use at most 120 characters for name, 180 for email, and 30 for phone.",
            id="121-character-name",
        ),
    ],
)
def test_signup_displays_server_validation_errors(signup_page, browser, name, expected):
    details = VALID_SIGNUP.copy()
    details["full_name"] = name
    signup_page.fill_form(**details)
    signup_page.submit()

    assert signup_page.error_message() == expected
    assert urlsplit(browser.current_url).path == "/signup"
