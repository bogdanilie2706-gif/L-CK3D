"""Poze pentru panourile de UI (dialog, puzzle-uri). Se pun in assets/ui/images/."""
from __future__ import annotations

from pathlib import Path

import pygame

import settings as cfg

_cache: dict[tuple[str, tuple[int, int] | None], pygame.Surface | None] = {}


def images_dirs() -> list[Path]:
    ui = Path(cfg.UI_DIR)
    return [ui / "images", ui, ui / "icons"]


def load_ui_image(name: str | None, box: tuple[int, int] | None = None) -> pygame.Surface | None:
    """Imaginea 'name', micsorata ca sa incapa in box (w, h) cu proportiile pastrate.
    Intoarce None daca nu exista fisierul, ca panoul sa arate bine si fara poza."""
    if not name:
        return None
    key = (name, box)
    if key in _cache:
        return _cache[key]
    result = None
    for base in images_dirs():
        path = base / name
        if path.is_file():
            try:
                img = pygame.image.load(str(path))
                if pygame.display.get_surface() is not None:
                    img = img.convert_alpha()
                if box:
                    w, h = img.get_size()
                    scale = min(box[0] / w, box[1] / h)
                    img = pygame.transform.smoothscale(img, (max(1, int(w * scale)), max(1, int(h * scale))))
                result = img
                break
            except pygame.error:
                pass
    _cache[key] = result
    return result
