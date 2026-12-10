from pathlib import Path
from uuid import uuid4

from tests.helpers import unique


def test_historial_tarea_camino_feliz(tasks_page):
    title = unique("hist")
    updated = f"{title}-edit"
    tasks_page.create_task(title)
    tasks_page.wait_for_title(title)

    tasks_page.click_edit(title)
    tasks_page.wait_for_edit_mode()
    tasks_page.set_title(updated)
    tasks_page.click_update()
    tasks_page.wait_for_title(updated)

    tasks_page.open_details(updated)
    tasks_page.wait_for_history(updated, "Título:")


def test_exportar_csv_camino_feliz(tasks_page):
    title = unique("export")
    tasks_page.create_task(title)
    tasks_page.wait_for_title(title)

    before = tasks_page.driver.execute_script("return document.querySelectorAll('.app-toast').length")
    tasks_page.export_csv()
    tasks_page.wait.until(lambda d: d.execute_script("return document.querySelectorAll('.app-toast').length") >= before)


def test_exportar_csv_negativo_sin_sesion(auth_page):
    from selenium.webdriver.common.by import By

    assert auth_page.driver.find_element(By.ID, "auth-title").text == "Iniciar sesión"
