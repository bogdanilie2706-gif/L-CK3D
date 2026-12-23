"""Teste pentru logic/game_state.py: conditii, flaguri, salvare."""
import conftest  # noqa: F401

from logic.game_state import GameState


def test_camera_implicita_e_numele_hartii():
    assert GameState().current_room == "cabana"
    assert GameState.from_dict({}).current_room == "cabana"


def test_check_conditii():
    s = GameState()
    assert s.check(None) and s.check("") and s.check("   ")
    assert not s.check("item:lista_nice")
    s.inventory.add("lista_nice")
    assert s.check("item:lista_nice")
    assert not s.check("flag:notita_10_citita")
    s.set_flag("notita_10_citita")
    assert s.check("flag:notita_10_citita")
    assert not s.check("!flag:notita_10_citita")
    assert s.check("item:lista_nice,flag:notita_10_citita")
    assert not s.check("item:lista_nice,item:calendar_mos")


def test_prefix_necunoscut_da_valueerror():
    try:
        GameState().check("ceva:x")
    except ValueError as e:
        assert "ceva" in str(e)
    else:
        raise AssertionError("prefixul necunoscut trebuia respins")


def test_clear_flag():
    s = GameState()
    s.set_flag("placa_apasata")
    s.clear_flag("placa_apasata")
    assert not s.has_flag("placa_apasata")


def test_salvare_si_incarcare_pastreaza_totul():
    s = GameState()
    s.current_room = "camera_reni"
    s.set_flag("calendar_24_out_dancing")
    s.inventory.add("calendar_mos")
    s.inventory.add("switcher_radio")
    s.inventory.select(1)
    r = GameState.from_dict(s.to_dict())
    assert r.current_room == "camera_reni"
    assert r.has_flag("calendar_24_out_dancing")
    assert r.inventory.slots == s.inventory.slots
    assert r.inventory.selected_index == 1


ORDINE = ["Dasher", "Dancer", "Prancer", "Vixen", "Comet", "Cupid", "Donder", "Blitzen"]
ORDINE_SCHIMBATA = ["Dasher", "Blitzen", "Prancer", "Vixen", "Comet", "Cupid", "Donder", "Dancer"]


def test_radio_colind_reni_se_activeaza_doar_pe_frecventa_potrivita():
    s = GameState()
    s.set_radio_frequency("colind_reni")
    assert s.has_flag("radio_colind_reni") and s.room_data["radio"]["colind_reni_activ"]
    s.set_radio_frequency("alt_colind")
    assert not s.has_flag("radio_colind_reni") and not s.room_data["radio"]["colind_reni_activ"]


def test_prima_ordine_a_renilor_deschide_camera_mosului_nu_cutiile():
    s = GameState()
    assert s.active_reindeer_lineup() == ORDINE
    assert s.verify_reindeer_sequence(ORDINE) is True
    assert s.has_flag("reni_ordine_corecta") and s.has_flag("camera_mosului_deschisa")
    assert s.has_flag("seifuri_deschis")  # asa se cheama flagul in cabana.tmx
    assert not s.has_flag("cutii_12_deschise")


def test_ordine_gresita_nu_deschide_nimic():
    s = GameState()
    assert s.verify_reindeer_sequence(list(reversed(ORDINE))) is False
    assert not s.has_flag("camera_mosului_deschisa")


def test_dancer_face_schimb_cu_ultimul_dupa_notita_si_calendar():
    s = GameState()
    s.set_flag("notita_10_citita")
    assert s.active_reindeer_lineup() == ORDINE  # notita singura nu ajunge
    s.set_flag("calendar_24_out_dancing")
    assert s.active_reindeer_lineup() == ORDINE_SCHIMBATA
    assert s.verify_reindeer_sequence(ORDINE) is False  # vechea ordine nu mai e valida
    assert s.verify_reindeer_sequence(ORDINE_SCHIMBATA) is True
    assert s.has_flag("cutii_12_deschise")


def test_butoanele_renilor_se_reseteaza_la_greseala():
    s = GameState()
    assert s.press_reindeer("Dasher") == "continua"
    assert s.press_reindeer("Prancer") == "gresit"  # trebuia Dancer
    assert s.room_data["reni_panou"]["apasate"] == []
    rezultate = [s.press_reindeer(n) for n in ORDINE]
    assert rezultate[:-1] == ["continua"] * 7 and rezultate[-1] == "corect"
    assert s.has_flag("camera_mosului_deschisa")


def test_dulap_cu_carti_cere_exact_cele_3_carti():
    s = GameState()
    tinta = ["A", "B", "C"]
    assert s.verify_books_selection(["A", "B"], tinta) is False
    assert s.verify_books_selection(["A", "B", "D"], tinta) is False
    assert not s.has_flag("camera_dupa_dulap_deschisa")
    assert s.verify_books_selection(["C", "A", "B"], tinta) is True
    assert s.has_flag("dulap_carti_deschis") and s.has_flag("camera_dupa_dulap_deschisa")
    assert s.has_flag("biblioteca_deschisa")  # asa se cheama flagul in cabana.tmx


def test_calendarul_inspectat_arata_out_dancing():
    s = GameState()
    s.inspect_item("lista_nice")
    assert not s.has_flag("calendar_24_out_dancing")
    s.inspect_item("calendar_mos")
    assert s.has_flag("calendar_24_out_dancing")


if __name__ == "__main__":
    tests = [(n, f) for n, f in sorted(globals().items()) if n.startswith("test_")]
    for name, fn in tests:
        fn()
        print("ok  ", name)
    print(f"{len(tests)} teste trecute")
