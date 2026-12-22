from __future__ import annotations

import os
from collections.abc import Callable
from pathlib import Path

import pygame

import settings as cfg
from settings import *
from logic.game_state import GameState
from ui.hud import Hotbar
from ui.widgets import Button, ImageButton, LegacyImageButton, Panel, draw_text_wrapped, load_ui_font

BACKGROUND_FILE = "background.png"
BUTTON_FILES = {
    "start": "btn_start.png",
    "quit": "btn_quit.png",
}
TITLE = "L?CK3D"


class Interfata:
    def __init__(self):
        self.menu_active = True
        self.fade = 0.0
        self.cursor_hand = False

        self.title_font = pygame.font.SysFont("arial", 64, bold=True)
        self.background = self._load_background()

        cx = width // 2
        cy = height // 2

        self.buttons = [
        LegacyImageButton("Start", BUTTON_FILES["start"], (cx, cy), "start"),
        LegacyImageButton("Quit", BUTTON_FILES["quit"], (cx, cy + 110), "quit"),
        ]

    def _load_background(self):
        bg = pygame.Surface((width, height))
        path = os.path.join(UI_DIR, BACKGROUND_FILE)
        if os.path.exists(path):
            img = pygame.image.load(path).convert()
            iw, ih = img.get_size()
            s = max(width / iw, height / ih)  # "cover" scaling, no stretching
            img = pygame.transform.smoothscale(img, (int(iw * s) + 1, int(ih * s) + 1))
            bg.blit(img, img.get_rect(center=(width // 2, height // 2)))
        else:
            bg.fill((20, 20, 35))

        # slight dark overlay so buttons/title stay readable
        overlay = pygame.Surface((width, height), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 80))
        bg.blit(overlay, (0, 0))
        return bg

    def _set_cursor(self, hand):
        if hand != self.cursor_hand:
            self.cursor_hand = hand
            pygame.mouse.set_cursor(pygame.SYSTEM_CURSOR_HAND if hand else pygame.SYSTEM_CURSOR_ARROW)

    def handle_event(self, event):
        """Returns "start", "quit" or None."""
        if not self.menu_active:
            # ESC during the game goes back to the menu
            if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                self.menu_active = True
                self.fade = 0.0
            return None

        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            for b in self.buttons:
                if b.rect.collidepoint(event.pos):
                    b.pressed = True

        elif event.type == pygame.MOUSEBUTTONUP and event.button == 1:
            clicked = None
            for b in self.buttons:
                if b.pressed and b.rect.collidepoint(event.pos):
                    clicked = b.action
                b.pressed = False

            if clicked == "start":
                self.menu_active = False
                self._set_cursor(False)
            return clicked

        return None

    def update(self):
        if not self.menu_active:
            return
        self.fade = min(1.0, self.fade + 0.04)
        mouse = pygame.mouse.get_pos()
        for b in self.buttons:
            b.update(mouse)
        self._set_cursor(any(b.hovered for b in self.buttons))

    def draw(self, screen):
        if not self.menu_active:
            return

        screen.blit(self.background, (0, 0))

        if TITLE:
            shadow = self.title_font.render(TITLE, True, (0, 0, 0))
            text = self.title_font.render(TITLE, True, (255, 235, 180))
            pos = (width // 2, height // 4)
            screen.blit(shadow, shadow.get_rect(center=(pos[0] + 3, pos[1] + 3)))
            screen.blit(text, text.get_rect(center=pos))

        for b in self.buttons:
            b.draw(screen)

        # fade-in when the menu appears
        if self.fade < 1.0:
            veil = pygame.Surface((width, height))
            veil.set_alpha(int(255 * (1.0 - self.fade)))
            screen.blit(veil, (0, 0))


def _get_ui_dir() -> Path:
    if hasattr(cfg, "UI_DIR"):
        return Path(cfg.UI_DIR)
    return Path(__file__).resolve().parents[2] / "assets" / "ui"


def _has_save_file() -> bool:
    saves_dir = (
        Path(cfg.SAVES_DIR)
        if hasattr(cfg, "SAVES_DIR")
        else Path(__file__).resolve().parents[2] / "saves"
    )
    save_path = saves_dir / "save.json"
    return save_path.exists() and save_path.stat().st_size > 0


class MenuManager:
    def __init__(
        self,
        screen_size: tuple[int, int],
        callbacks: dict[str, Callable[[], None]] | None = None,
    ) -> None:
        self.screen_size = screen_size
        self.callbacks: dict[str, Callable[[], None]] = callbacks or {}
        self.active_screen: str | None = "main"
        self.menu_active: bool = True
        self.fade_alpha: float = 255.0

        self.title_font = load_ui_font(54, bold=True)
        self.subtitle_font = load_ui_font(20, bold=False)
        self.btn_font = load_ui_font(22, bold=True)

        ui_dir = _get_ui_dir()
        self._bg_raw = self._load_image(ui_dir / "background.png")
        self._bg_scaled: pygame.Surface | None = None
        if self._bg_raw is not None:
            self._bg_scaled = self._scale_cover(self._bg_raw, screen_size)

        self._btn_start_img = self._load_image(ui_dir / "btn_start.png")
        self._btn_quit_img = self._load_image(ui_dir / "btn_quit.png")

        self.main_buttons: list[Button | ImageButton] = []
        self.pause_buttons: list[Button] = []
        self.settings_panel = Panel(
            pygame.Rect(
                screen_size[0] // 2 - 240,
                screen_size[1] // 2 - 150,
                480,
                300,
            )
        )
        self.settings_back_btn = Button(
            pygame.Rect(screen_size[0] // 2 - 90, screen_size[1] // 2 + 85, 180, 42),
            "Înapoi",
            on_click=self._back_from_settings,
            font=self.btn_font,
        )
        self._previous_screen: str = "main"
        self.focus_index: int = 0

        self._build_buttons()
        self.show_screen("main")

    @staticmethod
    def _load_image(path: Path) -> pygame.Surface | None:
        if not path.exists():
            return None
        try:
            img = pygame.image.load(str(path))
            if pygame.display.get_surface() is not None:
                return img.convert_alpha()
            return img
        except pygame.error:
            return None

    @staticmethod
    def _scale_cover(img: pygame.Surface, target_size: tuple[int, int]) -> pygame.Surface:
        tw, th = target_size
        iw, ih = img.get_size()
        if iw == 0 or ih == 0:
            return pygame.Surface((tw, th), pygame.SRCALPHA)
        scale = max(tw / iw, th / ih)
        nw, nh = max(1, int(round(iw * scale))), max(1, int(round(ih * scale)))
        scaled = pygame.transform.smoothscale(img, (nw, nh))
        out = pygame.Surface((tw, th), pygame.SRCALPHA)
        out.blit(scaled, ((tw - nw) // 2, (th - nh) // 2))
        return out

    def _fire(self, name: str) -> None:
        cb = self.callbacks.get(name)
        if cb:
            cb()

    def _open_settings(self) -> None:
        self._previous_screen = self.active_screen or "main"
        self.show_screen("settings")

    def _back_from_settings(self) -> None:
        self.show_screen(self._previous_screen)
