from pathlib import Path
import sys
import pygame

ROOT = Path(__file__).resolve().parent
SRC = ROOT / "src"
for p in (str(ROOT), str(SRC)):
    if p not in sys.path:
        sys.path.insert(0, p)

from logic.inventory import Inventory
from logic.items import load_items
from ui.hud import Hotbar


def main() -> None:
    pygame.init()
    screen = pygame.display.set_mode((800, 600))
    pygame.display.set_caption("Test Hotbar - G1.3")
    clock = pygame.time.Clock()

    load_items()
    inv = Inventory(size=8)
    inv.add("cheie_mica")
    inv.add("baterie")
    inv.add("lanterna_goala")
    inv.add("bilet_cod")
    inv.add("surubelnita")

    hud = Hotbar((800, 600), inv)

    running = True
    while running:
        dt = min(clock.tick(60) / 1000.0, 0.05)
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                running = False
            else:
                hud.handle_event(event)

        hud.update(dt)
        screen.fill((30, 34, 44))
        hud.draw(screen)
        pygame.display.flip()

    pygame.quit()


if __name__ == "__main__":
    main()