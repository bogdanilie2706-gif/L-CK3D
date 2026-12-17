"""Teste pentru logic/inventory.py. Rulare: `make test` sau `python tests/test_inventory.py`."""
import conftest  # noqa: F401  (pune src/ in sys.path)

from logic.inventory import Inventory


def test_add_pune_in_primul_slot_liber():
    inv = Inventory(4)
    assert inv.add("switcher_radio") is True
    assert inv.add("calendar_mos") is True
    assert inv.slots == ["switcher_radio", "calendar_mos", None, None]
    inv.remove("switcher_radio")
    assert inv.add("poza_mos_craciunita") is True
    assert inv.slots[0] == "poza_mos_craciunita"


def test_add_intr_un_inventar_plin_intoarce_false():
    inv = Inventory(2)
    assert inv.add("switcher_radio") and inv.add("calendar_mos")
    assert inv.is_full()
    assert inv.add("poza_mos_craciunita") is False
    assert inv.slots == ["switcher_radio", "calendar_mos"]


def test_remove_si_has():
    inv = Inventory()
    inv.add("lista_nice")
    assert inv.has("lista_nice")
    assert inv.remove("lista_nice") is True
    assert not inv.has("lista_nice")


def test_remove_item_inexistent_nu_opreste_jocul():
    inv = Inventory()
    v = inv.version
    assert inv.remove("nu_exista") is False
    assert inv.version == v


def test_select_si_selected():
    inv = Inventory()
    inv.add("switcher_radio")
    assert inv.selected() == "switcher_radio"
    inv.select(3)
    assert inv.selected_index == 3 and inv.selected() is None
    inv.select(99)  # in afara limitelor: ignorat
    inv.select(-1)
    assert inv.selected_index == 3


def test_swap():
    inv = Inventory(3)
    inv.add("switcher_radio")
    assert inv.swap(0, 2) is True
    assert inv.slots == [None, None, "switcher_radio"]
    assert inv.swap(0, 5) is False
    assert inv.swap(1, 1) is True


def test_replace():
    inv = Inventory(3)
    inv.add("switcher_radio")
    assert inv.replace(0, "lista_naughty") is True
    assert inv.slots[0] == "lista_naughty"
    assert inv.replace(0, None) is True and inv.slots[0] is None
    assert inv.replace(9, "x") is False


def test_version_creste_doar_la_modificari():
    inv = Inventory()
    v0 = inv.version
    inv.add("switcher_radio")
    v1 = inv.version
    assert v1 > v0
    inv.select(0)  # deja selectat: nu se schimba nimic
    assert inv.version == v1
    inv.select(1)
    assert inv.version > v1


def test_dimensiune_invalida():
    for bad in (0, -3):
        try:
            Inventory(bad)
        except ValueError:
            continue
        raise AssertionError("Inventory(%d) trebuia sa dea ValueError" % bad)


if __name__ == "__main__":
    tests = [(n, f) for n, f in sorted(globals().items()) if n.startswith("test_")]
    for name, fn in tests:
        fn()
        print("ok  ", name)
    print(f"{len(tests)} teste trecute")
