from tests.helpers import long_title, unique


def test_actualizar_tarea_camino_feliz(tasks_page):
    original = unique("editar")
    updated = unique("actualizada")

    tasks_page.create_task(original)
    tasks_page.wait_for_title(original)
    tasks_page.click_edit(original)
    tasks_page.wait_for_edit_mode()

    tasks_page.set_title(updated)
    tasks_page.set_status("completada")
    tasks_page.click_update()

    tasks_page.wait_for_title(updated)
    tasks_page.wait_for_title(original, present=False)
    assert tasks_page.status_of(updated) == "Completada"


def test_actualizar_tarea_negativo_titulo_vacio(tasks_page):
    original = unique("sin-titulo")

    tasks_page.create_task(original)
    tasks_page.wait_for_title(original)
    tasks_page.click_edit(original)
    tasks_page.wait_for_edit_mode()

    tasks_page.set_title("")
    tasks_page.click_update()

    tasks_page.wait_for_text("Escribe un título para la tarea.")
    assert (
        tasks_page.form_error_text()
        == "Escribe un título para la tarea."
    )
    tasks_page.wait_for_title(original, present=True)


def test_actualizar_tarea_limite_titulo_80_caracteres(tasks_page):
    original = unique("limite-edit")
    updated = long_title(80)

    tasks_page.create_task(original)
    tasks_page.wait_for_title(original)
    tasks_page.click_edit(original)
    tasks_page.wait_for_edit_mode()

    tasks_page.set_title(updated)
    tasks_page.click_update()

    tasks_page.wait_for_title(updated)
    assert len(updated) == 80
