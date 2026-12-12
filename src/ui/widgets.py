from __future__ import annotations

import os
from collections.abc import Callable
from pathlib import Path

import pygame

import settings as cfg
from settings import *

# latimea la care se scaleaza butoanele (inaltimea isi pastreaza proportia)
BUTTON_WIDTH = 130


class LegacyImageButton:
    def __init__(self, label, image_file, center, action):
        self.action = action
        self.base = self._load(label, image_file)
        self.rect = self.base.get_rect(center=center)

        # brighter copy, faded in on hover
        self.bright = self.base.copy()
        self.bright.fill((60, 60, 60, 0), special_flags=pygame.BLEND_RGB_ADD)

        self.hover = 0.0     # 0..1, animated
        self.press = 0.0     # 0..1, animated
        self.hovered = False
        self.pressed = False

    def _load(self, label, image_file):
        path = os.path.join(UI_DIR, image_file)
        if os.path.exists(path):
            img = pygame.image.load(path).convert_alpha()
            h = int(img.get_height() * BUTTON_WIDTH / img.get_width())
            return pygame.transform.smoothscale(img, (BUTTON_WIDTH, h))

        # fallback if the picture is missing: simple rounded button with text
        surf = pygame.Surface((BUTTON_WIDTH, 80), pygame.SRCALPHA)
        pygame.draw.rect(surf, (40, 40, 70), surf.get_rect(), border_radius=18)
        pygame.draw.rect(surf, (120, 120, 200), surf.get_rect(), width=3, border_radius=18)
        font = pygame.font.SysFont("arial", 34, bold=True)
        text = font.render(label, True, (240, 240, 240))
        surf.blit(text, text.get_rect(center=surf.get_rect().center))
        return surf

    def update(self, mouse_pos):
        self.hovered = self.rect.collidepoint(mouse_pos)
        # smooth animation towards the target
        self.hover += ((1.0 if self.hovered else 0.0) - self.hover) * 0.2
        target_press = 1.0 if (self.pressed and self.hovered) else 0.0
        self.press += (target_press - self.press) * 0.35

    def draw(self, screen):
        scale = 1.0 + 0.12 * self.hover - 0.08 * self.press
        w = int(self.base.get_width() * scale)
        h = int(self.base.get_height() * scale)
        center = (self.rect.centerx, self.rect.centery - 6 * self.hover)  # small lift

        # soft golden glow behind the button
        if self.hover > 0.02:
            glow = pygame.Surface((w + 100, h + 100), pygame.SRCALPHA)
            steps = 10
            for i in range(steps):  # biggest and faintest first
                r = pygame.Rect(0, 0, w + (steps - i) * 8, h + (steps - i) * 8)
                r.center = glow.get_rect().center
                alpha = int(((i + 1) / steps) * 60 * self.hover)
                pygame.draw.rect(glow, (255, 200, 80, alpha), r, border_radius=20 + (steps - i) * 3)
            screen.blit(glow, glow.get_rect(center=center))

        img = pygame.transform.smoothscale(self.base, (w, h))
        screen.blit(img, img.get_rect(center=center))

        # brighten on hover
        if self.hover > 0.02:
            b = pygame.transform.smoothscale(self.bright, (w, h))
            b.set_alpha(int(255 * self.hover))
            screen.blit(b, b.get_rect(center=center))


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
