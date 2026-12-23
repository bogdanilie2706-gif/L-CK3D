"""Notitele detectivului (tasta J): ce a aflat jucatorul pana acum."""
from __future__ import annotations

from logic.content import load_puzzles
from logic.game_state import GameState


def build_notes(state: GameState) -> list[str]:
    puzzles = load_puzzles()
    pages = [f"Cifrul cutiei electrice: {puzzles.get('cutie_electrica', {}).get('cod', '?')}."]
    if state.has_flag("hint_carti_gasit"):
        carti = puzzles.get("carti", {})
        initiale = {c["id"]: c.get("initiale", "?") for c in carti.get("carti", [])}
        grupe = " · ".join(initiale.get(cid, "?") for cid in carti.get("corecte", []))
        pages.append(f"Bilețelul din semineu: {grupe}. Par inițialele unor autori. Cărțile lor sunt în dulap.")
    if state.has_flag("colind_reni_auzit"):
        freq = next((f["frecventa"] for f in puzzles.get("radio", {}).get("frecvente", []) if f["id"] == "colind_reni"), "?")
        pages.append(f"La radio, pe {freq} FM, cântă colindul cu renii. Ordinea lor e în versuri.")
    if state.has_flag("notita_10_citita"):
        pages.append("Notiță din camera Moșului: line-up-ul renilor s-a schimbat. Unul dintre ei e prea obosit și vrea să facă schimb cu ultimul.")
    if state.has_flag("calendar_24_out_dancing"):
        pages.append("În calendar, pe 24 decembrie: Out dancing. Renul obosit e Dancer.")
    return pages
