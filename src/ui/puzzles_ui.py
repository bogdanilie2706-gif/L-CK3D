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


class BookshelfPuzzle(PuzzleScreen):
    """Punctul 7: dulapul cu carti. Hintul din semineu da initialele autorilor, jucatorul trage in afara cele 3 carti potrivite."""

    title = "Dulapul cu cărți"
    size = (640, 510)
    COLS = 8
    BOOK_W, BOOK_H, GAP, ROW_GAP = 56, 140, 10, 40

    def __init__(self, screen_size, state: GameState, carti: list[dict], corecte: list[str], on_solved=None, imagine=None) -> None:
        super().__init__(screen_size, on_solved, imagine)
        self.state = state
        self.carti = carti
        self.corecte = corecte
        self.pulled: list[str] = list(state.room_data.get("dulap_carti", {}).get("carti_trase", []))
        self.cursor = 0
        cols = min(self.COLS, len(carti)) or 1
        x0 = self.body.centerx - (cols * self.BOOK_W + (cols - 1) * self.GAP) // 2
        self.rects = []
        for i in range(len(carti)):
            row, col = divmod(i, cols)
            self.rects.append(pygame.Rect(x0 + col * (self.BOOK_W + self.GAP), self.rect.top + 64 + row * (self.BOOK_H + self.ROW_GAP),
                                          self.BOOK_W, self.BOOK_H))
        self.spines = [self._spine(c["titlu"], self.BOOK_H - 14, self.BOOK_W - 8) for c in carti]

    @staticmethod
    def _wrap(titlu: str, font: pygame.font.Font, length: int) -> list[str]:
        lines, cur = [], ""
        for word in titlu.split():
            test = f"{cur} {word}".strip()
            if cur and font.size(test)[0] > length:
                lines.append(cur)
                cur = word
            else:
                cur = test
        return lines + [cur]

    def _spine(self, titlu: str, length: int, thickness: int) -> pygame.Surface:
        # cel mai mare font la care titlul incape pe cotor, pe una pana la trei linii
        for size in (14, 13, 12, 11, 10, 9, 8):
            font = load_ui_font(size, bold=True)
            lines = self._wrap(titlu, font, length)
            if len(lines) * font.get_linesize() <= thickness:
                break
        lh = font.get_linesize()
        surf = pygame.Surface((length, lh * len(lines)), pygame.SRCALPHA)
        for i, line in enumerate(lines):
            txt = font.render(line, True, (250, 244, 230))
            surf.blit(txt, txt.get_rect(midtop=(length // 2, i * lh)))
        return pygame.transform.rotate(surf, 90)

    def toggle(self, i: int) -> None:
        cid = self.carti[i]["id"]
        if cid in self.pulled:
            self.pulled.remove(cid)
        else:
            self.pulled.append(cid)
        self.state.room_data.setdefault("dulap_carti", {})["carti_trase"] = list(self.pulled)
        if self.state.verify_books_selection(list(self.pulled), list(self.corecte)):
            self.say("Dulapul se mișcă...", GREEN)
            self.solve()

    def on_event(self, event) -> None:
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            for i, r in enumerate(self.rects):
                if r.collidepoint(event.pos):
                    self.cursor = i
                    self.toggle(i)
                    break
        elif event.type == pygame.KEYDOWN:
            if event.key in (pygame.K_LEFT, pygame.K_a):
                self.cursor = (self.cursor - 1) % len(self.carti)
            elif event.key in (pygame.K_RIGHT, pygame.K_d):
                self.cursor = (self.cursor + 1) % len(self.carti)
            elif event.key in (pygame.K_UP, pygame.K_w):
                self.cursor = (self.cursor - self.COLS) % len(self.carti)
            elif event.key in (pygame.K_DOWN, pygame.K_s):
                self.cursor = (self.cursor + self.COLS) % len(self.carti)
            elif event.key in (pygame.K_RETURN, pygame.K_KP_ENTER, pygame.K_SPACE):
                self.toggle(self.cursor)

    def hint(self) -> str:
        return "Click pe o carte o trage afară · săgeți + Enter · E sau ESC - închide"

    def draw_body(self, surface) -> None:
        hover = next((i for i, r in enumerate(self.rects) if r.collidepoint(self.mouse)), None)
        for row_top in sorted({r.top for r in self.rects}):
            shelf = pygame.Rect(self.body.left + 24, row_top + self.BOOK_H + 4, self.body.width - 48, 9)
            pygame.draw.rect(surface, (110, 78, 50), shelf, border_radius=3)
        for i, (c, r) in enumerate(zip(self.carti, self.rects)):
            rr = r.move(0, 20) if c["id"] in self.pulled else r
            pygame.draw.rect(surface, tuple(max(0, v - 60) for v in c["culoare"]), rr.move(3, 3), border_radius=3)
            pygame.draw.rect(surface, tuple(c["culoare"]), rr, border_radius=3)
            pygame.draw.rect(surface, GOLD if i in (hover, self.cursor) else (20, 16, 14), rr, 2, border_radius=3)
            sp = self.spines[i]
            surface.blit(sp, sp.get_rect(center=rr.center))
        c = self.carti[hover if hover is not None else self.cursor]
        cap = self.font.render(f"{c['titlu']} — {c.get('autor', '')}", True, TEXT)
        surface.blit(cap, cap.get_rect(midtop=(self.body.centerx, self.rect.bottom - 74)))


class ReindeerPuzzle(PuzzleScreen):
    """Punctul 8: 8 butoane, unul pentru fiecare ren. Trebuie apasate in ordinea corecta, la greseala se reseteaza."""

    title = "Panoul renilor"
    size = (560, 420)

    def __init__(self, screen_size, state: GameState, nume: list[str], on_solved=None, imagine=None) -> None:
        super().__init__(screen_size, on_solved, imagine)
        self.state = state
        self.nume = nume
        self.flash = 0.0
        self.buttons: list[pygame.Rect] = []
        x0 = self.body.centerx - 3 * 133 // 2
        for i in range(len(nume)):
            col, row = i % 4, i // 4
            self.buttons.append(pygame.Rect(0, 0, 100, 100))
            self.buttons[-1].center = (x0 + col * 133, self.rect.top + 150 + row * 120)

    def pressed(self) -> list[str]:
        return self.state.room_data.get("reni_panou", {}).get("apasate", [])

    def press(self, i: int) -> None:
        faza_cutii = self.state.reindeer_lineup_changed()
        rez = self.state.press_reindeer(self.nume[i])
        if rez == "gresit":
            self.flash = 0.5
            self.say("Ordine greșită. Butoanele s-au resetat.", RED)
        elif rez == "corect":
            self.say("Ordinea e corectă!", GREEN)
            self.solve("cutii" if faza_cutii else "camera")
        else:
            self.say("")

    def on_event(self, event) -> None:
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            for i, r in enumerate(self.buttons):
                if pygame.Vector2(r.center).distance_to(event.pos) <= r.width / 2:
                    self.press(i)
                    break
        elif event.type == pygame.KEYDOWN and pygame.K_1 <= event.key <= pygame.K_8:
            i = event.key - pygame.K_1
            if i < len(self.nume):
                self.press(i)

    def update(self, dt=1 / 60) -> None:
        super().update(dt)
        self.flash = max(0.0, self.flash - dt)

    def hint(self) -> str:
        return "Apasă renii în ordine · tastele 1-8 · ESC - închide"

    def draw_body(self, surface) -> None:
        apasate = self.pressed()
        total = len(self.nume)
        for i in range(total):
            c = pygame.Rect(0, 0, 14, 14)
            c.center = (self.body.centerx - (total - 1) * 11 + i * 22, self.rect.top + 62)
            pygame.draw.circle(surface, GREEN if i < len(apasate) else (60, 55, 66), c.center, 7)
        for i, (n, r) in enumerate(zip(self.nume, self.buttons)):
            lit = n in apasate
            hover = pygame.Vector2(r.center).distance_to(self.mouse) <= r.width / 2
            fill = RED if self.flash else (GREEN if lit else (70, 60, 84))
            if hover and not lit and not self.flash:
                fill = (95, 82, 112)
            pygame.draw.circle(surface, fill, r.center, r.width // 2)
            pygame.draw.circle(surface, (210, 175, 95), r.center, r.width // 2, 3)
            txt = self.font_small.render(n, True, TEXT)
            surface.blit(txt, txt.get_rect(center=(r.centerx, r.centery - 8)))
            num = self.font_small.render(str(i + 1), True, DIM)
            surface.blit(num, num.get_rect(center=(r.centerx, r.centery + 14)))


def build_puzzle(puzzle_id: str, state: GameState, screen_size: tuple[int, int], on_solved=None) -> PuzzleScreen | None:
    data = load_puzzles()
    if puzzle_id == "cutie_electrica":
        c = data["cutie_electrica"]
        return CodeLockPuzzle(screen_size, c["cod"], on_solved, c.get("imagine"))
    if puzzle_id == "radio":
        c = data["radio"]
        return RadioPuzzle(screen_size, state, c["frecvente"], on_solved, c.get("imagine"))
    if puzzle_id == "biblioteca":
        c = data["carti"]
        return BookshelfPuzzle(screen_size, state, c["carti"], c["corecte"], on_solved, c.get("imagine"))
    if puzzle_id == "panou_reni":
        c = data["reni"]
        return ReindeerPuzzle(screen_size, state, c["aranjare"], on_solved, c.get("imagine"))
    return None
