"""Datele din data/puzzles.json si data/dialog.json se potrivesc intre ele si cu planul."""
import conftest  # noqa: F401

from logic.content import dialog_entry, dialog_pages, load_dialog, load_puzzles


def test_cifrul_din_cutscene_e_cel_din_puzzle():
    cod = load_puzzles(force_reload=True)["cutie_electrica"]["cod"]
    _, pagini = dialog_pages("intro")
    assert cod in " ".join(pagini)


def test_exact_3_carti_corecte_si_exista_in_lista():
    c = load_puzzles()["carti"]
    ids = [x["id"] for x in c["carti"]]
    assert len(c["corecte"]) == 3 and all(x in ids for x in c["corecte"])
    assert len(ids) == len(set(ids))


def test_hintul_din_semineu_da_initialele_autorilor_nu_titlurile():
    c = load_puzzles()["carti"]
    carti = {x["id"]: x for x in c["carti"]}
    hint = " ".join(dialog_pages("semineu")[1])
    for cid in c["corecte"]:
        assert carti[cid]["initiale"] in hint, cid
        assert carti[cid]["titlu"].lower() not in hint.lower()
    # fiecare grup de initiale duce la o singura carte din dulap
    initiale = [x["initiale"] for x in c["carti"]]
    assert len(initiale) == len(set(initiale))


def test_dulapul_are_destule_carti_cu_autor():
    carti = load_puzzles()["carti"]["carti"]
    assert len(carti) >= 16
    assert all(x["autor"].strip() and x["initiale"].strip() for x in carti)


def test_radio_are_mai_multe_frecvente_si_colindul_cu_reni():
    fr = load_puzzles()["radio"]["frecvente"]
    assert len(fr) >= 6 and len({f["frecventa"] for f in fr}) == len(fr)
    reni = [f for f in fr if f["id"] == "colind_reni"]
    assert len(reni) == 1 and reni[0].get("audio")


def test_cei_8_reni_si_colindul_cu_ordinea():
    p = load_puzzles()
    assert sorted(p["reni"]["aranjare"]) == sorted(["Dasher", "Dancer", "Prancer", "Vixen", "Comet", "Cupid", "Donder", "Blitzen"])
    ids = [f["id"] for f in p["radio"]["frecvente"]]
    assert "colind_reni" in ids and len(ids) == len(set(ids))


def test_toate_itemele_inspectabile_au_text():
    from logic.items import load_items
    for item_id in load_items():
        assert dialog_entry(item_id), f"{item_id} nu are intrare in dialog.json"
    assert dialog_entry("final") and dialog_entry("intro")
    assert all(isinstance(v, dict) for v in load_dialog().values())


if __name__ == "__main__":
    tests = [(n, f) for n, f in sorted(globals().items()) if n.startswith("test_")]
    for name, fn in tests:
        fn()
        print("ok  ", name)
    print(f"{len(tests)} teste trecute")
