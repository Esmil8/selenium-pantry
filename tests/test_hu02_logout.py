from tests.helpers import unique


def test_logout_camino_feliz(tasks_page):
    title = unique("logout")
    tasks_page.create_task(title)
    tasks_page.wait_for_title(title)

    tasks_page.logout()

    assert tasks_page.driver.find_element("id", "auth-title").text == "Iniciar sesión"


def test_logout_negativo_no_ve_tareas_tras_salir(tasks_page):
    title = unique("logout-oculta")
    tasks_page.create_task(title)
    tasks_page.wait_for_title(title)

    tasks_page.logout()

    body = tasks_page.driver.find_element("tag name", "body").text
    assert title not in body
    assert "Cerrar sesión" not in body
