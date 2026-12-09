from __future__ import annotations

import pygame

from logic.inventory import Inventory
from logic.items import find_recipe, load_items
from ui.widgets import Panel, load_ui_font


class Hotbar:
    def __init__(
        self,
        screen_size: tuple[int, int],
        inventory: Inventory,
        slot_size: int = 44,
        gap: int = 8,
        margin_bottom: int = 16,
    ) -> None:
        self.screen_size = screen_size
        self.inventory = inventory
        self.slot_size = slot_size
        self.gap = gap
        self.margin_bottom = margin_bottom

        self.font_key = load_ui_font(13, bold=True)
        self.font_tooltip = load_ui_font(18, bold=True)
        self.font_toast = load_ui_font(17, bold=True)

        count = len(inventory.slots)
        pad = 10
        total_w = count * slot_size + (count - 1) * gap + pad * 2
        total_h = slot_size + pad * 2

        w, h = screen_size
        self.panel_rect = pygame.Rect(
            (w - total_w) // 2,
            h - margin_bottom - total_h,
            total_w,
            total_h,
        )
        self._panel = Panel(self.panel_rect, radius=10)

        self.slot_rects: list[pygame.Rect] = []
        start_x = self.panel_rect.left + pad
        slot_y = self.panel_rect.top + pad
        for i in range(count):
            sx = start_x + i * (slot_size + gap)
            self.slot_rects.append(pygame.Rect(sx, slot_y, slot_size, slot_size))

        self._hover_index: int | None = None
        self._cached_version: int = -1
        self._cached_selected: int = -1
        self._cached_bar_surf: pygame.Surface | None = None
        self._scaled_icons: dict[str, pygame.Surface] = {}

        # Drag & drop
        self._drag_source: int | None = None
        self._drag_item_id: str | None = None
        self._drag_pos: tuple[int, int] = (0, 0)
        self._drag_started: bool = False

        # Mod combinare de la tastatura: C -> 1..8 -> Enter
        self.combine_mode: bool = False
        self.combine_first_idx: int | None = None
        self.combine_second_idx: int | None = None

        # Toast
        self._toast_text: str | None = None
        self._toast_timer: float = 0.0
        self._toast_duration: float = 2.0

    def is_blocking(self) -> bool:
        return self._drag_started or self.combine_mode

    def toast(self, text: str, duration: float = 2.0) -> None:
        self._toast_text = text
        self._toast_duration = max(0.5, duration)
        self._toast_timer = self._toast_duration

    def _get_item_name(self, item_id: str) -> str:
        items = load_items()
        if item_id in items:
            return items[item_id].nume
        return item_id

    def _get_scaled_icon(self, item_id: str) -> pygame.Surface:
        if item_id in self._scaled_icons:
            return self._scaled_icons[item_id]
        items = load_items()
        item = items.get(item_id)
        inner = max(16, self.slot_size - 10)
        if item is not None:
            raw = item.icon
            scaled = pygame.transform.scale(raw, (inner, inner))
        else:
            scaled = pygame.Surface((inner, inner), pygame.SRCALPHA)
            scaled.fill((140, 140, 150, 255))
        self._scaled_icons[item_id] = scaled
        return scaled

    def _try_combine_slots(self, src_idx: int, dst_idx: int) -> bool:
        if src_idx == dst_idx:
            return False
        item_a = self.inventory.slots[src_idx]
        item_b = self.inventory.slots[dst_idx]
        if not item_a:
            return False

        # Slot tinta gol -> mutare simpla
        if not item_b:
            self.inventory.swap(src_idx, dst_idx)
            self.inventory.select(dst_idx)
            return True

        result_id = find_recipe(item_a, item_b)
        if result_id:
            # Scoatem primul item si punem rezultatul in slotul tinta
            self.inventory.replace(src_idx, None)
            self.inventory.replace(dst_idx, result_id)
            self.inventory.select(dst_idx)
            self.toast(f"Ai obținut: {self._get_item_name(result_id)}")
            return True

        self.toast("Nu se potrivesc")
        return False

    def _cancel_combine_mode(self) -> None:
        self.combine_mode = False
        self.combine_first_idx = None
        self.combine_second_idx = None

    def _rebuild_cache(self) -> pygame.Surface:
        w, h = self.screen_size
        surf = pygame.Surface((w, h), pygame.SRCALPHA)
        self._panel.draw(surf)

        for i, rect in enumerate(self.slot_rects):
            is_selected = i == self.inventory.selected_index
            slot_bg = (58, 52, 42, 235) if is_selected else (34, 32, 42, 215)
            border_col = (245, 200, 75, 255) if is_selected else (115, 110, 128, 220)
            border_w = 3 if is_selected else 2

            pygame.draw.rect(surf, slot_bg, rect, border_radius=6)

            item_id = self.inventory.slots[i]
            if item_id and not (self._drag_started and self._drag_source == i):
                icon = self._get_scaled_icon(item_id)
                surf.blit(icon, icon.get_rect(center=rect.center))

            pygame.draw.rect(surf, border_col, rect, width=border_w, border_radius=6)

            key_label = self.font_key.render(str(i + 1), True, (210, 205, 195))
            surf.blit(key_label, (rect.left + 4, rect.top + 2))

        self._cached_version = self.inventory.version
        self._cached_selected = self.inventory.selected_index
        self._cached_bar_surf = surf
        return surf

    def handle_event(self, event: pygame.event.Event) -> bool:
        number_keys = [
            pygame.K_1,
            pygame.K_2,
            pygame.K_3,
            pygame.K_4,
            pygame.K_5,
            pygame.K_6,
            pygame.K_7,
            pygame.K_8,
        ]

        if event.type == pygame.MOUSEMOTION:
            self._drag_pos = event.pos
            if self._drag_source is not None and not self._drag_started:
                self._drag_started = True
                self._cached_bar_surf = None

            found: int | None = None
            for i, rect in enumerate(self.slot_rects):
                if rect.collidepoint(event.pos):
                    found = i
                    break
            self._hover_index = found
            return self._drag_started

        if event.type == pygame.KEYDOWN:
            if self.combine_mode:
                if event.key in (pygame.K_ESCAPE, pygame.K_c):
                    self._cancel_combine_mode()
                    return True
                if event.key in number_keys:
                    idx = number_keys.index(event.key)
                    if idx < len(self.inventory.slots) and idx != self.combine_first_idx:
                        self.combine_second_idx = idx
                        self.inventory.select(idx)
                    return True
                if event.key in (pygame.K_RETURN, pygame.K_KP_ENTER):
                    if self.combine_first_idx is not None and self.combine_second_idx is not None:
                        self._try_combine_slots(self.combine_first_idx, self.combine_second_idx)
                    self._cancel_combine_mode()
                    return True
                return True

            if event.key == pygame.K_c:
                sel = self.inventory.selected_index
                if 0 <= sel < len(self.inventory.slots) and self.inventory.slots[sel]:
                    self.combine_mode = True
                    self.combine_first_idx = sel
                    self.combine_second_idx = None
                    self.toast("Alege al 2-lea slot (1-8) și apasă Enter")
                    return True

            if event.key in number_keys:
                idx = number_keys.index(event.key)
                if idx < len(self.inventory.slots):
                    self.inventory.select(idx)
                    return True

        if event.type == pygame.MOUSEWHEEL:
            if self.combine_mode:
                return True
            count = len(self.inventory.slots)
            if count > 0 and event.y != 0:
                step = -1 if event.y > 0 else 1
                new_idx = (self.inventory.selected_index + step) % count
                self.inventory.select(new_idx)
                return True

        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            for i, rect in enumerate(self.slot_rects):
                if rect.collidepoint(event.pos):
                    if self.combine_mode and self.combine_first_idx is not None:
                        if i != self.combine_first_idx:
                            self._try_combine_slots(self.combine_first_idx, i)
                        self._cancel_combine_mode()
                        return True

                    self.inventory.select(i)
                    item_id = self.inventory.slots[i]
                    if item_id:
                        self._drag_source = i
                        self._drag_item_id = item_id
                        self._drag_pos = event.pos
                        self._drag_started = False
                    return True

            if self.panel_rect.collidepoint(event.pos):
                return True

        if event.type == pygame.MOUSEBUTTONUP and event.button == 1:
            if self._drag_source is not None:
                src = self._drag_source
                was_drag = self._drag_started
                self._drag_source = None
                self._drag_item_id = None
                self._drag_started = False
                self._cached_bar_surf = None

                if was_drag:
                    for i, rect in enumerate(self.slot_rects):
                        if rect.collidepoint(event.pos):
                            self._try_combine_slots(src, i)
                            return True
                    return True

        return False

    def update(self, dt: float = 1.0 / 60.0) -> None:
        if self._toast_text is not None and self._toast_timer > 0.0:
            self._toast_timer = max(0.0, self._toast_timer - dt)
            if self._toast_timer == 0.0:
                self._toast_text = None

    def draw(self, surface: pygame.Surface) -> None:
        if (
            self._cached_bar_surf is None
            or self._cached_version != self.inventory.version
            or self._cached_selected != self.inventory.selected_index
        ):
            self._rebuild_cache()

        assert self._cached_bar_surf is not None
        surface.blit(self._cached_bar_surf, (0, 0))

        # Evidentiere pentru modul combinare (C)
        if self.combine_mode:
            if self.combine_first_idx is not None and 0 <= self.combine_first_idx < len(self.slot_rects):
                pygame.draw.rect(
                    surface,
                    (110, 215, 255),
                    self.slot_rects[self.combine_first_idx],
                    width=3,
                    border_radius=6,
                )
            if self.combine_second_idx is not None and 0 <= self.combine_second_idx < len(self.slot_rects):
                pygame.draw.rect(
                    surface,
                    (130, 245, 150),
                    self.slot_rects[self.combine_second_idx],
                    width=3,
                    border_radius=6,
                )

        # Iconita semi-transparenta urmarind cursorul la drag & drop
        if self._drag_started and self._drag_item_id:
            ghost = self._get_scaled_icon(self._drag_item_id).copy()
            ghost.set_alpha(185)
            surface.blit(ghost, ghost.get_rect(center=self._drag_pos))

        # Tooltip pentru slotul aflat sub cursor (cand nu tragem)
        if (
            not self._drag_started
            and self._hover_index is not None
            and 0 <= self._hover_index < len(self.inventory.slots)
        ):
            item_id = self.inventory.slots[self._hover_index]
            if item_id:
                title = self._get_item_name(item_id)
                text_surf = self.font_tooltip.render(title, True, (250, 245, 232))
                pad_x, pad_y = 10, 5
                box = pygame.Rect(
                    0,
                    0,
                    text_surf.get_width() + pad_x * 2,
                    text_surf.get_height() + pad_y * 2,
                )
                target_rect = self.slot_rects[self._hover_index]
                box.midbottom = (target_rect.centerx, self.panel_rect.top - 8)

                sw, sh = surface.get_size()
                box.left = max(8, min(box.left, sw - box.width - 8))
                box.top = max(8, min(box.top, sh - box.height - 8))

                pygame.draw.rect(surface, (24, 22, 30, 235), box, border_radius=6)
                pygame.draw.rect(surface, (210, 175, 95, 255), box, width=2, border_radius=6)
                surface.blit(text_surf, text_surf.get_rect(center=box.center))

        # Toast deasupra hotbar-ului
        if self._toast_text and self._toast_timer > 0.0:
            alpha = int(255 * min(1.0, self._toast_timer / 0.4))
            toast_surf = self.font_toast.render(self._toast_text, True, (255, 240, 190))
            pad_x, pad_y = 14, 7
            box = pygame.Rect(
                0,
                0,
                toast_surf.get_width() + pad_x * 2,
                toast_surf.get_height() + pad_y * 2,
            )
            box.midbottom = (surface.get_width() // 2, self.panel_rect.top - 36)

            toast_box = pygame.Surface(box.size, pygame.SRCALPHA)
            pygame.draw.rect(toast_box, (24, 22, 30, int(230 * alpha / 255)), toast_box.get_rect(), border_radius=8)
            pygame.draw.rect(toast_box, (210, 175, 95, alpha), toast_box.get_rect(), width=2, border_radius=8)

            text_alpha = toast_surf.copy()
            text_alpha.set_alpha(alpha)
            toast_box.blit(text_alpha, text_alpha.get_rect(center=toast_box.get_rect().center))
            surface.blit(toast_box, box.topleft)