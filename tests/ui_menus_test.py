"""Teste headless pentru clasa UI: dialoguri, inspectare, puzzle-uri (contractul 5.2)."""
import conftest  # noqa: F401

import pygame

pygame.init()
pygame.display.set_mode((960, 540))

from logic.game_state import GameState
from ui.menus import UI


def key(k):
    return pygame.event.Event(pygame.KEYDOWN, key=k)


def _ui(*items):
    state = GameState()
    for it in items:
        state.inventory.add(it)
    return UI(state, callbacks={}), state


def test_ui_porneste_fara_ecran_de_meniu():
    ui, _ = _ui()
    assert not ui.is_blocking()
    ui.update(1 / 60)
    ui.draw(pygame.display.get_surface())


def test_show_dialog_cu_cheie_din_dialog_json_si_on_close():
    ui, _ = _ui()
    log = []
    ui.show_dialog("intro", on_close=lambda: log.append("inchis"))
    assert ui.is_blocking() and len(ui.dialog.pages) > 1
    for _ in range(len(ui.dialog.pages)):
        assert ui.handle_event(key(pygame.K_e))
    assert log == ["inchis"] and not ui.is_blocking()
    ui.show_dialog("Un text simplu.")
    assert ui.dialog.pages == ["Un text simplu."]
    ui.handle_event(key(pygame.K_ESCAPE))
    assert not ui.dialog.active


def test_open_inspect_si_inchidere():
    ui, _ = _ui()
    ui.open_inspect({"id": "semineu"})  # textul vine din dialog.json
    assert ui.overlay.active and ui.overlay.title == "Semineul"
    ui.handle_event(key(pygame.K_ESCAPE))
    assert not ui.overlay.active
    ui.open_inspect({"id": "cadou_x", "titlu": "Cadou", "descriere": "Un cadou."})
    assert ui.overlay.description == "Un cadou."


def test_open_puzzle_cutie_electrica_apeleaza_on_solved():
    ui, _ = _ui()
    solved = []
    ui.open_puzzle("cutie_electrica", on_solved=lambda: solved.append(1))
    assert ui.is_blocking()
    for d in "1224":
        ui.handle_event(key(getattr(pygame, f"K_{d}")))
    assert solved == [1]
    ui.update(1 / 60)
    assert not ui.is_blocking()


def test_open_puzzle_necunoscut_nu_crapa():
    ui, _ = _ui()
    ui.open_puzzle("lacat_cufar", on_solved=lambda: None)
    assert ui.dialog.active and ui.puzzle is None


def test_i_inspecteaza_itemul_selectat_si_calendarul_seteaza_flagul():
    ui, state = _ui("switcher_radio", "calendar_mos")
    state.inventory.select(1)
    assert ui.handle_event(key(pygame.K_i)) is True
    assert ui.overlay.active and ui.overlay.title == "Calendarul Moșului"
    assert state.has_flag("calendar_24_out_dancing")
    ui.handle_event(key(pygame.K_ESCAPE))
    state.inventory.select(5)  # slot gol
    ui.handle_event(key(pygame.K_i))
    assert not ui.overlay.active


def test_toast_si_resize():
    ui, _ = _ui()
    ui.toast("salut")
    ui.resize((1024, 768))
    assert ui.hud.screen_size == (1024, 768)


if __name__ == "__main__":
    tests = [(n, f) for n, f in sorted(globals().items()) if n.startswith("test_")]
    for name, fn in tests:
        fn()
        print("ok  ", name)
    print(f"{len(tests)} teste trecute")
