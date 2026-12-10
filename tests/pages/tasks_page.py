from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import Select, WebDriverWait


class TasksPage:
    def __init__(self, driver, base_url, timeout=10):
        self.driver = driver
        self.base_url = base_url
        self.wait = WebDriverWait(driver, timeout)

    def wait_ready(self):
        self.wait.until(
            EC.visibility_of_element_located((By.CSS_SELECTOR, ".topbar h1"))
        )

    def wait_for_title(self, title, present=True):
        self.wait.until(
            lambda driver: (self.find_task_card(title) is not None) is present
        )

    def find_task_card(self, title):
        for card in self.driver.find_elements(By.CSS_SELECTOR, ".task-card"):
            task_title = card.find_element(By.CSS_SELECTOR, ".task-title")
            if task_title.text.strip() == title:
                return card
        return None

    def task_titles(self):
        return [
            element.text.strip()
            for element in self.driver.find_elements(
                By.CSS_SELECTOR, ".task-card .task-title"
            )
        ]

    def _set_value(self, field_id, value):
        field = self.driver.find_element(By.ID, field_id)
        self.driver.execute_script(
            """
            const field = arguments[0];
            const value = arguments[1];
            const prototype = field instanceof HTMLTextAreaElement
              ? window.HTMLTextAreaElement.prototype
              : window.HTMLInputElement.prototype;
            const setter = Object.getOwnPropertyDescriptor(
              prototype, "value"
            ).set;
            setter.call(field, value);
            field.dispatchEvent(new Event("input", { bubbles: true }));
            field.dispatchEvent(new Event("change", { bubbles: true }));
            """,
            field,
            value,
        )

    def set_title(self, title):
        self._set_value("title", title)

    def set_description(self, description):
        self._set_value("description", description)

    def set_status(self, status):
        Select(self.driver.find_element(By.ID, "status")).select_by_value(status)

    def set_priority(self, priority):
        Select(self.driver.find_element(By.ID, "priority")).select_by_value(
            priority
        )

    def set_due_date(self, due_date):
        self._set_value("dueDate", due_date)

    def create_task(
        self,
        title,
        description="",
        status="pendiente",
        priority="media",
        due_date=None,
    ):
        self.set_title(title)
        self.set_description(description)
        self.set_status(status)
        self.set_priority(priority)
        if due_date:
            self.set_due_date(due_date)
        self.click_save()

    def click_save(self):
        self.driver.find_element(
            By.XPATH, "//button[normalize-space()='Guardar tarea']"
        ).click()

    def click_update(self):
        self.driver.find_element(
            By.XPATH, "//button[normalize-space()='Actualizar tarea']"
        ).click()

    def click_edit(self, title):
        card = self.find_task_card(title)
        if card is None:
            raise AssertionError(f"No existe la tarea: {title}")
        card.find_element(
            By.CSS_SELECTOR, f'button[aria-label="Editar {title}"]'
        ).click()

    def wait_for_edit_mode(self):
        self.wait.until(
            EC.text_to_be_present_in_element(
                (By.ID, "form-title"), "Editar tarea"
            )
        )

    def click_delete(self, title):
        card = self.find_task_card(title)
        if card is None:
            raise AssertionError(f"No existe la tarea: {title}")
        card.find_element(
            By.CSS_SELECTOR, f'button[aria-label="Eliminar {title}"]'
        ).click()

        self.wait.until(
            EC.visibility_of_element_located((By.CSS_SELECTOR, ".confirm-toast"))
        )

    def confirmation_text(self):
        return self.driver.find_element(
            By.CSS_SELECTOR, ".confirm-toast"
        ).text.strip()

    def confirm_delete(self):
        self.driver.find_element(
            By.XPATH,
            "//div[@role='alertdialog']//button[normalize-space()='Eliminar']",
        ).click()
        self.wait.until(
            EC.invisibility_of_element_located(
                (By.CSS_SELECTOR, ".confirm-toast")
            )
        )

    def cancel_delete(self):
        self.driver.find_element(
            By.XPATH,
            "//div[@role='alertdialog']//button[normalize-space()='Cancelar']",
        ).click()
        self.wait.until(
            EC.invisibility_of_element_located(
                (By.CSS_SELECTOR, ".confirm-toast")
            )
        )

    def search(self, query):
        field = self.driver.find_element(By.ID, "search")
        field.clear()
        if query:
            field.send_keys(query)

    def wait_for_text(self, text):
        self.wait.until(
            lambda driver: text
            in driver.find_element(By.TAG_NAME, "body").text
        )

    def wait_for_task_count(self, expected):
        self.wait.until(lambda driver: len(self.task_titles()) == expected)

    def wait_for_search_result(self, text, present=True):
        self.wait.until(
            lambda driver: (text in driver.find_element(By.TAG_NAME, "body").text)
            is present
        )

    def empty_state_text(self):
        return self.driver.find_element(
            By.CSS_SELECTOR, ".empty-state"
        ).text.strip()

    def form_error_text(self):
        return self.driver.find_element(
            By.CSS_SELECTOR, ".form-error"
        ).text.strip()

    def status_of(self, title):
        card = self.find_task_card(title)
        if card is None:
            raise AssertionError(f"No existe la tarea: {title}")
        return card.find_element(By.CSS_SELECTOR, ".status").text.strip()

    def filter_by(self, label):
        btn = self.wait.until(
            EC.element_to_be_clickable((By.XPATH, f"//button[contains(@class,'nav-item')][.//span[normalize-space()='{label}']]") )
        )
        self.driver.execute_script("arguments[0].click();", btn)

    def wait_for_active_filter(self, label):
        self.wait.until(
            EC.presence_of_element_located(
                (By.XPATH, f"//button[contains(@class,'nav-item') and contains(@class,'nav-item--active')][.//span[normalize-space()='{label}']]")
            )
        )

    def open_details(self, title):
        card = self.find_task_card(title)
        if card is None:
            raise AssertionError(f"No existe la tarea: {title}")
        button = card.find_element(By.CSS_SELECTOR, ".task-open")
        if button.get_attribute("aria-expanded") != "true":
            button.click()
        self.wait.until(lambda d: button.get_attribute("aria-expanded") == "true")

    def add_comment(self, title, text):
        card = self.find_task_card(title)
        if card is None:
            raise AssertionError(f"No existe la tarea: {title}")
        self.open_details(title)
        field = card.find_element(By.CSS_SELECTOR, ".comment-form input")
        self.driver.execute_script(
            """
            const field = arguments[0];
            const value = arguments[1];
            const setter = Object.getOwnPropertyDescriptor(window.HTMLInputElement.prototype, 'value').set;
            setter.call(field, value);
            field.dispatchEvent(new Event('input', { bubbles: true }));
            field.dispatchEvent(new Event('change', { bubbles: true }));
            """,
            field,
            text,
        )
        button = card.find_element(By.CSS_SELECTOR, ".comment-form button[type='submit']")
        self.wait.until(lambda d: button.is_enabled())
        button.click()

    def wait_for_comment(self, title, text):
        def has_comment(driver):
            card = self.find_task_card(title)
            if card is None:
                return False
            return text in card.text
        self.wait.until(has_comment)

    def wait_for_history(self, title, text):
        def has_history(driver):
            card = self.find_task_card(title)
            if card is None:
                return False
            return text in card.text
        self.wait.until(has_history)

    def export_csv(self):
        btn = self.driver.find_element(
            By.XPATH, "//button[normalize-space()='Exportar CSV']"
        )
        self.driver.execute_script("arguments[0].scrollIntoView({block:'center'}); arguments[0].click();", btn)

    def logout(self):
        self.driver.find_element(
            By.XPATH, "//button[normalize-space()='Cerrar sesión']"
        ).click()
        self.wait.until(
            EC.visibility_of_element_located((By.ID, "auth-title"))
        )
