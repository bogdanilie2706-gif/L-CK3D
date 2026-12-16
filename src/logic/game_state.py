from __future__ import annotations

from collections.abc import Callable
from typing import Any

from logic.inventory import Inventory

FlagChangeCallback = Callable[[str, bool], None]

BASE_REINDEER_ORDER: list[str] = [
    "Dasher",
    "Dancer",
    "Prancer",
    "Vixen",
    "Comet",
    "Cupid",
    "Donder",
    "Blitzen",
]


class GameState:
    def __init__(self, inventory_size: int = 8) -> None:
        self.inventory = Inventory(size=inventory_size)
        self.flags: set[str] = set()
        self.current_room: str = "cabana"
        self.play_time: float = 0.0
        self.room_data: dict[str, dict[str, Any]] = {
            "radio": {"frecventa": "standard", "colind_reni_activ": False},
            "dulap_carti": {"carti_trase": [], "camera_deschisa": False},
            "reni_panou": {"apasate": [], "rezolvat": False},
            "seifuri": {"naughty_deschis": False, "nice_deschis": False},
        }
        self._flag_callbacks: list[FlagChangeCallback] = []

    def on_flag_change(self, callback: FlagChangeCallback) -> None:
        if callback not in self._flag_callbacks:
            self._flag_callbacks.append(callback)

    def _notify_flag(self, name: str, active: bool) -> None:
        for cb in self._flag_callbacks:
            cb(name, active)

    def set_flag(self, name: str) -> None:
        existed = name in self.flags
        self.flags.add(name)
        if not existed:
            self._notify_flag(name, True)

    def clear_flag(self, name: str) -> None:
        existed = name in self.flags
        self.flags.discard(name)
        if existed:
            self._notify_flag(name, False)

    def has_flag(self, name: str) -> bool:
        return name in self.flags

    def _check_single(self, expr: str) -> bool:
        token = expr.strip()
        if not token:
            return True

        negated = False
        if token.startswith("!"):
            negated = True
            token = token[1:].strip()

        if ":" not in token:
            raise ValueError(f"Conditie invalida (lipseste ':'): '{expr}'")

        kind, value = token.split(":", 1)
        kind = kind.strip()
        value = value.strip()

        if not value:
            raise ValueError(f"Conditie invalida (lipseste valoarea): '{expr}'")

        if kind == "item":
            result = self.inventory.has(value)
        elif kind == "flag":
            result = self.has_flag(value)
        else:
            raise ValueError(f"Prefix necunoscut in conditie: '{kind}' (in '{expr}')")

        return (not result) if negated else result

    def check(self, conditie: str | None) -> bool:
        if conditie is None:
            return True
        text = conditie.strip()
        if not text:
            return True

        parts = text.split(",")
        return all(self._check_single(part) for part in parts)

    def set_radio_frequency(self, freq_id: str) -> None:
        """Punctul 2 / 8: schimba frecventa radioului folosind switcher-ul din inventar."""
        radio = self.room_data.setdefault("radio", {})
        radio["frecventa"] = freq_id
        if freq_id == "colind_reni":
            radio["colind_reni_activ"] = True
            self.set_flag("radio_colind_reni")
        else:
            radio["colind_reni_activ"] = False
            self.clear_flag("radio_colind_reni")

    def reindeer_lineup_changed(self) -> bool:
        """Punctele 10 si 11: notita citita + calendarul arata 'Out dancing' pe 24."""
        return self.has_flag("notita_10_citita") and self.has_flag("calendar_24_out_dancing")

    def active_reindeer_lineup(self) -> list[str]:
        """Punctele 8, 10, 11: daca pe 24 dec este 'Out dancing', Dancer face schimb cu ultimul."""
        lineup = list(BASE_REINDEER_ORDER)
        if self.reindeer_lineup_changed():
            tired = "Dancer"
            if tired in lineup:
                i = lineup.index(tired)
                lineup[i], lineup[-1] = lineup[-1], lineup[i]
        return lineup

    def verify_reindeer_sequence(self, pressed: list[str]) -> bool:
        """Prima ordine corecta deschide camera Mosului (9); ordinea schimbata deschide cutiile (12)."""
        expected = self.active_reindeer_lineup()
        if pressed == expected:
            self.set_flag("reni_ordine_corecta")
            if self.reindeer_lineup_changed():
                self.set_flag("cutii_12_deschise")
            else:
                self.set_flag("camera_mosului_deschisa")
                self.set_flag("seifuri_deschis")  # asa se cheama flagul in harta cabana.tmx
            return True
        return False

    def press_reindeer(self, name: str) -> str:
        """Punctul 8: un buton de ren apasat. 'gresit' reseteaza butoanele, 'continua' sau 'corect'."""
        panel = self.room_data.setdefault("reni_panou", {"apasate": [], "rezolvat": False})
        pressed = panel.setdefault("apasate", [])
        expected = self.active_reindeer_lineup()
        pressed.append(name)
        if pressed != expected[: len(pressed)]:
            pressed.clear()
            return "gresit"
        if len(pressed) < len(expected):
            return "continua"
        self.verify_reindeer_sequence(list(pressed))
        pressed.clear()
        panel["rezolvat"] = True
        return "corect"

    def verify_books_selection(self, selected_books: list[str], target_books: list[str]) -> bool:
        """Punctul 7 (din indiciul 6): cele 3 carti trase mai in afara."""
        if sorted(selected_books) == sorted(target_books) and len(selected_books) == 3:
            self.set_flag("dulap_carti_deschis")
            self.set_flag("camera_dupa_dulap_deschisa")
            self.set_flag("biblioteca_deschisa")  # asa se cheama flagul in harta cabana.tmx
            return True
        return False

    def inspect_item(self, item_id: str) -> None:
        """Punctul 11: cand se citeste calendarul se vede ca pe 24 Mosul are 'Out dancing'."""
        if item_id == "calendar_mos":
            self.set_flag("calendar_24_out_dancing")

    def to_dict(self) -> dict[str, Any]:
        return {
            "current_room": self.current_room,
            "play_time": self.play_time,
            "flags": sorted(self.flags),
            "inventory": {
                "slots": list(self.inventory.slots),
                "selected_index": self.inventory.selected_index,
            },
            "room_data": self.room_data,
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> GameState:
        inv_data = data.get("inventory", {})
        raw_slots = inv_data.get("slots", [])
        size = max(len(raw_slots), 8) if raw_slots else 8

        state = cls(inventory_size=size)
        state.current_room = data.get("current_room", "cabana")
        state.play_time = float(data.get("play_time", 0.0))
        state.flags = set(data.get("flags", []))

        loaded_rooms = data.get("room_data")
        if isinstance(loaded_rooms, dict) and loaded_rooms:
            state.room_data = dict(loaded_rooms)

        slots: list[str | None] = [
            slot if isinstance(slot, str) else None for slot in raw_slots[:size]
        ]
        if len(slots) < size:
            slots.extend([None] * (size - len(slots)))
        state.inventory.slots = slots

        sel = int(inv_data.get("selected_index", 0))
        state.inventory.selected_index = max(0, min(sel, size - 1))
        return state
