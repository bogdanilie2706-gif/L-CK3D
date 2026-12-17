"""Puzzle-urile din plan: cutia electrica (1), radioul (2/8), panoul renilor (8), dulapul cu carti (7)."""
from __future__ import annotations

import math
import random
from collections.abc import Callable

import pygame

from logic.content import load_puzzles
from logic.game_state import GameState
from ui.audio import RadioAudio
from ui.images import load_ui_image
from ui.widgets import Panel, draw_text_wrapped, load_ui_font

GOLD = (245, 225, 165)
TEXT = (242, 238, 228)
DIM = (170, 160, 140)
RED = (210, 70, 60)
GREEN = (90, 190, 110)
IMG_COL = 210  # latimea coloanei cu poza, cand un puzzle are "imagine" in puzzles.json


def _button(surface, rect, label, font, hover=False, color=(60, 52, 70), border=(210, 175, 95)):
    pygame.draw.rect(surface, tuple(min(255, c + 25) for c in color) if hover else color, rect, border_radius=8)
    pygame.draw.rect(surface, border, rect, 2, border_radius=8)
    txt = font.render(label, True, TEXT)
    surface.blit(txt, txt.get_rect(center=rect.center))


class PuzzleScreen:
    """Baza: fereastra modala. ESC sau E o inchid. Cu "imagine" in puzzles.json apare o poza in stanga."""

    title = ""
    size = (540, 420)  # marimea zonei de continut, fara coloana cu poza

    def __init__(self, screen_size: tuple[int, int], on_solved: Callable[..., None] | None = None, imagine: str | None = None) -> None:
        sw, sh = screen_size
        self.image = load_ui_image(imagine, (IMG_COL - 30, self.size[1] - 120))
        extra = IMG_COL if self.image else 0
        w, h = min(self.size[0] + extra, sw - 20), min(self.size[1], sh - 20)
        self.rect = pygame.Rect((sw - w) // 2, max(10, (sh - h) // 2 - 34), w, h)  # putin mai sus, sa nu acopere hotbar-ul
        self.body = pygame.Rect(self.rect.left + extra, self.rect.top, self.rect.width - extra, self.rect.height)
        self._panel = Panel(self.rect, radius=12)
        self.font_title = load_ui_font(24, bold=True)
        self.font = load_ui_font(18)
        self.font_small = load_ui_font(14)
        self.font_big = load_ui_font(38, bold=True)
        self.active = True
        self.on_solved = on_solved
        self.message = ""
        self.message_color = TEXT
        self.timer = 0.0
        self.mouse = (0, 0)

    def close(self) -> None:
        self.active = False

    def solve(self, *args) -> None:
        cb = self.on_solved
        self.close()
        if cb:
            cb(*args)

    def say(self, text: str, color=TEXT) -> None:
        self.message, self.message_color = text, color

    def handle_event(self, event: pygame.event.Event) -> bool:
        if not self.active:
            return False
        if event.type == pygame.MOUSEMOTION:
            self.mouse = event.pos
        if event.type == pygame.KEYDOWN and event.key in (pygame.K_ESCAPE, self.close_key()):
            self.close()
            return True
        self.on_event(event)
        return event.type in (pygame.KEYDOWN, pygame.KEYUP, pygame.MOUSEBUTTONDOWN, pygame.MOUSEBUTTONUP,
                              pygame.MOUSEMOTION, pygame.MOUSEWHEEL)

    def close_key(self):
        return pygame.K_e

    def on_event(self, event: pygame.event.Event) -> None:
        pass

    def update(self, dt: float = 1.0 / 60.0) -> None:
        self.timer += dt

    def draw(self, surface: pygame.Surface) -> None:
        if not self.active:
            return
        dim = pygame.Surface(surface.get_size(), pygame.SRCALPHA)
        dim.fill((0, 0, 0, 150))
        surface.blit(dim, (0, 0))
        self._panel.draw(surface)
        if self.image is not None:
            slot = pygame.Rect(self.rect.left + 15, self.rect.top + 60, IMG_COL - 30, self.rect.height - 120)
            surface.blit(self.image, self.image.get_rect(center=slot.center))
        title = self.font_title.render(self.title, True, GOLD)
        surface.blit(title, title.get_rect(midtop=(self.body.centerx, self.rect.top + 16)))
        self.draw_body(surface)
        if self.message:
            msg = self.font.render(self.message, True, self.message_color)
            surface.blit(msg, msg.get_rect(midbottom=(self.body.centerx, self.rect.bottom - 34)))
        hint = self.font_small.render(self.hint(), True, DIM)
        surface.blit(hint, hint.get_rect(midbottom=(self.body.centerx, self.rect.bottom - 10)))

    def hint(self) -> str:
        return "ESC - închide"

    def draw_body(self, surface: pygame.Surface) -> None:
        pass
