"""Ce se intampla cand jucatorul apasa E pe un obiect din harta (Interactiuni din Tiled)."""
from __future__ import annotations

from collections.abc import Callable

from logic.content import dialog_entry
from world.interactable import TEXT_BLOCAT, Interactable

# obiectele a caror interactiune e un puzzle (id ul e campul Name din Tiled)
PUZZLE_IDS = ("cutie_electrica", "biblioteca", "panou_reni", "radio")

TITLURI = {
    "cadou_craciunita": "Cadou pentru Crăciuniță",
    "cadou_rudolph": "Cadou pentru Rudolph",
    "cadou_carbuni": "Cadoul desfăcut",
    "semineu": "Semineul",
    "notita": "Notiță",
    "masa_mos": "Masa Mosului",
    "masa_craciunita": "Masa Craciunitei",
    "rafturi": "Rafturi cu jucarii",
    "sac_cadouri": "Sac cu cadouri",
}

# decor fara poza, textul apare in dialog, nu in fereastra de inspectare
DECOR = ("masa_mos", "masa_craciunita", "rafturi", "sac_cadouri")

# flaguri puse la inspectarea unor obiecte, folosite la notite
EXTRA_FLAGS = {"semineu": "hint_carti_gasit", "cadou_carbuni": "cadou_carbuni_vazut"}


def _titlu(obj: Interactable) -> str:
    return TITLURI.get(obj.id) or str(obj.id or "Obiect").replace("_", " ").capitalize()


def _puzzle_solved(obj: Interactable, state, ui, rezultat: str | None = None) -> None:
    if obj.id == "cutie_electrica":
        state.set_flag("lumina_aprinsa")
        ui.show_dialog("Curentul a revenit. Acum se vede mai bine prin cabană.")
    elif obj.id == "biblioteca":
        ui.show_dialog("Dulapul cu cărți se mută în lături și lasă la vedere un pasaj spre o cameră ascunsă.")
    elif obj.id == "panou_reni":
        if rezultat == "cutii":
            ui.show_dialog("Clic! Seifurile din camera Mosului s-au deschis.")
        else:
            ui.show_dialog("Se aude o ușă greoaie deschizându-se: camera cea mai sigură a Moșului e acum deschisă.")


def _mesaj_reni(state) -> str | None:
    # dupa prima ordine panoul mai are rost doar cu biletul si calendarul citite
    if state.has_flag("cutii_12_deschise"):
        return "Seifurile sunt deja deschise."
    if not state.has_flag("seifuri_deschis") or state.reindeer_lineup_changed():
        return None
    if not state.has_flag("notita_10_citita"):
        return "Usa cea grea e deja deschisa. Mai intai sa vad ce e in camera cu seifuri."
    return "Unul dintre reni e prea obosit, dar care? Poate scrie in calendarul Mosului. Il aleg din inventar si il citesc cu I."


def interact(obj: Interactable, state, ui, on_end: Callable[[], None] | None = None) -> None:
    """Deschide ce trebuie in ui (dialog, inspectare, puzzle) si schimba starea jocului."""
    necesita = obj.data.get("necesita")
    if necesita and not state.check(necesita):
        ui.show_dialog(obj.data.get("text_blocat") or TEXT_BLOCAT.get(obj.tip, "Nu se întâmplă nimic."))
        return

    if obj.id == "panou_reni":
        mesaj = _mesaj_reni(state)
        if mesaj:
            ui.show_dialog(mesaj)
            return

    if obj.id in PUZZLE_IDS:
        ui.open_puzzle(obj.id, on_solved=lambda rez=None: _puzzle_solved(obj, state, ui, rez))
        return

    if obj.id in DECOR:
        ui.dialog.open([obj.interact(state)], title=_titlu(obj))
        return

    if obj.tip == "inspect":
        text = obj.interact(state)  # pune si seteaza_flag, ex notita_10_citita
        if obj.id in EXTRA_FLAGS:
            state.set_flag(EXTRA_FLAGS[obj.id])
        data = {"id": obj.id, "titlu": _titlu(obj), "descriere": text}
        if dialog_entry(obj.id):
            data.pop("descriere")
        ui.open_inspect(data)
        return

    if obj.tip == "pickup":
        mesaj = obj.interact(state)
        ui.toast(mesaj)
        return

    if obj.tip == "door":
        mesaj = obj.interact(state)
        if state.has_flag("joc_terminat"):
            ui.show_dialog("final", on_close=on_end)
        else:
            ui.show_dialog(mesaj)
        return

    ui.show_dialog(obj.interact(state))
