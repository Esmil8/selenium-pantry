from tests.helpers import long_title, unique


def test_crear_tarea_camino_feliz(tasks_page):
    title = unique("crear")
    description = "Descripcion de prueba automatizada"

    tasks_page.create_task(
        title,
        description=description,
        status="en-progreso",
        priority="alta",
    )

    tasks_page.wait_for_title(title)
    card = tasks_page.find_task_card(title)
    assert description in card.text
    assert tasks_page.status_of(title) == "En progreso"
    assert "Prioridad: Alta" in card.text


def test_crear_tarea_negativo_titulo_vacio(tasks_page):
    tasks_page.click_save()

    tasks_page.wait_for_text("Escribe un título para la tarea.")
    assert (
        tasks_page.form_error_text()
        == "Escribe un título para la tarea."
    )


def test_crear_tarea_limite_titulo_80_caracteres(tasks_page):
    title = long_title(80)

    tasks_page.create_task(title)

    tasks_page.wait_for_title(title)
    assert len(title) == 80
    assert title in tasks_page.task_titles()
