"""Teste pentru data/items.json si logic/items.py (itemele din planul escape room-ului)."""
import json
import tempfile
from pathlib import Path

import conftest  # noqa: F401

from logic import items as items_mod
from logic.items import find_recipe, load_items

# Itemele care ajung in inventar: 2 (switcher), 3 (calendar), 4 (poza), 12 (listele).
ITEME_PLAN = {"switcher_radio", "calendar_mos", "poza_mos_craciunita", "lista_naughty", "lista_nice"}


def test_itemele_din_plan_exista_si_au_text():
    items = load_items(force_reload=True)
    assert set(items) == ITEME_PLAN
    for item_id, item in items.items():
        assert item.id == item_id
        assert item.nume.strip(), f"{item_id} fara nume"
        assert item.descriere.strip(), f"{item_id} fara descriere"


def test_planul_nu_are_combinatii():
    load_items(force_reload=True)
    ids = sorted(ITEME_PLAN)
    for a in ids:
        for b in ids:
            assert find_recipe(a, b) is None


def test_find_recipe_cu_valori_goale_sau_necunoscute():
    assert find_recipe(None, "calendar_mos") is None
    assert find_recipe("calendar_mos", None) is None
    assert find_recipe("calendar_mos", "calendar_mos") is None
    assert find_recipe("calendar_mos", "item_inexistent") is None


def test_fiecare_item_are_iconita():
    import pygame
    pygame.init()
    for item in load_items().values():
        assert isinstance(item.icon, pygame.Surface)  # png din assets/ui/icons sau patratul de rezerva
        assert item.icon.get_width() >= 32


def _incarca(continut: dict):
    with tempfile.TemporaryDirectory() as d:
        p = Path(d) / "items.json"
        p.write_text(json.dumps(continut), encoding="utf-8")
        return items_mod._load_raw_data(p)


def test_reteta_valida_functioneaza_in_ambele_directii():
    # Mecanismul de retete ramane testat, desi planul nu are nicio combinatie.
    items, retete = _incarca({
        "items": {"a": {"nume": "A"}, "b": {"nume": "B"}, "c": {"nume": "C"}},
        "retete": [{"din": ["a", "b"], "rezulta": "c"}],
    })
    assert retete[frozenset(("a", "b"))] == "c"
    assert retete[frozenset(("b", "a"))] == "c"


def test_greseala_de_scriere_in_reteta_e_prinsa_la_incarcare():
    baza = {"a": {"nume": "A"}, "b": {"nume": "B"}}
    cazuri = [
        ({"din": ["a", "bateri"], "rezulta": "b"}, "bateri"),
        ({"din": ["a", "b"], "rezulta": "c"}, "'c'"),
        ({"din": ["a"], "rezulta": "b"}, "2 ingrediente"),
    ]
    for reteta, mesaj in cazuri:
        try:
            _incarca({"items": baza, "retete": [reteta]})
        except ValueError as e:
            assert mesaj in str(e)
        else:
            raise AssertionError(f"reteta {reteta} trebuia respinsa")


if __name__ == "__main__":
    tests = [(n, f) for n, f in sorted(globals().items()) if n.startswith("test_")]
    for name, fn in tests:
        fn()
        print("ok  ", name)
    print(f"{len(tests)} teste trecute")
