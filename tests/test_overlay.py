from pathlib import Path
import sys
import pygame

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
for p in (str(ROOT), str(SRC)):
    if p not in sys.path:
        sys.path.insert(0, p)

from ui.overlay import InspectOverlay


def main() -> None:
    pygame.init()
    pygame.display.set_mode((800, 600))

    ov = InspectOverlay((800, 600))
    taken: list[bool] = []
    used: list[str] = []

    ov.open_inspect(
        {"id": "sertar_birou", "tip": "pickup", "descriere": "Un sertar vechi."},
        on_take=lambda: taken.append(True),
        on_use=lambda item_id: used.append(item_id),
        selected_item_id="cheie_mica",
    )
    assert ov.is_blocking() is True
    assert ov.title == "sertar_birou"
    ov._handle_take()
    assert taken == [True]
    assert ov.is_blocking() is False

    ov.open_inspect(
        {"id": "sertar_birou", "tip": "inspect", "descriere": "Un sertar vechi."},
        on_use=lambda item_id: used.append(item_id),
        selected_item_id="cheie_mica",
    )
    ov._handle_use()
    assert used == ["cheie_mica"]
    assert ov.is_blocking() is False

    print("OK overlay G2.1")
    pygame.quit()


if __name__ == "__main__":
    main()