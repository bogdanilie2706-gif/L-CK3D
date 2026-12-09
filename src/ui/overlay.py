from __future__ import annotations

from collections.abc import Callable
import json
from pathlib import Path
from typing import Any
import pygame

import settings as cfg
from logic.items import load_items
from ui.widgets import Button, Panel, draw_text_wrapped, load_ui_font


def _get_dialog_json_path() -> Path:
    if hasattr(cfg, "DIALOG_FILE"):
        return Path(cfg.DIALOG_FILE)
    if hasattr(cfg, "DATA_DIR"):
        return Path(cfg.DATA_DIR) / "dialog.json"
    return Path(__file__).resolve().parents[2] / "data" / "dialog.json"


def _load_dialog_data() -> dict[str, Any]:
    path = _get_dialog_json_path()
    if not path.exists():
        return {}
    with path.open("r", encoding="utf-8") as f:
        data = json.load(f)
    return data if isinstance(data, dict) else {}


def _get_images_dirs() -> list[Path]:
    dirs: list[Path] = []
    if hasattr(cfg, "UI_DIR"):
        ui_dir = Path(cfg.UI_DIR)
        dirs.append(ui_dir)
        dirs.append(ui_dir / "icons")
    if hasattr(cfg, "SPRITES_DIR"):
        dirs.append(Path(cfg.SPRITES_DIR))
    if not dirs:
        root = Path(__file__).resolve().parents[2]
        dirs.extend([root / "assets" / "ui", root / "assets" / "ui" / "icons", root / "assets" / "sprites"])
    return dirs


class InspectOverlay:
    def __init__(
        self,
        screen_size: tuple[int, int],
        width: int = 600,
        height: int = 360,
    ) -> None:
        self.screen_size = screen_size
        sw, sh = screen_size
        w = min(width, sw - 32)
        h = min(height, sh - 32)
        self.panel_rect = pygame.Rect((sw - w) // 2, (sh - h) // 2, w, h)
        self._panel = Panel(self.panel_rect, radius=12)

        self.font_title = load_ui_font(24, bold=True)
        self.font_body = load_ui_font(18, bold=False)
        self.font_btn = load_ui_font(18, bold=True)

        self.active: bool = False
        self.title: str = ""
        self.description: str = ""
        self.image: pygame.Surface | None = None
        self._on_take: Callable[[], None] | None = None
        self._on_use: Callable[[str], None] | None = None
        self._selected_item_id: str | None = None
        self._buttons: list[Button] = []

        img_size = min(190, w // 3, h - 110)
        self.image_rect = pygame.Rect(
            self.panel_rect.left + 24,
            self.panel_rect.top + 32,
            img_size,
            img_size,
        )
        self.text_rect = pygame.Rect(
            self.image_rect.right + 24,
            self.panel_rect.top + 74,
            self.panel_rect.right - (self.image_rect.right + 24) - 24,
            h - 148,
        )

    def is_blocking(self) -> bool:
        return self.active

    def close(self) -> None:
        self.active = False
        self._on_take = None
        self._on_use = None
        self._selected_item_id = None
        self._buttons = []

    def _resolve_image(self, obj_data: dict[str, Any], dialog_entry: dict[str, Any] | None) -> pygame.Surface:
        img_name: str | None = None
        if isinstance(dialog_entry, dict) and isinstance(dialog_entry.get("imagine"), str):
            img_name = dialog_entry["imagine"]
        elif isinstance(obj_data.get("imagine"), str):
            img_name = obj_data["imagine"]

        if img_name:
            for base in _get_images_dirs():
                candidate = base / img_name
                if candidate.exists():
                    try:
                        loaded = pygame.image.load(str(candidate))
                        if pygame.display.get_surface() is not None:
                            loaded = loaded.convert_alpha()
                        return pygame.transform.scale(loaded, self.image_rect.size)
                    except pygame.error:
                        pass

        # Fallback: iconita itemului daca exista in obj_data["item"]
        item_id = obj_data.get("item")
        if isinstance(item_id, str):
            items = load_items()
            if item_id in items:
                return pygame.transform.scale(items[item_id].icon, self.image_rect.size)

        # Fallback final: panou placeholder
        surf = pygame.Surface(self.image_rect.size, pygame.SRCALPHA)
        surf.fill((38, 36, 48, 255))
        pygame.draw.rect(surf, (130, 120, 145, 255), surf.get_rect(), width=2, border_radius=8)
        q = self.font_title.render("?", True, (215, 190, 120))
        surf.blit(q, q.get_rect(center=surf.get_rect().center))
        return surf

    def _resolve_title_and_text(
        self,
        obj_data: dict[str, Any],
        dialog_entry: dict[str, Any] | None,
    ) -> tuple[str, str]:
        text_key = obj_data.get("text")
        if isinstance(dialog_entry, dict):
            title = str(dialog_entry.get("titlu") or obj_data.get("titlu") or obj_data.get("id") or "Obiect")
            pages = dialog_entry.get("pagini")
            if isinstance(pages, list) and pages:
                body = "\n\n".join(str(p) for p in pages)
            elif isinstance(dialog_entry.get("text"), str):
                body = dialog_entry["text"]
            else:
                body = f"[lipsă: {text_key}]" if text_key else ""
            return title, body

        title = str(obj_data.get("titlu") or obj_data.get("id") or "Obiect")
        if isinstance(obj_data.get("descriere"), str):
            body = obj_data["descriere"]
        elif isinstance(text_key, str) and text_key:
            body = f"[lipsă: {text_key}]"
        else:
            body = ""
        return title, body

    def _build_buttons(self, show_take: bool, use_label: str | None) -> None:
        btn_h = 38
        gap = 12
        y = self.panel_rect.bottom - btn_h - 20

        specs: list[tuple[str, Callable[[], None]]] = []
        if show_take and self._on_take is not None:
            specs.append(("Ia", self._handle_take))
        if use_label and self._on_use is not None:
            specs.append((f"Folosește: {use_label}", self._handle_use))
        specs.append(("Închide", self.close))

        widths = [max(100, self.font_btn.size(lbl)[0] + 28) for lbl, _ in specs]
        total_w = sum(widths) + gap * (len(specs) - 1)
        cur_x = self.panel_rect.centerx - total_w // 2

        self._buttons = []
        for (lbl, cb), bw in zip(specs, widths):
            rect = pygame.Rect(cur_x, y, bw, btn_h)
            self._buttons.append(Button(rect, lbl, on_click=cb, font=self.font_btn))
            cur_x += bw + gap

    def _handle_take(self) -> None:
        cb = self._on_take
        self.close()
        if cb:
            cb()

    def _handle_use(self) -> None:
        cb = self._on_use
        item_id = self._selected_item_id
        self.close()
        if cb and item_id:
            cb(item_id)

    def open_inspect(
        self,
        obj_data: dict[str, Any],
        on_take: Callable[[], None] | None = None,
        on_use: Callable[[str], None] | None = None,
        selected_item_id: str | None = None,
    ) -> None:
        dialog_data = load_dialog_data()
        text_key = obj_data.get("text")
        dialog_entry = dialog_data.get(text_key) if isinstance(text_key, str) else None

        self.title, self.description = self._resolve_title_and_text(obj_data, dialog_entry)
        self.image = self._resolve_image(obj_data, dialog_entry)
        self._on_take = on_take
        self._on_use = on_use
        self._selected_item_id = selected_item_id

        show_take = on_take is not None or obj_data.get("tip") == "pickup"
        use_label: str | None = None
        if on_use is not None and selected_item_id:
            items = load_items()
            use_label = items[selected_item_id].nume if selected_item_id in items else selected_item_id

        self._build_buttons(show_take=show_take, use_label=use_label)
        self.active = True

    def handle_event(self, event: pygame.event.Event) -> bool:
        if not self.active:
            return False

        if event.type == pygame.KEYDOWN and event.key in (pygame.K_ESCAPE, pygame.K_e):
            self.close()
            return True

        for btn in self._buttons:
            if btn.handle_event(event):
                return True

        return event.type in (
            pygame.KEYDOWN,
            pygame.KEYUP,
            pygame.MOUSEBUTTONDOWN,
            pygame.MOUSEBUTTONUP,
            pygame.MOUSEMOTION,
        )

    def update(self, dt: float = 1.0 / 60.0) -> None:
        if not self.active:
            return
        for btn in self._buttons:
            btn.update(dt)

    def draw(self, surface: pygame.Surface) -> None:
        if not self.active:
            return

        w, h = surface.get_size()
        dim = pygame.Surface((w, h), pygame.SRCALPHA)
        dim.fill((0, 0, 0, 150))
        surface.blit(dim, (0, 0))

        self._panel.draw(surface)

        if self.image is not None:
            surface.blit(self.image, self.image_rect.topleft)

        title_x = self.text_rect.left
        title_y = self.panel_rect.top + 28
        title_surf = self.font_title.render(self.title, True, (245, 225, 165))
        surface.blit(title_surf, (title_x, title_y))

        draw_text_wrapped(
            surface,
            self.description,
            self.font_body,
            self.text_rect,
            color=(242, 238, 228),
            line_spacing=4,
        )

        for btn in self._buttons:
            btn.draw(surface)


class InspectOverlay:
    def __init__(
        self,
        screen_size: tuple[int, int],
        width: int = 600,
        height: int = 360,
    ) -> None:
        self.screen_size = screen_size
        sw, sh = screen_size
        w = min(width, sw - 32)
        h = min(height, sh - 32)
        self.panel_rect = pygame.Rect((sw - w) // 2, (sh - h) // 2, w, h)
        self._panel = Panel(self.panel_rect, radius=12)

        self.font_title = load_ui_font(24, bold=True)
        self.font_body = load_ui_font(18, bold=False)
        self.font_btn = load_ui_font(18, bold=True)

        self.active: bool = False
        self.title: str = ""
        self.description: str = ""
        self.image: pygame.Surface | None = None
        self._on_take: Callable[[], None] | None = None
        self._on_use: Callable[[str], None] | None = None
        self._selected_item_id: str | None = None
        self._buttons: list[Button] = []

        img_size = min(190, w // 3, h - 110)
        self.image_rect = pygame.Rect(
            self.panel_rect.left + 24,
            self.panel_rect.top + 32,
            img_size,
            img_size,
        )
        self.text_rect = pygame.Rect(
            self.image_rect.right + 24,
            self.panel_rect.top + 74,
            self.panel_rect.right - (self.image_rect.right + 24) - 24,
            h - 148,
        )

    def is_blocking(self) -> bool:
        return self.active

    def close(self) -> None:
        self.active = False
        self._on_take = None
        self._on_use = None
        self._selected_item_id = None
        self._buttons = []

    def _resolve_image(self, obj_data: dict[str, Any], dialog_entry: dict[str, Any] | None) -> pygame.Surface:
        img_name: str | None = None
        if isinstance(dialog_entry, dict) and isinstance(dialog_entry.get("imagine"), str):
            img_name = dialog_entry["imagine"]
        elif isinstance(obj_data.get("imagine"), str):
            img_name = obj_data["imagine"]

        if img_name:
            for base in _get_images_dirs():
                candidate = base / img_name
                if candidate.exists():
                    try:
                        loaded = pygame.image.load(str(candidate))
                        if pygame.display.get_surface() is not None:
                            loaded = loaded.convert_alpha()
                        return pygame.transform.scale(loaded, self.image_rect.size)
                    except pygame.error:
                        pass

        # Fallback: iconita itemului daca exista in obj_data["item"]
        item_id = obj_data.get("item")
        if isinstance(item_id, str):
            items = load_items()
            if item_id in items:
                return pygame.transform.scale(items[item_id].icon, self.image_rect.size)

        # Fallback final: panou placeholder
        surf = pygame.Surface(self.image_rect.size, pygame.SRCALPHA)
        surf.fill((38, 36, 48, 255))
        pygame.draw.rect(surf, (130, 120, 145, 255), surf.get_rect(), width=2, border_radius=8)
        q = self.font_title.render("?", True, (215, 190, 120))
        surf.blit(q, q.get_rect(center=surf.get_rect().center))
        return surf

    def _resolve_title_and_text(
        self,
        obj_data: dict[str, Any],
        dialog_entry: dict[str, Any] | None,
    ) -> tuple[str, str]:
        text_key = obj_data.get("text")
        if isinstance(dialog_entry, dict):
            title = str(dialog_entry.get("titlu") or obj_data.get("titlu") or obj_data.get("id") or "Obiect")
            pages = dialog_entry.get("pagini")
            if isinstance(pages, list) and pages:
                body = "\n\n".join(str(p) for p in pages)
            elif isinstance(dialog_entry.get("text"), str):
                body = dialog_entry["text"]
            else:
                body = f"[lipsă: {text_key}]" if text_key else ""
            return title, body

        title = str(obj_data.get("titlu") or obj_data.get("id") or "Obiect")
        if isinstance(obj_data.get("descriere"), str):
            body = obj_data["descriere"]
        elif isinstance(text_key, str) and text_key:
            body = f"[lipsă: {text_key}]"
        else:
            body = ""
        return title, body

    def _build_buttons(self, show_take: bool, use_label: str | None) -> None:
        btn_h = 38
        gap = 12
        y = self.panel_rect.bottom - btn_h - 20

        specs: list[tuple[str, Callable[[], None]]] = []
        if show_take and self._on_take is not None:
            specs.append(("Ia", self._handle_take))
        if use_label and self._on_use is not None:
            specs.append((f"Folosește: {use_label}", self._handle_use))
        specs.append(("Închide", self.close))

        widths = [max(100, self.font_btn.size(lbl)[0] + 28) for lbl, _ in specs]
        total_w = sum(widths) + gap * (len(specs) - 1)
        cur_x = self.panel_rect.centerx - total_w // 2

        self._buttons = []
        for (lbl, cb), bw in zip(specs, widths):
            rect = pygame.Rect(cur_x, y, bw, btn_h)
            self._buttons.append(Button(rect, lbl, on_click=cb, font=self.font_btn))
            cur_x += bw + gap

    def _handle_take(self) -> None:
        cb = self._on_take
        self.close()
        if cb:
            cb()

    def _handle_use(self) -> None:
        cb = self._on_use
        item_id = self._selected_item_id
        self.close()
        if cb and item_id:
            cb(item_id)

    def open_inspect(
        self,
        obj_data: dict[str, Any],
        on_take: Callable[[], None] | None = None,
        on_use: Callable[[str], None] | None = None,
        selected_item_id: str | None = None,
    ) -> None:
        dialog_data =_load_dialog_data()
        text_key = obj_data.get("text")
        dialog_entry = dialog_data.get(text_key) if isinstance(text_key, str) else None

        self.title, self.description = self._resolve_title_and_text(obj_data, dialog_entry)
        self.image = self._resolve_image(obj_data, dialog_entry)
        self._on_take = on_take
        self._on_use = on_use
        self._selected_item_id = selected_item_id

        show_take = on_take is not None or obj_data.get("tip") == "pickup"
        use_label: str | None = None
        if on_use is not None and selected_item_id:
            items = load_items()
            use_label = items[selected_item_id].nume if selected_item_id in items else selected_item_id

        self._build_buttons(show_take=show_take, use_label=use_label)
        self.active = True

    def handle_event(self, event: pygame.event.Event) -> bool:
        if not self.active:
            return False

        if event.type == pygame.KEYDOWN and event.key in (pygame.K_ESCAPE, pygame.K_e):
            self.close()
            return True

        for btn in self._buttons:
            if btn.handle_event(event):
                return True

        return event.type in (
            pygame.KEYDOWN,
            pygame.KEYUP,
            pygame.MOUSEBUTTONDOWN,
            pygame.MOUSEBUTTONUP,
            pygame.MOUSEMOTION,
        )

    def update(self, dt: float = 1.0 / 60.0) -> None:
        if not self.active:
            return
        for btn in self._buttons:
            btn.update(dt)

    def draw(self, surface: pygame.Surface) -> None:
        if not self.active:
            return

        w, h = surface.get_size()
        dim = pygame.Surface((w, h), pygame.SRCALPHA)
        dim.fill((0, 0, 0, 150))
        surface.blit(dim, (0, 0))

        self._panel.draw(surface)

        if self.image is not None:
            surface.blit(self.image, self.image_rect.topleft)

        title_x = self.text_rect.left
        title_y = self.panel_rect.top + 28
        title_surf = self.font_title.render(self.title, True, (245, 225, 165))
        surface.blit(title_surf, (title_x, title_y))

        draw_text_wrapped(
            surface,
            self.description,
            self.font_body,
            self.text_rect,
            color=(242, 238, 228),
            line_spacing=4,
        )

        for btn in self._buttons:
            btn.draw(surface)