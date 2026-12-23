"""Ajutoare pentru testele care joaca jocul fara fereastra: apasari de taste, mers la obiecte, puzzle-uri."""
import conftest  # noqa: F401

import pygame

from main import Game
from ui.puzzles_ui import ReindeerPuzzle


def key(g, k):
    g.handle_events_for_test = True
    g._handle_play_event(pygame.event.Event(pygame.KEYDOWN, key=k))
    frame(g, 2)


def click(g, pos):
    g._handle_play_event(pygame.event.Event(pygame.MOUSEBUTTONDOWN, pos=pos, button=1))
    g._handle_play_event(pygame.event.Event(pygame.MOUSEBUTTONUP, pos=pos, button=1))
    frame(g, 2)


def frame(g, n=1):
    for _ in range(n):
        g.update(0.016)
        g.draw()


def close_dialogs(g):
    # inchide toate dialogurile deschise (E pana nu mai e nimic)
    for _ in range(10):
        if not g.play_ui.dialog.active:
            return
        key(g, pygame.K_e)
    raise AssertionError("dialogul nu se mai inchide")


def go_to(g, obj_id):
    obj = next(o for o in g.level.interactables if o.id == obj_id)
    for dx, dy, direction in ((0, 1, "up"), (0, -1, "down"), (1, 0, "left"), (-1, 0, "right")):
        g.player.direction = direction
        f = g.player.facing
        # hitbox ul in fata obiectului, cu fata spre el
        centru = (obj.rect.centerx - f.x * 24, obj.rect.centery - f.y * 24)
        g.player.place((centru[0], centru[1] + g.player.hitbox.height // 2))
        if g.level.interactable_in_front(g.player, g.state) is obj:
            return obj
    raise AssertionError(f"nu pot ajunge la {obj_id}")


def use(g, obj_id):
    go_to(g, obj_id)
    key(g, pygame.K_e)


def pick(g, obj_id):
    use(g, obj_id)
    assert g.state.has_flag(f"luat_{obj_id}"), f"{obj_id} nu a fost luat"


def solve_reindeer(g, order):
    use(g, "panou_reni")
    p = g.play_ui.puzzle
    assert isinstance(p, ReindeerPuzzle)
    for nume in order:
        click(g, p.buttons[p.nume.index(nume)].center)


def new_game():
    pygame.init()
    g = Game()
    g.new_game()
    frame(g)
    return g
