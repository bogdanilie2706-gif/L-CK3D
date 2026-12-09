from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
for p in (str(ROOT), str(SRC)):
    if p not in sys.path:
        sys.path.insert(0, p)

from logic.inventory import Inventory
from logic.items import find_recipe, load_items


def test_items_and_recipe() -> None:
    items = load_items(force_reload=True)
    assert "cheie_mica" in items
    assert "lanterna" in items
    assert find_recipe("lanterna_goala", "baterie") == "lanterna"
    assert find_recipe("baterie", "lanterna_goala") == "lanterna"
    assert find_recipe("cheie_mica", "baterie") is None


def test_inventory_operations() -> None:
    inv = Inventory(size=3)
    assert inv.add("cheie_mica") is True
    assert inv.add("baterie") is True
    assert inv.add("surubelnita") is True
    assert inv.is_full() is True
    assert inv.add("bilet_cod") is False

    assert inv.has("baterie") is True
    assert inv.remove("baterie") is True
    assert inv.has("baterie") is False
    assert inv.remove("inexistent") is False

    inv.swap(0, 2)
    assert inv.slots[0] == "surubelnita"
    assert inv.slots[2] == "cheie_mica"

    inv.replace(0, "lanterna")
    assert inv.slots[0] == "lanterna"


if __name__ == "__main__":
    test_items_and_recipe()
    test_inventory_operations()
    print("OK: test_inventory.py")