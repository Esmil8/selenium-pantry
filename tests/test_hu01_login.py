from selenium.webdriver.common.by import By

from tests.pages.tasks_page import TasksPage


def test_login_camino_feliz(auth_page, driver, base_url):
    auth_page.login("admin", "admin123")

    tasks_page = TasksPage(driver, base_url)
    tasks_page.wait_ready()

    username = driver.find_element(By.CSS_SELECTOR, ".sidebar-footer strong")
    assert username.text.strip() == "admin"


def test_login_negativo_contrasena_incorrecta(auth_page):
    auth_page.login("admin", "incorrecta")

    auth_page.wait_for_message("Usuario o contraseña incorrectos.")
    assert auth_page.driver.find_element(By.ID, "auth-title").text == (
        "Iniciar sesión"
    )


def test_login_limite_contrasena_demasiado_larga(auth_page):
    auth_page.login("admin", "x" * 201)

    auth_page.wait_for_message("Usuario o contraseña incorrectos.")
    assert auth_page.driver.find_element(By.ID, "auth-title").text == (
        "Iniciar sesión"
    )
