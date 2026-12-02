from tests.helpers import long_title, unique


def test_eliminar_tarea_camino_feliz(tasks_page):
    title = unique("eliminar")

    tasks_page.create_task(title)
    tasks_page.wait_for_title(title)
    tasks_page.click_delete(title)

    assert title in tasks_page.confirmation_text()
    tasks_page.confirm_delete()

    tasks_page.wait_for_title(title, present=False)


def test_eliminar_tarea_negativo_cancelar(tasks_page):
    title = unique("cancelar")

    tasks_page.create_task(title)
    tasks_page.wait_for_title(title)
    tasks_page.click_delete(title)

    assert title in tasks_page.confirmation_text()
    tasks_page.cancel_delete()

    tasks_page.wait_for_title(title, present=True)


def test_eliminar_tarea_limite_titulo_80_caracteres(tasks_page):
    title = long_title(80)

    tasks_page.create_task(title)
    tasks_page.wait_for_title(title)
    tasks_page.click_delete(title)

    assert title in tasks_page.confirmation_text()
    tasks_page.confirm_delete()

    tasks_page.wait_for_title(title, present=False)
