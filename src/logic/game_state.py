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
