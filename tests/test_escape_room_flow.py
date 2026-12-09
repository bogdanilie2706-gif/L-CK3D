from pathlib import Path
import sys
import pygame

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
for p in (str(ROOT), str(SRC)):
    if p not in sys.path:
        sys.path.insert(0, p)

from logic.game_state import BASE_REINDEER_ORDER, GameState
from logic.items import load_items
from ui.overlay import InspectOverlay


def main() -> None:
    pygame.init()
    pygame.display.set_mode((800, 600))

    items = load_items()
    for item_id in (
        "switcher_radio",
        "calendar_mos",
        "poza_mos_craciunita",
        "lista_naughty",
        "lista_nice",
    ):
        assert item_id in items, f"Lipseste itemul {item_id} din data/items.json"

    state = GameState(inventory_size=8)

    # 1: Cutia electrica porneste curentul
    assert state.check("flag:curent_pornit") is False
    state.set_flag("curent_pornit")
    assert state.check("flag:curent_pornit") is True

    # 2, 3, 4: Colectare switcher, calendar si poza in inventar
    assert state.inventory.add("switcher_radio") is True
    assert state.inventory.add("calendar_mos") is True
    assert state.inventory.add("poza_mos_craciunita") is True
    assert state.check("item:switcher_radio,item:calendar_mos,item:poza_mos_craciunita") is True

    # 5: Bradul - cadourile pot fi inspectate, dar niciunul nu se colecteaza
    ov = InspectOverlay((800, 600))
    ov.open_inspect(
        {
            "id": "cadou_desfacut_5",
            "tip": "inspect",
            "titlu": "Cadou desfacut de sub brad",
            "descriere": "Etichetă ruptă și rămășițe de cărbuni înăuntru. Nu poate fi colectat.",
        }
    )
    assert ov.is_blocking() is True
    assert ov._on_take is None
    ov.close()

    # 6 & 7: Semineul da indiciul pentru 3 carti -> se deschide camera de dupa dulapul cu carti
    state.set_flag("hint_semineu_6")
    assert state.verify_books_selection(["carte_a", "carte_b", "carte_c"], ["carte_a", "carte_b", "carte_c"]) is True
    assert state.has_flag("camera_dupa_dulap_deschisa") is True

    # 2, 8, 10, 11: Radio pe colindul cu reni + calendar 24 Out dancing + notita 10 (Dancer -> ultimul)
    state.set_radio_frequency("colind_reni")
    state.set_flag("calendar_24_out_dancing")
    state.set_flag("notita_10_citita")

    expected_11 = [r for r in BASE_REINDEER_ORDER if r != "Dancer"] + ["Dancer"]
    assert state.active_reindeer_lineup() == expected_11
    assert state.verify_reindeer_sequence(expected_11) is True
    assert state.has_flag("camera_mosului_deschisa") is True

    # 12: Colectarea listelor naughty si nice
    assert state.inventory.add("lista_naughty") is True
    assert state.inventory.add("lista_nice") is True

    # 13: Conditia finala la usa
    state.set_flag("criminal_identificat")
    assert state.check("flag:curent_pornit,flag:camera_mosului_deschisa,item:lista_naughty,item:lista_nice,flag:criminal_identificat") is True

    print("OK: test_escape_room_flow.py")
    pygame.quit()


if __name__ == "__main__":
    main()