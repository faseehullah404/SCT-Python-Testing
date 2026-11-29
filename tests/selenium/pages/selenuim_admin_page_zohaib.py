
from urllib.parse import urlsplit

from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support.ui import Select

class AdminPage:
    DASHBOARD = (
        By.CSS_SELECTOR,
        ".admin-shell",
    )

    SIDEBAR_HEADING = (
        By.CSS_SELECTOR,
        ".admin-sidebar .section-title",
    )

    HEADING = (
        By.CSS_SELECTOR,
        ".admin-content h2.section-title",
    )

    ACCESS_BADGE = (
        By.CSS_SELECTOR,
        ".admin-content .badge.badge-soft",
    )

    LOGIN_EMAIL = (
        By.ID,
        "email",
    )

    FORBIDDEN_HEADING = (
        By.CSS_SELECTOR,
        "main h1.section-title",
    )

    FORBIDDEN_MESSAGE = (
        By.CSS_SELECTOR,
        'main p[role="alert"]',
    )

    ERROR_ALERT = (
        By.CSS_SELECTOR,
        '.alert-danger[role="alert"]',
    )

    SUCCESS_ALERT = (
        By.CSS_SELECTOR,
        '.alert-success[role="alert"]',
    )

    TABS = (
        "vehicles",
        "fleet",
        "drivers",
        "assignments",
        "stations",
        "routes",
        "schedules",
    )

    def __init__(self, driver, base_url, timeout=10):
        self.driver = driver
        self.base_url = base_url.rstrip("/")
        self.wait = WebDriverWait(driver, timeout)

    def open(self):
        self.driver.get(f"{self.base_url}/admin")

        self.wait.until(
            EC.any_of(
                EC.visibility_of_element_located(
                    self.DASHBOARD
                ),
                EC.visibility_of_element_located(
                    self.LOGIN_EMAIL
                ),
                EC.visibility_of_element_located(
                    self.FORBIDDEN_HEADING
                ),
            )
        )

    def wait_for_path(self, path):
        self.wait.until(
            lambda driver: urlsplit(
                driver.current_url
            ).path == path
        )

        return urlsplit(self.driver.current_url).path

    def visible(self, locator):
        return any(
            element.is_displayed()
            for element in self.driver.find_elements(
                *locator
            )
        )

    def dashboard_visible(self):
        return self.visible(self.DASHBOARD)

    def sidebar_heading(self):
        return self.wait.until(
            EC.visibility_of_element_located(
                self.SIDEBAR_HEADING
            )
        ).text

    def heading(self):
        return self.wait.until(
            EC.visibility_of_element_located(
                self.HEADING
            )
        ).text

    def access_badge(self):
        return self.wait.until(
            EC.visibility_of_element_located(
                self.ACCESS_BADGE
            )
        ).text

    def forbidden_heading(self):
        return self.wait.until(
            EC.visibility_of_element_located(
                self.FORBIDDEN_HEADING
            )
        ).text

    def forbidden_message(self):
        return self.wait.until(
            EC.visibility_of_element_located(
                self.FORBIDDEN_MESSAGE
            )
        ).text

    def error_message(self):
        return self.wait.until(
            EC.visibility_of_element_located(
                self.ERROR_ALERT
            )
        ).text

    def success_message(self):
        return self.wait.until(
            EC.visibility_of_element_located(
                self.SUCCESS_ALERT
            )
        ).text

    def tab_locator(self, name):
        return (
            By.CSS_SELECTOR,
            f'.admin-tab[data-target="{name}"]',
        )

    def panel_locator(self, name):
        return (
            By.CSS_SELECTOR,
            f'.admin-panel[data-panel="{name}"]',
        )

    def select_tab(self, name):
        self.wait.until(
            EC.element_to_be_clickable(
                self.tab_locator(name)
            )
        ).click()

        self.wait.until(
            EC.visibility_of_element_located(
                self.panel_locator(name)
            )
        )

        self.wait.until(
            lambda driver: urlsplit(
                driver.current_url
            ).fragment == name
        )

    def panel_visible(self, name):
        return self.visible(
            self.panel_locator(name)
        )

    def visible_panels(self):
        return [
            name
            for name in self.TABS
            if self.panel_visible(name)
        ]


    # ======================================
    # Reusable Admin Form Operations
    # ======================================

    def click_element(self, locator):
        element = self.wait.until(
            EC.element_to_be_clickable(locator)
        )

        self.driver.execute_script(
            """
            arguments[0].scrollIntoView({
                block: 'center',
                inline: 'nearest',
                behavior: 'instant'
            });
            """,
            element,
        )

        self.wait.until(
            EC.element_to_be_clickable(locator)
        ).click()

    def select_form_value(self, form, name, value):
        field = form.find_element(
            By.NAME,
            name,
        )

        Select(field).select_by_value(
            str(value)
        )

    # ======================================
    # Route Management Operations
    # ======================================

    ROUTE_ADD_FORM = (
        By.XPATH,
        (
            "//div[@id='routes']//form"
            "[.//input[@name='action' "
            "and @value='add_route']]"
        ),
    )

    ROUTE_TABLE = (
        By.CSS_SELECTOR,
        "#routes table",
    )

    def fill_route_form(
        self, form_locator, start, end, active
    ):
        form = self.wait.until(
            EC.visibility_of_element_located(
                form_locator
            )
        )

        self.select_form_value(
            form, "start_station_id", start
        )

        self.select_form_value(
            form, "end_station_id", end
        )

        self.select_form_value(
            form, "is_active", active
        )

    def add_route(self, start, end, active=1):
        self.fill_route_form(
            self.ROUTE_ADD_FORM,
            start,
            end,
            active,
        )

        self.click_element(
            (
                By.XPATH,
                self.ROUTE_ADD_FORM[1]
                + '//button[@type="submit"]',
            )
        )

    def route_rows(self):
        if not self.panel_visible("routes"):
            self.select_tab("routes")

        table = self.wait.until(
            EC.visibility_of_element_located(
                self.ROUTE_TABLE
            )
        )

        rows = []

        for row in table.find_elements(
            By.CSS_SELECTOR, "tbody tr"
        ):
            cells = row.find_elements(
                By.TAG_NAME, "td"
            )

            if len(cells) == 5:
                rows.append(
                    tuple(
                        cell.text
                        for cell in cells[:4]
                    )
                )

        return rows

    def open_route_edit(self, route_id):
        locator = (
            By.CSS_SELECTOR,
            (
                'button[data-bs-target='
                f'"#editRouteModal{route_id}"]'
            ),
        )

        self.click_element(locator)

        self.wait.until(
            EC.visibility_of_element_located(
                (
                    By.ID,
                    f"editRouteModal{route_id}",
                )
            )
        )

    def update_route(
        self, route_id, start, end, active
    ):
        self.open_route_edit(route_id)

        form_locator = (
            By.CSS_SELECTOR,
            f"#editRouteModal{route_id} form",
        )

        self.fill_route_form(
            form_locator,
            start,
            end,
            active,
        )

        self.click_element(
            (
                By.CSS_SELECTOR,
                (
                    f"#editRouteModal{route_id} "
                    'button[type="submit"]'
                ),
            )
        )

    def request_route_deletion(self, route_id):
        locator = (
            By.XPATH,
            (
                "//div[@id='routes']//form"
                "[.//input[@name='action' "
                "and @value='delete_route']]"
                "[.//input[@name='id' "
                f"and @value='{route_id}']]"
                "//button[@type='submit']"
            ),
        )

        self.click_element(locator)

        self.wait.until(
            EC.alert_is_present()
        )

    def confirmation_message(self):
        return self.wait.until(
            EC.alert_is_present()
        ).text

    def accept_confirmation(self):
        self.wait.until(
            EC.alert_is_present()
        ).accept()

    # ======================================
    # Reusable CRUD Form Operations
    # ======================================

    def action_form(self, panel, action, record_id=None):
        xpath = (
            f"//div[@id='{panel}']//form"
            "[.//input[@name='action' "
            f"and @value='{action}']]"
        )

        if record_id is not None:
            xpath += (
                "[.//input[@name='id' "
                f"and @value='{record_id}']]"
            )

        return (By.XPATH, xpath)

    def get_form(self, locator):
        return self.wait.until(
            EC.visibility_of_element_located(locator)
        )

    def fill_number(self, form, name, value):
        field = form.find_element(By.NAME, name)

        field.clear()
        field.send_keys(str(value))

    def submit_form(self, locator):
        self.click_element(
            (
                By.XPATH,
                locator[1] + "//button[@type='submit']",
            )
        )

    def validation_message(self, locator, name):
        form = self.get_form(locator)

        field = form.find_element(By.NAME, name)

        return field.get_property("validationMessage")

    def open_record_edit(self, entity, record_id):
        modal_id = (
            f"edit{entity.capitalize()}Modal{record_id}"
        )

        self.click_element(
            (
                By.CSS_SELECTOR,
                f'button[data-bs-target="#{modal_id}"]',
            )
        )

        self.wait.until(
            EC.visibility_of_element_located(
                (By.ID, modal_id)
            )
        )

    def request_record_deletion(
        self, panel, entity, record_id
    ):
        locator = self.action_form(
            panel,
            f"delete_{entity}",
            record_id,
        )

        self.submit_form(locator)

        self.wait.until(EC.alert_is_present())

    def read_table_rows(self, panel, locator):
        if not self.panel_visible(panel):
            self.select_tab(panel)

        table = self.wait.until(
            EC.visibility_of_element_located(locator)
        )

        rows = []

        for row in table.find_elements(
            By.CSS_SELECTOR, "tbody tr"
        ):
            cells = row.find_elements(
                By.TAG_NAME, "td"
            )

            if len(cells) == 5:
                rows.append(
                    tuple(
                        cell.text
                        for cell in cells[:4]
                    )
                )

        return rows

    # ======================================
    # Part C - Fare Management Operations
    # ======================================

    PRICE_ADD_FORM = (
        By.XPATH,
        (
            "//div[@id='assignments']//form"
            "[.//input[@name='action' "
            "and @value='set_price']]"
        ),
    )

    PRICE_TABLE = (
        By.XPATH,
        (
            "//div[@id='assignments']"
            "//h6[normalize-space()='Pricing rules']"
            "/following-sibling::div[1]//table"
        ),
    )

    def fill_price_form(
        self, locator, amount, per_km, vehicle_type
    ):
        form = self.get_form(locator)

        self.fill_number(form, "amount", amount)
        self.fill_number(form, "per_km", per_km)

        self.select_form_value(
            form, "vehicle_type", vehicle_type
        )

    def add_price(self, amount, per_km, vehicle_type):
        self.fill_price_form(
            self.PRICE_ADD_FORM,
            amount,
            per_km,
            vehicle_type,
        )

        self.submit_form(self.PRICE_ADD_FORM)

    def price_rows(self):
        rows = self.read_table_rows(
            "assignments",
            self.PRICE_TABLE,
        )

        return [
            (
                row[0],
                row[1],
                float(row[2]),
                float(row[3]),
            )
            for row in rows
        ]

    def update_price(
        self, price_id, amount, per_km, vehicle_type
    ):
        self.open_record_edit("price", price_id)

        locator = self.action_form(
            "assignments",
            "update_price",
            price_id,
        )

        self.fill_price_form(
            locator,
            amount,
            per_km,
            vehicle_type,
        )

        self.submit_form(locator)

    def request_price_deletion(self, price_id):
        self.request_record_deletion(
            "assignments",
            "price",
            price_id,
        )

    # ======================================
    # Part D - Schedule Management Operations
    # ======================================

    SCHEDULE_ADD_FORM = (
        By.XPATH,
        (
            "//div[@id='schedules']//form"
            "[.//input[@name='action' "
            "and @value='add_schedule']]"
        ),
    )

    SCHEDULE_TABLE = (
        By.CSS_SELECTOR,
        "#schedules table",
    )

    def fill_datetime(self, form, name, value):
        field = form.find_element(By.NAME, name)

        # Browser locale se independent datetime input.
        self.driver.execute_script(
            """
            arguments[0].value = arguments[1];

            arguments[0].dispatchEvent(
                new Event('input', {bubbles: true})
            );

            arguments[0].dispatchEvent(
                new Event('change', {bubbles: true})
            );
            """,
            field,
            value,
        )

    def fill_schedule_form(
        self,
        locator,
        schedule_type,
        vehicle_id,
        start,
        destination,
        departure,
        arrival,
        distance,
        route_id,
    ):
        form = self.get_form(locator)

        self.select_form_value(
            form,
            "schedule_type",
            schedule_type,
        )

        vehicle_field = f"{schedule_type}_id"

        self.wait.until(
            lambda driver: form.find_element(
                By.NAME, vehicle_field
            ).is_enabled()
        )

        self.select_form_value(
            form,
            vehicle_field,
            vehicle_id,
        )

        self.select_form_value(
            form,
            "from_station_id",
            start,
        )

        self.select_form_value(
            form,
            "destination_station_id",
            destination,
        )

        self.fill_datetime(
            form,
            "departure_time",
            departure,
        )

        self.fill_datetime(
            form,
            "arrival_time",
            arrival,
        )

        self.fill_number(
            form,
            "distance_km",
            distance,
        )

        self.select_form_value(
            form,
            "route_id",
            route_id,
        )

    def add_schedule(self, **values):
        self.fill_schedule_form(
            self.SCHEDULE_ADD_FORM,
            **values,
        )

        self.submit_form(self.SCHEDULE_ADD_FORM)

    def schedule_rows(self):
        return self.read_table_rows(
            "schedules",
            self.SCHEDULE_TABLE,
        )

    def update_schedule(self, schedule_id, **values):
        self.open_record_edit(
            "schedule",
            schedule_id,
        )

        locator = self.action_form(
            "schedules",
            "update_schedule",
            schedule_id,
        )

        self.fill_schedule_form(
            locator,
            **values,
        )

        self.submit_form(locator)

    def schedule_values(self, schedule_id):
        self.open_record_edit(
            "schedule",
            schedule_id,
        )

        locator = self.action_form(
            "schedules",
            "update_schedule",
            schedule_id,
        )

        form = self.get_form(locator)

        fields = (
            "schedule_type",
            "bus_id",
            "train_id",
            "from_station_id",
            "destination_station_id",
            "departure_time",
            "arrival_time",
            "distance_km",
            "route_id",
        )

        return {
            name: form.find_element(
                By.NAME, name
            ).get_property("value")
            for name in fields
        }

    def request_schedule_deletion(self, schedule_id):
        self.request_record_deletion(
            "schedules",
            "schedule",
            schedule_id,
        )
