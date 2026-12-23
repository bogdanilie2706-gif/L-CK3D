"""Caseta de dialog cu mai multe pagini (cutscene-ul de inceput, mesaje, final). Fiecare pagina poate avea o poza."""
from __future__ import annotations

from collections.abc import Callable
from typing import Any

import pygame

from ui.images import load_ui_image
from ui.widgets import Panel, draw_text_wrapped, load_ui_font

NEXT_KEYS = (pygame.K_e, pygame.K_RETURN, pygame.K_KP_ENTER, pygame.K_SPACE)
IMAGE_SIZE = 110


def _page(p: Any) -> dict[str, str | None]:
    if isinstance(p, dict):
        return {"text": str(p.get("text", "")), "imagine": p.get("imagine")}
    return {"text": str(p), "imagine": None}


class DialogBox:
    def __init__(self, screen_size: tuple[int, int], bottom_margin: int = 24) -> None:
        sw, sh = screen_size
        w = min(sw - 40, 760)
        h = 150
        self.rect = pygame.Rect(0, 0, w, h)
        self.rect.midbottom = (sw // 2, sh - bottom_margin)
        self._panel = Panel(self.rect, radius=10)
        self.font_title = load_ui_font(18, bold=True)
        self.font_body = load_ui_font(18)
        self.font_hint = load_ui_font(13)

        self.active = False
        self.title: str | None = None
        self.pages: list[str] = []
        self._images: list[str | None] = []
        self.index = 0
        self._on_close: Callable[[], None] | None = None

    def is_blocking(self) -> bool:
        return self.active

    def open(self, pages: list[Any] | str, on_close: Callable[[], None] | None = None, title: str | None = None) -> None:
        raw = [pages] if isinstance(pages, (str, dict)) else list(pages)
        norm = [_page(p) for p in raw]
        self.pages = [p["text"] for p in norm]
        self._images = [p["imagine"] for p in norm]
        self.title = title
        self.index = 0
        self._on_close = on_close
        self.active = bool(self.pages)
        if not self.active and on_close:
            on_close()

    def close(self) -> None:
        cb = self._on_close
        self.active = False
        self._on_close = None
        self.pages = []
        self._images = []
        if cb:
            cb()

    def _next(self) -> None:
        if self.index + 1 < len(self.pages):
            self.index += 1
        else:
            self.close()

    def handle_event(self, event: pygame.event.Event) -> bool:
        if not self.active:
            return False
        if event.type == pygame.KEYDOWN:
            if event.key in NEXT_KEYS:
                self._next()
            elif event.key == pygame.K_ESCAPE:
                self.close()  # ESC sare peste tot restul dialogului
            return True
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            self._next()
            return True
        return event.type in (pygame.KEYUP, pygame.MOUSEBUTTONUP, pygame.MOUSEMOTION)

    def update(self, dt: float = 1.0 / 60.0) -> None:
        pass

    def draw(self, surface: pygame.Surface) -> None:
        if not self.active:
            return
        self._panel.draw(surface)
        x, y = self.rect.left + 20, self.rect.top + 14
        image = load_ui_image(self._images[self.index], (IMAGE_SIZE, self.rect.height - 28))
        if image is not None:
            slot = pygame.Rect(self.rect.left + 16, self.rect.top + 14, IMAGE_SIZE, self.rect.height - 28)
            surface.blit(image, image.get_rect(center=slot.center))
            x = self.rect.left + 16 + IMAGE_SIZE + 16
        if self.title:
            surface.blit(self.font_title.render(self.title, True, (245, 225, 165)), (x, y))
            y += 28
        body = pygame.Rect(x, y, self.rect.right - x - 20, self.rect.bottom - y - 26)
        draw_text_wrapped(surface, self.pages[self.index], self.font_body, body, color=(242, 238, 228), line_spacing=3)
        ultima = self.index + 1 >= len(self.pages)
        hint = f"E - {'închide' if ultima else 'continuă'}   ({self.index + 1}/{len(self.pages)})"
        surf = self.font_hint.render(hint, True, (170, 160, 140))
        surface.blit(surf, surf.get_rect(bottomright=(self.rect.right - 14, self.rect.bottom - 8)))
