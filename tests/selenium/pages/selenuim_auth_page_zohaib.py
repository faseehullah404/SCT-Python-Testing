
from urllib.parse import urlsplit

from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait


class LoginPage:
    FIELDS = {
        "email": (By.ID, "email"),
        "password": (By.ID, "password"),
    }

    SUBMIT = (
        By.CSS_SELECTOR,
        'form[action$="/login"] button[type="submit"]',
    )

    LOGOUT = (
        By.CSS_SELECTOR,
        'form[action$="/logout"] button',
    )

    ERROR_ALERT = (
        By.CSS_SELECTOR,
        '.alert-danger[role="alert"]',
    )

    GREETING = (
        By.CSS_SELECTOR,
        "#navbarNav span.text-white-50",
    )

    LOGIN_LINK = (
        By.CSS_SELECTOR,
        '#navbarNav a[href="/login"]',
    )

    ADMIN_LINK = (
        By.CSS_SELECTOR,
        '#navbarNav a[href="/admin"]',
    )

    TICKETS_LINK = (
        By.CSS_SELECTOR,
        '#navbarNav a[href="/my-tickets"]',
    )

    HEADING = (
        By.CSS_SELECTOR,
        "main h2.section-title",
    )

    def __init__(self, driver, base_url, timeout=10):
        self.driver = driver
        self.base_url = base_url.rstrip("/")
        self.wait = WebDriverWait(driver, timeout)

    def open(self):
        self.driver.get(f"{self.base_url}/login")

        self.wait.until(
            EC.visibility_of_element_located(
                self.FIELDS["email"]
            )
        )

    def fill_form(self, email, password):
        values = {
            "email": email,
            "password": password,
        }

        for name, value in values.items():
            field = self.wait.until(
                EC.element_to_be_clickable(
                    self.FIELDS[name]
                )
            )

            field.clear()

            if value:
                field.send_keys(value)

    def submit(self):
        self.wait.until(
            EC.element_to_be_clickable(self.SUBMIT)
        ).click()

    def login(self, email, password):
        self.open()
        self.fill_form(email, password)
        self.submit()

    
    def logout(self):
        button = self.wait.until(
            EC.element_to_be_clickable(self.LOGOUT)
        )

        # Logout button ko browser viewport mein lana.
        self.driver.execute_script(
            """
            arguments[0].scrollIntoView({
                block: 'center',
                inline: 'nearest',
                behavior: 'instant'
            });
            """,
            button,
        )

        self.wait.until(
            EC.element_to_be_clickable(self.LOGOUT)
        ).click()

        self.wait.until(
            EC.visibility_of_element_located(
                self.LOGIN_LINK
            )
        )


    def wait_for_path(self, path):
        self.wait.until(
            lambda driver: urlsplit(
                driver.current_url
            ).path == path
        )

        return urlsplit(self.driver.current_url).path

    def heading(self):
        return self.wait.until(
            EC.visibility_of_element_located(
                self.HEADING
            )
        ).text

    def error_message(self):
        return self.wait.until(
            EC.visibility_of_element_located(
                self.ERROR_ALERT
            )
        ).text

    def greeting(self):
        return self.wait.until(
            EC.visibility_of_element_located(
                self.GREETING
            )
        ).text

    def field_validation_message(self, name):
        field = self.wait.until(
            EC.visibility_of_element_located(
                self.FIELDS[name]
            )
        )

        return field.get_property("validationMessage")

    def visible(self, locator):
        return any(
            element.is_displayed()
            for element in self.driver.find_elements(
                *locator
            )
        )

    def is_logged_in(self):
        return self.visible(self.LOGOUT)

    def admin_link_visible(self):
        return self.visible(self.ADMIN_LINK)

    def tickets_link_visible(self):
        return self.visible(self.TICKETS_LINK)

    def login_link_visible(self):
        return self.visible(self.LOGIN_LINK)
