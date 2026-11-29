
from urllib.parse import urlsplit

from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait


class TicketsPage:
    HEADING = (
        By.CSS_SELECTOR,
        "main h2.section-title",
    )

    TICKET_CODES = (
        By.CSS_SELECTOR,
        ".card.card-glow .fw-semibold",
    )

    EMPTY_MESSAGE = (
        By.CSS_SELECTOR,
        ".card.card-glow.text-center p",
    )

    SUCCESS_ALERT = (
        By.CSS_SELECTOR,
        '.alert-success[role="alert"]',
    )

    ERROR_ALERT = (
        By.CSS_SELECTOR,
        '.alert-danger[role="alert"]',
    )

    BOOK_LINK = (
        By.CSS_SELECTOR,
        'main a[href="/book"]',
    )

    def __init__(self, driver, base_url, timeout=10):
        self.driver = driver
        self.base_url = base_url.rstrip("/")
        self.wait = WebDriverWait(driver, timeout)

    def open(self):
        self.driver.get(
            f"{self.base_url}/my-tickets"
        )

        self.wait.until(
            EC.visibility_of_element_located(
                self.HEADING
            )
        )

    def heading(self):
        return self.wait.until(
            EC.visibility_of_element_located(
                self.HEADING
            )
        ).text

    def wait_for_path(self, path):
        self.wait.until(
            lambda driver: urlsplit(
                driver.current_url
            ).path == path
        )

        return urlsplit(
            self.driver.current_url
        ).path

    def ticket_locator(self, ticket_code):
        return (
            By.XPATH,
            (
                "//div[contains(@class, 'card-glow')]"
                "[.//div[@class='fw-semibold' "
                f"and normalize-space()='{ticket_code}']]"
            ),
        )

    def ticket_visible(self, ticket_code):
        return any(
            element.is_displayed()
            for element in self.driver.find_elements(
                *self.ticket_locator(ticket_code)
            )
        )

    def ticket_details(self, ticket_code):
        card = self.wait.until(
            EC.visibility_of_element_located(
                self.ticket_locator(ticket_code)
            )
        )

        return card.text

    def ticket_count(self):
        tickets = self.driver.find_elements(
            By.CSS_SELECTOR,
            ".card.card-glow button[data-bs-toggle='modal']",
        )

        return sum(
            ticket.is_displayed()
            for ticket in tickets
        )

    def empty_message(self):
        return self.wait.until(
            EC.visibility_of_element_located(
                self.EMPTY_MESSAGE
            )
        ).text

    def success_message(self):
        return self.wait.until(
            EC.visibility_of_element_located(
                self.SUCCESS_ALERT
            )
        ).text

    def error_message(self):
        return self.wait.until(
            EC.visibility_of_element_located(
                self.ERROR_ALERT
            )
        ).text

    def book_link_visible(self):
        return any(
            element.is_displayed()
            for element in self.driver.find_elements(
                *self.BOOK_LINK
            )
        )

    # ======================================
    # Ticket Editing Operations
    # ======================================

    def edit_button_locator(self, ticket_id):
        return (
            By.CSS_SELECTOR,
            f'button[data-bs-target="#editTicketModal{ticket_id}"]',
        )

    def modal_locator(self, ticket_id):
        return (
            By.ID,
            f"editTicketModal{ticket_id}",
        )

    def seats_locator(self, ticket_id):
        return (
            By.ID,
            f"ticket-seats-{ticket_id}",
        )

    def open_edit_modal(self, ticket_id):
        self.wait.until(
            EC.element_to_be_clickable(
                self.edit_button_locator(ticket_id)
            )
        ).click()

        self.wait.until(
            EC.visibility_of_element_located(
                self.modal_locator(ticket_id)
            )
        )

        self.wait.until(
            EC.element_to_be_clickable(
                self.seats_locator(ticket_id)
            )
        )

    def current_seats(self, ticket_id):
        field = self.wait.until(
            EC.visibility_of_element_located(
                self.seats_locator(ticket_id)
            )
        )

        return field.get_property("value")

    def set_seats(self, ticket_id, seats):
        field = self.wait.until(
            EC.element_to_be_clickable(
                self.seats_locator(ticket_id)
            )
        )

        field.clear()

        if seats is not None and seats != "":
            field.send_keys(str(seats))

    def submit_edit(self, ticket_id):
        locator = (
            By.CSS_SELECTOR,
            f'#editTicketModal{ticket_id} button[type="submit"]',
        )

        self.wait.until(
            EC.element_to_be_clickable(locator)
        ).click()

    def edit_ticket(self, ticket_id, seats):
        self.open_edit_modal(ticket_id)
        self.set_seats(ticket_id, seats)
        self.submit_edit(ticket_id)

    def edit_modal_visible(self, ticket_id):
        return any(
            element.is_displayed()
            for element in self.driver.find_elements(
                *self.modal_locator(ticket_id)
            )
        )

    def seats_validation_message(self, ticket_id):
        field = self.wait.until(
            EC.visibility_of_element_located(
                self.seats_locator(ticket_id)
            )
        )

        return field.get_property("validationMessage")

    def close_edit_modal(self, ticket_id):
        locator = (
            By.CSS_SELECTOR,
            (
                f'#editTicketModal{ticket_id} '
                '.modal-footer button[data-bs-dismiss="modal"]'
            ),
        )

        self.wait.until(
            EC.element_to_be_clickable(locator)
        ).click()

        self.wait.until(
            EC.invisibility_of_element_located(
                self.modal_locator(ticket_id)
            )
        )

    # ======================================
    # Ticket Cancellation Operations
    # ======================================

    def cancel_button_locator(self, ticket_code):
        return (
            By.XPATH,
            self.ticket_locator(ticket_code)[1]
            + "//button[contains(normalize-space(.), "
            "'Cancel ticket')]",
        )

    def request_cancellation(self, ticket_code):
        self.wait.until(
            EC.element_to_be_clickable(
                self.cancel_button_locator(ticket_code)
            )
        ).click()

        self.wait.until(
            EC.alert_is_present()
        )

    def cancellation_confirmation_message(self):
        alert = self.wait.until(
            EC.alert_is_present()
        )

        return alert.text

    def accept_cancellation(self):
        alert = self.wait.until(
            EC.alert_is_present()
        )

        alert.accept()

    def dismiss_cancellation(self):
        alert = self.wait.until(
            EC.alert_is_present()
        )

        alert.dismiss()

    def wait_for_ticket_removal(self, ticket_code):
        return self.wait.until(
            EC.invisibility_of_element_located(
                self.ticket_locator(ticket_code)
            )
        )
