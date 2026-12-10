from tests.helpers import unique


def test_filtrar_tareas_camino_feliz(tasks_page):
    pendiente = unique("filtro-pend")
    completada = unique("filtro-comp")

    tasks_page.create_task(pendiente, status="pendiente")
    tasks_page.wait_for_title(pendiente)
    tasks_page.create_task(completada, status="completada")
    tasks_page.wait_for_title(completada)

    tasks_page.search("filtro-pend")
    tasks_page.filter_by("Pendiente")
    tasks_page.wait_for_active_filter("Pendiente")
    tasks_page.wait_for_title(pendiente, present=True)
    tasks_page.wait_for_title(completada, present=False)

    tasks_page.search("filtro-comp")
    tasks_page.filter_by("Completada")
    tasks_page.wait_for_active_filter("Completada")
    tasks_page.wait_for_title(completada, present=True)
    tasks_page.wait_for_title(pendiente, present=False)


def test_filtrar_tareas_negativo_sin_resultados(tasks_page):
    token = unique("sin-resultado")
    tasks_page.search(token)
    tasks_page.filter_by("Vencidas")
    tasks_page.wait_for_active_filter("Vencidas")

    assert tasks_page.empty_state_text() == "No hay tareas para mostrar."


def test_filtrar_tareas_limite_una_sola_tarea(tasks_page):
    title = unique("filtro-una")

    tasks_page.create_task(title, status="en-progreso")
    tasks_page.wait_for_title(title)
    tasks_page.search(title)
    tasks_page.filter_by("En progreso")
    tasks_page.wait_for_active_filter("En progreso")

    tasks_page.wait_for_title(title, present=True)
    assert tasks_page.task_titles() == [title]
