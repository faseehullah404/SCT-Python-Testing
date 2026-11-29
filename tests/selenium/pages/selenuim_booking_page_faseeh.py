from urllib.parse import urlencode

from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import Select, WebDriverWait


class BookingPage:
    FIELDS = {
        "schedule": (By.ID, "schedule-id"),
        "seats": (By.ID, "seats"),
        "guest_name": (By.ID, "guest-name"),
        "guest_phone": (By.ID, "guest-phone"),
        "guest_email": (By.ID, "guest-email"),
    }
    SUBMIT = (By.CSS_SELECTOR, 'form[action$="/book"] button[type="submit"]')
    PROFILE = (By.CSS_SELECTOR, 'form[action$="/book"] .alert-info')
    EMPTY_STATUS = (By.CSS_SELECTOR, 'form[action$="/book"] [role="status"]')
    SUCCESS_ALERT = (By.CSS_SELECTOR, '.alert-success[role="alert"]')
    ERROR_ALERT = (By.CSS_SELECTOR, '.alert-danger[role="alert"]')

    def __init__(self, driver, base_url, timeout=10):
        self.driver = driver
        self.base_url = base_url.rstrip("/")
        self.wait = WebDriverWait(driver, timeout)

    def open(self, schedule_id=None):
        url = f"{self.base_url}/book"
        if schedule_id is not None:
            url += "?" + urlencode({"schedule_id": schedule_id})
        self.driver.get(url)
        self.wait.until(EC.visibility_of_element_located(self.FIELDS["schedule"]))

    def select_schedule(self, schedule_id):
        field = self.wait.until(EC.element_to_be_clickable(self.FIELDS["schedule"]))
        Select(field).select_by_value(str(schedule_id))

    def selected_schedule(self):
        field = self.wait.until(EC.visibility_of_element_located(self.FIELDS["schedule"]))
        return field.get_property("value")

    def schedule_options(self):
        field = self.wait.until(EC.visibility_of_element_located(self.FIELDS["schedule"]))
        return {
            option.get_property("value"): {"label": option.text, "enabled": option.is_enabled()}
            for option in Select(field).options
        }

    def set_seats(self, seats):
        self._fill_field("seats", str(seats))

    def fill_guest_details(self, name, phone, email=""):
        self._fill_field("guest_name", name)
        self._fill_field("guest_phone", phone)
        self._fill_field("guest_email", email)

    def guest_details_visible(self):
        fields = self.driver.find_elements(*self.FIELDS["guest_name"])
        return any(field.is_displayed() for field in fields)

    def submit(self):
        self.wait.until(EC.element_to_be_clickable(self.SUBMIT)).click()

    def booking_profile(self):
        return self.wait.until(EC.visibility_of_element_located(self.PROFILE)).text

    def empty_message(self):
        return self.wait.until(EC.visibility_of_element_located(self.EMPTY_STATUS)).text

    def success_message(self):
        return self.wait.until(EC.visibility_of_element_located(self.SUCCESS_ALERT)).text

    def error_message(self):
        return self.wait.until(EC.visibility_of_element_located(self.ERROR_ALERT)).text

    def field_validation_message(self, name):
        field = self.wait.until(EC.visibility_of_element_located(self.FIELDS[name]))
        return field.get_property("validationMessage")

    def _fill_field(self, name, value):
        field = self.wait.until(EC.element_to_be_clickable(self.FIELDS[name]))
        field.clear()
        if value:
            field.send_keys(value)
