from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import Select, WebDriverWait


class SchedulesPage:
    SEARCH_INPUT = (By.ID, "schedule-search")
    VEHICLE_TYPE = (By.ID, "vehicle-type")
    SEARCH_BUTTON = (By.CSS_SELECTOR, 'form[action$="/schedules"] button[type="submit"]')
    CLEAR_LINK = (By.CSS_SELECTOR, 'form[action$="/schedules"] a[href$="/schedules"]')
    RESULTS = (By.CSS_SELECTOR, "main section > .row.g-4")
    SCHEDULE_CARDS = (By.CSS_SELECTOR, ".col-lg-6 .card")
    EMPTY_MESSAGE = (By.CSS_SELECTOR, ".col-12 .card p")

    def __init__(self, driver, base_url, timeout=10):
        self.driver = driver
        self.base_url = base_url.rstrip("/")
        self.wait = WebDriverWait(driver, timeout)

    def open(self):
        self.driver.get(f"{self.base_url}/schedules")
        self.wait.until(EC.visibility_of_element_located(self.SEARCH_INPUT))

    def search(self, query="", vehicle_type=""):
        search_input = self.wait.until(EC.element_to_be_clickable(self.SEARCH_INPUT))
        search_input.clear()
        if query:
            search_input.send_keys(query)

        vehicle_select = self.wait.until(EC.element_to_be_clickable(self.VEHICLE_TYPE))
        Select(vehicle_select).select_by_value(vehicle_type)
        self.wait.until(EC.element_to_be_clickable(self.SEARCH_BUTTON)).click()
        self._wait_for_results(search_input)

    def clear_filters(self):
        search_input = self.wait.until(EC.visibility_of_element_located(self.SEARCH_INPUT))
        self.wait.until(EC.element_to_be_clickable(self.CLEAR_LINK)).click()
        self._wait_for_results(search_input)

    def filter_values(self):
        search_input = self.wait.until(EC.visibility_of_element_located(self.SEARCH_INPUT))
        vehicle_select = self.wait.until(EC.visibility_of_element_located(self.VEHICLE_TYPE))
        return search_input.get_property("value"), vehicle_select.get_property("value")

    def result_texts(self):
        results = self.wait.until(EC.visibility_of_element_located(self.RESULTS))
        return [card.text for card in results.find_elements(*self.SCHEDULE_CARDS) if card.is_displayed()]

    def empty_message(self):
        results = self.wait.until(EC.visibility_of_element_located(self.RESULTS))
        return results.find_element(*self.EMPTY_MESSAGE).text

    def _wait_for_results(self, previous_input):
        self.wait.until(EC.staleness_of(previous_input))
        self.wait.until(EC.visibility_of_element_located(self.RESULTS))
