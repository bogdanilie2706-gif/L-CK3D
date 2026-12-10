from __future__ import annotations

from collections.abc import Callable
from pathlib import Path
import pygame

import settings as cfg
from ui.widgets import Button, ImageButton, Panel, draw_text_wrapped, load_ui_font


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

    def _build_buttons(self) -> None:
        w, h = self.screen_size
        cx = w // 2
        btn_w, btn_h = 260, 52
        start_y = h // 2 - 70
        gap = 72

        has_save = _has_save_file()

        def _make_img_or_text_btn(
            img: pygame.Surface | None,
            text: str,
            y_center: int,
            on_click: Callable[[], None],
            enabled: bool = True,
        ) -> Button | ImageButton:
            if img is not None:
                iw, ih = img.get_size()
                # Pastreaza proportiile fara sa intinda aiurea
                max_w, max_h = 280, 68
                scale = min(max_w / max(1, iw), max_h / max(1, ih), 1.0)
                rect = pygame.Rect(0, 0, max(60, int(round(iw * scale))), max(32, int(round(ih * scale))))
                rect.center = (cx, y_center)
                return ImageButton(rect, img, on_click=on_click, enabled=enabled)

            rect = pygame.Rect(0, 0, btn_w, btn_h)
            rect.center = (cx, y_center)
            return Button(rect, text, on_click=on_click, font=self.btn_font, enabled=enabled)

        btn_new = _make_img_or_text_btn(
            self._btn_start_img,
            "Joc nou",
            start_y,
            lambda: self._fire("new_game"),
        )

        btn_continue = Button(
            pygame.Rect(cx - btn_w // 2, start_y + gap - btn_h // 2, btn_w, btn_h),
            "Continuă",
            on_click=lambda: self._fire("continue"),
            font=self.btn_font,
            enabled=has_save,
        )

        btn_settings = Button(
            pygame.Rect(cx - btn_w // 2, start_y + gap * 2 - btn_h // 2, btn_w, btn_h),
            "Setări",
            on_click=self._open_settings,
            font=self.btn_font,
        )

        btn_quit = _make_img_or_text_btn(
            self._btn_quit_img,
            "Ieșire",
            start_y + gap * 3,
            lambda: self._fire("quit"),
        )

        self.main_buttons = [btn_new, btn_continue, btn_settings, btn_quit]

        p_start_y = h // 2 - 50
        self.pause_buttons = [
            Button(
                pygame.Rect(cx - btn_w // 2, p_start_y - btn_h // 2, btn_w, btn_h),
                "Continuă",
                on_click=lambda: self._fire("resume"),
                font=self.btn_font,
            ),
            Button(
                pygame.Rect(cx - btn_w // 2, p_start_y + gap - btn_h // 2, btn_w, btn_h),
                "Setări",
                on_click=self._open_settings,
                font=self.btn_font,
            ),
            Button(
                pygame.Rect(cx - btn_w // 2, p_start_y + gap * 2 - btn_h // 2, btn_w, btn_h),
                "Meniu principal",
                on_click=lambda: self._fire("main_menu"),
                font=self.btn_font,
            ),
        ]

    def show_screen(self, screen_name: str | None) -> None:
        if screen_name == "main":
            self._build_buttons()
        self.active_screen = screen_name
        self.menu_active = screen_name == "main"
        if screen_name == "main":
            self.fade_alpha = 255.0
        self.focus_index = 0
        self._sync_focus()

    def _current_buttons(self) -> list[Button | ImageButton]:
        if self.active_screen == "main":
            return self.main_buttons
        if self.active_screen == "pause":
            return self.pause_buttons
        if self.active_screen == "settings":
            return [self.settings_back_btn]
        return []

    def _sync_focus(self) -> None:
        buttons = self._current_buttons()
        enabled_indices = [i for i, b in enumerate(buttons) if getattr(b, "enabled", True)]
        if not enabled_indices:
            for b in buttons:
                b.focused = False
            return
        if self.focus_index not in enabled_indices:
            self.focus_index = enabled_indices[0]
        for i, b in enumerate(buttons):
            b.focused = i == self.focus_index

    def _move_focus(self, delta: int) -> None:
        buttons = self._current_buttons()
        enabled_indices = [i for i, b in enumerate(buttons) if getattr(b, "enabled", True)]
        if not enabled_indices:
            return
        if self.focus_index in enabled_indices:
            pos = enabled_indices.index(self.focus_index)
            self.focus_index = enabled_indices[(pos + delta) % len(enabled_indices)]
        else:
            self.focus_index = enabled_indices[0]
        self._sync_focus()

    def handle_event(self, event: pygame.event.Event) -> bool:
        if self.active_screen is None:
            return False

        if event.type == pygame.KEYDOWN:
            if event.key in (pygame.K_DOWN, pygame.K_s):
                self._move_focus(1)
                return True
            if event.key in (pygame.K_UP, pygame.K_w):
                self._move_focus(-1)
                return True

        buttons = self._current_buttons()
        for i, btn in enumerate(buttons):
            if event.type == pygame.MOUSEMOTION and getattr(btn, "enabled", True):
                if btn.rect.collidepoint(event.pos):
                    self.focus_index = i
                    self._sync_focus()
            if btn.handle_event(event):
                return True

        # Blocheaza click-urile pe fundal cand suntem intr-un ecran de meniu
        return event.type in (pygame.MOUSEBUTTONDOWN, pygame.MOUSEBUTTONUP)

    def update(self, dt: float = 1.0 / 60.0) -> None:
        if self.active_screen is None:
            return
        if self.active_screen == "main" and self.fade_alpha > 0.0:
            self.fade_alpha = max(0.0, self.fade_alpha - 420.0 * dt)
        for btn in self._current_buttons():
            btn.update(dt)

    def draw(self, surface: pygame.Surface) -> None:
        if self.active_screen is None:
            return

        w, h = surface.get_size()

        if self.active_screen == "main":
            if self._bg_scaled is not None:
                surface.blit(self._bg_scaled, (0, 0))
            else:
                surface.fill((18, 20, 28))

            title_text = "L?CK3D"
            shadow = self.title_font.render(title_text, True, (10, 10, 15))
            title = self.title_font.render(title_text, True, (245, 225, 165))
            t_rect = title.get_rect(center=(w // 2, h // 4 - 10))
            surface.blit(shadow, t_rect.move(3, 4))
            surface.blit(title, t_rect)

            for btn in self.main_buttons:
                btn.draw(surface)

            if self.fade_alpha > 0.0:
                fade_surf = pygame.Surface((w, h))
                fade_surf.fill((0, 0, 0))
                fade_surf.set_alpha(int(self.fade_alpha))
                surface.blit(fade_surf, (0, 0))

        elif self.active_screen == "pause":
            dim = pygame.Surface((w, h), pygame.SRCALPHA)
            dim.fill((0, 0, 0, 155))
            surface.blit(dim, (0, 0))

            p_title = self.title_font.render("PAUZĂ", True, (245, 240, 230))
            surface.blit(p_title, p_title.get_rect(center=(w // 2, h // 4)))

            for btn in self.pause_buttons:
                btn.draw(surface)

        elif self.active_screen == "settings":
            dim = pygame.Surface((w, h), pygame.SRCALPHA)
            dim.fill((0, 0, 0, 165))
            surface.blit(dim, (0, 0))

            self.settings_panel.draw(surface)
            heading = self.btn_font.render("Setări", True, (245, 225, 165))
            surface.blit(
                heading,
                heading.get_rect(center=(self.settings_panel.rect.centerx, self.settings_panel.rect.top + 32)),
            )
            info_rect = pygame.Rect(
                self.settings_panel.rect.left + 28,
                self.settings_panel.rect.top + 68,
                self.settings_panel.rect.width - 56,
                110,
            )
            draw_text_wrapped(
                surface,
                "Controale: WASD mișcare, Shift sprint, 1-8 hotbar, ESC pauză.\nVolumul și setările complete vor fi adăugate în G4.2.",
                self.subtitle_font,
                info_rect,
                color=(225, 220, 210),
            )
            self.settings_back_btn.draw(surface)
class Interfata(MenuManager):
    """Compatibilitate temporara cu src/main.py pana la finalizarea B1.1."""

    def __init__(self, screen_size: tuple[int, int] | None = None) -> None:
        if screen_size is None:
            surf = pygame.display.get_surface()
            if surf is not None:
                screen_size = surf.get_size()
            elif hasattr(cfg, "WIDTH") and hasattr(cfg, "HEIGHT"):
                screen_size = (int(cfg.WIDTH), int(cfg.HEIGHT))
            else:
                screen_size = (800, 600)

        self._pending_action: str | None = None
        super().__init__(
            screen_size,
            callbacks={
                "new_game": self._on_start,
                "continue": self._on_start,
                "quit": self._on_quit,
                "resume": self._on_resume,
                "main_menu": self._on_main_menu,
            },
        )

    def _on_start(self) -> None:
        self.menu_active = False
        self.active_screen = None
        self._pending_action = "start"

    def _on_quit(self) -> None:
        self.menu_active = False
        self._pending_action = "quit"
        pygame.event.post(pygame.event.Event(pygame.QUIT))

    def _on_resume(self) -> None:
        self.active_screen = None
        self.menu_active = False

    def _on_main_menu(self) -> None:
        self.show_screen("main")

    def handle_event(self, event: pygame.event.Event) -> str | None:  # type: ignore[override]
        if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
            if not self.menu_active:
                self.show_screen("main")
                return "menu"

        self._pending_action = None
        super().handle_event(event)
        return self._pending_action
class UI:

    def __init__(
        self,
        state: GameState,
        callbacks: dict[str, Callable[[], None]] | None = None,
        screen_size: tuple[int, int] | None = None,
    ) -> None:
        if screen_size is None:
            surf = pygame.display.get_surface()
            if surf is not None:
                screen_size = surf.get_size()
            elif hasattr(cfg, "WIDTH") and hasattr(cfg, "HEIGHT"):
                screen_size = (int(cfg.WIDTH), int(cfg.HEIGHT))
            else:
                screen_size = (800, 600)

        self.state = state
        self.menus = MenuManager(screen_size, callbacks=callbacks)
        self.hud = Hotbar(screen_size, state.inventory)

    def show_screen(self, screen_name: str | None) -> None:
        self.menus.show_screen(screen_name)

    def is_blocking(self) -> bool:
        return self.menus.active_screen is not None

    def handle_event(self, event: pygame.event.Event) -> bool:
        if self.menus.active_screen is not None:
            return self.menus.handle_event(event)
        return self.hud.handle_event(event)

    def update(self, dt: float = 1.0 / 60.0) -> None:
        self.menus.update(dt)
        if self.menus.active_screen is None:
            self.hud.update(dt)

    def draw(self, surface: pygame.Surface) -> None:
        if self.menus.active_screen is not None:
            self.menus.draw(surface)
            return
        self.hud.draw(surface)

    # Stub-uri conform contractului 5.2 (se completeaza in G1.4, G2.1, G2.2, G3.1)
    def open_inspect(self, obj_data: dict, on_take=None, on_use=None) -> None:
        print("[STUB UI] open_inspect:", obj_data.get("id"))

    def show_dialog(self, text_key: str, on_close=None) -> None:
        print("[STUB UI] show_dialog:", text_key)
        if on_close:
            on_close()

    def open_puzzle(self, puzzle_id: str, on_solved=None) -> None:
        print("[STUB UI] open_puzzle:", puzzle_id)
        if on_solved:
            on_solved()

    def toast(self, text: str) -> None:
        print("[STUB UI] toast:", text)