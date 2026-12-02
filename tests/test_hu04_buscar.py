from uuid import uuid4

from tests.helpers import unique


def test_buscar_tareas_camino_feliz(tasks_page):
    token_a = uuid4().hex[:8]
    token_b = uuid4().hex[:8]
    title_a = f"T4-buscar-alfa-{token_a}"
    title_b = f"T4-buscar-beta-{token_b}"
    description_b = f"descripcion-coincidente-{token_b}"

    tasks_page.create_task(title_a)
    tasks_page.wait_for_title(title_a)
    tasks_page.create_task(title_b, description=description_b)
    tasks_page.wait_for_title(title_b)

    tasks_page.search(token_a)
    tasks_page.wait_for_search_result(title_a, present=True)
    tasks_page.wait_for_search_result(title_b, present=False)

    tasks_page.search(description_b)
    tasks_page.wait_for_search_result(title_b, present=True)
    tasks_page.wait_for_search_result(title_a, present=False)


def test_buscar_tarea_negativo_sin_resultados(tasks_page):
    tasks_page.search(f"T4-no-existe-{uuid4().hex}")

    tasks_page.wait_for_text("No hay tareas para mostrar.")
    assert tasks_page.empty_state_text() == "No hay tareas para mostrar."


def test_buscar_tarea_limite_un_caracter(tasks_page):
    title = f"T4-Zeta-{uuid4().hex[:8]}"

    tasks_page.create_task(title)
    tasks_page.wait_for_title(title)
    tasks_page.search("Z")

    tasks_page.wait_for_search_result(title, present=True)
