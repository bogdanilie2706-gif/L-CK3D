"""Teste headless pentru Hotbar (fara fereastra). Rulare: `python tests/ui_test.py`."""
import conftest  # noqa: F401

import contextlib

import pygame

pygame.init()
pygame.display.set_mode((960, 540))

from logic import items as items_mod
from logic.game_state import GameState
from logic.items import load_items
from logic.inventory import Inventory
from ui.hud import Hotbar
from ui.menus import UI
from ui.overlay import InspectOverlay  # noqa: F401  (import fara NameError / clasa unica)

SIZE = (960, 540)


def key(k):
    return pygame.event.Event(pygame.KEYDOWN, key=k)


def click_ev(type_, pos):
    return pygame.event.Event(type_, pos=pos, button=1)


def hotbar(*items):
    inv = Inventory()
    for it in items:
        inv.add(it)
    return Hotbar(SIZE, inv), inv


def test_selectie_cu_tastele_1_8():
    hb, inv = hotbar("switcher_radio", "calendar_mos")
    for i, k in enumerate(range(pygame.K_1, pygame.K_8 + 1)):
        assert hb.handle_event(key(k)) is True
        assert inv.selected_index == i


def test_selectie_cu_rotita_cu_trecere_circulara():
    hb, inv = hotbar("switcher_radio")
    hb.handle_event(pygame.event.Event(pygame.MOUSEWHEEL, x=0, y=1))  # in sus: inapoi, de la 0 la ultimul
    assert inv.selected_index == 7
    hb.handle_event(pygame.event.Event(pygame.MOUSEWHEEL, x=0, y=-1))  # in jos: inainte, de la ultimul la 0
    assert inv.selected_index == 0


def test_selectie_cu_click_pe_slot_si_click_consumat():
    hb, inv = hotbar("switcher_radio", "calendar_mos", "poza_mos_craciunita")
    pos = hb.slot_rects[2].center
    assert hb.handle_event(click_ev(pygame.MOUSEBUTTONDOWN, pos)) is True
    hb.handle_event(click_ev(pygame.MOUSEBUTTONUP, pos))
    assert inv.selected_index == 2
    # click pe panou, intre sloturi: consumat, nu ajunge la lume
    gap = (hb.slot_rects[0].right + 2, hb.slot_rects[0].centery)
    assert hb.handle_event(click_ev(pygame.MOUSEBUTTONDOWN, gap)) is True
    # click in afara hotbar-ului: ajunge la lume
    assert hb.handle_event(click_ev(pygame.MOUSEBUTTONDOWN, (5, 5))) is False


def test_slot_gol_arata_diferit_de_slot_plin():
    hb, _ = hotbar("switcher_radio")
    surf = pygame.Surface(SIZE, pygame.SRCALPHA)
    hb.draw(surf)

    def aspect(i):
        # doar zona centrala: in colt sta cifra slotului (1-8), care difera de la slot la slot
        centru = pygame.Rect(0, 0, 20, 20)
        centru.center = hb.slot_rects[i].center
        return pygame.image.tobytes(surf.subsurface(centru).copy(), "RGBA")

    assert aspect(0) != aspect(3)  # plin vs gol
    assert aspect(2) == aspect(3)  # doua sloturi goale arata la fel


def test_cache_se_reface_doar_cand_se_schimba_inventarul():
    hb, inv = hotbar("switcher_radio")
    surf = pygame.Surface(SIZE, pygame.SRCALPHA)
    hb.draw(surf)
    primul = hb._cached_bar_surf
    hb.draw(surf)
    assert hb._cached_bar_surf is primul
    inv.add("poza_mos_craciunita")
    hb.draw(surf)
    assert hb._cached_bar_surf is not primul


def _drag(hb, src, dst):
    hb.handle_event(click_ev(pygame.MOUSEBUTTONDOWN, hb.slot_rects[src].center))
    hb.handle_event(pygame.event.Event(pygame.MOUSEMOTION, pos=hb.slot_rects[dst].center, rel=(0, 0), buttons=(1, 0, 0)))
    hb.handle_event(click_ev(pygame.MOUSEBUTTONUP, hb.slot_rects[dst].center))


@contextlib.contextmanager
def reteta_de_test():
    """Planul nu are combinatii, deci injectam una de proba (calendar + poza -> lista_nice)."""
    load_items()
    vechi = dict(items_mod._RECIPES_CACHE)
    items_mod._RECIPES_CACHE[frozenset(("calendar_mos", "poza_mos_craciunita"))] = "lista_nice"
    try:
        yield
    finally:
        items_mod._RECIPES_CACHE.clear()
        items_mod._RECIPES_CACHE.update(vechi)


def test_combinare_prin_drag_in_ambele_directii():
    with reteta_de_test():
        for src, dst in ((0, 1), (1, 0)):
            hb, inv = hotbar("calendar_mos", "poza_mos_craciunita")
            _drag(hb, src, dst)
            assert [s for s in inv.slots if s] == ["lista_nice"]
            assert inv.slots[dst] == "lista_nice" and inv.slots[src] is None
            assert "Lista Nice" in hb._toast_text


def test_combinare_cu_tastatura_c_slot_enter():
    with reteta_de_test():
        for primul, al_doilea in ((0, 1), (1, 0)):
            hb, inv = hotbar("calendar_mos", "poza_mos_craciunita")
            inv.select(primul)
            hb.handle_event(key(pygame.K_c))
            assert hb.combine_mode and hb.is_blocking()
            hb.handle_event(key(pygame.K_1 + al_doilea))
            hb.handle_event(key(pygame.K_RETURN))
            assert not hb.combine_mode
            assert [s for s in inv.slots if s] == ["lista_nice"]


def test_combinare_gresita_nu_pierde_iteme():
    # In planul real nicio pereche de iteme nu are reteta.
    hb, inv = hotbar("switcher_radio", "calendar_mos")
    before = list(inv.slots)
    _drag(hb, 0, 1)
    assert inv.slots == before
    assert hb._toast_text == "Nu se potrivesc"


def test_drag_pe_slot_gol_muta_itemul():
    hb, inv = hotbar("switcher_radio")
    _drag(hb, 0, 4)
    assert inv.slots[0] is None and inv.slots[4] == "switcher_radio"


def test_combine_mode_se_anuleaza_cu_escape():
    hb, inv = hotbar("switcher_radio", "calendar_mos")
    hb.handle_event(key(pygame.K_c))
    hb.handle_event(key(pygame.K_ESCAPE))
    assert not hb.combine_mode and inv.slots[:2] == ["switcher_radio", "calendar_mos"]


if __name__ == "__main__":
    tests = [(n, f) for n, f in sorted(globals().items()) if n.startswith("test_")]
    for name, fn in tests:
        fn()
        print("ok  ", name)
    print(f"{len(tests)} teste trecute")
