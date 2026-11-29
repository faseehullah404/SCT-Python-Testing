from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait


class SignupPage:
    FIELDS = {
        "full_name": (By.ID, "full-name"),
        "email": (By.ID, "email"),
        "phone": (By.ID, "phone"),
        "password": (By.ID, "password"),
    }
    SUBMIT = (By.CSS_SELECTOR, 'form[action$="/signup"] button[type="submit"]')
    SUCCESS_ALERT = (By.CSS_SELECTOR, '.alert-success[role="alert"]')
    ERROR_ALERT = (By.CSS_SELECTOR, '.alert-danger[role="alert"]')

    def __init__(self, driver, base_url, timeout=10):
        self.driver = driver
        self.base_url = base_url.rstrip("/")
        self.wait = WebDriverWait(driver, timeout)

    def open(self):
        self.driver.get(f"{self.base_url}/signup")
        self.wait.until(EC.visibility_of_element_located(self.FIELDS["full_name"]))

    def fill_form(self, full_name, email, phone, password):
        values = (
            ("full_name", full_name),
            ("email", email),
            ("phone", phone),
            ("password", password),
        )
        for name, value in values:
            field = self.wait.until(EC.element_to_be_clickable(self.FIELDS[name]))
            field.clear()
            if value:
                field.send_keys(value)

    def submit(self):
        self.wait.until(EC.element_to_be_clickable(self.SUBMIT)).click()

    def success_message(self):
        return self.wait.until(EC.visibility_of_element_located(self.SUCCESS_ALERT)).text

    def error_message(self):
        return self.wait.until(EC.visibility_of_element_located(self.ERROR_ALERT)).text

    def field_validation_message(self, name):
        field = self.wait.until(EC.visibility_of_element_located(self.FIELDS[name]))
        return field.get_property("validationMessage")
