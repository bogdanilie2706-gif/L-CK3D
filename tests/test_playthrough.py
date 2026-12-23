"""Joaca tot scenariul din plan, fara fereastra: de la cutscene pana la usa de la final."""
import conftest  # noqa: F401

import pygame

from main import Mode
from logic.content import load_puzzles
from play_helpers import click, close_dialogs, frame, key, new_game, pick, solve_reindeer, use
from ui.puzzles_ui import BookshelfPuzzle, CodeLockPuzzle, RadioPuzzle


def test_scenariul_complet_din_plan():
    g = new_game()
    s = g.state
    P = load_puzzles()
    assert g.mode == Mode.PLAY and g.play_ui.dialog.active  # cutscene ul de inceput
    assert P["cutie_electrica"]["cod"] in " ".join(g.play_ui.dialog.pages)  # cifrul e dat acolo
    close_dialogs(g)
    assert g.level.is_dark(s)

    # 1: cutia electrica, cifru gresit apoi corect
    use(g, "cutie_electrica")
    lock = g.play_ui.puzzle
    assert isinstance(lock, CodeLockPuzzle)
    for d in "0000":
        key(g, getattr(pygame, f"K_{d}"))
    assert not s.has_flag("lumina_aprinsa") and g.play_ui.puzzle is lock
    for d in P["cutie_electrica"]["cod"]:
        key(g, getattr(pygame, f"K_{d}"))
    assert s.has_flag("lumina_aprinsa") and g.play_ui.dialog.active
    close_dialogs(g)
    assert not g.level.is_dark(s)

    # 2, 3, 4: switcher-ul, calendarul si poza raman in inventar
    pick(g, "cadavru"); pick(g, "calendar"); pick(g, "poza")
    assert s.inventory.has("switcher_radio") and s.inventory.has("calendar_mos") and s.inventory.has("poza_mos_craciunita")

    # 6 nu merge din prima: semineul se cerceteaza abia dupa ce vedem cadoul cu carbuni
    use(g, "semineu")
    assert g.play_ui.dialog.active and not s.has_flag("hint_carti_gasit") and not g.play_ui.overlay.active
    close_dialogs(g)

    # 5: cadourile se pot inspecta, nu se pot lua
    use(g, "cadou_carbuni")
    assert g.play_ui.overlay.active
    key(g, pygame.K_ESCAPE)
    assert not s.has_flag("luat_cadou_carbuni") and s.has_flag("cadou_carbuni_vazut")

    # 8 fara hint: panoul e in camera ascunsa, dulapul nu s-a deschis inca
    assert not s.has_flag("biblioteca_deschisa")

    # 6: semineul da hintul cu cartile
    use(g, "semineu")
    assert g.play_ui.overlay.active and s.has_flag("hint_carti_gasit")
    key(g, pygame.K_ESCAPE)

    # 7: dulapul cu carti, intai cele gresite, apoi cele 3 corecte
    use(g, "biblioteca")
    shelf = g.play_ui.puzzle
    assert isinstance(shelf, BookshelfPuzzle)
    gresita = next(i for i, c in enumerate(shelf.carti) if c["id"] not in shelf.corecte)
    click(g, shelf.rects[gresita].center)
    for cid in shelf.corecte:
        click(g, shelf.rects[[c["id"] for c in shelf.carti].index(cid)].center)
    assert not s.has_flag("biblioteca_deschisa"), "cu o carte gresita trasa nu trebuie sa se deschida"
    click(g, shelf.rects[gresita].center)  # o impingem la loc
    assert s.has_flag("biblioteca_deschisa") and s.has_flag("camera_dupa_dulap_deschisa")
    close_dialogs(g)

    # radioul: fara switcher e blocat (aici il avem), pe frecventa colindului renilor se afla ordinea
    use(g, "radio")
    radio = g.play_ui.puzzle
    assert isinstance(radio, RadioPuzzle)
    for _ in range(len(radio.frecvente)):
        if s.has_flag("radio_colind_reni"):
            break
        key(g, pygame.K_RIGHT)
    assert s.has_flag("radio_colind_reni") and s.has_flag("colind_reni_auzit")
    assert radio.frecvente[radio.index]["id"] == "colind_reni"
    assert not radio.sound_ok  # in teste nu exista fisierele audio
    key(g, pygame.K_ESCAPE)

    # 8: ordine gresita, se reseteaza
    ordine = ["Dasher", "Dancer", "Prancer", "Vixen", "Comet", "Cupid", "Donder", "Blitzen"]
    use(g, "panou_reni")
    p = g.play_ui.puzzle
    click(g, p.buttons[p.nume.index("Dancer")].center)
    assert s.room_data["reni_panou"]["apasate"] == []
    key(g, pygame.K_ESCAPE)

    # 8 + 9: ordinea corecta deschide camera cu seifuri
    assert not s.has_flag("seifuri_deschis")
    solve_reindeer(g, ordine)
    assert s.has_flag("seifuri_deschis") and s.has_flag("camera_mosului_deschisa") and not s.has_flag("cutii_12_deschise")
    close_dialogs(g)

    # cutiile de la 12 nu merg inca
    use(g, "seif_naughty")
    assert not s.inventory.has("lista_naughty")
    assert "reni" not in " ".join(g.play_ui.dialog.pages).lower()  # fara indiciu, biletul din camera il da deja
    close_dialogs(g)

    # 10: notita, 11: calendarul (tasta I cu calendarul selectat)
    use(g, "notita")
    assert g.play_ui.overlay.active and s.has_flag("notita_10_citita")
    key(g, pygame.K_ESCAPE)
    s.inventory.select(s.inventory.slots.index("calendar_mos"))
    key(g, pygame.K_i)
    assert g.play_ui.overlay.active and s.has_flag("calendar_24_out_dancing")
    key(g, pygame.K_ESCAPE)

    # ordinea veche nu mai merge, Dancer face schimb cu ultimul
    solve_reindeer(g, ordine)
    assert not s.has_flag("cutii_12_deschise")
    key(g, pygame.K_ESCAPE)
    solve_reindeer(g, ["Dasher", "Blitzen", "Prancer", "Vixen", "Comet", "Cupid", "Donder", "Dancer"])
    assert s.has_flag("cutii_12_deschise")
    close_dialogs(g)

    # 12: listele
    # usa de iesire e blocata pana avem listele
    use(g, "usa_iesire")
    assert g.mode == Mode.PLAY and not s.has_flag("joc_terminat")
    close_dialogs(g)
    pick(g, "seif_naughty"); pick(g, "seif_nice")
    assert s.inventory.has("lista_naughty") and s.inventory.has("lista_nice")

    # 13: usa, detectivul striga numele, jocul se incheie
    use(g, "usa_iesire")
    assert s.has_flag("joc_terminat") and g.play_ui.dialog.active
    close_dialogs(g)
    assert g.mode == Mode.END
    frame(g, 2)
    g._handle_play_event  # nu mai e in joc
    pygame.event.post(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_RETURN))
    g.handle_events()
    assert g.mode == Mode.MENU


def test_fara_switcher_radioul_e_blocat():
    g = new_game()
    close_dialogs(g)
    use(g, "radio")
    assert g.play_ui.puzzle is None and g.play_ui.dialog.active


def test_notitele_se_completeaza_pe_masura_ce_afli():
    from logic.notes import build_notes
    g = new_game()
    assert len(build_notes(g.state)) == 1
    g.state.set_flag("hint_carti_gasit")
    g.state.set_flag("colind_reni_auzit")
    assert len(build_notes(g.state)) == 3


if __name__ == "__main__":
    tests = [(n, f) for n, f in sorted(globals().items()) if n.startswith("test_")]
    for name, fn in tests:
        fn()
        print("ok  ", name)
    print(f"{len(tests)} teste trecute")
