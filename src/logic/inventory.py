from __future__ import annotations


class Inventory:
    def __init__(self, size: int = 8) -> None:
        if size <= 0:
            raise ValueError("Dimensiunea inventarului trebuie sa fie > 0")
        self.slots: list[str | None] = [None] * size
        self.selected_index: int = 0
        self.version: int = 0

    def _bump(self) -> None:
        self.version += 1

    def add(self, item_id: str) -> bool:
        for idx, slot in enumerate(self.slots):
            if slot is None:
                self.slots[idx] = item_id
                self._bump()
                return True
        return False

    def remove(self, item_id: str) -> bool:
        for idx, slot in enumerate(self.slots):
            if slot == item_id:
                self.slots[idx] = None
                self._bump()
                return True
        return False

    def has(self, item_id: str) -> bool:
        return item_id in self.slots

    def is_full(self) -> bool:
        return all(slot is not None for slot in self.slots)

    def select(self, index: int) -> None:
        if 0 <= index < len(self.slots) and self.selected_index != index:
            self.selected_index = index
            self._bump()

    def selected(self) -> str | None:
        return self.slots[self.selected_index]

    def swap(self, index_a: int, index_b: int) -> bool:
        n = len(self.slots)
        if not (0 <= index_a < n and 0 <= index_b < n):
            return False
        if index_a == index_b:
            return True
        self.slots[index_a], self.slots[index_b] = self.slots[index_b], self.slots[index_a]
        self._bump()
        return True

    def replace(self, index: int, new_item_id: str | None) -> bool:
        if not (0 <= index < len(self.slots)):
            return False
        self.slots[index] = new_item_id
        self._bump()
        return True