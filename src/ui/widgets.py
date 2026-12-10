from __future__ import annotations

from collections.abc import Callable
from pathlib import Path
import pygame

import settings as cfg


def _get_fonts_dir() -> Path:
    if hasattr(cfg, "FONTS_DIR"):
        return Path(cfg.FONTS_DIR)
    if hasattr(cfg, "UI_DIR"):
        return Path(cfg.UI_DIR) / "fonts"
    return Path(__file__).resolve().parents[2] / "assets" / "ui" / "fonts"


def load_ui_font(size: int, bold: bool = False) -> pygame.font.Font:
    fonts_dir = _get_fonts_dir()
    if fonts_dir.exists():
        for ext in ("*.ttf", "*.otf"):
            matches = sorted(fonts_dir.glob(ext))
            if matches:
                try:
                    return pygame.font.Font(str(matches[0]), size)
                except pygame.error:
                    pass

    for name in ("dejavusans", "liberation sans", "arial", None):
        try:
            return pygame.font.SysFont(name, size, bold=bold)
        except pygame.error:
            continue
    return pygame.font.Font(None, size)


def draw_text_wrapped(
    surface: pygame.Surface,
    text: str,
    font: pygame.font.Font,
    rect: pygame.Rect,
    color: tuple[int, int, int] = (245, 240, 230),
    line_spacing: int = 4,
    align: str = "left",
) -> int:
    """Deseneaza text cu word-wrap in pixeli si intoarce inaltimea totala folosita."""
    line_h = font.get_linesize() + line_spacing
    lines: list[str] = []

    for paragraph in text.split("\n"):
        if not paragraph:
            lines.append("")
            continue
        words = paragraph.split(" ")
        current = ""
        for word in words:
            candidate = word if not current else f"{current} {word}"
            if font.size(candidate)[0] <= rect.width:
                current = candidate
            else:
                if current:
                    lines.append(current)
                if font.size(word)[0] > rect.width:
                    # Cuvant mai lat decat rect-ul: taiem pe caractere
                    chunk = ""
                    for ch in word:
                        c2 = chunk + ch
                        if font.size(c2)[0] <= rect.width:
                            chunk = c2
                        else:
                            if chunk:
                                lines.append(chunk)
                            chunk = ch
                    current = chunk
                else:
                    current = word
        if current:
            lines.append(current)

    y = rect.top
    for line in lines:
        if y + font.get_linesize() > rect.bottom + line_spacing:
            break
        if line:
            surf_line = font.render(line, True, color)
            if align == "center":
                x = rect.centerx - surf_line.get_width() // 2
            elif align == "right":
                x = rect.right - surf_line.get_width()
            else:
                x = rect.left
            surface.blit(surf_line, (x, y))
        y += line_h

    return max(0, (y - line_spacing) - rect.top)


class Panel:
    def __init__(
        self,
        rect: pygame.Rect,
        bg_color: tuple[int, int, int, int] = (24, 22, 30, 225),
        border_color: tuple[int, int, int, int] = (210, 175, 95, 255),
        border_width: int = 2,
        radius: int = 10,
    ) -> None:
        self.rect = pygame.Rect(rect)
        self.bg_color = bg_color
        self.border_color = border_color
        self.border_width = border_width
        self.radius = radius
        self._cached_surf: pygame.Surface | None = None
        self._cached_size: tuple[int, int] | None = None

    def _build_cache(self) -> pygame.Surface:
        w, h = self.rect.size
        surf = pygame.Surface((w, h), pygame.SRCALPHA)
        pygame.draw.rect(surf, self.bg_color, surf.get_rect(), border_radius=self.radius)
        if self.border_width > 0:
            pygame.draw.rect(
                surf,
                self.border_color,
                surf.get_rect(),
                width=self.border_width,
                border_radius=self.radius,
            )
        return surf

    def set_rect(self, rect: pygame.Rect) -> None:
        if rect.size != self.rect.size:
            self._cached_surf = None
        self.rect = pygame.Rect(rect)

    def draw(self, surface: pygame.Surface) -> None:
        if self._cached_surf is None or self._cached_size != self.rect.size:
            self._cached_surf = self._build_cache()
            self._cached_size = self.rect.size
        surface.blit(self._cached_surf, self.rect.topleft)


class Button:
    def __init__(
        self,
        rect: pygame.Rect,
        text: str,
        on_click: Callable[[], None] | None = None,
        font: pygame.font.Font | None = None,
        enabled: bool = True,
    ) -> None:
        self.rect = pygame.Rect(rect)
        self.text = text
        self.on_click = on_click
        self.font = font or load_ui_font(22, bold=True)
        self.enabled = enabled
        self.hovered = False
        self.focused = False
        self.hover_t = 0.0
        self.press_t = 0.0
        self._pressed_down = False

    def set_enabled(self, enabled: bool) -> None:
        self.enabled = enabled
        if not enabled:
            self.hovered = False
            self._pressed_down = False

    def handle_event(self, event: pygame.event.Event) -> bool:
        if not self.enabled:
            return False

        if event.type == pygame.MOUSEMOTION:
            self.hovered = self.rect.collidepoint(event.pos)
            return False

        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.rect.collidepoint(event.pos):
                self._pressed_down = True
                return True

        if event.type == pygame.MOUSEBUTTONUP and event.button == 1:
            was_down = self._pressed_down
            self._pressed_down = False
            if was_down and self.rect.collidepoint(event.pos):
                if self.on_click:
                    self.on_click()
                return True

        if event.type == pygame.KEYDOWN and self.focused:
            if event.key in (pygame.K_RETURN, pygame.K_KP_ENTER, pygame.K_SPACE):
                if self.on_click:
                    self.on_click()
                return True

        return False

    def update(self, dt: float) -> None:
        active_hover = self.enabled and (self.hovered or self.focused)
        target_hover = 1.0 if active_hover else 0.0
        target_press = 1.0 if (self.enabled and self._pressed_down) else 0.0

        self.hover_t += (target_hover - self.hover_t) * min(1.0, 12.0 * dt)
        self.press_t += (target_press - self.press_t) * min(1.0, 18.0 * dt)

    def draw(self, surface: pygame.Surface) -> None:
        offset_y = int(round(2.0 * self.press_t))
        draw_rect = self.rect.move(0, offset_y)

        if not self.enabled:
            bg = (45, 45, 52)
            border = (90, 90, 100)
            fg = (130, 130, 140)
        else:
            bg = (
                int(52 + 38 * self.hover_t),
                int(48 + 34 * self.hover_t),
                int(68 + 42 * self.hover_t),
            )
            border = (
                int(175 + 65 * self.hover_t),
                int(145 + 65 * self.hover_t),
                int(80 + 40 * self.hover_t),
            )
            fg = (250, 245, 232)

        pygame.draw.rect(surface, bg, draw_rect, border_radius=8)
        pygame.draw.rect(surface, border, draw_rect, width=2, border_radius=8)

        label = self.font.render(self.text, True, fg)
        surface.blit(label, label.get_rect(center=draw_rect.center))


class ImageButton:
    def __init__(
        self,
        rect: pygame.Rect,
        image: pygame.Surface,
        on_click: Callable[[], None] | None = None,
        enabled: bool = True,
        glow_color: tuple[int, int, int] = (255, 220, 120),
    ) -> None:
        self.rect = pygame.Rect(rect)
        self.on_click = on_click
        self.enabled = enabled
        self.hovered = False
        self.focused = False
        self.hover_t = 0.0
        self.press_t = 0.0
        self._pressed_down = False

        # Cache scalat si glow calculat o singura data
        self._scaled_normal = pygame.transform.smoothscale(image, self.rect.size)
        self._scaled_hover = pygame.transform.smoothscale(
            image,
            (int(self.rect.width * 1.06), int(self.rect.height * 1.06)),
        )
        self._glow_surf = self._build_glow(self._scaled_hover, glow_color)

    @staticmethod
    def _build_glow(img: pygame.Surface, color: tuple[int, int, int]) -> pygame.Surface:
        pad = 12
        glow = pygame.Surface((img.get_width() + pad * 2, img.get_height() + pad * 2), pygame.SRCALPHA)
        mask = pygame.mask.from_surface(img)
        outline = mask.outline()
        if outline:
            shifted = [(x + pad, y + pad) for (x, y) in outline]
            pygame.draw.lines(glow, (*color, 110), True, shifted, 5)
        return glow

    def handle_event(self, event: pygame.event.Event) -> bool:
        if not self.enabled:
            return False

        if event.type == pygame.MOUSEMOTION:
            self.hovered = self.rect.collidepoint(event.pos)
            return False

        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.rect.collidepoint(event.pos):
                self._pressed_down = True
                return True

        if event.type == pygame.MOUSEBUTTONUP and event.button == 1:
            was_down = self._pressed_down
            self._pressed_down = False
            if was_down and self.rect.collidepoint(event.pos):
                if self.on_click:
                    self.on_click()
                return True

        if event.type == pygame.KEYDOWN and self.focused:
            if event.key in (pygame.K_RETURN, pygame.K_KP_ENTER, pygame.K_SPACE):
                if self.on_click:
                    self.on_click()
                return True

        return False

    def update(self, dt: float) -> None:
        active = self.enabled and (self.hovered or self.focused)
        target_hover = 1.0 if active else 0.0
        target_press = 1.0 if (self.enabled and self._pressed_down) else 0.0
        self.hover_t += (target_hover - self.hover_t) * min(1.0, 12.0 * dt)
        self.press_t += (target_press - self.press_t) * min(1.0, 18.0 * dt)

    def draw(self, surface: pygame.Surface) -> None:
        if self.hover_t > 0.02 and self.enabled:
            g = self._glow_surf.copy()
            g.set_alpha(int(255 * self.hover_t))
            g_rect = g.get_rect(center=self.rect.center)
            surface.blit(g, g_rect)

        if self.hover_t > 0.5:
            img = self._scaled_hover
        else:
            img = self._scaled_normal

        if not self.enabled:
            img = img.copy()
            img.set_alpha(110)

        offset_y = int(round(3.0 * self.press_t))
        draw_rect = img.get_rect(center=(self.rect.centerx, self.rect.centery + offset_y))
        surface.blit(img, draw_rect)