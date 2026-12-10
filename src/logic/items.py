from __future__ import annotations

from dataclasses import dataclass, field
import json
from pathlib import Path
import pygame

import settings as cfg


def _get_icons_dir() -> Path:
    if hasattr(cfg, "ICONS_DIR"):
        return Path(cfg.ICONS_DIR)
    if hasattr(cfg, "UI_DIR"):
        return Path(cfg.UI_DIR) / "icons"
    return Path(__file__).resolve().parents[2] / "assets" / "ui" / "icons"


def _get_items_json_path() -> Path:
    if hasattr(cfg, "ITEMS_FILE"):
        return Path(cfg.ITEMS_FILE)
    if hasattr(cfg, "DATA_DIR"):
        return Path(cfg.DATA_DIR) / "items.json"
    return Path(__file__).resolve().parents[2] / "data" / "items.json"


def _make_placeholder_icon(item_id: str, nume: str, size: int = 32) -> pygame.Surface:
    surf = pygame.Surface((size, size), pygame.SRCALPHA)
    hue_seed = sum(ord(ch) for ch in item_id)
    color = (
        70 + (hue_seed * 37) % 150,
        70 + (hue_seed * 61) % 150,
        70 + (hue_seed * 97) % 150,
        255,
    )
    pygame.draw.rect(surf, color, surf.get_rect(), border_radius=6)
    pygame.draw.rect(surf, (240, 240, 240, 255), surf.get_rect(), width=2, border_radius=6)

    letter = (nume.strip()[:1] or item_id[:1] or "?").upper()
    font = pygame.font.SysFont(None, int(size * 0.65))
    text_surf = font.render(letter, True, (20, 20, 20))
    text_rect = text_surf.get_rect(center=surf.get_rect().center)
    surf.blit(text_surf, text_rect)
    return surf


@dataclass
class Item:
    id: str
    nume: str
    descriere: str = ""
    icon_file: str | None = None
    _cached_icon: pygame.Surface | None = field(default=None, repr=False, compare=False)

    @property
    def icon(self) -> pygame.Surface:
        if self._cached_icon is not None:
            return self._cached_icon

        if self.icon_file:
            icon_path = _get_icons_dir() / self.icon_file
            if icon_path.exists():
                try:
                    loaded = pygame.image.load(str(icon_path))
                    if pygame.display.get_surface() is not None:
                        loaded = loaded.convert_alpha()
                    self._cached_icon = loaded
                    return self._cached_icon
                except pygame.error:
                    pass

        self._cached_icon = _make_placeholder_icon(self.id, self.nume)
        return self._cached_icon


_ITEMS_CACHE: dict[str, Item] | None = None
_RECIPES_CACHE: dict[frozenset[str], str] | None = None


def _load_raw_data(path: Path | None = None) -> tuple[dict[str, Item], dict[frozenset[str], str]]:
    target = path or _get_items_json_path()
    with target.open("r", encoding="utf-8") as f:
        raw = json.load(f)

    raw_items = raw.get("items", {})
    items: dict[str, Item] = {}
    for item_id, data in raw_items.items():
        items[item_id] = Item(
            id=item_id,
            nume=data.get("nume", item_id),
            descriere=data.get("descriere", ""),
            icon_file=data.get("icon"),
        )

    recipes: dict[frozenset[str], str] = {}
    for idx, entry in enumerate(raw.get("retete", [])):
        ingredients = entry.get("din", [])
        result = entry.get("rezulta")

        if len(ingredients) != 2:
            raise ValueError(f"Reteta #{idx} trebuie sa aiba exact 2 ingrediente, are: {ingredients}")

        for ing in ingredients:
            if ing not in items:
                raise ValueError(f"Reteta foloseste itemul necunoscut '{ing}'")

        if not result or result not in items:
            raise ValueError(f"Reteta foloseste rezultatul necunoscut '{result}'")

        recipes[frozenset(ingredients)] = result

    return items, recipes


def load_items(force_reload: bool = False) -> dict[str, Item]:
    global _ITEMS_CACHE, _RECIPES_CACHE
    if force_reload or _ITEMS_CACHE is None or _RECIPES_CACHE is None:
        _ITEMS_CACHE, _RECIPES_CACHE = _load_raw_data()
    return _ITEMS_CACHE


def find_recipe(item_a: str | None, item_b: str | None) -> str | None:
    if not item_a or not item_b or item_a == item_b:
        return None
    load_items()
    assert _RECIPES_CACHE is not None
    return _RECIPES_CACHE.get(frozenset((item_a, item_b)))