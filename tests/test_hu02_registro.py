from uuid import uuid4

from selenium.webdriver.common.by import By

from tests.pages.tasks_page import TasksPage


def test_registro_camino_feliz(auth_page, driver, base_url):
    username = f"usuario_{uuid4().hex[:8]}"
    password = "clave1234"

    auth_page.register(username, password, password)

    tasks_page = TasksPage(driver, base_url)
    tasks_page.wait_ready()

    account = driver.find_element(By.CSS_SELECTOR, ".sidebar-footer strong")
    assert account.text.strip() == username


def test_registro_negativo_usuario_duplicado(auth_page, driver, base_url):
    username = f"duplicado_{uuid4().hex[:8]}"
    password = "clave1234"

    auth_page.register(username, password, password)
    tasks_page = TasksPage(driver, base_url)
    tasks_page.wait_ready()
    tasks_page.logout()
    auth_page.wait_ready()

    auth_page.register(username, password, password)

    auth_page.wait_for_message("Ese usuario ya está registrado.")
    assert driver.find_element(By.ID, "auth-title").text == "Crear cuenta"


def test_registro_limite_usuario_y_contrasena_minimos(
    auth_page, driver, base_url
):
    username = f"u{uuid4().hex[:2]}"
    password = "clave123"

    auth_page.register(username, password, password)

    tasks_page = TasksPage(driver, base_url)
    tasks_page.wait_ready()

    account = driver.find_element(By.CSS_SELECTOR, ".sidebar-footer strong")
    assert account.text.strip() == username
    assert len(username) == 3
    assert len(password) == 8
