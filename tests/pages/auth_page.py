from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait


class AuthPage:
    def __init__(self, driver, base_url, timeout=10):
        self.driver = driver
        self.base_url = base_url
        self.wait = WebDriverWait(driver, timeout)

    def open(self):
        self.driver.get(self.base_url)
        return self

    def wait_ready(self):
        self.wait.until(
            EC.visibility_of_element_located((By.ID, "auth-title"))
        )

    def _set_value(self, field_id, value):
        field = self.driver.find_element(By.ID, field_id)
        field.clear()
        field.send_keys(value)

    def set_username(self, username):
        self._set_value("username", username)

    def set_password(self, password):
        self._set_value("password", password)

    def set_confirmation(self, confirmation):
        self._set_value("confirmation", confirmation)

    def toggle_to_register(self):
        title = self.driver.find_element(By.ID, "auth-title").text.strip()
        if title == "Crear cuenta":
            return

        self.driver.find_element(By.CSS_SELECTOR, ".auth-switch button").click()
        self.wait.until(
            EC.text_to_be_present_in_element(
                (By.ID, "auth-title"), "Crear cuenta"
            )
        )

    def toggle_to_login(self):
        title = self.driver.find_element(By.ID, "auth-title").text.strip()
        if title == "Iniciar sesión":
            return

        self.driver.find_element(By.CSS_SELECTOR, ".auth-switch button").click()
        self.wait.until(
            EC.text_to_be_present_in_element(
                (By.ID, "auth-title"), "Iniciar sesión"
            )
        )

    def submit(self):
        self.driver.find_element(By.CSS_SELECTOR, ".auth-submit").click()

    def login(self, username, password):
        self.set_username(username)
        self.set_password(password)
        self.submit()

    def register(self, username, password, confirmation):
        self.toggle_to_register()
        self.set_username(username)
        self.set_password(password)
        self.set_confirmation(confirmation)
        self.submit()

    def wait_for_message(self, text):
        self.wait.until(
            lambda driver: text
            in driver.find_element(By.TAG_NAME, "body").text
        )
