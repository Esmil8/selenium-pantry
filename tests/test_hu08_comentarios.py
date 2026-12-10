from selenium.webdriver.common.by import By

from tests.helpers import unique


def test_comentar_tarea_camino_feliz(tasks_page):
    title = unique("coment")
    tasks_page.create_task(title)
    tasks_page.wait_for_title(title)

    tasks_page.add_comment(title, "avance inicial")
    tasks_page.wait_for_comment(title, "avance inicial")


def test_comentar_tarea_negativo_vacio(tasks_page):
    title = unique("coment-vacio")
    tasks_page.create_task(title)
    tasks_page.wait_for_title(title)

    tasks_page.open_details(title)
    card = tasks_page.find_task_card(title)
    button = card.find_element(By.CSS_SELECTOR, ".comment-form button[type='submit']")
    assert not button.is_enabled()
    assert "Sin comentarios." in card.text


def test_comentar_tarea_limite_500_caracteres(tasks_page):
    title = unique("coment-limite")
    text = "c" * 500
    tasks_page.create_task(title)
    tasks_page.wait_for_title(title)

    tasks_page.add_comment(title, text)
    tasks_page.wait_for_comment(title, text)
