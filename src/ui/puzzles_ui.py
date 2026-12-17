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


class CodeLockPuzzle(PuzzleScreen):
    """Punctul 1: lacatul cutiei electrice, cifrul e dat in cutscene-ul de inceput."""

    title = "Cutia electrică"
    size = (360, 460)

    def __init__(self, screen_size, code: str, on_solved=None, imagine=None) -> None:
        super().__init__(screen_size, on_solved, imagine)
        self.code = str(code)
        self.entered = ""
        self.shake = 0.0
        self.keys: list[tuple[str, pygame.Rect]] = []
        labels = ["1", "2", "3", "4", "5", "6", "7", "8", "9", "C", "0", "OK"]
        bw, bh, gap = 70, 52, 10
        x0 = self.body.centerx - (3 * bw + 2 * gap) // 2
        y0 = self.rect.top + 150
        for i, lab in enumerate(labels):
            r = pygame.Rect(x0 + (i % 3) * (bw + gap), y0 + (i // 3) * (bh + gap), bw, bh)
            self.keys.append((lab, r))

    def close_key(self):
        return None  # E nu inchide aici, ca sa nu iasa cand scrii cifre

    def press(self, label: str) -> None:
        if label == "C":
            self.entered = ""
            self.say("")
        elif label == "OK":
            self.submit()
        elif len(self.entered) < len(self.code):
            self.entered += label
            if len(self.entered) == len(self.code):
                self.submit()

    def submit(self) -> None:
        if self.entered == self.code:
            self.say("Click! Lacătul s-a deschis.", GREEN)
            self.solve()
        else:
            self.entered = ""
            self.shake = 0.4
            self.say("Cifru greșit.", RED)

    def on_event(self, event) -> None:
        if event.type == pygame.KEYDOWN:
            if pygame.K_0 <= event.key <= pygame.K_9:
                self.press(chr(event.key))
            elif pygame.K_KP0 <= event.key <= pygame.K_KP9:
                self.press(str(event.key - pygame.K_KP0))
            elif event.key == pygame.K_BACKSPACE:
                self.entered = self.entered[:-1]
            elif event.key in (pygame.K_RETURN, pygame.K_KP_ENTER):
                self.submit()
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            for lab, r in self.keys:
                if r.collidepoint(event.pos):
                    self.press(lab)

    def update(self, dt=1 / 60) -> None:
        super().update(dt)
        self.shake = max(0.0, self.shake - dt)

    def hint(self) -> str:
        return "Cifre de la tastatură sau click · ESC - închide"

    def draw_body(self, surface) -> None:
        dx = round(math.sin(self.timer * 60) * 6) if self.shake else 0
        n = len(self.code)
        bw = 46
        x0 = self.body.centerx - (n * bw + (n - 1) * 8) // 2 + dx
        for i in range(n):
            r = pygame.Rect(x0 + i * (bw + 8), self.rect.top + 70, bw, 58)
            pygame.draw.rect(surface, (20, 18, 26), r, border_radius=6)
            pygame.draw.rect(surface, RED if self.shake else (210, 175, 95), r, 2, border_radius=6)
            if i < len(self.entered):
                d = self.font_big.render(self.entered[i], True, TEXT)
                surface.blit(d, d.get_rect(center=r.center))
        for lab, r in self.keys:
            _button(surface, r, lab, self.font, r.collidepoint(self.mouse))


class RadioPuzzle(PuzzleScreen):
    """Punctele 2 si 8: radioul. Cu switcher-ul se schimba frecventa, pe fiecare incepe alt colind (fisier audio).
    Nu se afiseaza titluri sau versuri; textul din "text_fara_audio" apare doar cand nu se poate reda sunetul."""

    title = "Radioul"
    size = (560, 340)

    def __init__(self, screen_size, state: GameState, frecvente: list[dict], on_solved=None, imagine=None,
                 audio: RadioAudio | None = None) -> None:
        super().__init__(screen_size, on_solved, imagine)
        self.state = state
        self.frecvente = frecvente
        self.audio = audio or RadioAudio()
        self.sound_ok = False
        curent = state.room_data.get("radio", {}).get("frecventa")
        self.index = next((i for i, f in enumerate(frecvente) if f["id"] == curent), 0)
        self.left = pygame.Rect(self.body.left + 24, self.rect.top + 70, 50, 50)
        self.right = pygame.Rect(self.body.right - 74, self.rect.top + 70, 50, 50)
        self._apply(burst=False)

    def _apply(self, burst: bool = True) -> None:
        f = self.frecvente[self.index]
        self.state.set_radio_frequency(f["id"])
        if f["id"] == "colind_reni":
            self.state.set_flag("colind_reni_auzit")
        if burst:
            self.audio.static_burst()
        self.sound_ok = self.audio.play(f.get("audio"))

    def close(self) -> None:
        self.audio.stop()
        super().close()

    def step(self, d: int) -> None:
        self.index = (self.index + d) % len(self.frecvente)
        self._apply()

    def on_event(self, event) -> None:
        if event.type == pygame.KEYDOWN:
            if event.key in (pygame.K_LEFT, pygame.K_a):
                self.step(-1)
            elif event.key in (pygame.K_RIGHT, pygame.K_d):
                self.step(1)
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.left.collidepoint(event.pos):
                self.step(-1)
            elif self.right.collidepoint(event.pos):
                self.step(1)

    def hint(self) -> str:
        return "◄ ► schimbă frecvența · E sau ESC - închide"

    def draw_body(self, surface) -> None:
        f = self.frecvente[self.index]
        _button(surface, self.left, "◄", self.font, self.left.collidepoint(self.mouse))
        _button(surface, self.right, "►", self.font, self.right.collidepoint(self.mouse))
        freq = self.font_big.render(f"{f['frecventa']} FM", True, GOLD)
        surface.blit(freq, freq.get_rect(center=(self.body.centerx, self.rect.top + 95)))
        # "egalizator": se misca cand se aude ceva, statica mica altfel
        n, bw = 16, 14
        x0 = self.body.centerx - (n * (bw + 4)) // 2
        base = self.rect.top + 200
        for i in range(n):
            if self.sound_ok:
                h = 8 + int(34 * abs(math.sin(self.timer * 5 + i * 0.7) * math.cos(self.timer * 3.1 + i)))
            else:
                h = 4 + random.randint(0, 6)
            pygame.draw.rect(surface, GOLD if self.sound_ok else (90, 85, 100), (x0 + i * (bw + 4), base - h, bw, h), border_radius=2)
        if not self.sound_ok and f.get("text_fara_audio"):
            note = self.font_small.render("(fără sunet)", True, DIM)
            surface.blit(note, note.get_rect(midtop=(self.body.centerx, base + 12)))
            area = pygame.Rect(self.body.left + 40, base + 34, self.body.width - 80, 70)
            draw_text_wrapped(surface, f["text_fara_audio"], self.font_small, area, color=(190, 184, 170), line_spacing=3, align="center")
